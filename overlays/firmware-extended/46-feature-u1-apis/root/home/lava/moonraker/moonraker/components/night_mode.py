# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Scheduled night/quiet mode with optional touchscreen backlight dimming."""

from __future__ import annotations

import datetime
import json
import math
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Dict, Optional

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

DEFAULT_STORE_PATH = "/oem/printer_data/config/extended/night_mode.json"
DEFAULT_BACKLIGHT_DIR = "/sys/class/backlight/backlight"
HHMM_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

DEFAULT_CONFIG: Dict[str, Any] = {
    "schedule_enabled": False,
    "start_time": "22:00",
    "end_time": "07:00",
    "velocity": 200.0,
    "accel": 4000.0,
    "z_accel": 150.0,
    "cavity_fan_cap": 0.5,
    "led": 0.2,
    "dim_backlight": True,
    "backlight_pct": 15,
}

# Stock [printer] limits. U1_QUIET_MODE enforces the same bounds.
MOTION_MAX = {"velocity": 500.0, "accel": 20000.0, "z_accel": 500.0}


def _parse_hhmm(value: str) -> int:
    match = HHMM_RE.match(value.strip())
    if not match:
        raise ValueError("Time must use HH:MM 24-hour format")
    return int(match.group(1)) * 60 + int(match.group(2))


