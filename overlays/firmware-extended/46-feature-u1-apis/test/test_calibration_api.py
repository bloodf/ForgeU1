#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `calibration_api.py`."""

import asyncio
import base64
import importlib.util
import os
import pathlib
import sys
import tempfile
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/calibration_api.py"


def load_mod():
    pkg = types.ModuleType("mr_cal_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_cal_test.common")

    class RequestType:
        GET = 1

    common.RequestType = RequestType
    comp = types.ModuleType("mr_cal_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_cal_test"] = pkg
    sys.modules["mr_cal_test.common"] = common
    sys.modules["mr_cal_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_cal_test.components.calibration_api", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cal_mod = load_mod()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeApis:
    async def query_objects(self, _objs):
        return {
            "save_variables": {"variables": {"smart_flow_valid_e0": 1, "smart_flow_sig_e0": "PLA:abc"}},
            "flow_calibrator": {"current_k": {"extruder": 0.042}},
            "configfile": {"settings": {"input_shaper": {
                "shaper_type_x": "mzv", "shaper_freq_x": 52.0,
                "shaper_type_y": "ei", "shaper_freq_y": 41.2,
            }}},
            "phase_stepping_calibrate": {"state": "idle", "error": "", "auto_enable": True, "calibration_valid": True},
        }


class FakeServer:
    error = FakeError

    def __init__(self):
        self.apis = FakeApis()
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


class CalibrationApiTest(unittest.TestCase):
    def test_summary_and_artifacts_and_traversal_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            art_dir = os.path.join(tmp, "artifacts")
            ext_dir = os.path.join(tmp, "ext")
            os.makedirs(art_dir)
            os.makedirs(ext_dir)
            png_bytes = b"\x89PNG\r\n\x1a\nfake"
            with open(os.path.join(art_dir, "calibration_data_x_test.png"), "wb") as f:
                f.write(png_bytes)
            with open(os.path.join(art_dir, "shaper_type_x_test.csv"), "w", encoding="utf-8") as f:
                f.write("shaper_type,freq\nmzv,52.0\n")
            with open(os.path.join(art_dir, "ignored_secret.txt"), "w", encoding="utf-8") as f:
                f.write("nope")
            with open(os.path.join(ext_dir, "shaper_graphs.cfg"), "w", encoding="utf-8") as f:
                f.write("[resonance_tester]\ndebug: 1\n")

            server = FakeServer()
            cal_mod.load_component(FakeConfig(server, {
                "artifact_dirs": art_dir,
                "klipper_extended_dir": ext_dir,
            }))

            summary = asyncio.run(server.endpoints["/server/calibration/summary"](FakeRequest()))
            self.assertTrue(summary["smart_flow"]["lanes"]["e0"]["valid"])
            self.assertEqual(summary["smart_flow"]["current_k"]["extruder"], 0.042)
            self.assertEqual(summary["input_shaper"]["shaper_type_x"], "mzv")
            self.assertTrue(summary["input_shaper"]["graphs_enabled"])
            names = [a["name"] for a in summary["input_shaper"]["artifacts"]]
            self.assertEqual(sorted(names), ["calibration_data_x_test.png", "shaper_type_x_test.csv"])
            self.assertTrue(summary["phase_stepping"]["calibration_valid"])

            art = asyncio.run(server.endpoints["/server/calibration/artifact"](
                FakeRequest({"name": "calibration_data_x_test.png"})
            ))
            self.assertEqual(base64.b64decode(art["data_base64"]), png_bytes)

            csv_art = asyncio.run(server.endpoints["/server/calibration/artifact"](
                FakeRequest({"name": "shaper_type_x_test.csv", "format": "text"})
            ))
            self.assertIn("mzv,52.0", csv_art["content"])

            for bad in ("../etc/passwd", "ignored_secret.txt", "a/b.png", "random_screenshot.png"):
                with self.assertRaises(FakeError):
                    asyncio.run(server.endpoints["/server/calibration/artifact"](FakeRequest({"name": bad})))

    def test_flow_config_json_fallback_and_prefix_rejection(self):
        import json

        class NoFlowApis:
            async def query_objects(self, _objs):
                return {
                    "save_variables": {"variables": {}},
                    "extruder": {"pressure_advance": 0.031},
                    "extruder1": {"pressure_advance": 0.044},
                    "configfile": {"settings": {"input_shaper": {}}},
                    "phase_stepping_calibrate": {},
                }

        with tempfile.TemporaryDirectory() as tmp:
            art_dir = os.path.join(tmp, "artifacts")
            os.makedirs(art_dir)
            with open(os.path.join(art_dir, "private_photo.png"), "wb") as f:
                f.write(b"\x89PNG")
            flow_json = os.path.join(tmp, "flow_calibrator.json")
            with open(flow_json, "w", encoding="utf-8") as f:
                json.dump({"factor": {"extruder": 0.051, "extruder1": 0.062}}, f)

            server = FakeServer()
            server.apis = NoFlowApis()
            cal_mod.load_component(FakeConfig(server, {
                "artifact_dirs": art_dir,
                "flow_config_path": flow_json,
            }))

            summary = asyncio.run(server.endpoints["/server/calibration/summary"](FakeRequest()))
            self.assertEqual(summary["smart_flow"]["current_k"], {"extruder": 0.051, "extruder1": 0.062})
            with self.assertRaises(FakeError) as caught:
                asyncio.run(server.endpoints["/server/calibration/artifact"](FakeRequest({"name": "private_photo.png"})))
            self.assertEqual(caught.exception.status_code, 404)

            os.unlink(flow_json)
            summary2 = asyncio.run(server.endpoints["/server/calibration/summary"](FakeRequest()))
            self.assertEqual(summary2["smart_flow"]["current_k"], {"extruder": 0.031, "extruder1": 0.044})


if __name__ == "__main__":
    unittest.main(verbosity=2)
