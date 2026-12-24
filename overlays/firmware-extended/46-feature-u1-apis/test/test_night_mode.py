#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `night_mode.py`."""

import asyncio
import datetime
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/night_mode.py"


def load_mod():
    pkg = types.ModuleType("mr_nm_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_nm_test.common")

    class RequestType:
        GET = 1
        POST = 2

    common.RequestType = RequestType
    comp = types.ModuleType("mr_nm_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_nm_test"] = pkg
    sys.modules["mr_nm_test.common"] = common
    sys.modules["mr_nm_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_nm_test.components.night_mode", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


nm_mod = load_mod()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeLoop:
    def delay_callback(self, _d, _fn):
        class H:
            def cancel(self):
                pass
        return H()


class FakeApis:
    def __init__(self):
        self.gcodes = []

    async def run_gcode(self, script):
        self.gcodes.append(script)


class FakeServer:
    error = FakeError

    def __init__(self, apis):
        self.loop = FakeLoop()
        self.apis = apis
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


class FakeRequest:
    def __init__(self, args=None):
        self.args = dict(args or {})

    def get(self, key, default=None):
        return self.args.get(key, default)


class NightModeTest(unittest.TestCase):
    def _make_backlight(self, tmp):
        bl = os.path.join(tmp, "backlight")
        os.makedirs(bl)
        with open(os.path.join(bl, "max_brightness"), "w", encoding="utf-8") as f:
            f.write("255")
        with open(os.path.join(bl, "brightness"), "w", encoding="utf-8") as f:
            f.write("200")
        with open(os.path.join(bl, "bl_power"), "w", encoding="utf-8") as f:
            f.write("0")
        return bl

    def test_window_helpers(self):
        self.assertTrue(nm_mod._in_window(23 * 60, 22 * 60, 7 * 60))
        self.assertTrue(nm_mod._in_window(6 * 60 + 59, 22 * 60, 7 * 60))
        self.assertFalse(nm_mod._in_window(7 * 60, 22 * 60, 7 * 60))
        self.assertFalse(nm_mod._in_window(12 * 60, 22 * 60, 7 * 60))
        self.assertTrue(nm_mod._in_window(14 * 60, 13 * 60, 15 * 60))
        self.assertFalse(nm_mod._in_window(15 * 60, 13 * 60, 15 * 60))
        self.assertFalse(nm_mod._in_window(10 * 60, 10 * 60, 10 * 60))

    def test_schedule_backlight_override_and_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "night_mode.json")
            bl = self._make_backlight(tmp)
            clock = [datetime.datetime(2026, 12, 22, 21, 30)]
            apis = FakeApis()
            server = FakeServer(apis)
            nm = nm_mod.NightMode(
                FakeConfig(server, {"store_path": store, "backlight_dir": bl, "poll_interval": 0}),
                now_fn=lambda: clock[0],
            )

            res = asyncio.run(server.endpoints["/server/night_mode/config"](FakeRequest({
                "schedule_enabled": True,
                "start_time": "22:00",
                "end_time": "07:00",
                "backlight_pct": 20,
                "velocity": 160,
            })))
            self.assertTrue(res["schedule_enabled"])
            self.assertFalse(res["active"])
            self.assertTrue(os.path.exists(store))

            # Enter overnight window
            clock[0] = datetime.datetime(2026, 12, 22, 22, 5)
            asyncio.run(nm._poll_once())
            self.assertTrue(nm.active)
            self.assertIn("U1_QUIET_MODE ENABLE=1 VELOCITY=160.0", apis.gcodes[-1])
            self.assertEqual(pathlib.Path(bl, "brightness").read_text(encoding="utf-8"), "51")
            self.assertEqual(pathlib.Path(bl, "bl_power").read_text(encoding="utf-8"), "0")

            # Manual override off inside window
            tog = asyncio.run(server.endpoints["/server/night_mode/toggle"](FakeRequest({"enable": False})))
            self.assertFalse(tog["active"])
            self.assertIs(tog["manual_override"], False)
            self.assertEqual(pathlib.Path(bl, "brightness").read_text(encoding="utf-8"), "200")

            # Boundary transition clears manual override
            clock[0] = datetime.datetime(2026, 12, 23, 7, 1)
            asyncio.run(nm._poll_once())
            self.assertIsNone(nm.manual_override)
            self.assertFalse(nm.active)

            # Zero backlight_pct uses bl_power=1
            asyncio.run(server.endpoints["/server/night_mode/config"](FakeRequest({"backlight_pct": 0})))
            asyncio.run(server.endpoints["/server/night_mode/toggle"](FakeRequest({"enable": True})))
            self.assertEqual(pathlib.Path(bl, "bl_power").read_text(encoding="utf-8"), "1")
            asyncio.run(server.endpoints["/server/night_mode/toggle"](FakeRequest({"enable": False})))
            self.assertEqual(pathlib.Path(bl, "bl_power").read_text(encoding="utf-8"), "0")

            # Validation errors
            for bad in ({"start_time": "25:00"}, {"backlight_pct": 120}, {"velocity": -1}, {"led": 1.5}):
                with self.assertRaises(FakeError) as caught:
                    asyncio.run(server.endpoints["/server/night_mode/config"](FakeRequest(bad)))
                self.assertEqual(caught.exception.status_code, 400)

    def test_motion_limits_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "night_mode.json")
            server = FakeServer(FakeApis())
            nm = nm_mod.NightMode(FakeConfig(server, {"store_path": store, "poll_interval": 0}))
            handler = server.endpoints["/server/night_mode/config"]
            nan, inf = float("nan"), float("inf")
            for key, top in (("velocity", 500), ("accel", 20000), ("z_accel", 500)):
                for bad in (nan, inf, -inf, "nan", "inf", "-inf", 0, -1, top + 1, 10 ** 400):
                    with self.subTest(key=key, bad=str(bad)[:8]), self.assertRaises(FakeError) as caught:
                        asyncio.run(handler(FakeRequest({key: bad})))
                    self.assertEqual(caught.exception.status_code, 400)
                self.assertEqual(asyncio.run(handler(FakeRequest({key: top})))[key], top)
            for key in ("cavity_fan_cap", "led", "backlight_pct"):
                for bad in (nan, inf, -inf):
                    with self.subTest(key=key, bad=bad), self.assertRaises(FakeError):
                        asyncio.run(handler(FakeRequest({key: bad})))
            self.assertEqual(nm.cfg["velocity"], 500)

    def test_stored_motion_limits_fall_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "night_mode.json")
            with open(store, "w", encoding="utf-8") as f:
                json.dump({"velocity": float("nan"), "accel": 10 ** 6, "z_accel": 120}, f)
            nm = nm_mod.NightMode(FakeConfig(FakeServer(FakeApis()), {"store_path": store, "poll_interval": 0}))
            self.assertEqual((nm.cfg["velocity"], nm.cfg["accel"], nm.cfg["z_accel"]), (200.0, 4000.0, 120.0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
