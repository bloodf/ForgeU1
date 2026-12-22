#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `print_preflight.py`."""

import asyncio
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/print_preflight.py"


def load_mod():
    pkg = types.ModuleType("mr_pf_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_pf_test.common")

    class RequestType:
        GET = 1
        POST = 2

    common.RequestType = RequestType
    comp = types.ModuleType("mr_pf_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_pf_test"] = pkg
    sys.modules["mr_pf_test.common"] = common
    sys.modules["mr_pf_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_pf_test.components.print_preflight", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pf_mod = load_mod()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeFM:
    def get_file_metadata(self, filename):
        if filename == "match.gcode":
            return {
                "filament_type": "PLA;PETG",
                "filament_colour": "#FF0000;#00FF00",
                "filament_weight": [12.5, 4.0],
                "nozzle_diameter_list": [0.4, 0.4],
                "layer_count": 50,
            }
        if filename == "mismatch.gcode":
            return {
                "filament_type": "ABS;PLA;PETG",
                "filament_colour": "#0000FF;#00FF00;#FFFFFF",
                "nozzle_diameter_list": [0.4, 0.4, 0.6],
            }
        return {}


class FakeApis:
    def __init__(self):
        self.state = "standby"
        self.last_filename = ""
        self.gcodes = []
        self.started = []

    async def query_objects(self, objs):
        if list(objs.keys()) == ["print_stats"]:
            return {"print_stats": {"state": self.state, "filename": self.last_filename}}
        return {
            "print_task_config": {
                "filament_type": ["PLA", "PETG", "NONE", "PLA"],
                "filament_color_rgba": ["FF0000FF", "00FF00FF", "FFFFFFFF", "000000FF"],
                "filament_exist": [True, True, False, False],
            },
            "filament_detect": {},
            "extruder": {"nozzle_diameter": 0.4},
            "extruder1": {"nozzle_diameter": 0.4},
            "extruder2": {"nozzle_diameter": 0.4},
            "extruder3": {"nozzle_diameter": 0.4},
        }

    async def run_gcode(self, cmd):
        self.gcodes.append(cmd)

    async def start_print(self, filename):
        self.started.append(filename)


class FakeHistory:
    def __init__(self, job=None):
        self.job = job

    async def get_last_job(self):
        return self.job


class FakeServer:
    error = FakeError

    def __init__(self, history=None):
        self.apis = FakeApis()
        self.fm = FakeFM()
        self.history = history
        self.endpoints = {}

    def lookup_component(self, name, default=None):
        if name == "klippy_apis":
            return self.apis
        if name == "file_manager":
            return self.fm
        if name == "history" and self.history is not None:
            return self.history
        return default

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler


class FakeConfig:
    def __init__(self, server, values=None):
        self._server = server
        self._values = dict(values or {})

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


class PrintPreflightTest(unittest.TestCase):
    def test_match_mismatch_and_clean_bed_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            defect_json = os.path.join(tmp, "defect_detection.json")
            with open(defect_json, "w", encoding="utf-8") as f:
                json.dump({"main_enable": True, "clean_bed": {"enable": False}}, f)
            server = FakeServer()
            pf_mod.load_component(FakeConfig(server, {"defect_json": defect_json}))

            ok_res = asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "match.gcode"})))
            self.assertTrue(ok_res["ok"])
            self.assertEqual(ok_res["mismatches"], [])
            self.assertEqual(ok_res["layer_count"], 50)
            self.assertEqual(ok_res["tools"][0]["weight_g"], 12.5)
            self.assertIsNone(ok_res["tools"][2]["actual_type"])
            self.assertIsNone(ok_res["tools"][3]["actual_type"])
            self.assertTrue(ok_res["clean_bed_check"]["ai_master_enabled"])
            self.assertFalse(ok_res["clean_bed_check"]["enabled"])

            bad_res = asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "mismatch.gcode"})))
            self.assertFalse(bad_res["ok"])
            self.assertEqual(len(bad_res["mismatches"]), 4)
            self.assertEqual(bad_res["tools"][2]["actual_type"], None)
            self.assertEqual(bad_res["mismatches"][-1]["field"], "nozzle_diameter")
            self.assertGreaterEqual(len(bad_res["warnings"]), 1)

            with self.assertRaises(FakeError):
                asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "../bad.gcode"})))

    def test_last_job_and_reprint_guards(self):
        history = FakeHistory({"filename": "match.gcode", "status": "completed", "end_time": 1234.0})
        server = FakeServer(history=history)
        pf_mod.load_component(FakeConfig(server))

        last = asyncio.run(server.endpoints["/server/print_preflight/last_job"](FakeRequest()))
        self.assertTrue(last["available"])
        self.assertEqual(last["filename"], "match.gcode")
        self.assertTrue(last["preflight"]["ok"])

        rep = asyncio.run(server.endpoints["/server/print_preflight/reprint"](
            FakeRequest({"run_bed_check": True})
        ))
        self.assertTrue(rep["started"])
        self.assertTrue(rep["bed_check_triggered"])
        self.assertEqual(server.apis.gcodes, ["DEFECT_DETECTION_DETECT_BED"])
        self.assertEqual(server.apis.started, ["match.gcode"])

        with self.assertRaises(FakeError) as caught:
            asyncio.run(server.endpoints["/server/print_preflight/reprint"](
                FakeRequest({"filename": "mismatch.gcode"})
            ))
        self.assertEqual(caught.exception.status_code, 409)

        forced = asyncio.run(server.endpoints["/server/print_preflight/reprint"](
            FakeRequest({"filename": "mismatch.gcode", "force": True})
        ))
        self.assertTrue(forced["started"])
        self.assertTrue(forced["forced"])

        server.apis.state = "printing"
        with self.assertRaises(FakeError) as busy:
            asyncio.run(server.endpoints["/server/print_preflight/reprint"](FakeRequest()))
        self.assertEqual(busy.exception.status_code, 409)

        # Fallback to print_stats when history is empty
        server.apis.state = "standby"
        server.apis.last_filename = "match.gcode"
        history.job = None
        last_fb = asyncio.run(server.endpoints["/server/print_preflight/last_job"](FakeRequest()))
        self.assertTrue(last_fb["available"])
        self.assertEqual(last_fb["filename"], "match.gcode")


if __name__ == "__main__":
    unittest.main(verbosity=2)
