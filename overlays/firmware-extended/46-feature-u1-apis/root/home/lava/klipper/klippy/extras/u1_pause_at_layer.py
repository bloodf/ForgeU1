# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Non-destructive pause-at-layer status bridge aligned with stock `fluidd.cfg`."""


class U1PauseAtLayer:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        self.enabled = False
        self.target_layer = 0
        self.pause_next_layer = False
        self.macro_name = 'PAUSE'
        self.printer.register_event_handler('klippy:ready', self._handle_ready)

    def _handle_ready(self):
        # Register fallback commands only if fluidd.cfg did not define them.
        handlers = getattr(self.gcode, 'gcode_handlers', {})
        if 'SET_PAUSE_AT_LAYER' not in handlers:
            self.gcode.register_command(
                'SET_PAUSE_AT_LAYER', self.cmd_SET_PAUSE_AT_LAYER,
                desc="Enable/disable a pause when a target layer is reached")
        if 'SET_PAUSE_NEXT_LAYER' not in handlers:
            self.gcode.register_command(
                'SET_PAUSE_NEXT_LAYER', self.cmd_SET_PAUSE_NEXT_LAYER,
                desc="Enable/disable a pause at the next layer")

    def cmd_SET_PAUSE_AT_LAYER(self, gcmd):
        if gcmd.get('ENABLE', None) is not None:
            self.enabled = gcmd.get_int('ENABLE', 0) != 0
        else:
            self.enabled = gcmd.get('LAYER', None) is not None
        if gcmd.get('LAYER', None) is not None:
            self.target_layer = gcmd.get_int('LAYER', 0, minval=0)
        if gcmd.get('MACRO', None) is not None:
            self.macro_name = gcmd.get('MACRO')

    def cmd_SET_PAUSE_NEXT_LAYER(self, gcmd):
        self.pause_next_layer = gcmd.get_int('ENABLE', 1) != 0
        if gcmd.get('MACRO', None) is not None:
            self.macro_name = gcmd.get('MACRO')

    def get_status(self, eventtime=None):
        enabled = self.enabled
        target_layer = self.target_layer
        pause_next = self.pause_next_layer
        macro_name = self.macro_name
        current_layer = 0
        total_layer = 0

        macro = self.printer.lookup_object('gcode_macro SET_PRINT_STATS_INFO', None)
        if macro is not None:
            variables = getattr(macro, 'variables', None)
            if variables is None:
                try:
                    variables = macro.get_status(eventtime)
                except Exception:
                    variables = {}
            pal = variables.get('pause_at_layer') or {}
            pnl = variables.get('pause_next_layer') or {}
            if isinstance(pal, dict):
                enabled = bool(pal.get('enable', enabled))
                target_layer = int(pal.get('layer', target_layer) or 0)
                macro_name = str(pal.get('call', macro_name))
            if isinstance(pnl, dict):
                pause_next = bool(pnl.get('enable', pause_next))

        print_stats = self.printer.lookup_object('print_stats', None)
        if print_stats is not None:
            current_layer = int(getattr(print_stats, 'info_current_layer', 0) or 0)
            total_layer = int(getattr(print_stats, 'info_total_layer', 0) or 0)
            if not current_layer and hasattr(print_stats, 'get_status'):
                try:
                    info = (print_stats.get_status(eventtime) or {}).get('info') or {}
                    current_layer = int(info.get('current_layer') or 0)
                    total_layer = int(info.get('total_layer') or 0)
                except Exception:
                    pass

        return {
            'enabled': bool(enabled),
            'target_layer': int(target_layer),
            'current_layer': int(current_layer),
            'total_layer': int(total_layer),
            'pause_next_layer': bool(pause_next),
            'macro': macro_name,
        }


def load_config(config):
    return U1PauseAtLayer(config)
