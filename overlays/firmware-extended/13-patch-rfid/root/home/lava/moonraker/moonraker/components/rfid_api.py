# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Structured Moonraker HTTP API wrapping Klipper's `filament_tag_writer`."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

CHANNEL_COUNT = 4
WRITE_OPTIONAL_FIELDS = (
    "brand",
    "subtype",
    "min_temp",
    "max_temp",
    "bed_min_temp",
    "bed_max_temp",
    "alpha",
    "weight",
    "diameter",
    "additional_color_hexes",
    "overwrite",
)


def _disabled_payload(channel: int = -1, message: str = "RFID tag writer is disabled") -> Dict[str, Any]:
    return {
        "writer_enabled": False,
        "channel": channel,
        "state": "disabled",
        "uid": "",
        "chip": "",
        "writable": False,
        "free_bytes": 0,
        "current_openspool": None,
        "progress": 0,
        "total": 0,
        "error_code": "writer_disabled",
        "message": message,
    }


class RfidApi:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.server.register_endpoint("/server/rfid/peek", RequestType.POST, self._handle_peek)
        self.server.register_endpoint("/server/rfid/write", RequestType.POST, self._handle_write)
        self.server.register_endpoint("/server/rfid/cancel", RequestType.POST, self._handle_cancel)
        self.server.register_endpoint("/server/rfid/status", RequestType.GET, self._handle_status)

    async def _call_writer(self, method: str, args: Dict[str, Any], channel: int = -1) -> Dict[str, Any]:
        klippy = self.server.lookup_component("klippy_connection", None)
        if klippy is not None and not klippy.is_connected():
            payload = _disabled_payload(channel=channel, message="Klippy is not connected")
            payload["error_code"] = "klippy_offline"
            payload["state"] = "offline"
            return payload
        try:
            res = await self.klippy_apis._send_klippy_request(method, args)
        except Exception as exc:
            msg = str(exc)
            lower = msg.lower()
            if any(tok in lower for tok in ("unknown endpoint", "no handler", "not registered",
                                            "no registered callback", "method not found")):
                return _disabled_payload(channel=channel)
            payload = _disabled_payload(channel=channel, message=msg)
            payload["writer_enabled"] = True
            payload["state"] = "failed"
            payload["error_code"] = "klippy_error"
            return payload
        if isinstance(res, dict):
            res.setdefault("writer_enabled", True)
            return res
        return _disabled_payload(channel=channel, message="Unexpected response from Klipper")

    async def _query_channels(self) -> List[Dict[str, Any]]:
        try:
            data = await self.klippy_apis.query_objects({"filament_detect": None, "print_task_config": None})
        except Exception:
            return []
        fd = (data or {}).get("filament_detect") or {}
        ptc = (data or {}).get("print_task_config") or {}
        infos = fd.get("info") if isinstance(fd.get("info"), list) else (fd.get("filament_info") or [])
        vendors = ptc.get("filament_vendor") or []
        types = ptc.get("filament_type") or []
        sub_types = ptc.get("filament_sub_type") or []
        colors = ptc.get("filament_color_rgba") or []
        spool_ids = ptc.get("filament_spool_id") or []
        channels: List[Dict[str, Any]] = []
        for idx in range(CHANNEL_COUNT):
            info = infos[idx] if idx < len(infos) and isinstance(infos[idx], dict) else {}
            uid_raw = info.get("CARD_UID") or []
            uid = "".join(f"{int(b):02X}" for b in uid_raw) if isinstance(uid_raw, list) else str(uid_raw)
            channels.append({
                "channel": idx,
                "uid": uid,
                "card_type": info.get("CARD_TYPE", ""),
                "vendor": vendors[idx] if idx < len(vendors) else info.get("VENDOR", ""),
                "type": types[idx] if idx < len(types) else info.get("MAIN_TYPE", ""),
                "subtype": sub_types[idx] if idx < len(sub_types) else info.get("SUB_TYPE", ""),
                "color": colors[idx] if idx < len(colors) else "",
                "spool_id": spool_ids[idx] if idx < len(spool_ids) else 0,
            })
        return channels

    async def _handle_peek(self, web_request: WebRequest) -> Dict[str, Any]:
        channel = web_request.get_int("channel")
        if not 0 <= channel < CHANNEL_COUNT:
            raise self.server.error(f"Invalid channel {channel}, must be 0 to {CHANNEL_COUNT - 1}")
        return await self._call_writer("filament_tag_writer/peek", {"channel": channel}, channel=channel)

    async def _handle_write(self, web_request: WebRequest) -> Dict[str, Any]:
        channel = web_request.get_int("channel")
        if not 0 <= channel < CHANNEL_COUNT:
            raise self.server.error(f"Invalid channel {channel}, must be 0 to {CHANNEL_COUNT - 1}")
        args: Dict[str, Any] = {
            "channel": channel,
            "uid": web_request.get_str("uid"),
            "type": web_request.get_str("type"),
            "color_hex": web_request.get_str("color_hex"),
        }
        for key in WRITE_OPTIONAL_FIELDS:
            val = web_request.get(key, None)
            if val is not None:
                args[key] = val
        return await self._call_writer("filament_tag_writer/write", args, channel=channel)

    async def _handle_cancel(self, web_request: WebRequest) -> Dict[str, Any]:
        return await self._call_writer("filament_tag_writer/cancel", {})

    async def _handle_status(self, web_request: WebRequest) -> Dict[str, Any]:
        result = await self._call_writer("filament_tag_writer/status", {})
        result["channels"] = await self._query_channels()
        return result


def load_component(config: ConfigHelper) -> RfidApi:
    return RfidApi(config)
