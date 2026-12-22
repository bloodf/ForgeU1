# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Clean-room pre-print filament/color/nozzle mismatch checker."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp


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


class PrintPreflight:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.server.register_endpoint(
            "/server/print_preflight", RequestType.GET, self._handle_preflight
        )

    async def _get_metadata(self, filename: str) -> Dict[str, Any]:
        fm = self.server.lookup_component("file_manager", None)
        if fm is None:
            return {}
        meta = fm.get_file_metadata(filename)
        return dict(meta or {})

    async def _handle_preflight(self, web_request: WebRequest) -> Dict[str, Any]:
        filename = web_request.get_str("filename").strip()
        if not filename or filename.startswith("/") or ".." in filename.split("/"):
            raise self.server.error("Invalid filename", 400)
        meta = await self._get_metadata(filename)
        if not meta:
            raise self.server.error(f"Metadata not found for {filename}", 404)

        data = await self.klippy_apis.query_objects({
            "print_task_config": None,
            "filament_detect": None,
        }) or {}
        ptc = data.get("print_task_config") or {}
        loaded_types = ptc.get("filament_type") or []
        loaded_colors = ptc.get("filament_color_rgba") or []
        loaded_nozzles = ptc.get("extruder_nozzle_diameter") or []

        req_types = _split_list(meta.get("filament_type"))
        req_colors = _split_list(meta.get("extruder_colors") or meta.get("filament_colors"))
        req_nozzle = meta.get("nozzle_diameter")
        req_weights = meta.get("filament_weights") or []

        mismatches: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        tools: List[Dict[str, Any]] = []

        count = max(len(req_types), len(req_colors), 0)
        count = min(max(count, 4), 4)
        for idx in range(count):
            expected_type = _norm_type(req_types[idx]) if idx < len(req_types) else ""
            expected_color = _norm_color(req_colors[idx]) if idx < len(req_colors) else ""
            actual_type = _norm_type(loaded_types[idx]) if idx < len(loaded_types) else ""
            actual_color = _norm_color(loaded_colors[idx]) if idx < len(loaded_colors) else ""
            actual_nozzle = loaded_nozzles[idx] if idx < len(loaded_nozzles) else None
            tool_status = "ok"

            if expected_type and not actual_type:
                mismatches.append({
                    "tool": idx,
                    "field": "filament_type",
                    "expected": expected_type,
                    "actual": "",
                    "message": f"T{idx} has no loaded filament",
                })
                tool_status = "mismatch"
            elif expected_type and actual_type and expected_type != actual_type:
                mismatches.append({
                    "tool": idx,
                    "field": "filament_type",
                    "expected": expected_type,
                    "actual": actual_type,
                    "message": f"T{idx} expects {expected_type}, loaded {actual_type}",
                })
                tool_status = "mismatch"

            if expected_color and actual_color and expected_color != actual_color:
                warnings.append({
                    "tool": idx,
                    "field": "color",
                    "expected": f"#{expected_color}",
                    "actual": f"#{actual_color}",
                    "message": f"T{idx} color #{actual_color} differs from #{expected_color}",
                })
                if tool_status == "ok":
                    tool_status = "warning"

            if req_nozzle is not None and actual_nozzle is not None:
                try:
                    if abs(float(req_nozzle) - float(actual_nozzle)) > 0.01:
                        mismatches.append({
                            "tool": idx,
                            "field": "nozzle_diameter",
                            "expected": float(req_nozzle),
                            "actual": float(actual_nozzle),
                            "message": f"T{idx} nozzle {actual_nozzle}mm != {req_nozzle}mm",
                        })
                        tool_status = "mismatch"
                except (TypeError, ValueError):
                    pass

            tools.append({
                "tool": idx,
                "status": tool_status,
                "expected_type": expected_type or None,
                "actual_type": actual_type or None,
                "expected_color": f"#{expected_color}" if expected_color else None,
                "actual_color": f"#{actual_color}" if actual_color else None,
                "actual_nozzle": actual_nozzle,
                "weight_g": req_weights[idx] if idx < len(req_weights) else None,
            })

        return {
            "ok": len(mismatches) == 0,
            "filename": filename,
            "layer_count": meta.get("layer_count"),
            "mismatches": mismatches,
            "warnings": warnings,
            "tools": tools,
        }


def load_component(config: ConfigHelper) -> PrintPreflight:
    return PrintPreflight(config)
