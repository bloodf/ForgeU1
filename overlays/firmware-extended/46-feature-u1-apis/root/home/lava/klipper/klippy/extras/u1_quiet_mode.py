# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Runtime quiet/night mode without restarting Klipper."""

import math

# Stock [printer] limits. night_mode.py enforces the same bounds.
MAX_VELOCITY = 500.0
MAX_ACCEL = 20000.0
MAX_Z_ACCEL = 500.0


def _get_finite(gcmd, name, default, **limits):
    # NaN passes the range checks in get_float.
    value = gcmd.get_float(name, default, **limits)
    if not math.isfinite(value):
        raise gcmd.error("%s must be a finite number" % name)
    return value


class _CappedFanProxy:
    def __init__(self, fan, cap):
        self._fan = fan
        self._cap = float(cap)

    def _clamp(self, value):
        return max(0.0, min(self._cap, float(value)))

    def set_speed(self, print_time, value, control_enable=True):
        return self._fan.set_speed(print_time, self._clamp(value), control_enable)

    def set_speed_from_command(self, value, control_enable=True):
        return self._fan.set_speed_from_command(self._clamp(value), control_enable)

    def __getattr__(self, name):
        return getattr(self._fan, name)


class U1QuietMode:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        self.enabled = False
        self.velocity = 200.0
        self.accel = 4000.0
        self.z_accel = 150.0
        self.cavity_fan_cap = 0.5
        self.led = 0.2
        self._saved = {}
        self._orig_fan = None
        self.gcode.register_command(
            'U1_QUIET_MODE', self.cmd_U1_QUIET_MODE,
            desc="Toggle runtime quiet/night mode without restarting Klipper")

    def _set_cavity_led(self, value):
        if self.printer.lookup_object('led cavity_led', None) is None:
            return
        self.gcode.run_script_from_command("SET_LED LED=cavity_led WHITE=%.2f" % value)

    def _enable(self, gcmd):
        # Read every value before changing state, so a rejected command has no effect.
        velocity = _get_finite(gcmd, 'VELOCITY', 200.0, above=0.0, maxval=MAX_VELOCITY)
        accel = _get_finite(gcmd, 'ACCEL', 4000.0, above=0.0, maxval=MAX_ACCEL)
        z_accel = _get_finite(gcmd, 'Z_ACCEL', 150.0, above=0.0, maxval=MAX_Z_ACCEL)
        cavity_fan_cap = _get_finite(gcmd, 'CAVITY_FAN_CAP', 0.5, minval=0.0, maxval=1.0)
        led = _get_finite(gcmd, 'LED', 0.2, minval=0.0, maxval=1.0)
        self.velocity = velocity
        self.accel = accel
        self.z_accel = z_accel
        self.cavity_fan_cap = cavity_fan_cap
        self.led = led

        toolhead = self.printer.lookup_object('toolhead', None)
        kin = toolhead.get_kinematics() if toolhead is not None and hasattr(toolhead, 'get_kinematics') else None
        cavity_fan = self.printer.lookup_object('fan_generic cavity_fan', None)
        cavity_led = self.printer.lookup_object('led cavity_led', None)

        if not self.enabled:
            self._saved = {}
            if toolhead is not None:
                self._saved['velocity'] = float(toolhead.max_velocity)
                self._saved['accel'] = float(toolhead.max_accel)
            if kin is not None and hasattr(kin, 'max_z_accel'):
                self._saved['z_accel'] = float(kin.max_z_accel)
            if cavity_fan is not None:
                self._orig_fan = cavity_fan.fan
                self._saved['cavity_fan_speed'] = float(getattr(cavity_fan.fan, 'last_fan_value', 0.0))
            if cavity_led is not None:
                try:
                    led_st = cavity_led.get_status(0.0)
                    color_data = led_st.get('color_data') or []
                    if color_data and len(color_data[0]) >= 4:
                        self._saved['led'] = float(color_data[0][3])
                except Exception:
                    pass

        if toolhead is not None:
            self.gcode.run_script_from_command(
                "SET_VELOCITY_LIMIT VELOCITY=%.1f ACCEL=%.1f" % (
                    min(self.velocity, self._saved.get('velocity', self.velocity)),
                    min(self.accel, self._saved.get('accel', self.accel)),
                ))
        if kin is not None and hasattr(kin, 'max_z_accel'):
            kin.max_z_accel = min(self.z_accel, self._saved.get('z_accel', self.z_accel))
        if cavity_fan is not None and self._orig_fan is not None:
            cavity_fan.fan = _CappedFanProxy(self._orig_fan, self.cavity_fan_cap)
            cur = float(getattr(self._orig_fan, 'last_fan_value', 0.0))
            if cur > self.cavity_fan_cap:
                self._orig_fan.set_speed_from_command(self.cavity_fan_cap)
        if cavity_led is not None:
            self._set_cavity_led(self.led)
        self.enabled = True
        gcmd.respond_info(
            "U1_QUIET_MODE enabled (vel=%.0f accel=%.0f z_accel=%.0f fan_cap=%.2f led=%.2f)" % (
                self.velocity, self.accel, self.z_accel, self.cavity_fan_cap, self.led))

    def _disable(self, gcmd):
        if not self.enabled:
            gcmd.respond_info("U1_QUIET_MODE already disabled")
            return
        toolhead = self.printer.lookup_object('toolhead', None)
        kin = toolhead.get_kinematics() if toolhead is not None and hasattr(toolhead, 'get_kinematics') else None
        cavity_fan = self.printer.lookup_object('fan_generic cavity_fan', None)

        if toolhead is not None and 'velocity' in self._saved and 'accel' in self._saved:
            self.gcode.run_script_from_command(
                "SET_VELOCITY_LIMIT VELOCITY=%.1f ACCEL=%.1f" % (
                    self._saved['velocity'], self._saved['accel']))
        if kin is not None and 'z_accel' in self._saved:
            kin.max_z_accel = self._saved['z_accel']
        if cavity_fan is not None and self._orig_fan is not None:
            cavity_fan.fan = self._orig_fan
            self._orig_fan = None
        if 'led' in self._saved:
            self._set_cavity_led(self._saved['led'])
        self.enabled = False
        self._saved = {}
        gcmd.respond_info("U1_QUIET_MODE disabled (previous limits restored)")

    def cmd_U1_QUIET_MODE(self, gcmd):
        enable = gcmd.get_int('ENABLE', 1, minval=0, maxval=1)
        if enable:
            self._enable(gcmd)
        else:
            self._disable(gcmd)

    def get_status(self, eventtime=None):
        return {
            'enabled': bool(self.enabled),
            'velocity': self.velocity,
            'accel': self.accel,
            'z_accel': self.z_accel,
            'cavity_fan_cap': self.cavity_fan_cap,
            'led': self.led,
            'saved': dict(self._saved),
        }


def load_config(config):
    return U1QuietMode(config)
