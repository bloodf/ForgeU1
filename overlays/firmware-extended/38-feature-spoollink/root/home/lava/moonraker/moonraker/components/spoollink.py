# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

# SpoolLink — bridge between Spoolman and the Snapmaker AFC/RFID stack.
#
# Runs inside Moonraker as a component. It registers the
# `spoollink_resolve_spool` and `spoollink_unlink_card` remote methods for
# the Klipper `[spoollink]` router, resolves scanned cards (or explicit spool IDs) against the
# Spoolman REST API, binds card UIDs to spools, keeps Moonraker's active
# spool in sync with the toolhead, and pushes the resolved filament info
# back into Klipper via the `spoollink/set` endpoint. `POST
# /server/spoollink/assign` assigns or clears a spool without G-code, so it
# does not wait for a running load or print.
#
# Card UIDs live in one store, selected by `tag_store`: `card_uids` (the
# default), the spool extra field that works with every Spoolman version, or
# `native`, Spoolman's NFC/RFID tags from v0.27.0. Moving the links when the
# store is switched is done by `spoollink_migrate.py`.
#
# This file may be distributed under the terms of the GNU GPLv3 license.

from __future__ import annotations
import asyncio
import json
import logging
import os
import re
import socket
import time
from datetime import timezone
from email.utils import parsedate_to_datetime
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple
from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .http_client import HttpClient, HttpResponse
    from .klippy_apis import KlippyAPI as APIComp

RESOLVE_METHOD = "spoollink_resolve_spool"
UNLINK_METHOD = "spoollink_unlink_card"
SET_ENDPOINT = "spoollink/set"
ASSIGN_ENDPOINT = "/server/spoollink/assign"
STATUS_ENDPOINT = "/server/spoollink/status"
CHANNEL_COUNT = 4
TAG_API_MIN_VERSION = (0, 27, 0)
# Cache entries that were not written for this long are dropped
CACHE_TTL_DAYS = 14
# Empty file in the cache directory. It marks that the entry times come from Spoolman
CACHE_CLOCK_MARKER = ".spoolman-time"
# `filament_color_multi` in Klipper holds at most this many colors
MAX_COLORS = 5
# `variant` values that mean "no subtype". Spoolman's web form stores an
# untouched field as an empty string, so an empty value cannot mean it.
NO_VARIANT = ("-", "none")
# Spoolman's `multi_color_direction` as Klipper's `MULTI_MODE`: 0 = segment,
# 1 = gradient
MULTI_MODES = {"coaxial": 1, "longitudinal": 0}


def _unquote(value: str) -> str:
    s = value.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s


def _parse_card_uids(spool: dict) -> List[str]:
    raw = _unquote((spool.get("extra") or {}).get("card_uids") or "")
    return [u.strip().upper() for u in raw.split(",") if u.strip()]


def _parse_tag_uids(spool: dict) -> List[str]:
    return [str(t["uid"]).upper() for t in spool.get("tags") or []
            if t.get("uid")]


# `tag_subtype` is used when the Spoolman filament has no variant.
def _parse_variant(vendor: str, filament: dict, tag_subtype: str = "") -> str:
    variant = _unquote(
        (filament.get("extra") or {}).get("variant") or "").strip()
    if variant.lower() in NO_VARIANT:
        return ""
    if variant or tag_subtype:
        return variant or tag_subtype
    return "Basic" if vendor.lower() == "snapmaker" else ""


# Splits a Spoolman color into RRGGBB and alpha. Spoolman stores `RRGGBB` or
# `RRGGBBAA`, alpha last. A color without alpha is opaque.
def _split_color(color: str) -> Tuple[str, int]:
    color = color.strip().upper()
    return color[:6], int(color[6:8], 16) if len(color) == 8 else 0xFF