def _in_window(now_minutes: int, start_minutes: int, end_minutes: int) -> bool:
    if start_minutes == end_minutes:
        return False
    if start_minutes < end_minutes:
        return start_minutes <= now_minutes < end_minutes
    return now_minutes >= start_minutes or now_minutes < end_minutes


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def _as_bool(value: Any, name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        low = value.strip().lower()
        if low in ("true", "1", "yes", "on"):
            return True
        if low in ("false", "0", "no", "off"):
            return False
    raise ValueError(f"{name} must be a boolean")


def _motion_limit(value: Any, name: str) -> float:
    val = float(value)
    if not math.isfinite(val) or not 0.0 < val <= MOTION_MAX[name]:
        raise ValueError(f"{name} must be > 0 and <= {MOTION_MAX[name]:.0f}")
    return val


class NightMode:
    def __init__(
        self,
        config: ConfigHelper,
        now_fn: Optional[Callable[[], datetime.datetime]] = None,
    ) -> None:
        self.server = config.get_server()
        self.eventloop = self.server.get_event_loop()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.store_path = Path(config.get("store_path", DEFAULT_STORE_PATH))
        self.backlight_dir = Path(config.get("backlight_dir", DEFAULT_BACKLIGHT_DIR))
        self.poll_interval = config.getfloat("poll_interval", 60.0)
        self._now_fn = now_fn or datetime.datetime.now

        self.cfg: Dict[str, Any] = self._load_config()
        self.active: bool = False
        self.manual_override: Optional[bool] = None
        self._saved_backlight: Optional[Dict[str, str]] = self._loaded_saved_backlight
        self._last_window_state: Optional[bool] = None
        self._last_error: str = ""
        self._timer_handle: Any = None

        self.server.register_endpoint(
            "/server/night_mode/status", RequestType.GET, self._handle_status
        )
        self.server.register_endpoint(
            "/server/night_mode/config", RequestType.POST, self._handle_config
        )
        self.server.register_endpoint(
            "/server/night_mode/toggle", RequestType.POST, self._handle_toggle
        )
        self.server.register_notification("night_mode:changed", "night_mode_changed")
        self.server.register_event_handler("server:klippy_ready", self._handle_klippy_ready)

    def _load_config(self) -> Dict[str, Any]:
        merged = dict(DEFAULT_CONFIG)
        self._loaded_saved_backlight: Optional[Dict[str, str]] = None
        if not self.store_path.exists():
            return merged
        try:
            raw = json.loads(self.store_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return merged
        if isinstance(raw, dict):
            for key in DEFAULT_CONFIG:
                if key in raw:
                    merged[key] = raw[key]
            for key in MOTION_MAX:
                try:
                    merged[key] = _motion_limit(merged[key], key)
                except (TypeError, ValueError, OverflowError):
                    merged[key] = DEFAULT_CONFIG[key]
            saved = raw.get("_saved_backlight")
            if isinstance(saved, dict):
                self._loaded_saved_backlight = {
                    str(k): str(v) for k, v in saved.items() if k in ("brightness", "bl_power")
                }
        return merged

    def _save_config(self) -> None:
        data = dict(self.cfg)
        if self._saved_backlight is not None:
            data["_saved_backlight"] = dict(self._saved_backlight)
        _atomic_write_json(self.store_path, data)

    def _backlight_available(self) -> bool:
        return (self.backlight_dir / "brightness").exists() and (
            self.backlight_dir / "max_brightness"
        ).exists()

    def _in_schedule_window(self) -> bool:
        if not self.cfg["schedule_enabled"]:
            return False
        now = self._now_fn()
        now_min = now.hour * 60 + now.minute
        try:
            start_min = _parse_hhmm(str(self.cfg["start_time"]))
            end_min = _parse_hhmm(str(self.cfg["end_time"]))
        except ValueError:
            return False
        return _in_window(now_min, start_min, end_min)

    def _status_payload(self) -> Dict[str, Any]:
        return {
            "active": self.active,
            "manual_override": self.manual_override,
            "in_schedule_window": self._in_schedule_window(),
            "schedule_enabled": bool(self.cfg["schedule_enabled"]),
            "start_time": str(self.cfg["start_time"]),
            "end_time": str(self.cfg["end_time"]),
            "velocity": float(self.cfg["velocity"]),
            "accel": float(self.cfg["accel"]),
            "z_accel": float(self.cfg["z_accel"]),
            "cavity_fan_cap": float(self.cfg["cavity_fan_cap"]),
            "led": float(self.cfg["led"]),
            "dim_backlight": bool(self.cfg["dim_backlight"]),
            "backlight_pct": int(self.cfg["backlight_pct"]),
            "backlight_available": self._backlight_available(),
            "error": self._last_error,
        }

    def _notify(self) -> None:
        try:
            self.server.send_event("night_mode:changed", self._status_payload())
        except Exception:
            pass

    def _apply_backlight(self, enable: bool) -> None:
        brightness_path = self.backlight_dir / "brightness"
        max_path = self.backlight_dir / "max_brightness"
        power_path = self.backlight_dir / "bl_power"
        try:
            if enable:
                if not self.cfg["dim_backlight"] or not self._backlight_available():
                    return
                if self._saved_backlight is None:
                    saved = {"brightness": brightness_path.read_text(encoding="utf-8").strip()}
                    if power_path.exists():
                        saved["bl_power"] = power_path.read_text(encoding="utf-8").strip()
                    self._saved_backlight = saved
                    self._save_config()
                pct = int(self.cfg["backlight_pct"])
                if pct <= 0:
                    if power_path.exists():
                        power_path.write_text("1", encoding="utf-8")
                else:
                    if power_path.exists():
                        power_path.write_text("0", encoding="utf-8")
                    max_val = int(max_path.read_text(encoding="utf-8").strip())
                    target = max(1, min(max_val, round(max_val * pct / 100.0)))
                    brightness_path.write_text(str(target), encoding="utf-8")
            else:
                if self._saved_backlight is None:
                    return
                if "brightness" in self._saved_backlight and brightness_path.exists():
                    brightness_path.write_text(
                        self._saved_backlight["brightness"], encoding="utf-8"
                    )
                if "bl_power" in self._saved_backlight and power_path.exists():
                    power_path.write_text(
                        self._saved_backlight["bl_power"], encoding="utf-8"
                    )
                self._saved_backlight = None
                self._save_config()
        except (OSError, ValueError):
            pass

    async def _apply_state(self, enable: bool) -> None:
        if enable:
            cmd = (
                f"U1_QUIET_MODE ENABLE=1"
                f" VELOCITY={float(self.cfg['velocity']):.1f}"
                f" ACCEL={float(self.cfg['accel']):.1f}"
                f" Z_ACCEL={float(self.cfg['z_accel']):.1f}"
                f" CAVITY_FAN_CAP={float(self.cfg['cavity_fan_cap']):.2f}"
                f" LED={float(self.cfg['led']):.2f}"
            )
        else:
            cmd = "U1_QUIET_MODE ENABLE=0"
        try:
            await self.klippy_apis.run_gcode(cmd)
            self._last_error = ""
        except Exception as exc:
            self._last_error = str(exc)
        self._apply_backlight(enable)
        self.active = enable
        self._notify()

    async def _evaluate_schedule(self, force_apply: bool = False) -> None:
        in_win = self._in_schedule_window()
        if self._last_window_state is not None and in_win != self._last_window_state:
            self.manual_override = None
        self._last_window_state = in_win
        desired = self.manual_override if self.manual_override is not None else in_win
        if force_apply or desired != self.active:
            await self._apply_state(desired)

    def _schedule_poll(self) -> None:
        if self._timer_handle is None and self.poll_interval > 0:
            self._timer_handle = self.eventloop.delay_callback(
                self.poll_interval, self._poll_once
            )

    async def _poll_once(self) -> None:
        self._timer_handle = None
        try:
            await self._evaluate_schedule()
        except Exception:
            pass
        self._schedule_poll()

    async def _handle_klippy_ready(self, *args: Any) -> None:
        await self._evaluate_schedule(force_apply=True)
        self._schedule_poll()

    async def _handle_status(self, web_request: WebRequest) -> Dict[str, Any]:
        return self._status_payload()

    async def _handle_config(self, web_request: WebRequest) -> Dict[str, Any]:
        updated = dict(self.cfg)
        try:
            for key in ("schedule_enabled", "dim_backlight"):
                raw = web_request.get(key, None)
                if raw is not None:
                    updated[key] = _as_bool(raw, key)
            for key in ("start_time", "end_time"):
                raw = web_request.get(key, None)
                if raw is not None:
                    text = str(raw).strip()
                    _parse_hhmm(text)
                    updated[key] = text
            for key in MOTION_MAX:
                raw = web_request.get(key, None)
                if raw is not None:
                    updated[key] = _motion_limit(raw, key)
            for key in ("cavity_fan_cap", "led"):
                raw = web_request.get(key, None)
                if raw is not None:
                    val = float(raw)
                    if not 0.0 <= val <= 1.0:
                        raise ValueError(f"{key} must be between 0 and 1")
                    updated[key] = val
            raw_pct = web_request.get("backlight_pct", None)
            if raw_pct is not None:
                pct = int(raw_pct)
                if not 0 <= pct <= 100:
                    raise ValueError("backlight_pct must be between 0 and 100")
                updated["backlight_pct"] = pct
        except (TypeError, ValueError, OverflowError) as exc:
            raise self.server.error(str(exc), 400)

        self.cfg = updated
        self._save_config()
        await self._evaluate_schedule(force_apply=self.active and self.manual_override is None)
        self._notify()
        return self._status_payload()

    async def _handle_toggle(self, web_request: WebRequest) -> Dict[str, Any]:
        clear_raw = web_request.get("clear_override", None)
        try:
            clear_override = _as_bool(clear_raw, "clear_override") if clear_raw is not None else False
        except ValueError as exc:
            raise self.server.error(str(exc), 400)
        if clear_override:
            self.manual_override = None
            await self._evaluate_schedule()
            self._notify()
            return self._status_payload()
        enable_raw = web_request.get("enable", None)
        if enable_raw is None:
            enable = not self.active
        else:
            try:
                enable = _as_bool(enable_raw, "enable")
            except ValueError as exc:
                raise self.server.error(str(exc), 400)
        self.manual_override = enable
        await self._apply_state(enable)
        return self._status_payload()

    def close(self) -> None:
        if self._timer_handle is not None:
            try:
                self._timer_handle.cancel()
            except Exception:
                pass
            self._timer_handle = None


def load_component(config: ConfigHelper) -> NightMode:
    return NightMode(config)
