# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Clean-room pre-print filament/color/nozzle mismatch checker and quick reprint."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

DEFAULT_DEFECT_JSON = "/home/lava/printer_data/config/snapmaker/defect_detection.json"
ACTIVE_PRINT_STATES = ("printing", "paused")


def _norm_color(val: Any) -> str:
    text = str(val or "").strip().lstrip("#").upper()
    if len(text) == 8:
        text = text[:6]
    return text if len(text) == 6 else ""


def _norm_type(val: Any) -> str:
    return str(val or "").strip().upper()


def _split_list(val: Any) -> List[str]:
    if isinstance(val, list):
        return [str(x).strip() for x in val]
    if isinstance(val, str):
        return [x.strip() for x in val.replace(";", ",").split(",") if x.strip()]
    return []


def _valid_filename(filename: str) -> bool:
    return bool(filename) and not filename.startswith("/") and ".." not in filename.split("/")


def _as_bool(val: Any, default: bool = False) -> bool:
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    if isinstance(val, int):
        return val != 0
    return str(val).strip().lower() in ("1", "true", "yes", "on")


class PrintPreflight:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.defect_json = config.get("defect_json", DEFAULT_DEFECT_JSON)
        self.server.register_endpoint(
            "/server/print_preflight", RequestType.GET, self._handle_preflight
        )
        self.server.register_endpoint(
            "/server/print_preflight/last_job", RequestType.GET, self._handle_last_job
        )
        self.server.register_endpoint(
            "/server/print_preflight/reprint", RequestType.POST, self._handle_reprint
        )

    def _read_clean_bed_check(self) -> Dict[str, Any]:
        ai_master = True
        enabled = True
        try:
            data = json.loads(Path(self.defect_json).read_text(encoding="utf-8"))
            if isinstance(data, dict):
                ai_master = bool(data.get("main_enable", True))
                clean_bed = data.get("clean_bed")
                if isinstance(clean_bed, dict):
                    enabled = bool(clean_bed.get("enable", True))
        except (OSError, json.JSONDecodeError):
            pass
        return {
            "ai_master_enabled": ai_master,
            "enabled": enabled,
            "trigger_endpoint": "/server/ai_detection/trigger",
        }

    async def _get_metadata(self, filename: str) -> Dict[str, Any]:
        fm = self.server.lookup_component("file_manager", None)
        if fm is None:
            return {}
        meta = fm.get_file_metadata(filename)
        return dict(meta or {})

    async def _evaluate_preflight(self, filename: str) -> Dict[str, Any]:
        meta = await self._get_metadata(filename)
        if not meta:
            raise self.server.error(f"Metadata not found for {filename}", 404)

        data = await self.klippy_apis.query_objects({
            "print_task_config": None,
            "filament_detect": None,
            "extruder": ["nozzle_diameter"],
            "extruder1": ["nozzle_diameter"],
            "extruder2": ["nozzle_diameter"],
            "extruder3": ["nozzle_diameter"],
        }) or {}
        ptc = data.get("print_task_config") or {}
        loaded_types = ptc.get("filament_type") or []
        loaded_colors = ptc.get("filament_color_rgba") or []
        loaded_exists = ptc.get("filament_exist")
        fallback_nozzles = ptc.get("extruder_nozzle_diameter") or []
        extruder_map = ptc.get("extruder_map_table") or []

        req_types = _split_list(meta.get("filament_type"))
        req_colors = _split_list(
            meta.get("filament_colour")
            or meta.get("extruder_colors")
            or meta.get("filament_colors")
        )
        req_nozzle_list = meta.get("nozzle_diameter_list")
        req_nozzle_scalar = meta.get("nozzle_diameter")
        req_weights = meta.get("filament_weight") or meta.get("filament_weights") or []

        mismatches: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        tools: List[Dict[str, Any]] = []

        count = max(len(req_types), len(req_colors), 0)
        count = min(max(count, 4), 4)
        for idx in range(count):
            phys_idx = idx
            if isinstance(extruder_map, list) and idx < len(extruder_map):
                try:
                    mapped = int(extruder_map[idx])
                    if 0 <= mapped < 4:
                        phys_idx = mapped
                except (TypeError, ValueError):
                    phys_idx = idx
            label = f"T{idx}" if phys_idx == idx else f"T{idx}->T{phys_idx}"

            weight_g = req_weights[idx] if idx < len(req_weights) else None
            if req_weights and weight_g is not None:
                try:
                    if float(weight_g) <= 0.0:
                        tools.append({
                            "tool": idx,
                            "mapped_tool": phys_idx,
                            "status": "unused",
                            "expected_type": _norm_type(req_types[idx]) if idx < len(req_types) else None,
                            "actual_type": None,
                            "expected_color": None,
                            "actual_color": None,
                            "actual_nozzle": None,
                            "weight_g": weight_g,
                        })
                        continue
                except (TypeError, ValueError):
                    pass

            expected_type = _norm_type(req_types[idx]) if idx < len(req_types) else ""
            expected_color = _norm_color(req_colors[idx]) if idx < len(req_colors) else ""
            raw_type = _norm_type(loaded_types[phys_idx]) if phys_idx < len(loaded_types) else ""
            slot_present = True
            if isinstance(loaded_exists, list) and phys_idx < len(loaded_exists):
                slot_present = bool(loaded_exists[phys_idx])
            actual_type = "" if (not slot_present or raw_type == "NONE") else raw_type
            actual_color = _norm_color(loaded_colors[phys_idx]) if phys_idx < len(loaded_colors) else ""
            ext_name = "extruder" if phys_idx == 0 else f"extruder{phys_idx}"
            actual_nozzle = (data.get(ext_name) or {}).get("nozzle_diameter")
            if actual_nozzle is None and phys_idx < len(fallback_nozzles):
                actual_nozzle = fallback_nozzles[phys_idx]
            req_nozzle = req_nozzle_scalar
            if isinstance(req_nozzle_list, list) and idx < len(req_nozzle_list):
                req_nozzle = req_nozzle_list[idx]
            tool_status = "ok"

            if expected_type and not actual_type:
                mismatches.append({
                    "tool": idx,
                    "mapped_tool": phys_idx,
                    "field": "filament_type",
                    "expected": expected_type,
                    "actual": "",
                    "message": f"{label} has no loaded filament",
                })
                tool_status = "mismatch"
            elif expected_type and actual_type and expected_type != actual_type:
                mismatches.append({
                    "tool": idx,
                    "mapped_tool": phys_idx,
                    "field": "filament_type",
                    "expected": expected_type,
                    "actual": actual_type,
                    "message": f"{label} expects {expected_type}, loaded {actual_type}",
                })
                tool_status = "mismatch"

            if expected_color and actual_color and expected_color != actual_color:
                warnings.append({
                    "tool": idx,
                    "mapped_tool": phys_idx,
                    "field": "color",
                    "expected": f"#{expected_color}",
                    "actual": f"#{actual_color}",
                    "message": f"{label} color #{actual_color} differs from #{expected_color}",
                })
                if tool_status == "ok":
                    tool_status = "warning"

            if req_nozzle is not None and actual_nozzle is not None:
                try:
                    if abs(float(req_nozzle) - float(actual_nozzle)) > 0.01:
                        mismatches.append({
                            "tool": idx,
                            "mapped_tool": phys_idx,
                            "field": "nozzle_diameter",
                            "expected": float(req_nozzle),
                            "actual": float(actual_nozzle),
                            "message": f"{label} nozzle {actual_nozzle}mm != {req_nozzle}mm",
                        })
                        tool_status = "mismatch"
                except (TypeError, ValueError):
                    pass

            tools.append({
                "tool": idx,
                "mapped_tool": phys_idx,
                "status": tool_status,
                "expected_type": expected_type or None,
                "actual_type": actual_type or None,
                "expected_color": f"#{expected_color}" if expected_color else None,
                "actual_color": f"#{actual_color}" if actual_color else None,
                "actual_nozzle": actual_nozzle,
                "weight_g": weight_g,
            })

        return {
            "ok": len(mismatches) == 0,
            "filename": filename,
            "layer_count": meta.get("layer_count"),
            "mismatches": mismatches,
            "warnings": warnings,
            "tools": tools,
            "clean_bed_check": self._read_clean_bed_check(),
        }

    async def _get_last_job(self) -> Optional[Dict[str, Any]]:
        history = self.server.lookup_component("history", None)
        if history is not None:
            if hasattr(history, "get_last_job"):
                job = await history.get_last_job()
                if isinstance(job, dict) and job.get("filename"):
                    return job
            elif hasattr(history, "history_table"):
                async def _query() -> Optional[Dict[str, Any]]:
                    cursor = await history.history_table.execute(
                        "SELECT filename, status, end_time, start_time FROM job_history "
                        "WHERE instance_id = ? ORDER BY job_id DESC LIMIT 1",
                        ("default",),
                    )
                    row = await cursor.fetchone()
                    if row is None:
                        return None
                    d = dict(row)
                    return d if d.get("filename") else None

                lock = getattr(history, "request_lock", None)
                try:
                    if lock is not None:
                        async with lock:
                            job = await _query()
                    else:
                        job = await _query()
                    if job is not None:
                        return job
                except Exception:
                    pass

        try:
            data = await self.klippy_apis.query_objects({"print_stats": ["filename", "state"]}) or {}
            ps = data.get("print_stats") or {}
            fn = str(ps.get("filename") or "").strip()
            if fn:
                return {"filename": fn, "status": ps.get("state"), "end_time": None}
        except Exception:
            pass
        return None

    async def _handle_preflight(self, web_request: WebRequest) -> Dict[str, Any]:
        filename = web_request.get_str("filename").strip()
        if not _valid_filename(filename):
            raise self.server.error("Invalid filename", 400)
        return await self._evaluate_preflight(filename)

    async def _handle_last_job(self, web_request: WebRequest) -> Dict[str, Any]:
        job = await self._get_last_job()
        if not job:
            return {
                "available": False,
                "filename": None,
                "last_status": None,
                "end_time": None,
                "preflight": None,
            }
        filename = str(job["filename"]).strip()
        preflight: Optional[Dict[str, Any]] = None
        if _valid_filename(filename):
            try:
                preflight = await self._evaluate_preflight(filename)
            except Exception:
                preflight = None
        return {
            "available": True,
            "filename": filename,
            "last_status": job.get("status"),
            "end_time": job.get("end_time"),
            "preflight": preflight,
        }

    async def _handle_reprint(self, web_request: WebRequest) -> Dict[str, Any]:
        raw_fn = web_request.get_str("filename", "").strip()
        if raw_fn:
            filename = raw_fn
        else:
            job = await self._get_last_job()
            if not job:
                raise self.server.error("No previous print job found", 404)
            filename = str(job["filename"]).strip()
        if not _valid_filename(filename):
            raise self.server.error("Invalid filename", 400)

        force = _as_bool(web_request.get("force", False))
        run_bed_check = _as_bool(web_request.get("run_bed_check", False))

        state_data = await self.klippy_apis.query_objects({"print_stats": ["state"]}) or {}
        state = str((state_data.get("print_stats") or {}).get("state", "unknown"))
        if state in ACTIVE_PRINT_STATES:
            raise self.server.error(f"Cannot reprint while printer is {state}", 409)

        preflight = await self._evaluate_preflight(filename)
        if not preflight["ok"] and not force:
            summary = "; ".join(m["message"] for m in preflight["mismatches"])
            raise self.server.error(f"Preflight failed: {summary}", 409)

        if run_bed_check:
            await self.klippy_apis.run_gcode("DEFECT_DETECTION_DETECT_BED")
        await self.klippy_apis.start_print(filename)
        return {
            "started": True,
            "filename": filename,
            "forced": force,
            "bed_check_triggered": run_bed_check,
            "preflight": preflight,
        }


def load_component(config: ConfigHelper) -> PrintPreflight:
    return PrintPreflight(config)
