# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Persistent Moonraker print scheduler stored on `/oem`."""

from __future__ import annotations

import asyncio
import datetime
import json
import logging
import math
import os
import re
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

LOG = logging.getLogger(__name__)
DEFAULT_STORE_PATH = "/oem/printer_data/config/extended/print_schedule.json"
MAX_OVERDUE_SECONDS = 300.0
MAX_PREHEAT_LEAD_SECONDS = 7200.0
TICK_MAX_SECONDS = 60.0
SAFE_KEY_RE = re.compile(r"^[A-Za-z0-9_]+$")
SAFE_VAL_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
ACTIVE_PRINT_STATES = ("printing", "paused")
PREFERENCE_KEY_MAP = {
    "bed_leveling": "BED_LEVEL",
    "auto_bed_leveling": "BED_LEVEL",
    "bed_level": "BED_LEVEL",
    "flow_calibrate": "FLOW_CALIBRATE",
    "shaper_calibrate": "SHAPER_CALIBRATE",
    "time_lapse_camera": "TIME_LAPSE_CAMERA",
    "auto_replenish_filament": "AUTO_REPLENISH_FILAMENT",
    "replenish_ignore_color": "REPLENISH_IGNORE_COLOR",
    "filament_entangle_detect": "FILAMENT_ENTANGLE_DETECT",
    "filament_entangle_sen": "FILAMENT_ENTANGLE_SEN",
    "end_led_turn_off": "END_LED_TURN_OFF",
    "end_unload_filament": "END_UNLOAD_FILAMENT",
}
ENTANGLE_SENSITIVITIES = ("low", "medium", "high")


