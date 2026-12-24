# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Screen-independent AI defect detection API (`/server/ai_detection/*`)."""

from __future__ import annotations

import configparser
import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

DEFAULT_EXTENDED_CFG = "/oem/printer_data/config/extended/extended2.cfg"
DEFAULT_DEFECT_JSON = "/home/lava/printer_data/config/snapmaker/defect_detection.json"
DEFAULT_LMD_PID = "/var/run/lmd.pid"
VALID_SENS = ("low", "high")
VALID_WRAP_SENS = ("low", "medium", "high")


def _read_ext_value(path: str, section: str, key: str, default: str) -> str:
    cfg = configparser.RawConfigParser(strict=False)
    try:
        cfg.read(path, encoding="utf-8")
    except (configparser.Error, OSError, UnicodeDecodeError):
        return default
    return cfg.get(section, key, fallback=default).strip().lower()


def _pid_alive(pid_file: str, proc_root: str = "/proc") -> bool:
    try:
        pid = int(Path(pid_file).read_text(encoding="utf-8").strip())
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        pass
    try:
        entries = os.listdir(proc_root)
    except OSError:
        return False
    for entry in entries:
        if not entry.isdigit():
            continue
        try:
            comm = Path(proc_root, entry, "comm").read_text(encoding="utf-8").strip()
            if comm == "lmd":
                return True
        except OSError:
            continue
    return False


class AiDetection:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.extended_cfg = config.get("extended_cfg", DEFAULT_EXTENDED_CFG)
        self.defect_json = config.get("defect_json", DEFAULT_DEFECT_JSON)
        self.lmd_pid_file = config.get("lmd_pid_file", DEFAULT_LMD_PID)
        self.proc_root = config.get("proc_root", "/proc")

        self.server.register_endpoint(
            "/server/ai_detection/status", RequestType.GET, self._handle_status
        )
        self.server.register_endpoint(
            "/server/ai_detection/config", RequestType.POST, self._handle_config
        )
        self.server.register_endpoint(
            "/server/ai_detection/trigger", RequestType.POST, self._handle_trigger
        )

    def _fallback_config(self) -> Dict[str, Any]:
        try:
            data = json.loads(Path(self.defect_json).read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return {}

    async def _handle_status(self, web_request: WebRequest) -> Dict[str, Any]:
        camera_internal = _read_ext_value(self.extended_cfg, "camera", "internal", "paxx12")
        screen_gui = _read_ext_value(self.extended_cfg, "components", "gui", "snapmaker")
        lmd_running = _pid_alive(self.lmd_pid_file, self.proc_root)
        mqtt_ready = False
        is_detected = False
        cfg_data: Dict[str, Any] = {}
        try:
            res = await self.klippy_apis._send_klippy_request("defect_detection/status", {})
            if isinstance(res, dict):
                cfg_data = dict(res.get("config") or {})
                mqtt_ready = bool(res.get("mqtt_ready", False))
                is_detected = bool(res.get("is_detected", False))
        except Exception:
            cfg_data = self._fallback_config()
        return {
            "available": camera_internal in ("paxx12", "snapmaker"),
            "lmd_running": lmd_running,
            "camera_internal": camera_internal,
            "screen_gui": screen_gui,
            "screen_independent": True,
            "mqtt_ready": mqtt_ready,
            "is_detected": is_detected,
            "config": cfg_data,
        }

    async def _handle_config(self, web_request: WebRequest) -> Dict[str, Any]:
        params: Dict[str, Any] = {}
        int_fields = (
            "main_enable",
            "clean_bed_enable",
            "clean_bed_check_window",
            "noodle_enable",
            "noodle_check_window",
            "wraphead_enable",
            "wraphead_check_window",
        )
        for key in int_fields:
            raw = web_request.get(key, None)
            if raw is None:
                continue
            try:
                val = int(bool(raw)) if isinstance(raw, bool) else int(raw)
            except (TypeError, ValueError):
                raise self.server.error(f"{key} must be an integer", 400)
            if key.endswith("_check_window") and not 1 <= val <= 20:
                raise self.server.error(f"{key} must be between 1 and 20", 400)
            params[key] = val

        for key in ("sensitivity", "clean_bed_sensitivity", "noodle_sensitivity"):
            raw = web_request.get_str(key, "").strip().lower()
            if raw:
                if raw not in VALID_SENS:
                    raise self.server.error(f"{key} must be one of {VALID_SENS}", 400)
                params[key] = raw

        wrap_sens = web_request.get_str("wraphead_sensitivity", "").strip().lower()
        if wrap_sens:
            if wrap_sens not in VALID_WRAP_SENS:
                raise self.server.error(
                    f"wraphead_sensitivity must be one of {VALID_WRAP_SENS}", 400
                )
            params["wraphead_sensitivity"] = wrap_sens

        if not params:
            raise self.server.error("No AI detection settings specified", 400)
        res = await self.klippy_apis._send_klippy_request("defect_detection/config", params)
        if isinstance(res, dict) and res.get("state") == "error":
            raise self.server.error(res.get("message", "AI detection config failed"), 400)
        return res if isinstance(res, dict) else {"state": "success"}

    async def _handle_trigger(self, web_request: WebRequest) -> Dict[str, Any]:
        kind = web_request.get_str("type", "noodle").strip().lower()
        if kind == "noodle":
            await self.klippy_apis.run_gcode("DEFECT_DETECTION_DETECT")
            return {"triggered": "noodle"}
        if kind == "bed":
            data = await self.klippy_apis.query_objects({"print_stats": ["state"]})
            state = str(((data or {}).get("print_stats") or {}).get("state", "unknown"))
            if state in ("printing", "paused"):
                raise self.server.error(f"Cannot run bed check while printer is {state}", 409)
            await self.klippy_apis.run_gcode("DEFECT_DETECTION_DETECT_BED")
            return {"triggered": "bed"}
        raise self.server.error("type must be 'noodle' or 'bed'", 400)


def load_component(config: ConfigHelper) -> AiDetection:
    return AiDetection(config)