class SpoolLink:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        url = config.get("server").strip().rstrip("/")
        if "://" not in url:
            url = "http://" + url
        self._spoolman_url = url
        self._cache_dir: Optional[str] = config.get("cache_dir", None)
        # Spoolman's time from its last response: (epoch, monotonic) or None
        self._spoolman_clock: Optional[tuple] = None
        # Day (Spoolman's calendar, UTC) of the last cache expiry run
        self._expiry_day: Optional[int] = None
        self._force_generic_vendor = config.getboolean(
            "force_generic_vendor", False)
        self._tag_api: bool = config.getchoice(
            "tag_store", {"card_uids": False, "native": True}, "card_uids",
            force_lowercase=True)
        # Whether the server supports native tags: None until checked.
        self._tag_api_supported: Optional[bool] = None
        self.http_client: HttpClient = self.server.lookup_component("http_client")
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")

        self._duplicate_uid_guard: bool = config.getboolean(
            "duplicate_uid_guard", True)
        self._extended_colors: bool = config.getboolean(
            "extended_colors", True)
        self._log_spool_drops: bool = config.getboolean(
            "log_spool_drops", False)
        self._cache_reconcile: bool = config.getboolean(
            "cache_reconcile", True)
        self._keep_tag_subtype: bool = config.getboolean(
            "keep_tag_subtype", True)
        self._fluidd_assign: bool = config.getboolean(
            "fluidd_assign", False)
        self._clear_missing_card: bool = config.getboolean(
            "clear_missing_card", True)

        self._channel_event_times: Dict[int, float] = {}
        # Channel -> spool SpoolLink applied from a card read, while that is
        # the channel's spool. Only these are cleared by a read with no tag.
        self._card_spools: Dict[int, int] = {}
        # Last `filament_detect.info` of each channel
        self._channel_info: Dict[int, Dict[str, Any]] = {}
        # Card each channel was resolved for, and the cards that were skipped
        # because another channel holds them
        self._held_uids: Dict[int, str] = {}
        self._duplicate_uids: Dict[int, str] = {}
        # Serializes what is done to one channel: scan, assign and recovery
        self._channel_locks: Dict[int, asyncio.Lock] = {}
        self._mirror_lock = asyncio.Lock()
        self._init_task: Optional[asyncio.Future] = None
        self._toolhead_extruder: str = "extruder"
        self._ptc_spool_ids: List[int] = []
        # Like `_ptc_spool_ids`, but kept while Klippy is disconnected, so a
        # spool lost in a Klipper restart is logged as a drop too
        self._last_spool_ids: List[int] = []
        self._active_spool_id: Optional[int] = None
        # Active spools set here, whose event has not arrived yet
        self._own_active_spools: List[Optional[int]] = []
        self._klippy_ready: bool = False
        self._spoolman_connected: bool = False
        self._recovering: bool = False
        self._mirror_location: bool = config.getboolean(
            "mirror_location", False)
        printer_name = config.get("printer_name", "").strip()
        self._printer_name: str = printer_name or socket.gethostname()

        self._last_filament_used: Optional[float] = None
        self._print_state = ""
        self._net_usage: Dict[int, float] = {}
        try:
            history = self.server.lookup_component("history")
        except self.server.error:
            history = None
        self._history = history
        if history is not None:
            from ..common import HistoryFieldData
            self._spool_usage = HistoryFieldData(
                "spool_usage", "spoollink", "Filament used per spool", "basic",
                units="mm", reset_callback=self._reset_spool_usage,
                exclude_paused=True)
            history.register_auxiliary_field(self._spool_usage)

        self.server.register_remote_method(RESOLVE_METHOD, self._resolve_spool)
        self.server.register_remote_method(UNLINK_METHOD, self._unlink_card)
        self.server.register_endpoint(
            ASSIGN_ENDPOINT, RequestType.POST, self._handle_assign)
        self.server.register_endpoint(
            STATUS_ENDPOINT, RequestType.GET, self._handle_status)
        self.server.register_event_handler(
            "server:klippy_ready", self._handle_klippy_ready)
        self.server.register_event_handler(
            "server:klippy_disconnect", self._handle_klippy_disconnect)
        self.server.register_event_handler(
            "spoolman:active_spool_set", self._handle_active_spool_set)
        self.server.register_event_handler(
            "spoolman:spoolman_status_changed", self._handle_spoolman_status_changed)

    async def component_init(self) -> None:
        logging.info(
            "spoollink starting (spoolman: %s, cache: %s, "
            "force generic vendor: %s, tag store: %s)",
            self._spoolman_url, self._cache_dir or "disabled",
            self._force_generic_vendor,
            "native" if self._tag_api else "card_uids")
        # Not awaited: with Spoolman unreachable, each request would hold up
        # Moonraker's startup until it times out
        self._init_task = self._fire(self._prepare_spoolman())

    async def _prepare_spoolman(self) -> None:
        await self._check_tag_api()
        await self._ensure_fields()

    # -- Klippy lifecycle ---------------------------------------------------

    async def _handle_klippy_ready(self) -> None:
        logging.info("[spoollink] Klippy ready, subscribing to objects")
        self._klippy_ready = True
        status = await self.klippy_apis.subscribe_objects({
            "filament_detect": None,
            "print_task_config": ["filament_spool_id"],
            "toolhead": ["extruder"],
            "print_stats": ["state", "filament_used"],
        }, self._handle_status_update, {})
        self._handle_status_update(status, 0.)
        self._fire(self._probe_spoolman_time())
        if self._cache_reconcile:
            self._fire(self._refresh_cache())

    def _handle_klippy_disconnect(self) -> None:
        logging.info("[spoollink] Klippy disconnected")
        self._klippy_ready = False
        self._channel_event_times = {}
        self._card_spools = {}
        self._channel_info = {}
        self._held_uids = {}
        self._duplicate_uids = {}
        self._ptc_spool_ids = []
        self._active_spool_id = None
        self._last_filament_used = None
        self._print_state = ""

    # -- Status and assign endpoints ----------------------------------------

    async def _handle_status(self, web_request: WebRequest) -> Dict[str, Any]:
        return {
            "enabled": True,
            "spoolman_connected": bool(self._spoolman_connected),
            "mirror_location": bool(self._mirror_location),
            "printer_name": self._printer_name,
            "tag_store": "native" if self._tag_api else "card_uids",
            "assign_supported": True,
        }

    # Does what the `SET_SPOOL_ID` macro does, without the G-code queue. Never
    # raise a 404 here: JSON-RPC reports it as -32601 (method not found), which
    # makes Filament Manager fall back to the macro.
    async def _handle_assign(self, web_request: WebRequest) -> Dict[str, Any]:
        channel = web_request.get_int("channel")
        spool_id = web_request.get_int("spool_id")
        card_uid = web_request.get_str("card_uid", "").strip().upper()
        if not 0 <= channel < CHANNEL_COUNT:
            raise self.server.error(
                f"Invalid channel {channel}, must be 0 to {CHANNEL_COUNT - 1}")
        if spool_id < 0:
            raise self.server.error(
                f"Invalid spool_id {spool_id}, must be 0 or greater")
        # The UID ends up in cache file names and Spoolman URLs
        if card_uid and not re.fullmatch(r"(?:[0-9A-F]{2})+", card_uid):
            raise self.server.error("Invalid card_uid, must be hex bytes")
        return await self._assign_spool(channel, spool_id, card_uid)

    async def _assign_spool(self, channel: int, spool_id: int,
                            card_uid: str = "") -> Dict[str, Any]:
        if not card_uid.strip("0"):
            card_uid = await self._query_card_uid(channel)

        if spool_id:
            await self._check_spool_exists(spool_id)
            error = await self._resolve_spool(
                channel, spool_id=spool_id, card_uid=card_uid or None)
        else:
            async with self._channel_lock(channel):
                self._card_spools.pop(channel, None)
                await self.klippy_apis._send_klippy_request(SET_ENDPOINT, {
                    "channel": channel, "status": "clear",
                    "message": f"SpoolLink: E{channel + 1} spool cleared"})
                error = await self._unlink_card(
                    channel, card_uid=card_uid or None)
        if error:
            raise self.server.error(error, 500)
        return {"channel": channel, "spool_id": spool_id, "card_uid": card_uid}

    async def _query_card_uid(self, channel: int) -> str:
        status = await self.klippy_apis.query_objects(
            {"filament_detect": ["info"]})
        info = (status.get("filament_detect") or {}).get("info") or []
        if channel >= len(info) or not isinstance(info[channel], dict):
            return ""
        return self._uid_to_hex(info[channel].get("CARD_UID"))

    # Checked here to tell the client why the spool cannot be assigned.
    async def _check_spool_exists(self, spool_id: int) -> None:
        try:
            spool = await self._spoolman_get_by_id(spool_id)
        except Exception as e:
            raise self.server.error(f"Spoolman request failed: {e}", 502)
        if spool is None:
            raise self.server.error(f"Spool #{spool_id} not found in Spoolman")

    # -- Remote method / subscription callbacks -----------------------------

    def _handle_spoolman_status_changed(self, payload: Dict[str, Any]) -> None:
        connected = bool(payload.get("spoolman_connected"))
        was_connected = self._spoolman_connected
        self._spoolman_connected = connected
        if connected and not was_connected:
            logging.info("[spoollink] Spoolman connected, scheduling channel recovery")
            self._fire(self._recover_channels())

    async def _recover_channels(self) -> None:
        if self._recovering:
            return
        self._recovering = True
        try:
            if self._init_task is not None:
                await asyncio.wait([self._init_task])
            await self._ensure_fields()
            if not self._klippy_ready:
                return
            status = await self.klippy_apis.query_objects({
                "filament_detect": None,
                "print_task_config": ["filament_spool_id"],
            })
            info_list = status.get("filament_detect", {}).get("info", [])
            spool_ids = status.get("print_task_config", {}).get("filament_spool_id", [])
            for ch, info in enumerate(info_list):
                if not isinstance(info, dict):
                    continue
                uid = self._uid_to_hex(info.get("CARD_UID"))
                if not uid:
                    continue
                current_spool = (spool_ids[ch] if ch < len(spool_ids) else 0) or 0
                if current_spool == 0 and self._uid_holder(ch, uid) is None:
                    logging.info("[spoollink] ch%d: recovering spool for card %s",
                                 ch, uid)
                    await self._resolve_spool(
                        ch, card_uid=uid, notify_missing=False)
            # Locations that could not be written while Spoolman was away
            await self._mirror_locations([], self._ptc_spool_ids)
        except Exception as e:
            logging.error("[spoollink] recovery scan failed: %s", e)
        finally:
            self._recovering = False

    def _handle_active_spool_set(self, payload: Dict[str, Any]) -> None:
        spool_id = payload.get("spool_id")
        own = spool_id in self._own_active_spools
        if own:
            self._own_active_spools.remove(spool_id)
        if spool_id != self._active_spool_id:
            self._active_spool_id = spool_id
            logging.info("[spoollink] active spool received: spool_id=%s", spool_id)
            # A spool that a toolhead already holds is only synced: it was set by
            # a tool change, or would end up on two toolheads
            if (self._fluidd_assign and not own and spool_id
                    and self._klippy_ready
                    and spool_id not in self._ptc_spool_ids):
                channel = self._extruder_to_channel(self._toolhead_extruder)
                self._fire(self._assign_active_spool(channel, spool_id))
            else:
                self._fire(self._sync_active_spool())

    async def _assign_active_spool(self, channel: int, spool_id: int) -> None:
        logging.info("[spoollink] ch%d: assigning the selected active spool %s",
                     channel, spool_id)
        try:
            await self._assign_spool(channel, spool_id)
        except Exception as e:
            logging.error("[spoollink] ch%d: assigning the selected active "
                          "spool %s failed: %s", channel, spool_id, e)
            # Back to the spool the toolhead has
            await self._sync_active_spool()

    def _handle_status_update(self, status: Dict[str, Any], eventtime: float) -> None:
        # shortcut: charge a batched tool change to the previous spool until Klipper reports per-tool totals.
        stats = status.get("print_stats", {})
        state = stats.get("state", self._print_state)
        if state == "standby":
            self._last_filament_used = 0.
        elif state == "printing" and self._print_state not in ("printing", "paused"):
            self._last_filament_used = stats.get("filament_used", 0.)
        elif "filament_used" in stats:
            self._record_spool_usage(stats["filament_used"])
        self._print_state = state

        th = status.get("toolhead")
        if th is not None:
            extruder = th.get("extruder")
            if extruder is not None and extruder != self._toolhead_extruder:
                logging.info("[spoollink] toolhead extruder changed: %s → %s",
                             self._toolhead_extruder, extruder)
                self._toolhead_extruder = extruder
                self._fire(self._sync_active_spool())

        info_list = (status.get("filament_detect") or {}).get("info") or []
        for ch, info in enumerate(info_list):
            self._track_channel_info(ch, info)

        ptc = status.get("print_task_config")
        # Status updates are diffs, and Moonraker merges all components'
        # subscriptions: an update may carry other print_task_config fields
        # without filament_spool_id. Only a present field is a change.
        if ptc is not None and "filament_spool_id" in ptc:
            spool_ids = ptc.get("filament_spool_id")
            new_ids = list(spool_ids or [])
            if new_ids != self._ptc_spool_ids:
                logging.info("[spoollink] spool_ids changed: %s → %s",
                             self._ptc_spool_ids, new_ids)
                if self._log_spool_drops:
                    self._log_dropped_spools(self._last_spool_ids, new_ids)
                previous = self._ptc_spool_ids
                self._ptc_spool_ids = self._last_spool_ids = new_ids
                self._fire(self._sync_active_spool())
                self._fire(self._mirror_locations(previous, new_ids))

        # Oldest event first: of two channels with the same card, the one that
        # read it first holds it
        for ch in sorted(range(len(info_list)), key=self._event_time):
            self._handle_filament_detect_channel(ch)

    def _event_time(self, ch: int) -> float:
        return self._channel_info.get(ch, {}).get("CARD_EVENT_TIME") or 0

    def _channel_uid(self, ch: int) -> str:
        return self._uid_to_hex(self._channel_info.get(ch, {}).get("CARD_UID"))

    def _channel_sku(self, ch: int) -> int:
        sku = self._channel_info.get(ch, {}).get("SKU")
        return sku if isinstance(sku, int) else 0

    def _tag_subtype(self, ch: int, uid_hex: str) -> str:
        """The subtype stored on the channel's tag, if `uid_hex` is that tag."""
        if not self._keep_tag_subtype or uid_hex.upper() != self._channel_uid(ch):
            return ""
        subtype = str(self._channel_info.get(ch, {}).get("SUB_TYPE") or "").strip()
        return "" if subtype.upper() == "NONE" else subtype

    def _track_channel_info(self, ch: int, info: Any) -> None:
        if not isinstance(info, dict):
            return
        self._channel_info[ch] = info
        uid_hex = self._channel_uid(ch)
        for uids in (self._held_uids, self._duplicate_uids):
            if uids.get(ch) != uid_hex:
                uids.pop(ch, None)

    def _uid_holder(self, ch: int, uid_hex: str) -> Optional[int]:
        """The other channel that already holds this card, if any."""
        if not self._duplicate_uid_guard:
            return None
        return next((c for c, uid in self._held_uids.items()
                     if c != ch and uid == uid_hex), None)

    def _handle_filament_detect_channel(self, ch: int) -> None:
        event_time = self._event_time(ch)
        if event_time <= self._channel_event_times.get(ch, 0):
            return
        uid_hex = self._channel_uid(ch)
        holder = self._uid_holder(ch, uid_hex) if uid_hex else None
        if holder is not None:
            # The event time is not recorded, so the card is checked again on
            # the next update and resolves once the other channel is cleared
            if ch not in self._duplicate_uids:
                logging.warning(
                    "[spoollink] ch%d: card %s is already on ch%d, not "
                    "resolving it again", ch, uid_hex, holder)
                self._duplicate_uids[ch] = uid_hex
            return
        self._channel_event_times[ch] = event_time
        if uid_hex:
            self._held_uids[ch] = uid_hex
            logging.info("[spoollink] ch%d: detected at %.3f (card %s), resolving",
                         ch, event_time, uid_hex)
            self._fire(self._resolve_spool(
                ch, card_uid=uid_hex, notify_missing=False))
        elif self._clear_missing_card:
            info = self._channel_info.get(ch, {})
            if not info.get("CARD_TYPE") and not info.get("OFFICIAL"):
                # No card answered. A card that answered but could not be read
                # sets CARD_TYPE and keeps the spool.
                self._handle_no_card(ch)

    def _handle_no_card(self, ch: int) -> None:
        spool_id = self._card_spools.pop(ch, None)
        if spool_id is None:
            return
        current = self._ptc_spool_ids[ch] if ch < len(self._ptc_spool_ids) else 0
        if current != spool_id:
            return
        logging.info("[spoollink] ch%d: no card read, clearing spool %s set by a card",
                     ch, spool_id)
        self._fire(self._clear_card_spool(ch, spool_id))

    async def _clear_card_spool(self, ch: int, spool_id: int) -> None:
        async with self._channel_lock(ch):
            current = self._ptc_spool_ids[ch] if ch < len(self._ptc_spool_ids) else 0
            if current != spool_id or ch in self._card_spools:
                return
            await self._spoollink_set(
                ch, f"SpoolLink: E{ch + 1} no tag read, spool #{spool_id} cleared",
                info={})

    def _log_dropped_spools(self, previous: List[int],
                            current: List[int]) -> None:
        for ch, (old_id, new_id) in enumerate(zip(previous, current)):
            if old_id and not new_id:
                logging.info("[spoollink] spool drop: %s", json.dumps({
                    "ch": ch,
                    "spool_id": old_id,
                    "CARD_UID": self._channel_uid(ch),
                    "SKU": self._channel_sku(ch),
                    "CARD_EVENT_TIME": self._event_time(ch),
                    "klippy_ready": self._klippy_ready,
                    "spoolman_connected": self._spoolman_connected}))

    # -- Job history --------------------------------------------------------

    def _reset_spool_usage(self) -> Dict[int, float]:
        # The start status can arrive before Moonraker resets the history field.
        self._net_usage.clear()
        return {}

    def _record_spool_usage(self, used: float) -> None:
        previous = self._last_filament_used
        self._last_filament_used = used
        if previous is None or used == previous or self._history is None:
            return
        if not self._history.tracking_enabled(True):
            return
        channel = self._extruder_to_channel(self._toolhead_extruder)
        spool_id = self._channel_spool_id(channel)
        if spool_id:
            # Keep retraction debt internally. History retains each snapshot by reference.
            self._net_usage[spool_id] = self._net_usage.get(spool_id, 0.) + (used - previous)
            self._spool_usage.tracker.update({
                sid: max(0., total) for sid, total in self._net_usage.items()
            })

    # -- Active spool sync --------------------------------------------------

    @staticmethod
    def _uid_to_hex(uid_raw: Any) -> str:
        if not uid_raw:
            return ""
        if isinstance(uid_raw, (list, tuple)):
            if all(b == 0 for b in uid_raw):
                return ""
            return "".join(f"{b:02X}" for b in uid_raw)
        return ""

    @staticmethod
    def _extruder_to_channel(extruder: str) -> int:
        if extruder == "extruder":
            return 0
        try:
            return int(extruder.replace("extruder", ""))
        except ValueError:
            return 0

    def _channel_spool_id(self, channel: int) -> int:
        return (self._ptc_spool_ids[channel]
                if channel < len(self._ptc_spool_ids) else 0) or 0

    async def _sync_active_spool(self) -> None:
        channel = self._extruder_to_channel(self._toolhead_extruder)
        spool_id = self._channel_spool_id(channel)
        if spool_id == self._active_spool_id:
            return
        logging.info("[spoollink] set active spool: channel=%d spool_id=%s → %s",
                     channel, self._active_spool_id, spool_id)
        self._active_spool_id = spool_id
        spoolman = self.server.lookup_component("spoolman", None)
        if spoolman is None:
            return
        target = spool_id or None
        # Moonraker sends no event when the spool is already the active one
        pushed = getattr(spoolman, "spool_id", None) != target
        if pushed:
            self._own_active_spools.append(target)
        try:
            spoolman.set_active_spool(target)
        except Exception:
            if pushed and self._own_active_spools and self._own_active_spools[-1] == target:
                self._own_active_spools.pop()
            self._active_spool_id = None
            raise

    # -- Spoolman location mirroring ----------------------------------------
    #
    # Keeps each spool's Spoolman location in step with the toolhead it is
    # loaded on: <printer name> T<n>. print_task_config.filament_spool_id
    # stays the source of truth for reads; this only writes Spoolman's
    # location column. A bind always mirrors; an unbind clears the location
    # only when it still names this head, so manually set locations (e.g.
    # "Drawer" or another printer's slot) are never overwritten. All writes
    # are best-effort: errors are logged and never break the primary bind.

    async def _mirror_locations(self, previous: List[int],
                                current: List[int]) -> None:
        if not self._mirror_location or not self._spoolman_url:
            return
        # One change at a time, in the order they happened. Otherwise two
        # changes of one spool could leave the older location in Spoolman.
        async with self._mirror_lock:
            for ch in range(max(len(previous), len(current))):
                old_id = previous[ch] if ch < len(previous) else 0
                new_id = current[ch] if ch < len(current) else 0
                if old_id == new_id:
                    continue
                head = f"{self._printer_name} T{ch + 1}"
                if old_id:
                    await self._clear_location_if_match(old_id, head)
                if new_id:
                    await self._set_location(new_id, head)

    async def _get_location(self, spool_id: int) -> Optional[str]:
        try:
            resp = await self._retry(
                self.http_client.get,
                f"{self._spoolman_url}/api/v1/spool/{spool_id}",
                enable_cache=False)
        except Exception as e:
            logging.error("[spoollink] mirror: fetch spool #%s failed: %s",
                          spool_id, e)
            return None
        if resp.status_code == 404:
            logging.debug("[spoollink] mirror: spool #%s not found", spool_id)
            return None
        if resp.status_code != 200:
            logging.error(
                "[spoollink] mirror: fetch spool #%s: HTTP %s", spool_id,
                resp.status_code)
            return None
        return (resp.json() or {}).get("location") or ""

    async def _set_location(self, spool_id: int, location: str,
                            current: Optional[str] = None) -> None:
        if current is None:
            current = await self._get_location(spool_id)
            if current is None:
                return
        if current == location:
            return
        try:
            resp = await self._retry(
                self.http_client.request, "PATCH",
                f"{self._spoolman_url}/api/v1/spool/{spool_id}",
                body={"location": location})
            if resp.status_code == 200:
                logging.info("[spoollink] mirror: spool #%s location → %s",
                             spool_id, location or "(cleared)")
            else:
                logging.error(
                    "[spoollink] mirror: set spool #%s location: HTTP %s %s",
                    spool_id, resp.status_code, resp.text)
        except Exception as e:
            logging.error("[spoollink] mirror: set spool #%s location failed: %s",
                          spool_id, e)

    async def _clear_location_if_match(self, spool_id: int, head: str) -> None:
        current = await self._get_location(spool_id)
        if current is None:
            return
        if current != head:
            logging.debug("[spoollink] mirror: spool #%s location %r did not "
                          "match head %r — leaving alone", spool_id, current,
                          head)
            return
        await self._set_location(spool_id, "", current=current)

    # -- Klipper push -------------------------------------------------------

    async def _spoollink_set(self, channel: int, message: str,
                             info: Optional[dict] = None,
                             status: str = "ok") -> Optional[dict]:
        params: Dict[str, Any] = {
            "channel": channel, "message": message, "status": status}
        if info is not None:
            params["info"] = info
        try:
            return await self.klippy_apis._send_klippy_request(SET_ENDPOINT, params)
        except self.server.error as e:
            logging.error("[spoollink] ch%d: %s failed: %s", channel, SET_ENDPOINT, e)
            # Only these two mean that Klipper runs without `[spoollink]`
            if re.search("No registered callback|spoollink not supported", str(e)):
                hint = ("Spoolman integration appears disabled on the printer — "
                        "re-enable it via firmware-config and reboot")
            else:
                # Klipper ends a command at `#`, `*` or `;`, and a value at `"`
                reason = re.sub(r'[\x00-\x1f\\"#*;]+', " ", str(e)).strip()
                hint = f"E{channel + 1} could not be updated in Klipper: {reason}"
            # Not awaited, as it waits for the G-code that is running
            self._fire(self.klippy_apis.run_gcode(
                f'RESPOND TYPE=error MSG="SpoolLink: {hint}"', None))
            return None

    # -- Task helpers -------------------------------------------------------

    def _fire(self, coro) -> "asyncio.Future":
        task = asyncio.ensure_future(coro)
        task.add_done_callback(self._task_done)
        return task

    @staticmethod
    def _task_done(task: "asyncio.Future") -> None:
        if not task.cancelled() and task.exception() is not None:
            logging.error("[spoollink] background task failed: %s",
                          task.exception(), exc_info=task.exception())

    async def _retry(self, fn, *args, retries=3, **kwargs):
        delay = 1.0
        for attempt in range(retries + 1):
            try:
                return await fn(*args, **kwargs)
            except Exception as e:
                if attempt == retries:
                    raise
                logging.debug("[spoollink] attempt %d/%d failed: %s",
                              attempt + 1, retries, e)
                await asyncio.sleep(delay)
                delay *= 2

    # -- Local cache --------------------------------------------------------

    def _cache_path(self, card_uid: str) -> Optional[str]:
        if not self._cache_dir:
            return None
        return os.path.join(self._cache_dir, f"{card_uid.upper()}.json")

    def _load_cache(self, card_uid: str) -> Optional[dict]:
        path = self._cache_path(card_uid)
        if not path:
            return None
        try:
            with open(path) as f:
                spool = json.load(f)
            logging.info("[spoollink] cache hit for card %s (spool %s)",
                         card_uid, spool.get("id"))
            return spool
        except FileNotFoundError:
            return None
        except Exception as e:
            logging.warning("[spoollink] cache read failed for %s: %s", card_uid, e)
            return None

    def _save_cache(self, card_uid: str, spool: dict) -> None:
        path = self._cache_path(card_uid)
        if not path:
            return
        try:
            os.makedirs(self._cache_dir, exist_ok=True)
            with open(path, "w") as f:
                json.dump(spool, f)
            logging.info("[spoollink] cached spool %s for card %s",
                         spool.get("id"), card_uid)
        except Exception as e:
            logging.warning("[spoollink] cache write failed for %s: %s", card_uid, e)
            return
        # Set the entry's mtime to Spoolman's time (see `_note_spoolman_time`)
        now = self._spoolman_now()
        if now is not None:
            try:
                os.utime(path, (now, now))
            except OSError as e:
                logging.warning("[spoollink] could not set mtime of cache entry "
                                "%s: %s", card_uid, e)

    def _delete_cache(self, card_uid: str) -> None:
        path = self._cache_path(card_uid)
        if not path:
            return
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
        except Exception as e:
            logging.warning("[spoollink] cache delete failed for %s: %s", card_uid, e)

    # Spoolman's time, taken from the `Date` header of its responses. The
    # printer's own clock is not trusted (it may be wrong or unsynchronized), so
    # cache timestamps and expiry use this one. The monotonic clock carries it
    # forward between responses and is not affected by clock steps.
    def _note_spoolman_time(self, resp: "HttpResponse") -> None:
        # A broken header must never fail the Spoolman request it came with
        try:
            date = resp.headers.get("date")
            if not date:
                return
            parsed = parsedate_to_datetime(date)
            if parsed.tzinfo is None:
                # A zone like "-0000" gives a naive time, which is UTC here and
                # not the printer's local time
                parsed = parsed.replace(tzinfo=timezone.utc)
            stamp = parsed.timestamp()
        except Exception as e:
            logging.debug("[spoollink] ignoring Spoolman's Date header: %s", e)
            return
        self._spoolman_clock = (stamp, time.monotonic())
        # The first response of a new day on Spoolman's calendar starts an expiry
        # run, so a printer that stays up for days is cleaned up as well
        day = int(stamp // 86400)
        if day != self._expiry_day:
            self._expiry_day = day
            self._fire(self._expire_cache())

    def _spoolman_now(self) -> Optional[float]:
        if self._spoolman_clock is None:
            return None
        stamp, mono = self._spoolman_clock
        return stamp + (time.monotonic() - mono)

    # Asks Spoolman for its time. Every response carries it, and the first one
    # of a day starts the cache expiry (see _note_spoolman_time).
    async def _probe_spoolman_time(self) -> None:
        if not self._cache_dir:
            return

        async def _fetch_time() -> None:
            resp = await self.http_client.get(
                f"{self._spoolman_url}/api/v1/info", enable_cache=False)
            if resp.status_code != 200:
                raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")
            self._note_spoolman_time(resp)

        try:
            await self._retry(_fetch_time)
        except Exception as e:
            logging.warning("[spoollink] could not read Spoolman's time: %s", e)

    # Drops the entries that were not written for `CACHE_TTL_DAYS`, measured on
    # Spoolman's clock. Every successful scan rewrites the entry of its card and
    # sets its mtime to Spoolman's time. Nothing is dropped while Spoolman is
    # unreachable. The first run only sets the mtime of the existing entries
    # (it came from the printer clock), so their 14 days start then. The run
    # does not await anything, so it cannot interleave with a cache write, and a
    # scan never waits for it.
    async def _expire_cache(self) -> None:
        if not self._cache_dir or not os.path.isdir(self._cache_dir):
            return
        now = self._spoolman_now()
        if now is None:
            return

        try:
            names = sorted(os.listdir(self._cache_dir))
        except OSError as e:
            logging.warning("[spoollink] cache expiry: could not list the cache "
                            "directory: %s", e)
            return
        entries = []
        for name in names:
            # Only files named like a card UID are ours, anything else stays
            # untouched
            path = os.path.join(self._cache_dir, name)
            if re.fullmatch(r"[0-9A-F]+\.json", name) and os.path.isfile(path):
                entries.append((name[:-len(".json")], path))

        marker = os.path.join(self._cache_dir, CACHE_CLOCK_MARKER)
        if not os.path.exists(marker):
            # One entry that cannot be stamped must not keep the others from it,
            # or the run would repeat every day and nothing would ever expire
            stamped = 0
            for uid, path in entries:
                try:
                    os.utime(path, (now, now))
                    stamped += 1
                except OSError as e:
                    logging.warning("[spoollink] cache expiry: could not set "
                                    "mtime of %s: %s", uid, e)
            try:
                open(marker, "w").close()
            except OSError as e:
                logging.warning("[spoollink] cache expiry: could not write the "
                                "marker, the first run repeats: %s", e)
                return
            logging.info("[spoollink] cache expiry: set mtime of %d of %d entries "
                         "to Spoolman's time, the %d days start now",
                         stamped, len(entries), CACHE_TTL_DAYS)
            return

        limit = now - CACHE_TTL_DAYS * 86400
        dropped = kept = 0
        for uid, path in entries:
            try:
                if os.stat(path).st_mtime < limit:
                    logging.info("[spoollink] cache: card %s not refreshed for "
                                 "%d days, dropping it", uid, CACHE_TTL_DAYS)
                    self._delete_cache(uid)
                    if os.path.exists(path):
                        kept += 1
                    else:
                        dropped += 1
                else:
                    kept += 1
            except OSError as e:
                logging.warning("[spoollink] cache expiry failed for %s: %s", uid, e)
        logging.info("[spoollink] cache expiry: %d dropped, %d kept (ttl %d days)",
                     dropped, kept, CACHE_TTL_DAYS)

    # Brings the cache in line with Spoolman: rewrites the entries whose spool
    # changed, and drops the cards that no active spool carries any more (spool
    # archived or deleted, tag moved), so a stale card cannot resolve to the wrong
    # spool while Spoolman is away. Nothing is touched when it cannot be read.
    async def _refresh_cache(self) -> None:
        if not self._cache_dir or not os.path.isdir(self._cache_dir):
            return

        def _entries() -> Dict[str, int]:
            return {e.name: e.stat().st_ctime_ns
                    for e in os.scandir(self._cache_dir)
                    if re.fullmatch(r"[0-9A-F]+\.json", e.name) and e.is_file()}

        try:
            if self._tag_api:
                await self._check_tag_api()
                if not self._tag_api_supported:
                    return
            before = _entries()
            spools = await self._retry(self._spoolman_list_spools)
            after = _entries()
        except Exception as e:
            logging.error("[spoollink] cache refresh skipped: %s", e)
            return
        holders: Dict[str, List[dict]] = {}
        for spool in spools:
            for uid in self._card_uids(spool):
                holders.setdefault(uid, []).append(spool)
        refreshed = dropped = 0
        for name in sorted(after):
            # Written by a scan during the request, so newer than `spools`
            if after[name] != before.get(name):
                continue
            uid = name[:-len(".json")]
            found = holders.get(uid, [])
            if not found:
                logging.info("[spoollink] cache: no active spool carries card %s, "
                             "dropping it", uid)
                self._delete_cache(uid)
                dropped += 1
            elif len(found) > 1:
                logging.warning("[spoollink] cache: card %s is on several spools, "
                                "leaving it", uid)
            else:
                try:
                    with open(os.path.join(self._cache_dir, name)) as f:
                        current = json.load(f)
                except (OSError, ValueError):
                    current = None
                if current != found[0]:
                    self._save_cache(uid, found[0])
                    refreshed += 1
        logging.info("[spoollink] cache refresh: %d refreshed, %d dropped",
                     refreshed, dropped)

    # -- Spoolman REST ------------------------------------------------------

    # With native tags selected, checks the server supports them. Returns False
    # only for a server known to be too old, so an unreachable one is left to
    # the lookup that follows. Rechecked until supported, so upgrading
    # Spoolman needs no restart.
    async def _check_tag_api(self) -> bool:
        if not self._tag_api or self._tag_api_supported:
            return True
        try:
            resp = await self.http_client.get(
                f"{self._spoolman_url}/api/v1/info", enable_cache=False)
            if resp.status_code != 200:
                raise RuntimeError(f"HTTP {resp.status_code}")
            version = str(resp.json().get("version") or "")
        except Exception as e:
            logging.warning(
                "[spoollink] could not detect Spoolman version: %s", e)
            return True
        m = re.match(r"v?(\d+)\.(\d+)\.(\d+)", version)
        supported = bool(m) and tuple(
            int(g) for g in m.groups()) >= TAG_API_MIN_VERSION
        if not supported and self._tag_api_supported is None:
            logging.error(
                "[spoollink] tag_store is native, but Spoolman %s has no "
                "native tags (needs v0.27.0 or newer)", version or "?")
        self._tag_api_supported = supported
        return supported

    async def _ensure_fields(self) -> None:
        if not self._tag_api:
            await self._ensure_field("spool", "card_uids", "Card UIDs")
        await self._ensure_field("filament", "variant", "Variant")

    async def _ensure_field(self, entity_type: str, key: str, name: str) -> None:
        base = f"{self._spoolman_url}/api/v1/field/{entity_type}"
        try:
            resp = await self.http_client.get(base, enable_cache=False)
            if resp.status_code != 200:
                logging.warning(
                    "[spoollink] could not read custom fields for %s (HTTP %s)",
                    entity_type, resp.status_code)
                return
            fields = resp.json()
            if any(f.get("key") == key for f in fields):
                logging.info("[spoollink] field %s/%s: exists", entity_type, key)
                return
            body = {
                "name": name,
                "field_type": "text",
                "order": 1,
                "default_value": json.dumps(""),
            }
            resp = await self.http_client.post(f"{base}/{key}", body=body)
            if resp.status_code in (200, 201):
                logging.info("[spoollink] field %s/%s: created", entity_type, key)
            else:
                logging.warning(
                    "[spoollink] could not create field %s/%s: HTTP %s %s",
                    entity_type, key, resp.status_code, resp.text)
        except Exception as e:
            logging.warning(
                "[spoollink] custom fields check failed (%s/%s): %s",
                entity_type, key, e)

    async def _spoolman_get_by_id(self, spool_id: int) -> Optional[dict]:
        resp = await self.http_client.get(
            f"{self._spoolman_url}/api/v1/spool/{spool_id}", enable_cache=False)
        if resp.status_code == 200:
            self._note_spoolman_time(resp)
            return resp.json()
        if resp.status_code == 404:
            return None
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")

    def _card_uids(self, spool: dict) -> List[str]:
        if self._tag_api:
            return _parse_tag_uids(spool)
        return _parse_card_uids(spool)

    async def _spoolman_list_spools(self) -> List[dict]:
        limit = 1000
        offset = 0
        spools: Dict[int, dict] = {}
        while True:
            resp = await self.http_client.get(
                f"{self._spoolman_url}/api/v1/spool?limit={limit}&offset={offset}",
                enable_cache=False)
            if resp.status_code != 200:
                raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")
            self._note_spoolman_time(resp)
            page = resp.json()
            if not isinstance(page, list):
                raise RuntimeError("Spoolman returned an invalid spool list")
            for spool in page:
                if not isinstance(spool, dict) or type(spool.get("id")) is not int:
                    raise RuntimeError("Spoolman returned an invalid spool ID")
                spool_id = spool["id"]
                if spool_id in spools:
                    # An incomplete snapshot cannot safely reconcile the cache.
                    raise RuntimeError(f"Spoolman repeated spool #{spool_id} at offset {offset}")
                spools[spool_id] = spool
            if len(page) < limit:
                return list(spools.values())
            offset += len(page)

    async def _spoolman_find_by_card(self, card_uid: str) -> List[dict]:
        uid_upper = card_uid.upper()
        if self._tag_api:
            resp = await self.http_client.get(
                f"{self._spoolman_url}/api/v1/spool?tag={uid_upper}",
                enable_cache=False)
            if resp.status_code != 200:
                raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")
            self._note_spoolman_time(resp)
            return resp.json()
        spools = await self._spoolman_list_spools()
        return [s for s in spools if uid_upper in _parse_card_uids(s)]

    # Links a native tag to the spool, taking it from another spool holding it.
    async def _spoolman_link_tag(self, spool: dict, card_uid: str) -> None:
        url = f"{self._spoolman_url}/api/v1/spool/{spool['id']}/tag"
        resp = await self.http_client.post(url, body={"uid": card_uid})
        if resp.status_code == 409:
            holder = (resp.json() or {}).get("spool_id")
            if holder is None or holder == spool["id"]:
                raise RuntimeError(f"HTTP 409: {resp.text}")
            logging.info("[spoollink] moving tag %s from spool %s to %s",
                         card_uid, holder, spool["id"])
            await self._spoolman_unlink_tag({"id": holder}, card_uid)
            resp = await self.http_client.post(url, body={"uid": card_uid})
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")

    async def _spoolman_unlink_tag(self, spool: dict, card_uid: str) -> None:
        resp = await self.http_client.delete(
            f"{self._spoolman_url}/api/v1/spool/{spool['id']}/tag/{card_uid}")
        if resp.status_code not in (200, 204, 404):
            raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")

    async def _spoolman_patch_card_uids(self, spool: dict, uids: List[str]) -> dict:
        encoded = json.dumps(",".join(uids))
        resp = await self.http_client.request(
            "PATCH", f"{self._spoolman_url}/api/v1/spool/{spool['id']}",
            body={"extra": {"card_uids": encoded}})
        if resp.status_code == 200:
            return resp.json()
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")

    async def _spoolman_add_card_uid(self, spool: dict, card_uid: str) -> dict:
        uid_upper = card_uid.upper()
        existing = self._card_uids(spool)
        if uid_upper in existing:
            return spool
        if self._tag_api:
            await self._spoolman_link_tag(spool, uid_upper)
            return dict(spool, tags=(spool.get("tags") or []) + [{"uid": uid_upper}])
        return await self._spoolman_patch_card_uids(spool, existing + [uid_upper])

    async def _spoolman_remove_card_uid(self, spool: dict, card_uid: str) -> dict:
        uid_upper = card_uid.upper()
        existing = self._card_uids(spool)
        if uid_upper not in existing:
            return spool
        if self._tag_api:
            await self._spoolman_unlink_tag(spool, uid_upper)
            return dict(spool, tags=[t for t in spool.get("tags") or []
                                     if str(t.get("uid")).upper() != uid_upper])
        return await self._spoolman_patch_card_uids(
            spool, [u for u in existing if u != uid_upper])

    # -- Resolution ---------------------------------------------------------

    # `_unlink_card`, `_resolve_spool` and `_apply_spool` log their errors and
    # return the message, or None on success. Klipper's remote method calls
    # ignore it, the assign endpoint reports it.

    async def _unlink_card(self, channel: int,
                           card_uid: Any = None) -> Optional[str]:
        """Unbind a card from every spool holding it, so clearing a channel
        is not undone by the next scan of the same card."""
        card_uid = str(card_uid or "").upper()
        if channel is None or not card_uid.strip("0"):
            return None
        self._card_spools.pop(channel, None)
        if not await self._check_tag_api():
            logging.error("[spoollink] ch%d: unlink card %s skipped: Spoolman "
                          "has no native tags", channel, card_uid)
            return f"Card {card_uid} not unlinked: Spoolman has no native tags"
        self._delete_cache(card_uid)
        try:
            spools = await self._retry(self._spoolman_find_by_card, card_uid)
        except Exception as e:
            logging.error("[spoollink] ch%d: unlink card %s failed: %s",
                          channel, card_uid, e)
            return f"Card {card_uid} not unlinked: {e}"
        error = None
        for spool in spools:
            try:
                await self._retry(
                    self._spoolman_remove_card_uid, spool, card_uid)
                logging.info("[spoollink] ch%d: unbound card %s from spool %s",
                             channel, card_uid, spool["id"])
            except Exception as e:
                logging.error(
                    "[spoollink] ch%d: unbind card %s from spool %s failed: %s",
                    channel, card_uid, spool["id"], e)
                error = (f"Card {card_uid} not unlinked from "
                         f"spool #{spool['id']}: {e}")
        return error

    def _channel_lock(self, channel: int) -> asyncio.Lock:
        return self._channel_locks.setdefault(channel, asyncio.Lock())

    # `notify_missing` reports a card without a spool as an error on Klipper's
    # console. Scans and recovery only log it: a tag that is not in Spoolman is
    # normal there, and would be reported on every start.
    async def _resolve_spool(self, channel: int, spool_id: Any = None,
                             card_uid: Any = None,
                             notify_missing: bool = True) -> Optional[str]:
        if channel is None:
            logging.error("[spoollink] resolve_spool: missing channel")
            return "Missing channel"
        async with self._channel_lock(channel):
            return await self._resolve_spool_locked(
                channel, spool_id or None, card_uid or None, notify_missing)

    async def _resolve_spool_locked(self, channel: int, spool_id: Any,
                                    card_uid: Any,
                                    notify_missing: bool) -> Optional[str]:
        logging.debug("[spoollink] ch%d: resolve spool_id=%s card_uid=%s",
                      channel, spool_id, card_uid)
        spool_by_id = None
        spools_by_card: List[dict] = []
        spoolman_ok = True
        error = None

        if card_uid is not None and not await self._check_tag_api():
            error = (f"SpoolLink: E{channel + 1} native tags need Spoolman "
                     f"v0.27.0 or newer")
            await self._spoollink_set(channel, error, status="error")
            return error

        if spool_id is not None:
            try:
                spool_by_id = await self._retry(self._spoolman_get_by_id, spool_id)
            except Exception as e:
                logging.error("[spoollink] ch%d: fetch spool %s failed: %s",
                              channel, spool_id, e)
                spoolman_ok = False
            if spool_by_id is None:
                # Never apply another spool than the one asked for
                error = (f"SpoolLink: E{channel + 1} spool #{spool_id} could "
                         f"not be read from Spoolman")
                await self._spoollink_set(channel, error, status="error")
                return error

        if card_uid is not None:
            try:
                spools_by_card = await self._retry(
                    self._spoolman_find_by_card, card_uid)
            except Exception as e:
                logging.error("[spoollink] ch%d: fetch by card failed: %s",
                              channel, e)
                spoolman_ok = False

        if len(spools_by_card) > 1:
            ids = ", ".join(f"#{s['id']}" for s in spools_by_card)
            logging.warning("[spoollink] ch%d: card %s assigned to multiple spools: %s",
                            channel, card_uid, ids)
            error = (f"SpoolLink: E{channel + 1} card {card_uid} "
                     f"assigned to multiple spools: {ids}")
            await self._spoollink_set(channel, error, status="error")
            return error
        spool_by_card = spools_by_card[0] if spools_by_card else None
        spool = spool_by_id or spool_by_card
        cached = False
        if spool is None:
            if card_uid is not None and not spoolman_ok:
                spool = self._load_cache(card_uid)
                if spool is not None:
                    logging.warning("[spoollink] ch%d: using cached data for card %s",
                                    channel, card_uid)
            cached = spool is not None and not spoolman_ok
            if spool is None:
                if card_uid is not None:
                    if spoolman_ok:
                        self._delete_cache(card_uid)
                    error = (f"SpoolLink: E{channel + 1} no spool found "
                             f"for card {card_uid}")
                    if notify_missing:
                        await self._spoollink_set(channel, error, status="error")
                    else:
                        logging.info("[spoollink] ch%d: no spool found for "
                                     "card %s", channel, card_uid)
                return error

        if card_uid is not None and spool_by_id is not None:
            # Unbind first: a native tag can only be linked once it is free.
            for stale in spools_by_card:
                if stale["id"] == spool_by_id["id"]:
                    continue
                try:
                    await self._retry(
                        self._spoolman_remove_card_uid, stale, card_uid)
                    logging.info("[spoollink] ch%d: unbound card %s from spool %s",
                                 channel, card_uid, stale["id"])
                except Exception as e:
                    logging.error(
                        "[spoollink] ch%d: unbind card %s from spool %s failed: %s",
                        channel, card_uid, stale["id"], e)
                    error = (f"Card {card_uid} not unlinked from "
                             f"spool #{stale['id']}: {e}")

            if card_uid.upper() not in self._card_uids(spool_by_id):
                try:
                    spool = await self._retry(
                        self._spoolman_add_card_uid, spool_by_id, card_uid)
                    logging.info("[spoollink] ch%d: bound spool %s to card %s",
                                 channel, spool_by_id["id"], card_uid)
                except Exception as e:
                    logging.error("[spoollink] ch%d: bind spool %s failed: %s",
                                  channel, spool_by_id["id"], e)
                    error = (f"Card {card_uid} not linked to "
                             f"spool #{spool_by_id['id']}: {e}")

        if card_uid is not None and spoolman_ok:
            self._save_cache(card_uid, spool)

        apply_error = await self._apply_spool(
            channel, spool, card_uid or "", cached=cached)
        return apply_error or error

    async def _apply_spool(self, channel: int, spool: dict, uid_hex: str,
                           cached: bool = False) -> Optional[str]:
        spool_id = spool.get("id", 0)
        filament = spool.get("filament", {})
        material = (filament.get("material") or "").strip() or "PLA"
        vendor = ((filament.get("vendor") or {}).get("name") or "").strip() or "Generic"
        variant = _parse_variant(
            vendor, filament, self._tag_subtype(channel, uid_hex))

        if (self._force_generic_vendor
                and vendor.lower() != "snapmaker"):
            vendor = "Generic"
            variant = ""

        raw_multi = filament.get("multi_color_hexes") or ""
        raw_colors = [c for c in raw_multi.split(",") if c.strip()]
        # More colors than Klipper stores make it reset `print_task.json` on
        # its next start
        colors = [_split_color(c) for c in raw_colors
                  or [filament.get("color_hex") or "FFFFFF"]][:MAX_COLORS]
        color_nums = len(colors)
        color_list = ([rgb for rgb, _ in colors]
                      + ["000000"] * (MAX_COLORS - color_nums))
        alpha, multi_mode = 0xFF, 0
        if self._extended_colors:
            alpha = colors[0][1]
            if color_nums > 1:
                multi_mode = MULTI_MODES.get(
                    filament.get("multi_color_direction"), 0)

        card_uid = [int(uid_hex[i:i+2], 16)
                    for i in range(0, len(uid_hex), 2)] if uid_hex else []
        info = {
            "VENDOR": vendor,
            "MAIN_TYPE": material,
            "SUB_TYPE": variant,
            "RGB_1": int(color_list[0], 16),
            "RGB_2": int(color_list[1], 16),
            "RGB_3": int(color_list[2], 16),
            "RGB_4": int(color_list[3], 16),
            "RGB_5": int(color_list[4], 16),
            "ALPHA": alpha,
            "ARGB_COLOR": (alpha << 24) | int(color_list[0], 16),
            "COLOR_NUMS": color_nums,
            "MULTI_MODE": multi_mode,
            "OFFICIAL": True,
            # The tag's own SKU: Klipper compares it on the next read, and with
            # another one it replaces the spool and resets the flow calibration
            "SKU": self._channel_sku(channel),
            "SPOOL_ID": spool_id,
            "CARD_UID": card_uid,
            "CARD_TYPE": 0,
        }

        label = f"{vendor} {material}"
        if variant:
            label += f" {variant}"
        label += f" #{color_list[0]} (spool #{spool_id}, card {uid_hex or 'none'})"
        if cached:
            label += " [cached]"
        message = f"SpoolLink: E{channel + 1} loaded {label}"

        logging.info(
            "[spoollink] ch%d: applying spool %s — %s %s%s #%s (card %s)",
            channel, spool_id, vendor, material,
            f" {variant}" if variant else "",
            color_list[0], uid_hex or "none")
        reply = await self._spoollink_set(channel, message, info=info)
        if reply is None:
            return f"Spool #{spool_id} could not be applied in Klipper"
        logging.info("[spoollink] ch%d: spool %s applied", channel, spool_id)
        if uid_hex:
            self._card_spools[channel] = spool_id
        else:
            self._card_spools.pop(channel, None)
        return None


def load_component(config: ConfigHelper) -> SpoolLink:
    return SpoolLink(config)
