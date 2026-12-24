#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
"""Tests exhaust_manual_lock and exhaust_min_speed on the patched purifier.py.

    python3 test_exhaust_controls.py [--stock DIR]

DIR is a stock rootfs, or a directory holding it as rootfs.original or rootfs.
Without it, the rootfs is looked up as in test_exhaust_fan_706.py.
Every purifier.py patch is applied in build order with the build's patch command,
and Purifier is built by its own __init__. Only the hardware is faked.
"""

import os
import pathlib
import shutil
import sys
import tempfile
import unittest

import test_exhaust_fan_706 as h

OVERLAYS = pathlib.Path(__file__).resolve().parents[2]
PATCHES = [
    OVERLAYS / "11-patch-klipper/patches/home/lava/klipper/11_purifier_startup_detection.patch",
    *sorted((OVERLAYS / "41-feature-generic-purifier/patches/home/lava/klipper").glob("*.patch")),
]
MODULE = None  # the patched purifier.py, loaded in main()


class Reactor(h.FakeReactor):
    def register_timer(self, callback):
        return callback.__name__


class Fan(h.FakeFan):
    max_power = 1.0


class Pin:
    def __getattr__(self, name):
        return lambda *args: None


class Sensor:
    temp = 30.0

    def get_temp(self, eventtime):
        return self.temp, 0.0


class Printer(h.FakePrinter):
    def __init__(self):
        self.sensor = Sensor()
        super().__init__(Reactor(), {
            "fan_generic exhaust_fan": h.FakeFanGeneric(Fan()),
            "fan_generic circulation_fan": h.FakeFanGeneric(Fan()),
            "temperature_sensor cavity": self.sensor,
        })
        self._pins.setup_pin = lambda kind, pin: Pin()
        self.alarms = []

    def get_snapmaker_config_dir(self, kind):
        return "/nonexistent"

    def load_snapmaker_config_file(self, path, default):
        return dict(default)

    def load_object(self, config, name):
        return self._generics[name]

    def raise_structured_code_exception(self, code, message):
        self.alarms.append(code)

    def send_event(self, *args):
        pass


class WebRequest:
    """Klipper's WebRequest, as far as control/purifier uses it."""

    def __init__(self, **params):
        self.params, self.response = params, None

    def get(self, name, default=None):
        return self.params.get(name, default)

    def get_int(self, name, default=None):
        if name in self.params and type(self.params[name]) is not int:
            raise ValueError("Invalid Argument Type [%s]" % name)
        return self.params.get(name, default)

    def get_raw_parameters(self):
        return self.params

    def send(self, data):
        self.response = data


class Gcmd(h.FakeGcmd):
    error = ValueError

    def __init__(self, **params):
        super().__init__(params)

    def get(self, name, *default):
        if name not in self.params and not default:
            raise self.error("missing " + name)
        return self.params.get(name, *default)

    def get_raw_command_parameters(self):
        return str(self.params)


