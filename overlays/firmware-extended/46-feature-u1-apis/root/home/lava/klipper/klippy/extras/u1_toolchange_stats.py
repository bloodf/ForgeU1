# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Non-invasive toolchanger switch & park-fault telemetry (`u1_toolchange_stats`)."""


class U1ToolchangeStats:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.per_tool = {
            f"extruder{i if i else ''}": {
                'switches': 0,
                'park_errors': 0,
                'retry_count': 0,
                'fan_errors': 0,
                'last_duration_s': 0.0,
                'max_duration_s': 0.0,
                'avg_duration_s': 0.0,
                '_total_duration_s': 0.0,
                '_duration_samples': 0,
            }
            for i in range(4)
        }
        self._switch_start = None
        self.printer.register_event_handler('klippy:connect', self._handle_connect)
        self.printer.register_event_handler('klippy:shutdown', self._clear_switch_start)
        self.printer.register_event_handler('klippy:disconnect', self._clear_switch_start)
        self.printer.register_event_handler(
            'print_stats:update_exception_info', self._on_exception)
        self.printer.register_event_handler(
            'extruder:activate_extruder', self._on_extruder_activated)

    def _tool_name(self, index):
        try:
            idx = int(index)
        except (TypeError, ValueError):
            return None
        if not 0 <= idx < 4:
            return None
        return 'extruder' if idx == 0 else f'extruder{idx}'

    def _handle_connect(self):
        # Stock Klipper sends no event when a switch starts, and `extruder_switch_recorder` keeps
        # only counts. `_cmd_SWITCH_EXTRUDER` calls `set_grab_complete(False)` right after the
        # queued moves finish, with `activating_move` set, so take the start time from there.
        toolhead = self.printer.lookup_object('toolhead', None)
        set_grab_complete = getattr(toolhead, 'set_grab_complete', None)
        if set_grab_complete is None:
            return

        def timed_set_grab_complete(enable):
            self._clear_switch_start()
            set_grab_complete(enable)
            if not enable and self._switching():
                self._switch_start = self.reactor.monotonic()

        toolhead.set_grab_complete = timed_set_grab_complete
        for name in self.per_tool:
            extruder = self.printer.lookup_object(name, None)
            switch = getattr(extruder, '_cmd_SWITCH_EXTRUDER', None)
            if switch is not None:
                extruder._cmd_SWITCH_EXTRUDER = self._wrap_switch(switch)

    def _wrap_switch(self, switch):
        def clear_after_switch(*args, **kwargs):
            try:
                return switch(*args, **kwargs)
            finally:
                # A failure in the stock cleanup can skip the final set_grab_complete.
                self._clear_switch_start()

        return clear_after_switch

    def _clear_switch_start(self):
        self._switch_start = None

    def _switching(self):
        return any(
            getattr(self.printer.lookup_object(name, None), 'activating_move', False)
            for name in self.per_tool)

    def _on_exception(self, module_id, index, code, msg, level=2):
        text = str(msg or '').lower()
        name = self._tool_name(index)
        if name is None or name not in self.per_tool:
            return
        if 'park' in text or 'pick' in text or int(module_id or 0) == 523:
            self.per_tool[name]['park_errors'] += 1

    def _on_extruder_activated(self, extruder_name=None):
        start, self._switch_start = self._switch_start, None
        if extruder_name is None:
            toolhead = self.printer.lookup_object('toolhead', None)
            if toolhead is None or not hasattr(toolhead, 'get_extruder'):
                return
            ext = toolhead.get_extruder()
            if ext is None or not hasattr(ext, 'get_name'):
                return
            extruder_name = ext.get_name()
        entry = self.per_tool.get(extruder_name)
        if entry is None:
            return
        entry['switches'] += 1
        # `ACTIVATE_EXTRUDER` sends the same event without moving a tool, so it has no start.
        if start is not None:
            dur = max(0.0, self.reactor.monotonic() - start)
            entry['last_duration_s'] = round(dur, 3)
            entry['max_duration_s'] = round(max(entry['max_duration_s'], dur), 3)
            entry['_total_duration_s'] += dur
            entry['_duration_samples'] += 1
            entry['avg_duration_s'] = round(
                entry['_total_duration_s'] / entry['_duration_samples'], 3)

    def get_status(self, eventtime=None):
        recorder = self.printer.lookup_object('extruder_switch_recorder', None)
        rec_data = getattr(recorder, 'data', {}) if recorder is not None else {}
        tools = {}
        total_switches = 0
        total_park_errors = 0
        for name, item in self.per_tool.items():
            ext_obj = self.printer.lookup_object(name, None)
            rec = rec_data.get(name, {}) if isinstance(rec_data, dict) else {}
            switches = max(item['switches'], int(rec.get('switch_count', 0) or 0))
            retries = max(item['retry_count'], int(rec.get('retry_count', 0) or 0))
            rec_errs = int(rec.get('error_count', 0) or 0)
            live_errs = int(getattr(ext_obj, 'park_exception_cnt', 0) or 0)
            park_errors = max(item['park_errors'], rec_errs, live_errs)
            fan_errors = max(item['fan_errors'], int(rec.get('fan_error_count', 0) or 0))
            tools[name] = {
                'switches': switches,
                'retry_count': retries,
                'park_errors': park_errors,
                'fan_errors': fan_errors,
                'last_duration_s': item['last_duration_s'],
                'avg_duration_s': item['avg_duration_s'],
                'max_duration_s': item['max_duration_s'],
            }
            total_switches += switches
            total_park_errors += park_errors
        return {
            'total_switches': total_switches,
            'total_park_errors': total_park_errors,
            'tools': tools,
        }


def load_config(config):
    return U1ToolchangeStats(config)
