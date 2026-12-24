#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `u1_health.py`."""

import asyncio
import importlib.util
import os
import pathlib
import sys
import tempfile
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/u1_health.py"


def load_mod():
    pkg = types.ModuleType("mr_hlth_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_hlth_test.common")

    class RequestType:
        GET = 1

    common.RequestType = RequestType
    comp = types.ModuleType("mr_hlth_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_hlth_test"] = pkg
    sys.modules["mr_hlth_test.common"] = common
    sys.modules["mr_hlth_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_hlth_test.components.u1_health", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


health_mod = load_mod()


class FakeLoop:
    def delay_callback(self, _d, _fn):
        class H:
            def cancel(self):
                pass
        return H()


class FakeApis:
    async def query_objects(self, _objs):
        return {
            "temperature_sensor Mainboard": {"temperature": 42.3},
            "temperature_sensor cavity": {"temperature": 31.8},
            "tmc2240 stepper_x": {"temperature": 55.1},
            "u1_toolchange_stats": {"total_switches": 120, "total_park_errors": 2, "tools": {}},
        }


class FakeServer:
    def __init__(self):
        self.loop = FakeLoop()
        self.apis = FakeApis()
        self.endpoints = {}
        self.events = []

    def get_event_loop(self):
        return self.loop

    def lookup_component(self, name, default=None):
        return self.apis if name == "klippy_apis" else default

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler

    def register_notification(self, _name, _notify_name=None):
        pass

    def register_event_handler(self, _name, _cb):
        pass

    def send_event(self, name, payload):
        self.events.append((name, payload))


class FakeConfig:
    def __init__(self, server, values):
        self._server = server
        self._values = values

    def get_server(self):
        return self._server

    def get(self, key, default=""):
        return self._values.get(key, default)

    def getfloat(self, key, default=0.0):
        return float(self._values.get(key, default))


class U1HealthTest(unittest.TestCase):
    def test_collect_and_alert_dedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            mmc = os.path.join(tmp, "mmc0:0001")
            cg = os.path.join(tmp, "ext", "octoeverywhere")
            ext = os.path.join(tmp, "modules")
            os.makedirs(mmc)
            os.makedirs(cg)
            os.makedirs(ext)
            with open(os.path.join(mmc, "pre_eol_info"), "w", encoding="utf-8") as f:
                f.write("0x02\n")
            with open(os.path.join(mmc, "life_time"), "w", encoding="utf-8") as f:
                f.write("0x02 0x03\n")
            meminfo = os.path.join(tmp, "meminfo")
            with open(meminfo, "w", encoding="utf-8") as f:
                f.write("MemTotal: 1024000 kB\nMemAvailable: 512000 kB\nSwapTotal: 256000 kB\nSwapFree: 128000 kB\n")
            with open(os.path.join(cg, "memory.current"), "w", encoding="utf-8") as f:
                f.write("10000000\n")
            with open(os.path.join(cg, "memory.peak"), "w", encoding="utf-8") as f:
                f.write("20000000\n")
            with open(os.path.join(cg, "memory.max"), "w", encoding="utf-8") as f:
                f.write("134217728\n")
            with open(os.path.join(cg, "memory.events"), "w", encoding="utf-8") as f:
                f.write("oom_kill 1\n")
            temp = os.path.join(tmp, "cpu_temp")
            with open(temp, "w", encoding="utf-8") as f:
                f.write("82500\n")
            os.symlink("layer-2.2.0-w7", os.path.join(ext, "active"))
            os.symlink("layer-2.2.0-w6", os.path.join(ext, "previous"))
            with open(os.path.join(ext, ".boot-pending"), "w", encoding="utf-8") as f:
                f.write("1")

            server = FakeServer()
            comp = health_mod.load_component(FakeConfig(server, {
                "mmc_glob": os.path.join(tmp, "mmc0:*"),
                "meminfo_path": meminfo,
                "cgroup_ext_dir": os.path.join(tmp, "ext"),
                "cpu_temp_path": temp,
                "extended_dir": ext,
                "poll_interval": 0,
            }))
            res = asyncio.run(server.endpoints["/server/u1_health"](None))
            self.assertEqual(res["emmc"]["pre_eol_label"], "warning")
            self.assertEqual(res["emmc"]["life_time_a_pct"], "10%")
            self.assertEqual(res["memory"]["cgroups"]["octoeverywhere"]["oom_kills"], 1)
            self.assertEqual(res["thermal"]["cpu_c"], 82.5)
            self.assertEqual(res["thermal"]["mainboard_c"], 42.3)
            self.assertEqual(res["thermal"]["cavity_c"], 31.8)
            self.assertEqual(res["thermal"]["tmc2240"]["stepper_x"], 55.1)
            self.assertEqual(res["modular_layer"]["active"], "2.2.0-w7")
            self.assertTrue(res["modular_layer"]["pending_confirmation"])
            self.assertEqual(res["toolchanger"]["total_park_errors"], 2)

            asyncio.run(comp._poll_once())
            asyncio.run(comp._poll_once())
            self.assertEqual(len(server.events), 1)
            self.assertEqual(server.events[0][0], "u1_health:alert")


if __name__ == "__main__":
    unittest.main(verbosity=2)
