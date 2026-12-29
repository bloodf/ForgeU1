#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `camera_controls.py`, `14-internal-camera.sh`, and `15-usb-camera.sh`."""

import asyncio
import importlib.util
import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
import types
import unittest

OVERLAY = pathlib.Path(__file__).resolve().parents[1]
MOD_PATH = OVERLAY / "root/home/lava/moonraker/moonraker/components/camera_controls.py"
HOOK_PATH = OVERLAY / "root/etc/hooks/moonraker.d/15-usb-camera.sh"
INTERNAL_HOOK_PATH = OVERLAY / "root/etc/hooks/moonraker.d/14-internal-camera.sh"


def load_camera_controls():
    pkg = types.ModuleType("moonraker_cam_test")
    pkg.__path__ = []
    common = types.ModuleType("moonraker_cam_test.common")

    class RequestType:
        GET = 1
        POST = 2

    common.RequestType = RequestType
    comp_pkg = types.ModuleType("moonraker_cam_test.components")
    comp_pkg.__path__ = [str(MOD_PATH.parent)]
    sys.modules["moonraker_cam_test"] = pkg
    sys.modules["moonraker_cam_test.common"] = common
    sys.modules["moonraker_cam_test.components"] = comp_pkg
    spec = importlib.util.spec_from_file_location("moonraker_cam_test.components.camera_controls", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cam_mod = load_camera_controls()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeRequest:
    def __init__(self, method="GET", args=None):
        self.method = method
        self.args = dict(args or {})

    def get_request_type(self):
        return self.method

    def get_str(self, key, default=""):
        return str(self.args.get(key, default))

    def get(self, key, default=None):
        return self.args.get(key, default)


class FakeServer:
    error = FakeError

    def __init__(self):
        self.endpoints = {}

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler


class FakeConfig:
    def __init__(self, server, values):
        self._server = server
        self._values = values

    def get_server(self):
        return self._server

    def get(self, key, default=None):
        return self._values.get(key, default)


class FakeV4L2Server:
    def __init__(self, sock_path):
        self.sock_path = sock_path
        self.state = {
            "exposure_absolute": 150,
            "gain": 12,
            "brightness": 0,
            "contrast": 32,
            "white_balance_temperature": 4500,
            "horizontal_flip": 0,
            "vertical_flip": 0,
        }
        self._stop = False
        self._sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._sock.bind(sock_path)
        self._sock.listen(4)
        self._sock.settimeout(0.2)
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def _controls(self):
        return [
            {"name": k, "type": "int", "min": 0, "max": 10000, "value": v, "readonly": False}
            for k, v in self.state.items()
        ]

    def _serve(self):
        while not self._stop:
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                data = conn.recv(65536)
                if not data:
                    continue
                req = json.loads(data.decode("utf-8").strip())
                method = req["method"]
                params = req.get("params") or {}
                if method == "list":
                    res = {"controls": self._controls()}
                elif method == "set":
                    for k, v in params["controls"].items():
                        self.state[k] = int(v)
                    res = {"applied": params["controls"]}
                elif method == "reset":
                    self.state["exposure_absolute"] = 100
                    self.state["gain"] = 8
                    res = {"succeeded": list(self.state.keys())}
                else:
                    conn.sendall(json.dumps({"jsonrpc": "2.0", "id": 1, "error": {"message": "unknown"}}).encode() + b"\n")
                    continue
                conn.sendall(json.dumps({"jsonrpc": "2.0", "id": 1, "result": res}).encode() + b"\n")

    def close(self):
        self._stop = True
        self._sock.close()
        self._thread.join(timeout=2)


class CameraControlsTest(unittest.TestCase):
    def test_controls_presets_and_missing_socket(self):
        with tempfile.TemporaryDirectory() as tmp:
            sock_path = os.path.join(tmp, "mipi.sock")
            fake = FakeV4L2Server(sock_path)
            self.addCleanup(fake.close)
            server = FakeServer()
            cfg = FakeConfig(server, {
                "internal_sock": sock_path,
                "internal_presets": os.path.join(tmp, "internal_presets.json"),
                "usb_sock": os.path.join(tmp, "missing_usb.sock"),
                "usb_presets": os.path.join(tmp, "usb_presets.json"),
            })
            cam_mod.load_component(cfg)

            st = asyncio.run(server.endpoints["/server/camera_controls/internal"](FakeRequest(cam_mod.RequestType.GET)))
            self.assertTrue(st["available"])
            self.assertEqual(st["exposure"], 150)
            self.assertEqual(st["flip"], {"horizontal": False, "vertical": False})

            updated = asyncio.run(server.endpoints["/server/camera_controls/internal"](FakeRequest(cam_mod.RequestType.POST, {
                "exposure": 250,
                "gain": 20,
                "flip": {"horizontal": True},
                "save_preset": "light_on",
            })))
            self.assertEqual(updated["exposure"], 250)
            self.assertEqual(updated["gain"], 20)
            self.assertTrue(updated["flip"]["horizontal"])
            self.assertEqual(updated["presets"], ["light_on"])

            asyncio.run(server.endpoints["/server/camera_controls/internal"](FakeRequest(cam_mod.RequestType.POST, {"preset": "default"})))
            self.assertEqual(fake.state["exposure_absolute"], 100)

            restored = asyncio.run(server.endpoints["/server/camera_controls/internal"](FakeRequest(cam_mod.RequestType.POST, {"preset": "light_on"})))
            self.assertEqual(restored["exposure"], 250)

            usb = asyncio.run(server.endpoints["/server/camera_controls/usb"](FakeRequest(cam_mod.RequestType.GET)))
            self.assertFalse(usb["available"])
            with self.assertRaises(FakeError) as caught:
                asyncio.run(server.endpoints["/server/camera_controls/usb"](FakeRequest(cam_mod.RequestType.POST, {"gain": 5})))
            self.assertEqual(caught.exception.status_code, 503)

    def test_usb_camera_hook_modes(self):
        ext_cfg_py = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"
        with tempfile.TemporaryDirectory() as tmp:
            ext_cfg = os.path.join(tmp, "extended2.cfg")
            mr_cfg = os.path.join(tmp, "03_usb_camera.cfg")
            env = {
                **os.environ,
                "U1_EXTENDED_CFG": ext_cfg,
                "U1_USB_CAMERA_CFG": mr_cfg,
                "U1_HOOK_TMP_DIR": os.path.join(tmp, "staging"),
                "U1_EXTENDED_CONFIG_BIN": str(ext_cfg_py),
            }
            # Legacy migration: old [webcam usb_h264] / [webcam usb_mjpeg] collapses to
            # single [webcam usb] and persists usb_stream_mode in extended2.cfg.
            for legacy_cfg, expected_mode, expected_url in (
                ("[webcam usb_h264]\nenabled: true\nstream_url: /webcam2/player\n\n[webcam usb]\nenabled: true\n",
                 "h264", "/webcam2/player"),
                ("[webcam usb_mjpeg]\nenabled: true\nservice: mjpegstreamer-adaptive\nstream_url: /webcam2/stream.mjpg\n",
                 "mjpeg", "/webcam2/stream.mjpg"),
            ):
                with open(ext_cfg, "w", encoding="utf-8") as f:
                    f.write("[camera]\nusb: paxx12\n")
                with open(mr_cfg, "w", encoding="utf-8") as f:
                    f.write(legacy_cfg)
                r = subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_PATH}"'], env=env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                with open(mr_cfg, encoding="utf-8") as f:
                    content = f.read()
                self.assertEqual(content.count("[webcam "), 1)
                self.assertIn("[webcam usb]", content)
                self.assertIn(expected_url, content)
                with open(ext_cfg, encoding="utf-8") as f:
                    self.assertIn(f"usb_stream_mode: {expected_mode}", f.read())

            for mode, expected in (
                ("webrtc", "/webcam2/webrtc"),
                ("h264", "/webcam2/player"),
                ("mjpeg", "/webcam2/stream.mjpg"),
            ):
                with open(ext_cfg, "w", encoding="utf-8") as f:
                    f.write(f"[camera]\nusb: paxx12\nusb_stream_mode: {mode}\n")
                r = subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_PATH}"'], env=env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                with open(mr_cfg, encoding="utf-8") as f:
                    content = f.read()
                self.assertEqual(content.count("[webcam "), 1)
                self.assertIn("[webcam usb]", content)
                self.assertNotIn("[webcam usb_h264]", content)
                self.assertNotIn("[webcam usb_mjpeg]", content)
                self.assertIn(expected, content)
                self.assertIn("/webcam2/", content)
                self.assertNotIn(" /webcam/", content)

            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\nusb: none\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_PATH}"'], env=env, check=True)
            with open(mr_cfg, encoding="utf-8") as f:
                self.assertNotIn("[webcam ", f.read())

            # Unmanaged file is backed up once to .bak; managed runs never overwrite .bak.
            bak_cfg = mr_cfg + ".bak"
            if os.path.exists(bak_cfg):
                os.unlink(bak_cfg)
            user_text = "[webcam custom_usb]\nenabled: true\nstream_url: /webcam2/custom\n"
            with open(mr_cfg, "w", encoding="utf-8") as f:
                f.write(user_text)
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\nusb: paxx12\nusb_stream_mode: webrtc\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_PATH}"'], env=env, check=True)
            with open(bak_cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), user_text)
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\nusb: paxx12\nusb_stream_mode: h264\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_PATH}"'], env=env, check=True)
            with open(bak_cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), user_text)

    def test_internal_camera_hook_modes_and_legacy_migration(self):
        ext_cfg_py = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"
        with tempfile.TemporaryDirectory() as tmp:
            ext_cfg = os.path.join(tmp, "extended2.cfg")
            mr_cfg = os.path.join(tmp, "02_internal_camera.cfg")
            env = {
                **os.environ,
                "U1_EXTENDED_CFG": ext_cfg,
                "U1_INTERNAL_CAMERA_CFG": mr_cfg,
                "U1_HOOK_TMP_DIR": os.path.join(tmp, "staging"),
                "U1_EXTENDED_CONFIG_BIN": str(ext_cfg_py),
            }
            # Legacy migration: old [webcam h264] + [webcam case] collapses to single [webcam case]
            # and persists internal_stream_mode: h264 in extended2.cfg.
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\n")
            with open(mr_cfg, "w", encoding="utf-8") as f:
                f.write("[webcam h264]\nenabled: true\nstream_url: /webcam/player\n\n[webcam case]\nenabled: true\n")
            r = subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(mr_cfg, encoding="utf-8") as f:
                content = f.read()
            self.assertEqual(content.count("[webcam "), 1)
            self.assertIn("[webcam case]", content)
            self.assertIn("/webcam/player", content)
            with open(ext_cfg, encoding="utf-8") as f:
                self.assertIn("internal_stream_mode: h264", f.read())

            for mode, expected in (
                ("webrtc", "/webcam/webrtc"),
                ("h264", "/webcam/player"),
                ("mjpeg", "/webcam/stream.mjpg"),
            ):
                with open(ext_cfg, "w", encoding="utf-8") as f:
                    f.write(f"[camera]\ninternal: paxx12\ninternal_stream_mode: {mode}\n")
                r = subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                with open(mr_cfg, encoding="utf-8") as f:
                    content = f.read()
                self.assertEqual(content.count("[webcam "), 1)
                self.assertIn("[webcam case]", content)
                self.assertIn(expected, content)

            # internal: none clears [webcam ...] sections.
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: none\ninternal_stream_mode: webrtc\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, check=True)
            with open(mr_cfg, encoding="utf-8") as f:
                self.assertNotIn("[webcam ", f.read())

            # internal: snapmaker clears [webcam ...] sections so switching from
            # paxx12 to snapmaker does not leave a dead webcam entry.
            with open(mr_cfg, "w", encoding="utf-8") as f:
                f.write("[webcam case]\nenabled: true\nstream_url: /webcam/webrtc\n")
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: snapmaker\ninternal_stream_mode: webrtc\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, check=True)
            with open(mr_cfg, encoding="utf-8") as f:
                content = f.read()
            self.assertNotIn("[webcam ", content)
            self.assertIn("internal: snapmaker", content)

            # Unmanaged file is backed up once to .bak; managed runs never overwrite .bak.
            bak_cfg = mr_cfg + ".bak"
            if os.path.exists(bak_cfg):
                os.unlink(bak_cfg)
            user_text = "[webcam custom_internal]\nenabled: true\nstream_url: /webcam/custom\n"
            with open(mr_cfg, "w", encoding="utf-8") as f:
                f.write(user_text)
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\ninternal_stream_mode: webrtc\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, check=True)
            with open(bak_cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), user_text)
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\ninternal_stream_mode: h264\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{INTERNAL_HOOK_PATH}"'], env=env, check=True)
            with open(bak_cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), user_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
