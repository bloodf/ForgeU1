#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest


extra = Path(__file__).resolve().parents[1] / "root/home/lava/klipper/klippy/extras/driver_fan.py"
spec = importlib.util.spec_from_file_location("driver_fan", extra)
driver_fan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver_fan)


class DriverFanTest(unittest.TestCase):
    def test_boost_curve_and_hysteresis(self):
        cooler = driver_fan.load_config(self.config())
        readings = {"x": None, "y": None}
        cooler.drivers = {
            "stepper_x": SimpleNamespace(get_status=lambda _: {"temperature": readings["x"]}),
            "stepper_y": SimpleNamespace(get_status=lambda _: {"temperature": readings["y"]}),
        }
        for x, y, expected in [
            (None, None, 0.0),
            (54, None, 0.0),
            (55, None, 0.4),
            (60, 65, 0.7),
            (75, 60, 1.0),
            (52, 51, 0.4),
            (51, None, 0.0),
            (None, 80, 1.0),
            (None, float("nan"), 0.0),
        ]:
            with self.subTest(x=x, y=y):
                readings.update(x=x, y=y)
                self.assertAlmostEqual(cooler._speed_floor(0.0), expected)

    def test_missing_driver_sensors_leave_heater_fan_unchanged(self):
        heater_fan = SimpleNamespace(driver_speed_floor=None)
        cooler = driver_fan.load_config(self.config({"heater_fan power_fan": heater_fan}))
        cooler._connect()
        self.assertIsNone(heater_fan.driver_speed_floor)
        self.assertEqual(cooler.get_status(0.0), {
            "temperatures": {"stepper_x": None, "stepper_y": None},
            "boost": 0.0,
            "fan_speed": None,
        })

    @staticmethod
    def config(objects=None):
        objects = {"gcode": SimpleNamespace(register_command=lambda *args, **kwargs: None),
                   **(objects or {})}
        printer = SimpleNamespace(lookup_object=objects.get,
                                  register_event_handler=lambda *args: None)
        return SimpleNamespace(get_printer=lambda: printer,
                               getfloat=lambda key, default, **limits: default)


if __name__ == "__main__":
    unittest.main()
