# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

import math
from decimal import Decimal


def cooling_cutoff(target, temperature, settle_margin):
    cutoff = target + settle_margin
    return cutoff if temperature > cutoff else None


class FastNozzleCooldown:
    def __init__(self, config):
        self.enabled = config.getboolean('enabled', False)
        self.settle_margin = config.getfloat('settle_margin', 5.0, above=0.0)
        if not math.isfinite(self.settle_margin):
            raise config.error('fast_nozzle_cooldown settle_margin must be finite')
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.gcode = self.printer.lookup_object('gcode')
        self.gcode.register_command(
            'FAST_NOZZLE_COOLDOWN', self.cmd_FAST_NOZZLE_COOLDOWN,
            desc='Wait for the active nozzle with optional part-cooling fan assist')

    def cmd_FAST_NOZZLE_COOLDOWN(self, gcmd):
        target = gcmd.get_float('S', above=0.0)
        if not math.isfinite(target) or set(gcmd.get_command_parameters()) != {'S'}:
            raise gcmd.error('FAST_NOZZLE_COOLDOWN requires one finite S parameter')
        wait = f'M109 S{Decimal(str(target)):f}'
        if not self.enabled or self.printer.lookup_object('print_stats').state != 'printing':
            self.gcode.run_script_from_command(wait)
            return

        toolhead = self.printer.lookup_object('toolhead')
        if not toolhead.get_grab_complete() or not toolhead.check_homed():
            self.gcode.run_script_from_command(wait)
            return
        heater = toolhead.get_extruder().get_heater()
        fan = self.printer.lookup_object('fan').fan
        previous_speed = fan.get_requested_speed()
        temperature, _ = heater.get_temp(self.reactor.monotonic())
        # Let stock PID settle the last few degrees at the profile's fan speed.
        stop_temperature = cooling_cutoff(target, temperature, self.settle_margin)
        if (not heater.min_temp <= target <= heater.max_temp
                or stop_temperature is None or previous_speed >= 1.0):
            self.gcode.run_script_from_command(wait)
            return

        self._wait_with_fan(wait, heater, fan, previous_speed, stop_temperature)

    def _wait_with_fan(self, wait, heater, fan, previous_speed, stop_temperature):
        assisting = True

        def restore_fan():
            nonlocal assisting
            if assisting and not self.printer.is_shutdown() and fan.get_requested_speed() == 1.0:
                fan.set_speed_from_gcode(previous_speed)
            assisting = False

        def check_temperature(eventtime):
            temperature, _ = heater.get_temp(eventtime)
            if temperature <= stop_temperature or fan.get_requested_speed() != 1.0:
                restore_fan()
                return self.reactor.NEVER
            return eventtime + 0.25

        timer = self.reactor.register_timer(check_temperature)
        try:
            fan.set_speed_from_gcode(1.0)
            self.reactor.update_timer(timer, self.reactor.NOW)
            self.gcode.run_script_from_command(wait)
        finally:
            self.reactor.unregister_timer(timer)
            restore_fan()


def load_config(config):
    return FastNozzleCooldown(config)
