# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @intensivecarebear80

"""Add X/Y TMC2240 cooling to the stock nozzle-driven power fan."""

import math


class DriverFan:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.target = config.getfloat("target_temp", 55.0, minval=20.0, maxval=55.0)
        self.full = config.getfloat("full_temp", 75.0, above=self.target, maxval=75.0)
        self.minimum = config.getfloat("min_speed", 0.4, minval=0.4, maxval=1.0)
        self.hysteresis = config.getfloat("hysteresis", 3.0, minval=0.0, maxval=10.0)
        if not all(math.isfinite(value) for value in
                   (self.target, self.full, self.minimum, self.hysteresis)):
            raise config.error("Driver fan settings must be finite")
        self.temperatures = {"stepper_x": None, "stepper_y": None}
        self.drivers = {}
        self.boosting = False
        self.boost = 0.0
        self.heater_fan = None

        self.printer.register_event_handler("klippy:connect", self._connect)
        self.printer.lookup_object("gcode").register_command(
            "DRIVER_FAN_STATUS", self.cmd_DRIVER_FAN_STATUS,
            desc="Report X/Y driver temperatures and power fan speed")

    def _connect(self):
        heater_fan = self.printer.lookup_object("heater_fan power_fan", None)
        for name in self.temperatures:
            driver = self.printer.lookup_object(f"tmc2240 {name}", None)
            if driver is not None:
                self.drivers[name] = driver
        if self.drivers and heater_fan is not None:
            self.heater_fan = heater_fan
            heater_fan.driver_speed_floor = self._speed_floor

    def _speed_floor(self, eventtime):
        for name, driver in self.drivers.items():
            temp = driver.get_status(eventtime).get("temperature")
            self.temperatures[name] = temp if (
                isinstance(temp, (int, float)) and math.isfinite(temp)) else None
        hottest = max((t for t in self.temperatures.values() if t is not None), default=None)
        threshold = self.target - self.hysteresis if self.boosting else self.target
        self.boosting = hottest is not None and hottest >= threshold
        self.boost = 0.0
        if self.boosting:
            fraction = min(1.0, max(0.0, (hottest - self.target) / (self.full - self.target)))
            self.boost = self.minimum + (1.0 - self.minimum) * fraction
        return self.boost

    def get_status(self, eventtime):
        fan = self.heater_fan
        return {
            "temperatures": self.temperatures.copy(),
            "boost": self.boost,
            "fan_speed": fan.get_status(eventtime)["speed"] if fan is not None else None,
        }

    def cmd_DRIVER_FAN_STATUS(self, gcmd):
        status = self.get_status(self.printer.get_reactor().monotonic())
        readings = ", ".join(
            f"{name}: {temp:.0f} °C" if temp is not None else f"{name}: unavailable"
            for name, temp in status["temperatures"].items())
        actual = status["fan_speed"]
        actual_text = f"{actual:.0%}" if actual is not None else "unavailable"
        gcmd.respond_info(f"{readings}. Driver boost: {self.boost:.0%}. Power fan: {actual_text}.")


def load_config(config):
    return DriverFan(config)
