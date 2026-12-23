#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `ai_detection.py`."""

import asyncio
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/ai_detection.py"


def load_mod():
    pkg = types.ModuleType("mr_ai_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_ai_test.common")

    class RequestType:
        GET = 1
        POST = 2

    common.RequestType = RequestType
    comp = types.ModuleType("mr_ai_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_ai_test"] = pkg
    sys.modules["mr_ai_test.common"] = common
    sys.modules["mr_ai_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_ai_test.components.ai_detection", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ai_mod = load_mod()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeApis:
    def __init__(self):
        self.state = "standby"
        self.calls = []
        self.gcodes = []
        self.offline = False

    async def _send_klippy_request(self, method, args):
        self.calls.append((method, args))
        if self.offline:
            raise RuntimeError("offline")
        if method == "defect_detection/status":
            return {"state": "success", "mqtt_ready": True, "is_detected": False, "config": {"main_enable": True}}
        return {"state": "success", "config": {"main_enable": bool(args.get("main_enable", True))}}

    async def query_objects(self, _objs):
        return {"print_stats": {"state": self.state}}

    async def run_gcode(self, cmd):
        self.gcodes.append(cmd)


class FakeServer:
    error = FakeError

    def __init__(self, apis):
        self.apis = apis
        self.endpoints = {}

    def lookup_component(self, name, default=None):
        return self.apis if name == "klippy_apis" else default

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler


class FakeConfig:
    def __init__(self, server, values):
        self._server = server
        self._values = values

    def get_server(self):
        return self._server

    def get(self, key, default=""):
        return self._values.get(key, default)


class FakeRequest:
    def __init__(self, args=None):
        self.args = dict(args or {})

    def get_str(self, key, default=""):
        return str(self.args.get(key, default))

    def get(self, key, default=None):
        return self.args.get(key, default)


class AiDetectionTest(unittest.TestCase):
    def test_status_config_trigger_and_helixscreen_independence(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext_cfg = os.path.join(tmp, "extended2.cfg")
            defect_json = os.path.join(tmp, "defect_detection.json")
            pid_file = os.path.join(tmp, "lmd.pid")
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\n[components]\ngui: helixscreen\n")
            with open(defect_json, "w", encoding="utf-8") as f:
                json.dump({"main_enable": True, "noodle": {"enable": True}}, f)
            with open(pid_file, "w", encoding="utf-8") as f:
                f.write(str(os.getpid()))

            apis = FakeApis()
            server = FakeServer(apis)
            ai_mod.load_component(FakeConfig(server, {
                "extended_cfg": ext_cfg,
                "defect_json": defect_json,
                "lmd_pid_file": pid_file,
            }))

            st = asyncio.run(server.endpoints["/server/ai_detection/status"](FakeRequest()))
            self.assertTrue(st["available"])
            self.assertTrue(st["lmd_running"])
            self.assertEqual(st["screen_gui"], "helixscreen")
            self.assertTrue(st["screen_independent"])
            self.assertTrue(st["mqtt_ready"])

            apis.offline = True
            st2 = asyncio.run(server.endpoints["/server/ai_detection/status"](FakeRequest()))
            self.assertTrue(st2["config"]["main_enable"])

            apis.offline = False
            cfg_res = asyncio.run(server.endpoints["/server/ai_detection/config"](
                FakeRequest({"main_enable": 1, "noodle_sensitivity": "high"})
            ))
            self.assertEqual(cfg_res["state"], "success")

            asyncio.run(server.endpoints["/server/ai_detection/trigger"](FakeRequest({"type": "noodle"})))
            self.assertEqual(apis.gcodes[-1], "DEFECT_DETECTION_DETECT")

            apis.state = "printing"
            with self.assertRaises(FakeError) as caught:
                asyncio.run(server.endpoints["/server/ai_detection/trigger"](FakeRequest({"type": "bed"})))
            self.assertEqual(caught.exception.status_code, 409)

    def test_pid_alive_proc_comm_fallback_and_ctl_auth_forwarding(self):
        import subprocess
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import threading

        with tempfile.TemporaryDirectory() as tmp:
            proc_root = os.path.join(tmp, "proc")
            os.makedirs(os.path.join(proc_root, "4242"))
            with open(os.path.join(proc_root, "4242", "comm"), "w", encoding="utf-8") as f:
                f.write("lmd\n")
            self.assertTrue(ai_mod._pid_alive(os.path.join(tmp, "missing.pid"), proc_root))
            with open(os.path.join(proc_root, "4242", "comm"), "w", encoding="utf-8") as f:
                f.write("other\n")
            self.assertFalse(ai_mod._pid_alive(os.path.join(tmp, "missing.pid"), proc_root))

            defect_json = os.path.join(tmp, "defect_detection.json")
            with open(defect_json, "w", encoding="utf-8") as f:
                json.dump({"main_enable": False, "wraphead": {"enable": True}}, f)
            ctl = pathlib.Path(__file__).resolve().parents[1] / "root/usr/local/share/firmware-config/bin/ai-detection-ctl"
            self.assertEqual(
                subprocess.check_output([sys.executable, str(ctl), "get", "main_enable"],
                                        env={**os.environ, "U1_DEFECT_JSON": defect_json}, text=True).strip(),
                "disabled",
            )
            self.assertEqual(
                subprocess.check_output([sys.executable, str(ctl), "get", "wraphead"],
                                        env={**os.environ, "U1_DEFECT_JSON": defect_json}, text=True).strip(),
                "enabled",
            )

            seen = {}

            class Handler(BaseHTTPRequestHandler):
                def do_POST(self):
                    length = int(self.headers.get("Content-Length", "0"))
                    seen["auth"] = self.headers.get("Authorization")
                    seen["api_key"] = self.headers.get("X-Api-Key")
                    seen["body"] = json.loads(self.rfile.read(length).decode("utf-8"))
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'{"state":"success"}')

                def log_message(self, *_args):
                    pass

            httpd = HTTPServer(("127.0.0.1", 0), Handler)
            t = threading.Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            try:
                env = {
                    **os.environ,
                    "U1_MOONRAKER_URL": f"http://127.0.0.1:{httpd.server_address[1]}/server/ai_detection/config",
                    "MOONRAKER_AUTH_HEADER": "Bearer secret-jwt",
                    "MOONRAKER_API_KEY": "secret-key",
                }
                res = subprocess.run([sys.executable, str(ctl), "set", "main_enable", "1"],
                                     env=env, capture_output=True, text=True, check=True)
                self.assertNotIn("secret-jwt", res.stdout + res.stderr)
                self.assertNotIn("secret-key", res.stdout + res.stderr)
                self.assertEqual(seen["auth"], "Bearer secret-jwt")
                self.assertEqual(seen["api_key"], "secret-key")
                self.assertEqual(seen["body"], {"main_enable": 1})
            finally:
                httpd.shutdown()
                httpd.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