class ExhaustTest(unittest.TestCase):
    def build(self, **options):
        self.printer = Printer()
        self.p = MODULE.Purifier(h.FakeConfig(self.printer, {
            "exhaust_fan_name": "exhaust_fan", "inner_fan_name": "circulation_fan",
            "power_enable_pin": "PE15", "power_det_pin": "PA7",
            "external_temp_sensor": "cavity", "avg_temp_samples": "1", **options}))
        self.p._power_detected = True
        self.paused = []
        self.p._pause_print = lambda: self.paused.append(True)

    def mode(self, mode, **params):
        self.p.cmd_SET_PURIFIER_MODE(Gcmd(MODE=mode, **params))
        self.tick()

    def tick(self, seconds=1.0):
        self.printer.get_reactor().now += seconds
        self.p._periodic_status_check(self.printer.get_reactor().now)

    def fan_command(self, speed):  # SET_FAN_SPEED, control/generic_fan
        self.p._exhaust_fan.fan.set_speed_from_command(speed)

    def set_purifier(self, **params):
        self.p.cmd_SET_PURIFIER(Gcmd(**params))

    def assertSpeed(self, speed):
        self.assertAlmostEqual(self.p._exhaust_fan.fan.last_fan_value, speed)

    def cool_until_critical(self):
        self.printer.sensor.temp = 60.0
        for _ in range(12):
            self.tick(30.0)

    def test_defaults_are_stock(self):
        self.build()
        for mode in (MODULE.MODE_PREHEAT_CHAMBER, MODULE.MODE_HOT_CHAMBER):
            self.mode(mode)
            self.fan_command(0.5)
            self.assertSpeed(0.5)
            self.tick()
            self.assertSpeed(0.0)
        self.mode(MODULE.MODE_COOL_CHAMBER, FAN_SPEED=0.6)
        self.fan_command(0.0)
        self.cool_until_critical()
        self.assertSpeed(1.0)

    def test_lock_holds_speed_in_heat_modes(self):
        for mode in (MODULE.MODE_PREHEAT_CHAMBER, MODULE.MODE_HOT_CHAMBER):
            self.build(exhaust_manual_lock="True", exhaust_min_speed="0.2")
            self.mode(mode)
            self.assertSpeed(0.2)
            self.fan_command(0.0)
            self.tick()
            self.assertSpeed(0.0)
            self.set_purifier(FAN="exhaust", SPEED=0.7)
            self.tick()
            self.assertSpeed(0.7)

    def test_lock_holds_zero_in_cool_mode_until_critical(self):
        self.build(exhaust_manual_lock="True")
        self.mode(MODULE.MODE_COOL_CHAMBER, FAN_SPEED=0.6)
        self.fan_command(0.0)
        self.printer.sensor.temp = 40.0
        for _ in range(3):
            self.tick(30.0)
        self.assertSpeed(0.0)
        self.cool_until_critical()
        self.assertSpeed(1.0)
        self.assertEqual(self.printer.alarms, ["0002-0533-0000-0001"])
        self.assertTrue(self.paused)

    def test_lock_survives_a_mode_change(self):
        self.build(exhaust_manual_lock="True")
        self.mode(MODULE.MODE_HOT_CHAMBER)
        self.fan_command(0.4)
        self.mode(MODULE.MODE_COOL_CHAMBER, FAN_SPEED=0.6)
        self.assertSpeed(0.4)

    def test_lock_is_released(self):
        releases = {
            "EXHAUST_LOCK=0": lambda: self.set_purifier(EXHAUST_LOCK=0),
            "print stop": lambda: self.printer.event_handlers["print_stats:stop"](),
            "cancel": lambda: self.printer.event_handlers["pause_resume:cancel"](),
            "idle": lambda: (self.mode(MODULE.MODE_IDLE), self.mode(MODULE.MODE_HOT_CHAMBER)),
        }
        for name, release in releases.items():
            with self.subTest(name):
                self.build(exhaust_manual_lock="True")
                self.mode(MODULE.MODE_HOT_CHAMBER)
                self.fan_command(0.5)
                self.tick()
                self.assertSpeed(0.5)
                release()
                self.tick()
                self.assertSpeed(0.0)

    def test_speed_set_while_idle_does_not_lock_the_next_print(self):
        self.build(exhaust_manual_lock="True")
        self.fan_command(0.0)
        self.mode(MODULE.MODE_COOL_CHAMBER, FAN_SPEED=0.6)
        self.assertSpeed(0.6)

    def test_min_speed_is_kept_without_repeated_writes(self):
        for mode in (MODULE.MODE_PREHEAT_CHAMBER, MODULE.MODE_HOT_CHAMBER):
            self.build(exhaust_min_speed="0.2")
            self.mode(mode)
            self.fan_command(0.0)
            self.tick()
            self.assertSpeed(0.2)
            self.fan_command(0.8)
            self.tick()
            self.assertSpeed(0.2)
            writes = len(self.p._exhaust_fan.fan.speed_calls)
            self.tick()
            self.assertEqual(len(self.p._exhaust_fan.fan.speed_calls), writes)
            self.mode(MODULE.MODE_IDLE)
            self.assertSpeed(0.0)

    def test_fan_is_still_required_without_exhaust_lock(self):
        self.build()
        with self.assertRaises(ValueError):
            self.set_purifier(SPEED=0.5)

    def test_webhook_answers_a_bad_parameter_type(self):
        # The handler's finally block reads need_save. An exception raised
        # before it was assigned left the handler with UnboundLocalError,
        # which shuts Klipper down.
        self.build()
        request = WebRequest(fan="exhaust", speed="fast")
        self.p._handle_control_purifier(request)
        self.assertEqual(request.response["state"], "error")
        self.assertIn("speed", request.response["message"])

        request = WebRequest(fan="exhaust", speed=50)
        self.p._handle_control_purifier(request)
        self.assertEqual(request.response, {"state": "success"})
        self.assertSpeed(0.5)

    def test_get_status_reports_exhaust_controls(self):
        self.build()
        st = self.p.get_status(0.0)
        self.assertIs(st["exhaust_manual_lock"], False)
        self.assertIs(st["exhaust_manual_override"], False)
        self.assertEqual(st["exhaust_min_speed"], 0.0)

        self.build(exhaust_manual_lock="True", exhaust_min_speed="0.25")
        st = self.p.get_status(0.0)
        self.assertIs(st["exhaust_manual_lock"], True)
        self.assertIs(st["exhaust_manual_override"], False)
        self.assertAlmostEqual(st["exhaust_min_speed"], 0.25)

        self.mode(MODULE.MODE_HOT_CHAMBER)
        self.fan_command(0.6)
        st = self.p.get_status(0.0)
        self.assertIs(st["exhaust_manual_override"], True)

        self.set_purifier(EXHAUST_LOCK=0)
        st = self.p.get_status(0.0)
        self.assertIs(st["exhaust_manual_override"], False)


def main():
    global MODULE
    argv = sys.argv[:]
    stock = None
    if "--stock" in argv:
        at = argv.index("--stock")
        stock = argv[at + 1]
        del argv[at:at + 2]
    rootfs = h.stock_rootfs(stock)
    if rootfs is None:
        print(h.STOCK_HELP)
        return 2
    source = os.path.join(rootfs, h.STOCK_PURIFIER)
    with tempfile.TemporaryDirectory() as tmp:
        target = os.path.join(tmp, "klippy/extras/purifier.py")
        os.makedirs(os.path.dirname(target))
        shutil.copyfile(source, target)
        for patch in PATCHES:
            ok, output = h.apply_patch(str(patch), tmp)
            if not ok:
                print("patch failed: %s\n%s" % (patch.name, output.decode()))
                return 1
        MODULE = h.load_purifier_module(target)
        result = unittest.main(argv=argv, exit=False).result
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
