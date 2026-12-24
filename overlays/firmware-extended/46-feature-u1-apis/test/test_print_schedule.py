#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `print_schedule.py`."""

import asyncio
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import time
import types
import unittest

MOD_PATH = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/moonraker/moonraker/components/print_schedule.py"


def load_mod():
    pkg = types.ModuleType("mr_ps_test")
    pkg.__path__ = []
    common = types.ModuleType("mr_ps_test.common")

    class RequestType:
        GET = 1
        POST = 2

    common.RequestType = RequestType
    comp = types.ModuleType("mr_ps_test.components")
    comp.__path__ = [str(MOD_PATH.parent)]
    sys.modules["mr_ps_test"] = pkg
    sys.modules["mr_ps_test.common"] = common
    sys.modules["mr_ps_test.components"] = comp
    spec = importlib.util.spec_from_file_location("mr_ps_test.components.print_schedule", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ps_mod = load_mod()


class FakeError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code


class FakeHandle:
    def __init__(self, delay, fn):
        self.delay = delay
        self.fn = fn
        self.cancelled = False

    def cancel(self):
        self.cancelled = True


class FakeEventLoop:
    def __init__(self):
        self.handles = []

    def delay_callback(self, delay, fn):
        h = FakeHandle(delay, fn)
        self.handles.append(h)
        return h


class FakeKlippyApis:
    def __init__(self, state="standby"):
        self.state = state
        self.gcodes = []
        self.started = []

    async def query_objects(self, _objects):
        return {"print_stats": {"state": self.state}}

    async def run_gcode(self, script):
        self.gcodes.append(script)

    async def start_print(self, filename):
        self.started.append(filename)


class FakeServer:
    error = FakeError

    def __init__(self, loop, apis):
        self.loop = loop
        self.apis = apis
        self.endpoints = {}
        self.events = []

    def get_event_loop(self):
        return self.loop

    def lookup_component(self, name, default=None):
        return self.apis if name == "klippy_apis" else default

    def register_endpoint(self, path, method, handler):
        self.endpoints[path] = handler

    def register_notification(self, name, notify_name=None):
        pass

    def register_event_handler(self, name, cb):
        pass

    def send_event(self, name, payload):
        self.events.append((name, payload))


class FakeConfig:
    def __init__(self, server, store_path):
        self._server = server
        self._store = store_path

    def get_server(self):
        return self._server

    def get(self, key, default=None):
        return self._store if key == "store_path" else default


class FakeRequest:
    def __init__(self, args=None):
        self.args = dict(args or {})

    def get_str(self, key, default=""):
        return str(self.args.get(key, default))

    def get(self, key, default=None):
        return self.args.get(key, default)


class PrintScheduleTest(unittest.TestCase):
    def test_set_persist_reload_and_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "print_schedule.json")
            loop = FakeEventLoop()
            apis = FakeKlippyApis()
            server = FakeServer(loop, apis)
            sched = ps_mod.load_component(FakeConfig(server, store))

            start_at = time.time() + 1800
            res = asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "benchy.gcode",
                "start_at": start_at,
                "preheat_lead_s": 300,
                "preheat_bed_temp": 90,
                "preheat_chamber_temp": 45,
                "extruder_map": [0, 1, 2, 3],
                "preferences": {"bed_leveling": True},
            })))
            self.assertTrue(res["scheduled"])
            self.assertEqual(res["filename"], "benchy.gcode")
            self.assertTrue(os.path.exists(store))
            self.assertEqual(len(loop.handles), 1)

            # Simulate restart reload
            loop2 = FakeEventLoop()
            server2 = FakeServer(loop2, apis)
            sched2 = ps_mod.load_component(FakeConfig(server2, store))
            self.assertEqual(sched2.job["filename"], "benchy.gcode")
            asyncio.run(sched2._handle_klippy_ready())
            self.assertEqual(len(loop2.handles), 1)

            asyncio.run(sched2._run_preheat())
            self.assertIn("M140 S90.0", apis.gcodes[0])
            self.assertIn("M141 S45.0", apis.gcodes[0])

            asyncio.run(sched2._run_start())
            self.assertEqual(apis.started, ["benchy.gcode"])
            self.assertIn("SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=0 MAP_EXTRUDER=0", apis.gcodes[1])
            self.assertIn("SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=3 MAP_EXTRUDER=3", apis.gcodes[1])
            self.assertIn("SET_PRINT_PREFERENCES BED_LEVEL=1", apis.gcodes[1])
            self.assertNotIn("SET_PRINT_TASK_CONFIG", apis.gcodes[1])
            self.assertFalse(os.path.exists(store))
            self.assertEqual(sched2._state, "started")

            # Busy protection
            apis.state = "printing"
            asyncio.run(server2.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "second.gcode", "start_at": time.time() + 120,
            })))
            asyncio.run(sched2._run_start())
            self.assertEqual(sched2._state, "printer_busy")
            self.assertEqual(apis.started, ["benchy.gcode"])

            # Cancel clears persisted file
            asyncio.run(server2.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "third.gcode", "start_at": time.time() + 120,
            })))
            cres = asyncio.run(server2.endpoints["/server/print_schedule/cancel"](FakeRequest()))
            self.assertFalse(cres["scheduled"])
            self.assertEqual(cres["state"], "cancelled")
            self.assertFalse(os.path.exists(store))

    def test_overdue_and_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "print_schedule.json")
            with open(store, "w", encoding="utf-8") as f:
                json.dump({"filename": "old.gcode", "start_at": time.time() - 600}, f)
            loop = FakeEventLoop()
            apis = FakeKlippyApis()
            server = FakeServer(loop, apis)
            sched = ps_mod.load_component(FakeConfig(server, store))
            asyncio.run(sched._handle_klippy_ready())
            self.assertEqual(sched._state, "missed_schedule_window")
            self.assertIsNone(sched.job)

            with self.assertRaises(FakeError):
                asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                    "filename": "../evil.gcode", "start_at": time.time() + 60,
                })))
            with self.assertRaises(FakeError):
                asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                    "filename": "a.gcode", "start_at": time.time() - 10,
                })))
            for bad_ts in (float("nan"), float("inf"), "nan", "inf"):
                with self.assertRaises(FakeError):
                    asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                        "filename": "a.gcode", "start_at": bad_ts,
                    })))

    def test_preheat_backoff_and_replace_restores_idle_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "print_schedule.json")
            loop = FakeEventLoop()
            apis = FakeKlippyApis()
            apis.state = "printing"
            server = FakeServer(loop, apis)
            sched = ps_mod.load_component(FakeConfig(server, store))

            now = time.time()
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "job1.gcode",
                "start_at": now + 180,
                "preheat_lead_s": 300,
                "preheat_bed_temp": 60,
            })))
            # Simulate tick while printer is busy: next timer must back off (~60s), not 0.1s.
            loop.handles.clear()
            asyncio.run(sched._tick())
            self.assertEqual(len(loop.handles), 1)
            self.assertGreaterEqual(loop.handles[0].delay, 50.0)
            self.assertIn("Skipped preheat", sched._last_error)

            # Failed gcode run also backs off instead of spinning at 10 Hz.
            apis.state = "standby"
            orig_run_gcode = apis.run_gcode

            async def fail_gcode(script):
                raise RuntimeError("heater fault")

            apis.run_gcode = fail_gcode
            sched._preheat_next_try = 0.0
            loop.handles.clear()
            asyncio.run(sched._tick())
            self.assertEqual(len(loop.handles), 1)
            self.assertGreaterEqual(loop.handles[0].delay, 50.0)
            self.assertIn("Preheat failed", sched._last_error)

            # Replacing a preheating job restores its orig_idle_timeout.
            apis.run_gcode = orig_run_gcode
            sched.job["orig_idle_timeout"] = 450.0
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "job2.gcode",
                "start_at": time.time() + 300,
            })))
            self.assertTrue(any("SET_IDLE_TIMEOUT TIMEOUT=450" in g for g in apis.gcodes))

    def test_preheat_heaters_stopped_on_cancel_overdue_busy_and_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "print_schedule.json")
            loop = FakeEventLoop()
            apis = FakeKlippyApis()
            server = FakeServer(loop, apis)
            sched = ps_mod.load_component(FakeConfig(server, store))

            # 1. Cancel after preheat stops both heaters before restoring idle_timeout.
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "cancel_me.gcode",
                "start_at": time.time() + 600,
                "preheat_lead_s": 600,
                "preheat_bed_temp": 85,
                "preheat_chamber_temp": 50,
            })))
            asyncio.run(sched._run_preheat())
            apis.gcodes.clear()
            asyncio.run(server.endpoints["/server/print_schedule/cancel"](FakeRequest()))
            self.assertEqual(apis.gcodes[0], "M140 S0\nM141 S0")
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[1])

            # 2. Replacing a preheating job stops only enabled heaters (> 0) before idle_timeout.
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "replace_me.gcode",
                "start_at": time.time() + 600,
                "preheat_lead_s": 600,
                "preheat_bed_temp": 70,
                "preheat_chamber_temp": 0,
            })))
            asyncio.run(sched._run_preheat())
            apis.gcodes.clear()
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "replacement.gcode",
                "start_at": time.time() + 900,
            })))
            self.assertEqual(apis.gcodes[0], "M140 S0")
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[1])

            # 3. Overdue in _tick stops heaters before restoring idle_timeout.
            sched.job["preheat_started"] = True
            sched.job["preheat_bed_temp"] = 60.0
            sched.job["preheat_chamber_temp"] = 40.0
            sched.job["orig_idle_timeout"] = 360.0
            sched.job["start_at"] = time.time() - 600
            apis.gcodes.clear()
            asyncio.run(sched._tick())
            self.assertEqual(sched._state, "missed_schedule_window")
            self.assertEqual(apis.gcodes[0], "M140 S0\nM141 S0")
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=360", apis.gcodes[1])

            # 4. Overdue in _arm (on klippy_ready reload) stops heaters before restoring idle_timeout.
            with open(store, "w", encoding="utf-8") as f:
                json.dump({
                    "filename": "arm_overdue.gcode",
                    "start_at": time.time() - 600,
                    "preheat_started": True,
                    "preheat_bed_temp": 65.0,
                    "preheat_chamber_temp": None,
                    "orig_idle_timeout": 420.0,
                }, f)
            server2 = FakeServer(FakeEventLoop(), apis)
            sched2 = ps_mod.load_component(FakeConfig(server2, store))
            apis.gcodes.clear()
            asyncio.run(sched2._handle_klippy_ready())
            self.assertEqual(sched2._state, "missed_schedule_window")
            self.assertEqual(apis.gcodes[0], "M140 S0")
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=420", apis.gcodes[1])

            # 5. printer_busy in _run_start keeps active print heaters untouched and restores idle_timeout.
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "busy.gcode",
                "start_at": time.time() + 600,
                "preheat_lead_s": 600,
                "preheat_bed_temp": 80,
                "preheat_chamber_temp": 45,
            })))
            asyncio.run(sched._run_preheat())
            apis.gcodes.clear()
            apis.state = "printing"
            asyncio.run(sched._run_start())
            self.assertEqual(sched._state, "printer_busy")
            self.assertEqual(len(apis.gcodes), 1)
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[0])

            # 5b. Cancel and replace while printing or paused never send M140/M141.
            for active_state in ("printing", "paused"):
                apis.state = "standby"
                asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                    "filename": f"cancel_{active_state}.gcode",
                    "start_at": time.time() + 600,
                    "preheat_lead_s": 600,
                    "preheat_bed_temp": 75,
                    "preheat_chamber_temp": 45,
                })))
                asyncio.run(sched._run_preheat())
                apis.gcodes.clear()
                apis.state = active_state
                cres = asyncio.run(server.endpoints["/server/print_schedule/cancel"](FakeRequest()))
                self.assertEqual(cres["state"], "cancelled")
                self.assertEqual(len(apis.gcodes), 1)
                self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[0])

                apis.state = "standby"
                asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                    "filename": f"replace_{active_state}.gcode",
                    "start_at": time.time() + 600,
                    "preheat_lead_s": 600,
                    "preheat_bed_temp": 75,
                    "preheat_chamber_temp": 45,
                })))
                asyncio.run(sched._run_preheat())
                apis.gcodes.clear()
                apis.state = active_state
                asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                    "filename": "next.gcode",
                    "start_at": time.time() + 900,
                })))
                self.assertEqual(len(apis.gcodes), 1)
                self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[0])

            # 6. Failure to send M140/M141 is caught safely and does not block cancel/cleanup.
            apis.state = "standby"
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "err.gcode",
                "start_at": time.time() + 600,
                "preheat_lead_s": 600,
                "preheat_bed_temp": 60,
            })))
            asyncio.run(sched._run_preheat())

            # 6a. Failed print_stats query treats state as unknown and skips M140/M141.
            orig_query = apis.query_objects

            async def fail_query(_objects):
                raise RuntimeError("klippy unreachable")

            apis.query_objects = fail_query
            apis.gcodes.clear()
            cres_q = asyncio.run(server.endpoints["/server/print_schedule/cancel"](FakeRequest()))
            apis.query_objects = orig_query
            self.assertEqual(cres_q["state"], "cancelled")
            self.assertEqual(len(apis.gcodes), 1)
            self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=300", apis.gcodes[0])

            # 6b. Failure to send M140/M141 is caught safely and does not block cancel/cleanup.
            asyncio.run(server.endpoints["/server/print_schedule/set"](FakeRequest({
                "filename": "err2.gcode",
                "start_at": time.time() + 600,
                "preheat_lead_s": 600,
                "preheat_bed_temp": 60,
            })))
            asyncio.run(sched._run_preheat())
            calls = []

            async def fail_heaters(script):
                calls.append(script)
                if "M140" in script:
                    raise RuntimeError("klippy disconnected")

            apis.run_gcode = fail_heaters
            cres = asyncio.run(server.endpoints["/server/print_schedule/cancel"](FakeRequest()))
            self.assertEqual(cres["state"], "cancelled")
            self.assertEqual(calls[0], "M140 S0")
            self.assertIn("SET_IDLE_TIMEOUT", calls[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
