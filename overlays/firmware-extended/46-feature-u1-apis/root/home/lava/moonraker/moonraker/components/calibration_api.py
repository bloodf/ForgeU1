# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Aggregation API for Smart Flow, Input Shaper, Phase Stepping, and artifacts."""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

ARTIFACT_NAME_RE = re.compile(r"^[A-Za-z0-9._-]+\.(png|csv)$")
ARTIFACT_PREFIXES = (
    "calibration_data_",
    "resonances_",
    "shaper_type_",
    "shaper_calibrate_",
)
DEFAULT_ARTIFACT_DIRS = (
    "/tmp",
    "/home/lava/printer_data/logs",
    "/oem/printer_data/logs",
)
DEFAULT_KLIPPER_EXTENDED_DIR = "/oem/printer_data/config/extended/klipper"
DEFAULT_FLOW_CONFIG_PATH = "/home/lava/printer_data/config/snapmaker/flow_calibrator.json"
DEFAULT_INPUT_SHAPER_JSON = "/home/lava/printer_data/config/snapmaker/input_shaper.json"
MAX_ARTIFACT_BYTES = 8 * 1024 * 1024


class CalibrationApi:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        raw_dirs = config.get("artifact_dirs", "")
        if raw_dirs.strip():
            self.artifact_dirs = tuple(d.strip() for d in raw_dirs.split(",") if d.strip())
        else:
            self.artifact_dirs = DEFAULT_ARTIFACT_DIRS
        self.klipper_ext_dir = Path(
            config.get("klipper_extended_dir", DEFAULT_KLIPPER_EXTENDED_DIR)
        )
        self.flow_config_path = Path(
            config.get("flow_config_path", DEFAULT_FLOW_CONFIG_PATH)
        )
        self.input_shaper_json_path = Path(
            config.get("input_shaper_json", DEFAULT_INPUT_SHAPER_JSON)
        )
        self.server.register_endpoint(
            "/server/calibration/summary", RequestType.GET, self._handle_summary
        )
        self.server.register_endpoint(
            "/server/calibration/artifact", RequestType.GET, self._handle_artifact
        )

    def _discover_artifacts(self) -> List[Dict[str, Any]]:
        found: Dict[str, Dict[str, Any]] = {}
        for directory in self.artifact_dirs:
            if not os.path.isdir(directory):
                continue
            try:
                entries = os.listdir(directory)
            except OSError:
                continue
            for name in sorted(entries):
                if not ARTIFACT_NAME_RE.match(name):
                    continue
                if not name.startswith(ARTIFACT_PREFIXES):
                    continue
                full = os.path.realpath(os.path.join(directory, name))
                base = os.path.realpath(directory)
                if not full.startswith(base + os.sep) or not os.path.isfile(full):
                    continue
                try:
                    st = os.stat(full)
                except OSError:
                    continue
                if name in found and found[name]["mtime"] >= st.st_mtime:
                    continue
                kind = "png" if name.endswith(".png") else "csv"
                found[name] = {
                    "name": name,
                    "kind": kind,
                    "size": st.st_size,
                    "mtime": st.st_mtime,
                    "url": f"/server/calibration/artifact?name={name}&format=base64",
                }
        return sorted(found.values(), key=lambda x: x["mtime"], reverse=True)

    def _resolve_artifact(self, name: str) -> Optional[Tuple[str, str]]:
        if not ARTIFACT_NAME_RE.match(name) or not name.startswith(ARTIFACT_PREFIXES):
            return None
        for directory in self.artifact_dirs:
            if not os.path.isdir(directory):
                continue
            base = os.path.realpath(directory)
            candidate = os.path.realpath(os.path.join(directory, name))
            if not candidate.startswith(base + os.sep):
                continue
            if os.path.isfile(candidate):
                mime = "image/png" if name.endswith(".png") else (
                    mimetypes.guess_type(name)[0] or "text/csv"
                )
                return candidate, mime
        return None

    def _read_flow_config_k(self) -> Dict[str, Any]:
        try:
            data = json.loads(self.flow_config_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("factor"), dict):
                return dict(data["factor"])
        except (OSError, json.JSONDecodeError):
            pass
        return {}

    def _read_input_shaper_json(self) -> Dict[str, Any]:
        try:
            data = json.loads(self.input_shaper_json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        if not isinstance(data, dict):
            return {}
        out: Dict[str, Any] = {}
        for axis in ("x", "y"):
            t_key = f"shaper_type_{axis}"
            f_key = f"shaper_freq_{axis}"
            if t_key in data:
                out[t_key] = data[t_key]
            if f_key in data:
                out[f_key] = data[f_key]
            nested = data.get(axis)
            if isinstance(nested, dict):
                out.setdefault(t_key, nested.get("shaper_type") or nested.get("type"))
                out.setdefault(f_key, nested.get("shaper_freq") or nested.get("freq"))
        return out

    async def _handle_summary(self, web_request: WebRequest) -> Dict[str, Any]:
        status: Dict[str, Any] = {}
        try:
            status = await self.klippy_apis.query_objects({
                "save_variables": None,
                "flow_calibrator": None,
                "input_shaper": None,
                "extruder": ["pressure_advance"],
                "extruder1": ["pressure_advance"],
                "extruder2": ["pressure_advance"],
                "extruder3": ["pressure_advance"],
                "configfile": ["settings"],
                "phase_stepping_calibrate": None,
                "gcode_macro RESULTAT_PHASE_STEPPING": None,
                "gcode_macro APA_COIL_RUN_ALL": None,
            }) or {}
        except Exception:
            status = {}

        variables = ((status.get("save_variables") or {}).get("variables")) or {}
        flow_obj = status.get("flow_calibrator") or {}
        settings = ((status.get("configfile") or {}).get("settings")) or {}
        cfg_shaper = settings.get("input_shaper") or {}
        live_shaper = status.get("input_shaper") or {}
        json_shaper = self._read_input_shaper_json()
        shaper = {
            **cfg_shaper,
            **{k: v for k, v in live_shaper.items() if v is not None},
            **{k: v for k, v in json_shaper.items() if v is not None},
        }
        ps_cal = status.get("phase_stepping_calibrate") or {}

        current_k: Dict[str, Any] = dict(flow_obj.get("current_k") or {})
        if not current_k:
            current_k = self._read_flow_config_k()
        if not current_k:
            for ext_name in ("extruder", "extruder1", "extruder2", "extruder3"):
                pa = (status.get(ext_name) or {}).get("pressure_advance")
                if pa is not None:
                    current_k[ext_name] = pa

        smart_flow: Dict[str, Any] = {
            "current_k": current_k,
            "lanes": {},
        }
        for i in range(4):
            smart_flow["lanes"][f"e{i}"] = {
                "valid": int(variables.get(f"smart_flow_valid_e{i}", 0) or 0) == 1,
                "sig": variables.get(f"smart_flow_sig_e{i}", ""),
            }

        artifacts = self._discover_artifacts()
        graphs_enabled = (self.klipper_ext_dir / "shaper_graphs.cfg").exists()
        phase_unlocked = (self.klipper_ext_dir / "phase_stepping_unlocked.cfg").exists()
        apa_enabled = (self.klipper_ext_dir / "adaptive_pa_coil.cfg").exists()

        return {
            "smart_flow": smart_flow,
            "input_shaper": {
                "shaper_type_x": shaper.get("shaper_type_x"),
                "shaper_freq_x": shaper.get("shaper_freq_x"),
                "shaper_type_y": shaper.get("shaper_type_y"),
                "shaper_freq_y": shaper.get("shaper_freq_y"),
                "graphs_enabled": graphs_enabled,
                "artifacts": artifacts,
            },
            "phase_stepping": {
                "state": ps_cal.get("state", "unknown"),
                "error": ps_cal.get("error", ""),
                "auto_enable": bool(ps_cal.get("auto_enable", False)),
                "calibration_valid": bool(ps_cal.get("calibration_valid", False)),
                "unlocked_enabled": phase_unlocked,
                "result_macro": "RESULTAT_PHASE_STEPPING",
            },
            "wave7_flows": {
                "adaptive_pa": apa_enabled,
                "adaptive_pa_macro": "APA_COIL_RUN_ALL" if apa_enabled else None,
                "phase_stepping_result_macro": "RESULTAT_PHASE_STEPPING",
                "single_tool_calibration": False,
            },
        }

    async def _handle_artifact(self, web_request: WebRequest) -> Dict[str, Any]:
        name = web_request.get_str("name", "").strip()
        if not name or not ARTIFACT_NAME_RE.match(name):
            raise self.server.error("Invalid artifact name", 400)
        resolved = self._resolve_artifact(name)
        if resolved is None:
            raise self.server.error(f"Artifact not found: {name}", 404)
        path, mime = resolved
        size = os.path.getsize(path)
        if size > MAX_ARTIFACT_BYTES:
            raise self.server.error("Artifact exceeds size limit", 413)
        raw = Path(path).read_bytes()
        fmt = web_request.get_str("format", "base64").strip().lower()
        payload: Dict[str, Any] = {
            "name": name,
            "content_type": mime,
            "size": size,
        }
        if fmt == "text" and name.endswith(".csv"):
            payload["content"] = raw.decode("utf-8", "replace")
        else:
            payload["data_base64"] = base64.b64encode(raw).decode("ascii")
        return payload


def load_component(config: ConfigHelper) -> CalibrationApi:
    return CalibrationApi(config)
