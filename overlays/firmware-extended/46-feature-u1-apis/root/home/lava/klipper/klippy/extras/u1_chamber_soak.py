# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Chamber heat-soak controller integrating bed, purifier keep-warm, and optional chamber heater."""

import logging

POLL_INTERVAL = 2.0


class U1ChamberSoak:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.gcode = self.printer.lookup_object('gcode')
        self.sensor_name = config.get('sensor', 'temperature_sensor cavity')

        self.active = False
        self.stage = 'idle'
        self.target_temp = 0.0
        self.current_temp = 0.0
        self.bed_temp = 0.0
        self.heater_temp = 0.0
        self.inner_fan = 0.5
        self.hold_duration_s = 600.0
        self.hold_remaining_s = 0.0
        self.timeout_s = 3600.0
        self.elapsed_s = 0.0
        self.heater_name = None
        self._start_time = 0.0
        self._hold_start_time = None
        self._saved_idle_timeout = None
        self._timer = self.reactor.register_timer(self._poll)

        self.gcode.register_command(
            'CHAMBER_SOAK', self.cmd_CHAMBER_SOAK,
            desc="Preheat and heat-soak the chamber using bed, purifier, and optional heater")
        self.gcode.register_command(
            'CHAMBER_SOAK_CANCEL', self.cmd_CHAMBER_SOAK_CANCEL,
            desc="Cancel an active chamber heat-soak")

    def _find_chamber_heater(self):
        for name in ('heater_generic panda_breath', 'heater_generic dragonbreath'):
            if self.printer.lookup_object(name, None) is not None:
                return name
        return None

    def _read_temp(self, eventtime):
        sensor = self.printer.lookup_object(self.sensor_name, None)
        if sensor is None and self.heater_name:
            sensor = self.printer.lookup_object(self.heater_name, None)
        if sensor is None:
            return None
        try:
            st = sensor.get_status(eventtime)
            if 'temperature' in st and st['temperature'] is not None:
                return float(st['temperature'])
        except Exception:
            pass
        try:
            temp, _ = sensor.get_temp(eventtime)
            return float(temp)
        except Exception:
            return None

    def _run_gcode(self, script, from_command):
        if from_command:
            self.gcode.run_script_from_command(script)
        else:
            self.gcode.run_script(script)

    def _restore_idle_timeout(self, from_command):
        if self._saved_idle_timeout is None:
            return
        saved = self._saved_idle_timeout
        self._saved_idle_timeout = None
        try:
            self._run_gcode("SET_IDLE_TIMEOUT TIMEOUT=%.0f" % saved, from_command)
        except Exception as exc:
            logging.warning("[u1_chamber_soak] restore idle_timeout error: %s", exc)

    def _apply_outputs(self, bed_temp, heater_temp, purifier_mode, inner_fan, from_command=True):
        if self.printer.lookup_object('heater_bed', None) is not None:
            self._run_gcode(
                "SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=%.1f" % bed_temp,
                from_command)
        if self.heater_name is not None:
            if heater_temp > 0.0:
                self._run_gcode(
                    "SET_HEATER_TEMPERATURE HEATER=%s TARGET=%.1f" % (
                        self.heater_name.split()[-1], heater_temp),
                    from_command)
            else:
                self._run_gcode(
                    "SET_HEATER_TEMPERATURE HEATER=%s TARGET=0" % (
                        self.heater_name.split()[-1],),
                    from_command)
        if self.printer.lookup_object('purifier', None) is not None:
            if purifier_mode in (2, 3):
                self._run_gcode(
                    "SET_PURIFIER_MODE MODE=%d FAN_SPEED=%.2f DESIRE_TEMP=%.1f" % (
                        purifier_mode, inner_fan, self.target_temp),
                    from_command)
            else:
                self._run_gcode("SET_PURIFIER_MODE MODE=0", from_command)

    def cmd_CHAMBER_SOAK(self, gcmd):
        target = gcmd.get_float('TARGET', minval=25.0, maxval=65.0)
        hold = gcmd.get_float('HOLD', 600.0, minval=0.0, maxval=7200.0)
        bed = gcmd.get_float('BED_TEMP', 100.0, minval=0.0, maxval=120.0)
        heater = gcmd.get_float('HEATER_TEMP', target, minval=0.0, maxval=70.0)
        inner_fan = gcmd.get_float('INNER_FAN', 0.5, minval=0.0, maxval=1.0)
        timeout = gcmd.get_float('TIMEOUT', 3600.0, minval=30.0, maxval=14400.0)

        now = self.reactor.monotonic()
        self.heater_name = self._find_chamber_heater()
        self.target_temp = target
        self.hold_duration_s = hold
        self.hold_remaining_s = hold
        self.bed_temp = bed
        self.heater_temp = heater
        self.inner_fan = inner_fan
        self.timeout_s = timeout
        self.elapsed_s = 0.0
        self._start_time = now
        self._hold_start_time = None
        self.active = True
        self.stage = 'heating'

        temp = self._read_temp(now)
        if temp is not None:
            self.current_temp = temp
        idle_obj = self.printer.lookup_object('idle_timeout', None)
        orig_timeout = getattr(idle_obj, 'idle_timeout', None) if idle_obj is not None else None
        try:
            if isinstance(orig_timeout, (int, float)) and orig_timeout > 0:
                if self._saved_idle_timeout is None:
                    self._saved_idle_timeout = float(orig_timeout)
                needed = max(float(orig_timeout), timeout + 60.0)
                if needed > float(orig_timeout):
                    self._run_gcode("SET_IDLE_TIMEOUT TIMEOUT=%.0f" % needed, True)
            self._apply_outputs(bed, heater, 2, inner_fan, from_command=True)
        except Exception:
            self.active = False
            self.stage = 'error'
            self.hold_remaining_s = 0.0
            self._restore_idle_timeout(True)
            raise
        self.reactor.update_timer(self._timer, now + POLL_INTERVAL)
        gcmd.respond_info(
            "CHAMBER_SOAK started: target=%.1fC hold=%.0fs bed=%.1fC heater=%s" % (
                target, hold, bed, self.heater_name or 'none'))

    def cmd_CHAMBER_SOAK_CANCEL(self, gcmd):
        self.reactor.update_timer(self._timer, self.reactor.NEVER)
        was_active = self.active
        self.active = False
        self.stage = 'cancelled'
        self.hold_remaining_s = 0.0
        self._hold_start_time = None
        self._restore_idle_timeout(True)
        if was_active:
            try:
                self._apply_outputs(0.0, 0.0, 0, 0.0, from_command=True)
            except Exception as exc:
                logging.warning("[u1_chamber_soak] cancel output error: %s", exc)
        gcmd.respond_info("CHAMBER_SOAK cancelled")

    def _poll(self, eventtime):
        if not self.active:
            return self.reactor.NEVER
        print_stats = self.printer.lookup_object('print_stats', None)
        if print_stats is not None:
            try:
                ps_state = (print_stats.get_status(eventtime) or {}).get('state')
            except Exception:
                ps_state = None
            if ps_state in ('printing', 'paused'):
                self.active = False
                self.stage = 'cancelled_by_print'
                self.hold_remaining_s = 0.0
                self._hold_start_time = None
                self._restore_idle_timeout(False)
                return self.reactor.NEVER
        self.elapsed_s = max(0.0, eventtime - self._start_time)
        temp = self._read_temp(eventtime)
        if temp is not None:
            self.current_temp = temp
        if self.elapsed_s >= self.timeout_s:
            self.active = False
            self.stage = 'timeout'
            self.hold_remaining_s = 0.0
            self._restore_idle_timeout(False)
            try:
                self._apply_outputs(0.0, 0.0, 0, 0.0, from_command=False)
            except Exception as exc:
                logging.warning("[u1_chamber_soak] timeout output error: %s", exc)
            return self.reactor.NEVER
        if self.stage == 'heating' and temp is not None and temp >= (self.target_temp - 0.5):
            self.stage = 'holding'
            self._hold_start_time = eventtime
            try:
                self._apply_outputs(self.bed_temp, self.heater_temp, 3, self.inner_fan, from_command=False)
            except Exception as exc:
                logging.warning("[u1_chamber_soak] holding output error: %s", exc)
        if self.stage == 'holding' and self._hold_start_time is not None:
            held = max(0.0, eventtime - self._hold_start_time)
            self.hold_remaining_s = max(0.0, self.hold_duration_s - held)
            if self.hold_remaining_s <= 0.0:
                self.active = False
                self.stage = 'complete'
                self._restore_idle_timeout(False)
                return self.reactor.NEVER
        return eventtime + POLL_INTERVAL

    def get_status(self, eventtime=None):
        return {
            'active': bool(self.active),
            'stage': self.stage,
            'target_temp': round(self.target_temp, 2),
            'current_temp': round(self.current_temp, 2),
            'bed_temp': round(self.bed_temp, 2),
            'hold_duration_s': round(self.hold_duration_s, 1),
            'hold_remaining_s': round(self.hold_remaining_s, 1),
            'elapsed_s': round(self.elapsed_s, 1),
            'sensor': self.sensor_name,
            'heater': self.heater_name,
        }


def load_config(config):
    return U1ChamberSoak(config)
