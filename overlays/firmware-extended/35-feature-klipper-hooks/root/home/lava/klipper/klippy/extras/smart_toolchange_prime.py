# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Park-time-dependent toolchange prime based on Snapmaker/u1-klipper#21."""

import logging
import math


def prime_length(parked_at, now, first, minimum, maximum, idle, skip):
    if first:
        return 0.0
    if parked_at is None:
        return maximum
    elapsed = now - parked_at
    if elapsed < skip:
        return 0.0
    fraction = min(1.0, (elapsed - skip) / (idle - skip))
    return minimum + fraction * (maximum - minimum)


class SmartToolchangePrime:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.gcode = self.printer.lookup_object('gcode')
        self.parked_at = {}
        self.printer.register_event_handler('print_stats:new_task_start', self.reset)
        self.printer.register_event_handler('print_stats:paused', self.reset)
        self.printer.register_event_handler('print_stats:stop', self.reset)
        self.gcode.register_command(
            'SMART_TOOLCHANGE_PRIME', self.cmd_SMART_TOOLCHANGE_PRIME,
            desc='Prime the active tool into the purge chute after a tool change')

    def reset(self):
        # INNER_PAUSE cools the parked tools. Forget all pre-pause timings.
        self.parked_at.clear()

    def cmd_SMART_TOOLCHANGE_PRIME(self, gcmd):
        toolhead = self.printer.lookup_object('toolhead')
        extruder = toolhead.get_extruder()
        mapping = self.printer.lookup_object('print_task_config').get_extruder_map_table()
        tool = gcmd.get_int('TOOL', minval=0, maxval=len(mapping) - 1)
        previous = gcmd.get_int('PREV', -1, minval=-1, maxval=len(mapping) - 1)
        first = gcmd.get_int('FIRST', 0, minval=0, maxval=1)
        restore = gcmd.get_float('RESTORE', 0.0, minval=0.0)
        minimum = gcmd.get_float('MIN', 10.0, minval=0.0)
        maximum = gcmd.get_float('MAX', 20.0, minval=minimum)
        idle = gcmd.get_float('IDLE', 30.0, above=0.0)
        skip = gcmd.get_float('SKIP', 0.0, minval=0.0, below=idle)
        speed = gcmd.get_float('SPEED', 360.0, above=0.0)
        temp = gcmd.get_float('TEMP', 0.0, minval=0.0)
        if not all(map(math.isfinite, (restore, minimum, maximum, idle, skip, speed, temp))):
            raise gcmd.error('SMART_TOOLCHANGE_PRIME requires finite parameters')
        if not minimum <= maximum or not skip < idle:
            raise gcmd.error('SMART_TOOLCHANGE_PRIME requires MIN <= MAX and SKIP < IDLE')

        physical_tool = mapping[tool]
        if physical_tool != extruder.extruder_index or not toolhead.get_grab_complete():
            raise gcmd.error('SMART_TOOLCHANGE_PRIME TOOL must map to the mounted extruder')
        if self.printer.lookup_object('print_stats').state != 'printing':
            raise gcmd.error('SMART_TOOLCHANGE_PRIME requires an active print')

        now = self.reactor.monotonic()
        previous_tool = mapping[previous] if previous >= 0 else None
        length = 0.0 if previous_tool == physical_tool else prime_length(
            self.parked_at.get(physical_tool), now, first, minimum, maximum, idle, skip)
        self.parked_at.pop(physical_tool, None)
        if previous_tool is not None and previous_tool != physical_tool:
            self.parked_at[previous_tool] = now

        exclude_object = self.printer.lookup_object('exclude_object', None)
        if exclude_object is not None:
            exclusion = exclude_object.get_status(now)
            if exclusion['current_object'] in exclusion['excluded_objects']:
                return
        if restore or length:
            self._purge(gcmd, toolhead, extruder, exclude_object, restore + length, speed, temp)

    def _purge(self, gcmd, toolhead, extruder, exclude_object, length, speed, temp):
        gcode_move = self.printer.lookup_object('gcode_move')
        heater = extruder.get_heater()
        if not toolhead.check_homed():
            raise gcmd.error('SMART_TOOLCHANGE_PRIME requires homed XYZ axes')
        if max(length, 0.5) * gcode_move.extrude_factor > extruder.max_e_dist:
            raise gcmd.error('SMART_TOOLCHANGE_PRIME exceeds the extrusion distance limit')
        if speed * gcode_move.speed_factor > extruder.max_e_velocity:
            raise gcmd.error('SMART_TOOLCHANGE_PRIME exceeds the extrusion speed limit')
        if temp and not heater.min_extrude_temp <= temp <= heater.max_temp:
            raise gcmd.error('SMART_TOOLCHANGE_PRIME TEMP is outside the extrusion temperature range')

        run = self.gcode.run_script_from_command
        _, original_target = heater.get_temp(self.reactor.monotonic())
        state = 'smart_toolchange_prime'
        run(f'SAVE_GCODE_STATE NAME={state}')
        try:
            if temp:
                run(f'M109 S{temp:.6f}')
            current, _ = heater.get_temp(self.reactor.monotonic())
            if current < heater.min_extrude_temp or not heater.can_extrude:
                raise gcmd.error('SMART_TOOLCHANGE_PRIME requires a hot nozzle')
            run('MOVE_TO_DISCARD_FILAMENT_POSITION')
            if exclude_object is not None and exclude_object.next_transform is not None:
                # Reuse exclude_object's manual-move handling to clear stale XYZ
                # offsets even when the tool was already in the purge chute.
                exclude_object.last_tx_position = None
                gcode_move.reset_last_position()
            run(f"""M83
G1 E{length:.6f} F{speed:.6f}
G1 E-0.5
M400
M106 S255
G4 P5000
M400
INNER_CUTOFF_BASE_DISCARD
INNER_ROUGHLY_CLEAN_NOZZLE_BASE_DISCARD ACTION=4
INNER_DISCARD_FILAMENT_BASE_DISCARD
MOVE_TO_XY_IDLE_POSITION_EXTRUDER""")
        except Exception:
            # Keep the original command error if cleanup also fails.
            try:
                if temp and not self.printer.is_shutdown():
                    heater.set_temp(original_target)
                run(f'RESTORE_GCODE_STATE NAME={state}')
            except Exception:
                logging.exception('SMART_TOOLCHANGE_PRIME state restore failed')
            raise
        else:
            run(f'RESTORE_GCODE_STATE NAME={state}')


def load_config(config):
    return SmartToolchangePrime(config)
