#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for Wave 7 Klipper extras (soak, pause-at-layer, quiet mode, toolchange stats)."""

import importlib.util
import pathlib
import unittest

EXTRAS = pathlib.Path(__file__).resolve().parents[1] / "root/home/lava/klipper/klippy/extras"


def load_extra(name):
    spec = importlib.util.spec_from_file_location(name, EXTRAS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakeReactor:
    NOW = 0.0
    NEVER = 1e9

    def __init__(self):
        self.now = 10.0
        self.timers = {}

    def monotonic(self):
        return self.now

    def register_timer(self, cb):
        self.timers[cb.__name__] = cb
        return cb.__name__

    def update_timer(self, _h, _t):
        pass


class FakeGcode:
    def __init__(self):
        self.gcode_handlers = {}
        self.scripts = []
        self.responses = []

    def register_command(self, name, fn, desc=""):
        self.gcode_handlers[name] = fn

    def run_script_from_command(self, script):
        self.scripts.append(script)

    def run_script(self, script):
        self.scripts.append(script)


class FakeGcmd:
    error = ValueError

    def __init__(self, **params):
        self.params = params
        self.responses = []

    def get(self, key, default=None):
        return self.params.get(key, default)

    def get_int(self, key, default=None, minval=None, maxval=None):
        return int(self.params[key]) if key in self.params else default

    def get_float(self, key, default=None, minval=None, maxval=None, above=None):
        if key not in self.params:
            return default
        # Same comparisons as Klipper `GCodeCommand.get`, which let NaN through.
        value = float(self.params[key])
        if minval is not None and value < minval:
            raise self.error(f"{key} must have minimum of {minval}")
        if maxval is not None and value > maxval:
            raise self.error(f"{key} must have maximum of {maxval}")
        if above is not None and value <= above:
            raise self.error(f"{key} must be above {above}")
        return value

    def respond_info(self, msg):
        self.responses.append(msg)


class FakePrinter:
    def __init__(self, objects=None):
        self.reactor = FakeReactor()
        self.gcode = FakeGcode()
        self.objects = {"gcode": self.gcode, **(objects or {})}
        self.handlers = {}

    def get_reactor(self):
        return self.reactor

    def lookup_object(self, name, default=None):
        return self.objects.get(name, default)

    def register_event_handler(self, name, cb):
        self.handlers[name] = cb


class FakeConfig:
    def __init__(self, printer):
        self.printer = printer

    def get_printer(self):
        return self.printer

    def get(self, _k, default=None):
        return default


class FakeFan:
    def __init__(self, speed=0.0):
        self.last_fan_value = speed
        self.calls = []

    def set_speed(self, print_time, value, control_enable=True):
        self.last_fan_value = value
        self.calls.append(value)

    def set_speed_from_command(self, value, control_enable=True):
        self.last_fan_value = value
        self.calls.append(value)


class KlipperExtrasTest(unittest.TestCase):
    def test_chamber_soak_lifecycle(self):
        mod = load_extra("u1_chamber_soak")

        class Sensor:
            temp = 28.0

            def get_status(self, _e=None):
                return {"temperature": self.temp}

        sensor = Sensor()
        printer = FakePrinter({
            "temperature_sensor cavity": sensor,
            "heater_bed": object(),
            "purifier": object(),
            "heater_generic panda_breath": object(),
        })
        soak = mod.load_config(FakeConfig(printer))
        soak.cmd_CHAMBER_SOAK(FakeGcmd(TARGET=45.0, HOLD=60.0, BED_TEMP=100.0))
        self.assertTrue(soak.get_status()["active"])
        self.assertEqual(soak.get_status()["stage"], "heating")
        self.assertIn("SET_PURIFIER_MODE MODE=2 FAN_SPEED=0.50 DESIRE_TEMP=45.0", printer.gcode.scripts)
        sensor.temp = 45.2
        soak._poll(20.0)
        self.assertEqual(soak.get_status()["stage"], "holding")
        self.assertIn("SET_PURIFIER_MODE MODE=3 FAN_SPEED=0.50 DESIRE_TEMP=45.0", printer.gcode.scripts)
        soak._poll(85.0)
        self.assertFalse(soak.get_status()["active"])
        self.assertEqual(soak.get_status()["stage"], "complete")

        soak.cmd_CHAMBER_SOAK(FakeGcmd(TARGET=50.0, HOLD=120.0))
        soak.cmd_CHAMBER_SOAK_CANCEL(FakeGcmd())
        self.assertEqual(soak.get_status()["stage"], "cancelled")
        self.assertEqual(printer.gcode.scripts[-1], "SET_PURIFIER_MODE MODE=0")

    def test_pause_at_layer_bridge(self):
        mod = load_extra("u1_pause_at_layer")

        class Macro:
            variables = {
                "pause_at_layer": {"enable": True, "layer": 12, "call": "PAUSE"},
                "pause_next_layer": {"enable": False, "call": "PAUSE"},
            }

        class Stats:
            info_current_layer = 5
            info_total_layer = 40

        printer = FakePrinter({
            "gcode_macro SET_PRINT_STATS_INFO": Macro(),
            "print_stats": Stats(),
        })
        pal = mod.load_config(FakeConfig(printer))
        pal._handle_ready()
        st = pal.get_status()
        self.assertTrue(st["enabled"])
        self.assertEqual(st["target_layer"], 12)
        self.assertEqual(st["current_layer"], 5)
        self.assertEqual(st["total_layer"], 40)

    def test_quiet_mode_cap_and_restore(self):
        mod = load_extra("u1_quiet_mode")

        class Kin:
            max_z_accel = 300.0

        class Toolhead:
            max_velocity = 500.0
            max_accel = 10000.0

            def get_kinematics(self):
                return self.kin

        class FanWrap:
            def __init__(self, fan):
                self.fan = fan

        class Led:
            def get_status(self, _e=None):
                return {"color_data": [[0.0, 0.0, 0.0, 1.0]]}

        th = Toolhead()
        th.kin = Kin()
        raw_fan = FakeFan(0.8)
        wrap = FanWrap(raw_fan)
        printer = FakePrinter({
            "toolhead": th,
            "fan_generic cavity_fan": wrap,
            "led cavity_led": Led(),
        })
        qm = mod.load_config(FakeConfig(printer))
        qm.cmd_U1_QUIET_MODE(FakeGcmd(ENABLE=1, VELOCITY=180.0, ACCEL=3500.0, Z_ACCEL=120.0, CAVITY_FAN_CAP=0.5, LED=0.15))
        self.assertTrue(qm.get_status()["enabled"])
        self.assertEqual(th.kin.max_z_accel, 120.0)
        wrap.fan.set_speed_from_command(0.9)
        self.assertEqual(raw_fan.last_fan_value, 0.5)
        qm.cmd_U1_QUIET_MODE(FakeGcmd(ENABLE=0))
        self.assertFalse(qm.get_status()["enabled"])
        self.assertEqual(th.kin.max_z_accel, 300.0)
        wrap.fan.set_speed_from_command(0.9)
        self.assertEqual(raw_fan.last_fan_value, 0.9)

    def test_toolchange_stats(self):
        mod = load_extra("u1_toolchange_stats")

        class Rec:
            data = {"extruder3": {"switch_count": 50, "retry_count": 3, "error_count": 2, "fan_error_count": 0}}

        class Ext:
            activating_move = False

            def __init__(self, name):
                self._name = name

            def get_name(self):
                return self._name

            def _cmd_SWITCH_EXTRUDER(self, start, end, complete=True, flush_fails=False):
                # Follow the stock order, including a flush failure inside cleanup.
                printer.reactor.now = start
                self.activating_move = True
                th.set_grab_complete(False)
                self.activating_move = False
                printer.reactor.now = end
                if flush_fails:
                    raise ValueError("flush_step_generation failed")
                if complete:
                    th.active = self
                    printer.handlers["extruder:activate_extruder"]()
                th.set_grab_complete(complete)

        class Toolhead:
            grab_complete = True

            def get_extruder(self):
                return self.active

            def set_grab_complete(self, enable):
                self.grab_complete = enable

        th = Toolhead()
        tools = {name: Ext(name) for name in ("extruder", "extruder3")}
        th.active = tools["extruder"]
        printer = FakePrinter({"extruder_switch_recorder": Rec(), "toolhead": th, **tools})
        stats = mod.load_config(FakeConfig(printer))
        printer.handlers["klippy:connect"]()

        tools["extruder"]._cmd_SWITCH_EXTRUDER(10.0, 14.0)
        # 26 s of printing between the switches is not counted.
        switch = tools["extruder3"]._cmd_SWITCH_EXTRUDER
        switch(40.0, 44.5)
        # Neither is a failed attempt, or `ACTIVATE_EXTRUDER`, which moves nothing.
        switch(50.0, 70.0, complete=False)
        with self.assertRaisesRegex(ValueError, "flush_step_generation failed"):
            switch(72.0, 75.0, flush_fails=True)
        printer.reactor.now = 80.0
        printer.handlers["extruder:activate_extruder"]()
        self.assertEqual(stats.get_status()["tools"]["extruder3"]["last_duration_s"], 4.5)
        switch(90.0, 95.5)
        printer.handlers["print_stats:update_exception_info"](523, 3, 1, "park error", 2)
        st = stats.get_status()
        self.assertEqual(st["tools"]["extruder"]["last_duration_s"], 4.0)
        self.assertEqual(st["tools"]["extruder3"]["switches"], 50)
        self.assertEqual(st["tools"]["extruder3"]["park_errors"], 2)
        self.assertEqual(st["tools"]["extruder3"]["last_duration_s"], 5.5)
        self.assertEqual(st["tools"]["extruder3"]["avg_duration_s"], 5.0)
        self.assertEqual(st["tools"]["extruder3"]["max_duration_s"], 5.5)

    def test_quiet_mode_rejects_bad_values_without_side_effects(self):
        mod = load_extra("u1_quiet_mode")
        printer = FakePrinter({"toolhead": type("Toolhead", (), {"max_velocity": 500.0, "max_accel": 10000.0})()})
        qm = mod.load_config(FakeConfig(printer))
        before = qm.get_status()
        limits = {"VELOCITY": 500, "ACCEL": 20000, "Z_ACCEL": 500, "CAVITY_FAN_CAP": 1, "LED": 1}
        for key, top in limits.items():
            bad_values = ["nan", "inf", "-inf", -1, top + 1]
            if key not in ("CAVITY_FAN_CAP", "LED"):
                bad_values.append(0)
            for bad in bad_values:
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    qm.cmd_U1_QUIET_MODE(FakeGcmd(ENABLE=1, **{key: bad}))
                self.assertEqual(qm.get_status(), before)
                self.assertEqual(printer.gcode.scripts, [])
        qm.cmd_U1_QUIET_MODE(FakeGcmd(ENABLE=1, **limits))
        self.assertTrue(qm.get_status()["enabled"])
        self.assertEqual(printer.gcode.scripts, ["SET_VELOCITY_LIMIT VELOCITY=500.0 ACCEL=10000.0"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
