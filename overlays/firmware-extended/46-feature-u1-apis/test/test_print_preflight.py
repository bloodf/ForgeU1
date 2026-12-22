#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `print_preflight.py`."""

import asyncio
import importlib.util
import pathlib
import sys
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/print_preflight.py"


def load_mod():
    pkg = types.ModuleType("mr_pf_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_pf_test.common")

    class RequestType:
        GET = 1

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
                "extruder_colors": ["#FF0000", "#00FF00"],
                "nozzle_diameter": 0.4,
                "layer_count": 50,
            }
        if filename == "mismatch.gcode":
            return {
                "filament_type": "ABS;PLA",
                "extruder_colors": ["#0000FF", "#00FF00"],
                "nozzle_diameter": 0.4,
            }
        return {}


class FakeApis:
    async def query_objects(self, _objs):
        return {
            "print_task_config": {
                "filament_type": ["PLA", "PETG", "", ""],
                "filament_color_rgba": ["FF0000FF", "00FF00FF", "", ""],
                "extruder_nozzle_diameter": [0.4, 0.4, 0.4, 0.4],
            },
            "filament_detect": {},
        }


class FakeServer:
    error = FakeError

    def __init__(self):
        self.apis = FakeApis()
        self.fm = FakeFM()
        self.endpoints = {}

    def lookup_component(self, name, default=None):
        if name == "klippy_apis":
            return self.apis
        if name == "file_manager":
            return self.fm
        return default

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler


class FakeConfig:
    def __init__(self, server):
        self._server = server

    def get_server(self):
        return self._server


class FakeRequest:
    def __init__(self, args=None):
        self.args = dict(args or {})

    def get_str(self, key, default=""):
        return str(self.args.get(key, default))


class PrintPreflightTest(unittest.TestCase):
    def test_match_and_mismatch(self):
        server = FakeServer()
        pf_mod.load_component(FakeConfig(server))

        ok_res = asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "match.gcode"})))
        self.assertTrue(ok_res["ok"])
        self.assertEqual(ok_res["mismatches"], [])
        self.assertEqual(ok_res["layer_count"], 50)

        bad_res = asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "mismatch.gcode"})))
        self.assertFalse(bad_res["ok"])
        self.assertGreaterEqual(len(bad_res["mismatches"]), 1)
        self.assertGreaterEqual(len(bad_res["warnings"]), 1)

        with self.assertRaises(FakeError):
            asyncio.run(server.endpoints["/server/print_preflight"](FakeRequest({"filename": "../bad.gcode"})))


if __name__ == "__main__":
    unittest.main(verbosity=2)
