# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Normalized JSON API for v4l2-mpp camera controls and presets."""

from __future__ import annotations

import asyncio
import json
import os
import socket
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper

CAMERAS = {
    "internal": {
        "sock": "/tmp/v4l2-control-mipi.sock",
        "preset_file": "/oem/printer_data/config/extended/camera/internal_presets.json",
        "path": "/webcam/",
        "controls_api": "/webcam/api/controls",
    },
    "usb": {
        "sock": "/tmp/v4l2-control-usb.sock",
        "preset_file": "/oem/printer_data/config/extended/camera/usb_presets.json",
        "path": "/webcam2/",
        "controls_api": "/webcam2/api/controls",
    },
}

FRIENDLY_ALIASES: Dict[str, Tuple[str, ...]] = {
    "exposure": ("exposure_absolute", "exposure_time_absolute", "exposure", "exposure_auto"),
    "gain": ("gain", "analogue_gain", "analog_gain"),
    "brightness": ("brightness",),
    "contrast": ("contrast",),
    "white_balance": ("white_balance_temperature", "white_balance_temperature_auto", "white_balance"),
    "horizontal_flip": ("horizontal_flip", "hflip"),
    "vertical_flip": ("vertical_flip", "vflip"),
}


def _unix_jsonrpc(sock_path: str, method: str, params: Optional[Dict[str, Any]] = None, timeout: float = 3.0) -> Dict[str, Any]:
    req = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect(sock_path)
        sock.sendall((json.dumps(req) + "\n").encode("utf-8"))
        buf = b""
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buf += chunk
            if b"\n" in buf:
                break
    finally:
        sock.close()
    if not buf:
        raise OSError("Empty response from camera control socket")
    resp = json.loads(buf.decode("utf-8").strip())
    if "error" in resp:
        err = resp["error"]
        raise ValueError(err.get("message", str(err)) if isinstance(err, dict) else str(err))
    return resp.get("result") or {}


def _load_presets(path: Path) -> Dict[str, Dict[str, int]]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    out: Dict[str, Dict[str, int]] = {}
    for name in ("light_on", "light_off"):
        raw = data.get(name)
        if isinstance(raw, dict):
            out[name] = {str(k): int(v) for k, v in raw.items() if isinstance(v, (int, bool))}
    return out