def _parse_start_at(value: Any) -> float:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise ValueError("start_at must be finite")
        return parsed
    if isinstance(value, str):
        text = value.strip()
        try:
            parsed = float(text)
        except ValueError:
            parsed = None
        if parsed is not None:
            if not math.isfinite(parsed):
                raise ValueError("start_at must be finite")
            return parsed
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        dt = datetime.datetime.fromisoformat(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.timestamp()
    raise ValueError("start_at must be a UTC epoch timestamp or ISO-8601 string")


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def _clean_preference(key: str, value: Any) -> Any:
    """Return `value` if stock `SET_PRINT_PREFERENCES` accepts it, else raise ValueError."""
    if key == "filament_entangle_sen":
        # The only stock preference that takes a word instead of a flag.
        if (
            isinstance(value, str)
            and SAFE_VAL_RE.fullmatch(value)
            and value in ENTANGLE_SENSITIVITIES
        ):
            return value
        raise ValueError(f"{key} must be one of: {', '.join(ENTANGLE_SENSITIVITIES)}")
    if isinstance(value, int) and value in (0, 1):
        return value
    raise ValueError(f"{key} must be a boolean, 0 or 1")


def _preference_param(key: str, value: Any) -> str:
    name = PREFERENCE_KEY_MAP.get(key.lower(), key.upper())
    if isinstance(value, bool):
        value = int(value)
    if name == "END_UNLOAD_FILAMENT" and value in (0, 1):
        # Stock takes one flag per toolhead here.
        value = f"[{value},{value},{value},{value}]"
    return f"{name}={value}"


class PrintSchedule:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.eventloop = self.server.get_event_loop()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.store_path = Path(config.get("store_path", DEFAULT_STORE_PATH))
        self.job: Optional[Dict[str, Any]] = self._load()
        # Serializes job changes. Hold it before calling _arm, _run_preheat or _run_start.
        self._op_lock = asyncio.Lock()
        self._start_handle: Any = None
        self._preheat_handle: Any = None
        self._tick_handle: Any = None
        self._preheat_next_try: float = 0.0
        self._last_error: str = ""
        self._state: str = "scheduled" if self.job else "idle"

        self.server.register_endpoint(
            "/server/print_schedule/set", RequestType.POST, self._handle_set
        )
        self.server.register_endpoint(
            "/server/print_schedule/status", RequestType.GET, self._handle_status
        )
        self.server.register_endpoint(
            "/server/print_schedule/cancel", RequestType.POST, self._handle_cancel
        )
        self.server.register_notification("print_schedule:changed", "print_schedule_changed")
        self.server.register_event_handler("server:klippy_ready", self._handle_klippy_ready)

    def _load(self) -> Optional[Dict[str, Any]]:
        if not self.store_path.exists():
            return None
        try:
            data = json.loads(self.store_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if isinstance(data, dict) and data.get("filename") and data.get("start_at"):
            return data
        return None

    def _save(self) -> None:
        if self.job is None:
            try:
                self.store_path.unlink()
            except FileNotFoundError:
                pass
            return
        _atomic_write_json(self.store_path, self.job)

    def _cancel_timers(self) -> None:
        for attr in ("_tick_handle", "_preheat_handle", "_start_handle"):
            hdl = getattr(self, attr)
            if hdl is not None:
                try:
                    hdl.cancel()
                except Exception as exc:
                    LOG.warning("print_schedule cancel timer failed: %s", exc)
                setattr(self, attr, None)

    def _notify(self) -> None:
        try:
            self.server.send_event("print_schedule:changed", self._status_payload())
        except Exception as exc:
            LOG.warning("print_schedule notify failed: %s", exc)

    def _status_payload(self) -> Dict[str, Any]:
        now = time.time()
        if self.job is None:
            return {
                "scheduled": False,
                "state": self._state,
                "filename": None,
                "start_at": None,
                "remaining_s": 0.0,
                "preheat_lead_s": 0.0,
                "preheat_bed_temp": None,
                "preheat_chamber_temp": None,
                "extruder_map": None,
                "preferences": {},
                "error": self._last_error,
            }
        start_at = float(self.job["start_at"])
        return {
            "scheduled": True,
            "state": self._state,
            "filename": self.job["filename"],
            "start_at": start_at,
            "remaining_s": round(max(0.0, start_at - now), 1),
            "preheat_lead_s": float(self.job.get("preheat_lead_s", 0.0)),
            "preheat_bed_temp": self.job.get("preheat_bed_temp"),
            "preheat_chamber_temp": self.job.get("preheat_chamber_temp"),
            "extruder_map": self.job.get("extruder_map"),
            "preferences": self.job.get("preferences") or {},
            "preheat_started": bool(self.job.get("preheat_started", False)),
            "error": self._last_error,
        }

    async def _arm(self) -> None:
        self._cancel_timers()
        if self.job is None:
            return
        now = time.time()
        start_at = float(self.job["start_at"])
        lead = float(self.job.get("preheat_lead_s", 0.0))
        if now - start_at > MAX_OVERDUE_SECONDS:
            overdue_job = self.job
            await self._stop_preheat_heaters(overdue_job)
            await self._restore_idle_timeout(overdue_job.get("orig_idle_timeout"))
            self._state = "missed_schedule_window"
            self._last_error = "Scheduled time passed while printer was offline"
            self.job = None
            self._save()
            self._notify()
            return
        if not self.job.get("preheat_started"):
            self._state = "scheduled"
        next_due = start_at
        if lead > 0 and not self.job.get("preheat_started"):
            preheat_due = max(start_at - lead, self._preheat_next_try)
            next_due = min(next_due, preheat_due)
        delay = max(0.1, min(next_due - now, TICK_MAX_SECONDS))
        self._tick_handle = self.eventloop.delay_callback(delay, self._tick)

    async def _tick(self) -> None:
        async with self._op_lock:
            # The timer that fired may have been replaced while waiting for the lock.
            self._cancel_timers()
            if self.job is None:
                return
            now = time.time()
            start_at = float(self.job["start_at"])
            lead = float(self.job.get("preheat_lead_s", 0.0))
            if now - start_at > MAX_OVERDUE_SECONDS:
                overdue_job = self.job
                await self._stop_preheat_heaters(overdue_job)
                await self._restore_idle_timeout(overdue_job.get("orig_idle_timeout"))
                self._state = "missed_schedule_window"
                self._last_error = "Scheduled time passed while printer was offline"
                self.job = None
                self._save()
                self._notify()
                return
            if now >= start_at:
                await self._run_start()
                return
            preheat_due = max(start_at - lead, self._preheat_next_try)
            if lead > 0 and not self.job.get("preheat_started") and now >= preheat_due:
                await self._run_preheat()
            await self._arm()

    async def _stop_preheat_heaters(self, job: Optional[Dict[str, Any]]) -> None:
        if not job or not job.get("preheat_started"):
            return
        if await self._get_print_state() in (*ACTIVE_PRINT_STATES, "unknown"):
            return
        cmds: List[str] = []
        bed = job.get("preheat_bed_temp")
        if isinstance(bed, (int, float)) and not isinstance(bed, bool) and bed > 0:
            cmds.append("M140 S0")
        chamber = job.get("preheat_chamber_temp")
        if isinstance(chamber, (int, float)) and not isinstance(chamber, bool) and chamber > 0:
            cmds.append("M141 S0")
        if cmds:
            try:
                await self.klippy_apis.run_gcode("\n".join(cmds))
            except Exception as exc:
                LOG.warning("print_schedule stop preheat heaters failed: %s", exc)

    async def _restore_idle_timeout(self, orig_timeout: Any) -> None:
        if isinstance(orig_timeout, (int, float)) and orig_timeout > 0:
            try:
                await self.klippy_apis.run_gcode(f"SET_IDLE_TIMEOUT TIMEOUT={float(orig_timeout):.0f}")
            except Exception as exc:
                LOG.warning("print_schedule restore idle_timeout failed: %s", exc)

    async def _handle_klippy_ready(self) -> None:
        async with self._op_lock:
            if self.job is not None:
                await self._arm()

    async def _get_print_state(self) -> str:
        try:
            data = await self.klippy_apis.query_objects({"print_stats": ["state"]})
            return str(((data or {}).get("print_stats") or {}).get("state", "unknown"))
        except Exception as exc:
            LOG.warning("print_schedule query print_stats failed: %s", exc)
            return "unknown"

    async def _run_preheat(self) -> None:
        self._preheat_handle = None
        if self.job is None:
            return
        state = await self._get_print_state()
        if state in ACTIVE_PRINT_STATES:
            self._preheat_next_try = time.time() + TICK_MAX_SECONDS
            self._last_error = f"Skipped preheat: printer busy ({state})"
            self._notify()
            return
        scripts: List[str] = []
        bed = self.job.get("preheat_bed_temp")
        chamber = self.job.get("preheat_chamber_temp")
        if bed is not None:
            scripts.append(f"M140 S{float(bed):.1f}")
        if chamber is not None:
            scripts.append(f"M141 S{float(chamber):.1f}")
        if scripts:
            try:
                orig_timeout = 300.0
                try:
                    cfg_data = await self.klippy_apis.query_objects({"configfile": ["settings"]})
                    raw_to = (
                        (((cfg_data or {}).get("configfile") or {}).get("settings") or {})
                        .get("idle_timeout", {})
                        .get("timeout")
                    )
                    if isinstance(raw_to, (int, float)) and raw_to > 0:
                        orig_timeout = float(raw_to)
                except Exception as exc:
                    LOG.warning("print_schedule read idle_timeout failed: %s", exc)
                self.job["orig_idle_timeout"] = orig_timeout
                remaining = max(0.0, float(self.job["start_at"]) - time.time())
                needed = max(orig_timeout, remaining + 120.0)
                if needed > orig_timeout:
                    scripts.insert(0, f"SET_IDLE_TIMEOUT TIMEOUT={needed:.0f}")
                await self.klippy_apis.run_gcode("\n".join(scripts))
                self.job["preheat_started"] = True
                self._preheat_next_try = 0.0
                self._state = "preheating"
                self._save()
            except Exception as exc:
                self._preheat_next_try = time.time() + TICK_MAX_SECONDS
                self._last_error = f"Preheat failed: {exc}"
        else:
            self.job["preheat_started"] = True
            self._preheat_next_try = 0.0
            self._save()
        self._notify()

    async def _run_start(self) -> None:
        self._start_handle = None
        if self.job is None:
            return
        job = self.job
        state = await self._get_print_state()
        if state in ACTIVE_PRINT_STATES:
            await self._stop_preheat_heaters(job)
            await self._restore_idle_timeout(job.get("orig_idle_timeout"))
            self._state = "printer_busy"
            self._last_error = f"Scheduled print refused: printer is {state}"
            self.job = None
            self._save()
            self._notify()
            return
        try:
            cmds: List[str] = []
            orig_to = job.get("orig_idle_timeout")
            if isinstance(orig_to, (int, float)) and orig_to > 0:
                cmds.append(f"SET_IDLE_TIMEOUT TIMEOUT={float(orig_to):.0f}")
            emap = job.get("extruder_map")
            if isinstance(emap, list) and len(emap) == 4:
                for i, v in enumerate(emap):
                    cmds.append(
                        f"SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER={i} MAP_EXTRUDER={int(v)}"
                    )
            prefs = job.get("preferences")
            if isinstance(prefs, dict) and prefs:
                pairs = " ".join(_preference_param(str(k), v) for k, v in prefs.items())
                cmds.append(f"SET_PRINT_PREFERENCES {pairs}")
            if cmds:
                await self.klippy_apis.run_gcode("\n".join(cmds))
            await self.klippy_apis.start_print(job["filename"])
            self._state = "started"
            self._last_error = ""
        except Exception as exc:
            self._state = "failed"
            self._last_error = str(exc)
        finally:
            if self.job is job:
                self.job = None
                self._save()
                self._notify()

    async def _handle_set(self, web_request: WebRequest) -> Dict[str, Any]:
        filename = web_request.get_str("filename").strip()
        if (
            not filename
            or filename.startswith("/")
            or ".." in filename.split("/")
            or any(ch in filename for ch in ("\r", "\n", "\x00"))
        ):
            raise self.server.error("Invalid filename", 400)
        file_manager = self.server.lookup_component("file_manager", None)
        if file_manager is not None and not file_manager.check_file_exists("gcodes", filename):
            raise self.server.error("File not found", 404)
        try:
            start_at = _parse_start_at(web_request.get("start_at"))
        except ValueError as exc:
            raise self.server.error(str(exc), 400)
        now = time.time()
        if start_at <= now:
            raise self.server.error("start_at must be in the future", 400)
        lead_raw = web_request.get("preheat_lead_s", 0)
        try:
            preheat_lead_s = float(lead_raw)
        except (TypeError, ValueError):
            raise self.server.error("preheat_lead_s must be a number", 400)
        if not math.isfinite(preheat_lead_s) or not 0.0 <= preheat_lead_s <= MAX_PREHEAT_LEAD_SECONDS:
            raise self.server.error(
                f"preheat_lead_s must be between 0 and {int(MAX_PREHEAT_LEAD_SECONDS)}", 400
            )
        bed_raw = web_request.get("preheat_bed_temp", None)
        chamber_raw = web_request.get("preheat_chamber_temp", None)
        try:
            bed_temp = float(bed_raw) if bed_raw is not None else None
            chamber_temp = float(chamber_raw) if chamber_raw is not None else None
        except (TypeError, ValueError):
            raise self.server.error("Preheat temperatures must be numeric", 400)
        if bed_temp is not None and (not math.isfinite(bed_temp) or not 0.0 <= bed_temp <= 120.0):
            raise self.server.error("preheat_bed_temp must be 0 to 120", 400)
        if chamber_temp is not None and (not math.isfinite(chamber_temp) or not 0.0 <= chamber_temp <= 75.0):
            raise self.server.error("preheat_chamber_temp must be 0 to 75", 400)
        extruder_map = web_request.get("extruder_map", None)
        if extruder_map is not None:
            if not isinstance(extruder_map, list) or len(extruder_map) != 4:
                raise self.server.error("extruder_map must be a list of 4 integers", 400)
            cleaned_map = []
            for v in extruder_map:
                if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 3:
                    raise self.server.error("extruder_map entries must be integers 0 to 3", 400)
                cleaned_map.append(v)
            extruder_map = cleaned_map
        preferences = web_request.get("preferences", None)
        if preferences is not None:
            if not isinstance(preferences, dict):
                raise self.server.error("preferences must be an object", 400)
            cleaned_prefs: Dict[str, Any] = {}
            for k, v in preferences.items():
                sk = str(k).lower()
                if not SAFE_KEY_RE.fullmatch(sk) or sk not in PREFERENCE_KEY_MAP:
                    raise self.server.error(f"Invalid preference key: {k!r}", 400)
                try:
                    cleaned_prefs[sk] = _clean_preference(sk, v)
                except ValueError as exc:
                    raise self.server.error(f"Invalid preference value: {exc}", 400)
            preferences = cleaned_prefs

        async with self._op_lock:
            if self.job:
                await self._stop_preheat_heaters(self.job)
                if self.job.get("orig_idle_timeout") is not None:
                    await self._restore_idle_timeout(self.job.get("orig_idle_timeout"))
            self._preheat_next_try = 0.0
            self.job = {
                "filename": filename,
                "start_at": start_at,
                "preheat_lead_s": preheat_lead_s,
                "preheat_bed_temp": bed_temp,
                "preheat_chamber_temp": chamber_temp,
                "extruder_map": extruder_map,
                "preferences": dict(preferences or {}),
                "preheat_started": False,
                "created_at": now,
            }
            self._last_error = ""
            self._save()
            await self._arm()
            self._notify()
            return self._status_payload()

    async def _handle_status(self, web_request: WebRequest) -> Dict[str, Any]:
        return self._status_payload()

    async def _handle_cancel(self, web_request: WebRequest) -> Dict[str, Any]:
        pending = self.job
        async with self._op_lock:
            job = self.job
            if pending is not None and job is None:
                # The job finished while this request waited. Report how it ended.
                return self._status_payload()
            orig_to = job.get("orig_idle_timeout") if job else None
            self._cancel_timers()
            self._preheat_next_try = 0.0
            await self._stop_preheat_heaters(job)
            await self._restore_idle_timeout(orig_to)
            self.job = None
            self._state = "cancelled"
            self._last_error = ""
            self._save()
            self._notify()
            return self._status_payload()

    def close(self) -> None:
        self._cancel_timers()


def load_component(config: ConfigHelper) -> PrintSchedule:
    return PrintSchedule(config)