def _save_presets(path: Path, presets: Dict[str, Dict[str, int]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(presets, indent=2, sort_keys=True), encoding="utf-8")
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def _find_control(controls: List[Dict[str, Any]], key: str) -> Optional[Dict[str, Any]]:
    by_name = {c.get("name"): c for c in controls if isinstance(c, dict) and c.get("name")}
    for candidate in FRIENDLY_ALIASES.get(key, (key,)):
        if candidate in by_name:
            return by_name[candidate]
    return None


def _summarize(controls: List[Dict[str, Any]]) -> Dict[str, Any]:
    summary: Dict[str, Any] = {}
    for key in ("exposure", "gain", "brightness", "contrast", "white_balance"):
        ctrl = _find_control(controls, key)
        summary[key] = ctrl.get("value") if ctrl else None
    hf = _find_control(controls, "horizontal_flip")
    vf = _find_control(controls, "vertical_flip")
    summary["flip"] = {
        "horizontal": bool(hf.get("value")) if hf and hf.get("value") is not None else None,
        "vertical": bool(vf.get("value")) if vf and vf.get("value") is not None else None,
    }
    return summary


class CameraControls:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.cameras = {
            "internal": {
                **CAMERAS["internal"],
                "sock": config.get("internal_sock", CAMERAS["internal"]["sock"]),
                "preset_file": config.get("internal_presets", CAMERAS["internal"]["preset_file"]),
            },
            "usb": {
                **CAMERAS["usb"],
                "sock": config.get("usb_sock", CAMERAS["usb"]["sock"]),
                "preset_file": config.get("usb_presets", CAMERAS["usb"]["preset_file"]),
            },
        }
        self.server.register_endpoint(
            "/server/camera_controls", RequestType.GET, self._handle_list
        )
        self.server.register_endpoint(
            "/server/camera_controls/internal", RequestType.GET | RequestType.POST,
            self._handle_internal
        )
        self.server.register_endpoint(
            "/server/camera_controls/usb", RequestType.GET | RequestType.POST,
            self._handle_usb
        )

    async def _rpc(self, cam: str, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        sock_path = self.cameras[cam]["sock"]
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _unix_jsonrpc, sock_path, method, params)

    async def _get_camera_state(self, cam: str) -> Dict[str, Any]:
        meta = self.cameras[cam]
        preset_path = Path(meta["preset_file"])
        presets = _load_presets(preset_path)
        if not os.path.exists(meta["sock"]):
            return {
                "camera": cam,
                "path": meta["path"],
                "controls_api": meta["controls_api"],
                "available": False,
                "exposure": None,
                "gain": None,
                "brightness": None,
                "contrast": None,
                "white_balance": None,
                "flip": {"horizontal": None, "vertical": None},
                "controls": [],
                "presets": sorted(presets.keys()),
            }
        try:
            listed = await self._rpc(cam, "list")
        except Exception as exc:
            return {
                "camera": cam,
                "path": meta["path"],
                "controls_api": meta["controls_api"],
                "available": False,
                "error": str(exc),
                "exposure": None,
                "gain": None,
                "brightness": None,
                "contrast": None,
                "white_balance": None,
                "flip": {"horizontal": None, "vertical": None},
                "controls": [],
                "presets": sorted(presets.keys()),
            }
        controls = listed.get("controls") or []
        return {
            "camera": cam,
            "path": meta["path"],
            "controls_api": meta["controls_api"],
            "available": True,
            **_summarize(controls),
            "controls": controls,
            "presets": sorted(presets.keys()),
        }

    async def _apply_camera_controls(self, cam: str, web_request: WebRequest) -> Dict[str, Any]:
        meta = self.cameras[cam]
        if not os.path.exists(meta["sock"]):
            raise self.server.error(f"Camera control socket unavailable for {cam}", 503)

        preset_path = Path(meta["preset_file"])
        preset = web_request.get_str("preset", "").strip().lower()
        if preset == "default":
            await self._rpc(cam, "reset")
            state = await self._get_camera_state(cam)
            state["applied_preset"] = "default"
            return state

        listed = await self._rpc(cam, "list")
        controls = listed.get("controls") or []
        updates: Dict[str, int] = {}

        if preset:
            if preset not in ("light_on", "light_off"):
                raise self.server.error("preset must be light_on, light_off, or default", 400)
            presets = _load_presets(preset_path)
            if preset not in presets:
                raise self.server.error(f"Preset {preset!r} is not saved for {cam}", 404)
            updates.update(presets[preset])

        for key in ("exposure", "gain", "brightness", "contrast", "white_balance"):
            raw = web_request.get(key, None)
            if raw is None:
                continue
            ctrl = _find_control(controls, key)
            if ctrl is None:
                raise self.server.error(f"Control {key!r} not supported by {cam}", 400)
            if isinstance(raw, bool):
                val = int(raw)
            else:
                try:
                    val = int(raw)
                except (TypeError, ValueError):
                    raise self.server.error(f"Control {key!r} must be an integer", 400)
            updates[ctrl["name"]] = val

        flip = web_request.get("flip", None)
        if flip is not None:
            if not isinstance(flip, dict):
                raise self.server.error("flip must be an object with horizontal/vertical", 400)
            for side, alias in (("horizontal", "horizontal_flip"), ("vertical", "vertical_flip")):
                if side not in flip or flip[side] is None:
                    continue
                ctrl = _find_control(controls, alias)
                if ctrl is None:
                    raise self.server.error(f"Control {alias!r} not supported by {cam}", 400)
                updates[ctrl["name"]] = 1 if bool(flip[side]) else 0

        raw_controls = web_request.get("controls", None)
        if raw_controls is not None:
            if not isinstance(raw_controls, dict):
                raise self.server.error("controls must be an object", 400)
            for name, value in raw_controls.items():
                if isinstance(value, bool):
                    updates[str(name)] = int(value)
                elif isinstance(value, int):
                    updates[str(name)] = value
                else:
                    raise self.server.error(f"Control {name!r} must be an integer", 400)

        if updates:
            try:
                await self._rpc(cam, "set", {"controls": updates})
            except ValueError as exc:
                raise self.server.error(str(exc), 400)

        save_preset = web_request.get_str("save_preset", "").strip().lower()
        if save_preset:
            if save_preset not in ("light_on", "light_off"):
                raise self.server.error("save_preset must be light_on or light_off", 400)
            current = await self._rpc(cam, "list")
            snapshot = {
                c["name"]: int(c["value"])
                for c in (current.get("controls") or [])
                if not c.get("readonly") and isinstance(c.get("value"), int)
            }
            presets = _load_presets(preset_path)
            presets[save_preset] = snapshot
            _save_presets(preset_path, presets)

        state = await self._get_camera_state(cam)
        state["applied"] = updates
        if preset:
            state["applied_preset"] = preset
        if save_preset:
            state["saved_preset"] = save_preset
        return state

    async def _handle_list(self, web_request: WebRequest) -> Dict[str, Any]:
        return {
            "cameras": {
                "internal": await self._get_camera_state("internal"),
                "usb": await self._get_camera_state("usb"),
            }
        }

    async def _handle_internal(self, web_request: WebRequest) -> Dict[str, Any]:
        if web_request.get_request_type() == RequestType.POST:
            return await self._apply_camera_controls("internal", web_request)
        return await self._get_camera_state("internal")

    async def _handle_usb(self, web_request: WebRequest) -> Dict[str, Any]:
        if web_request.get_request_type() == RequestType.POST:
            return await self._apply_camera_controls("usb", web_request)
        return await self._get_camera_state("usb")


def load_component(config: ConfigHelper) -> CameraControls:
    return CameraControls(config)
