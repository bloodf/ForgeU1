# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import logging

from . import filament_protocol, print_task_config

class SpoolLink:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        self.printer.lookup_object('webhooks').register_endpoint(
            'spoollink/set', self._handle_set)

    def _handle_set(self, web_request):
        wh = self.printer.lookup_object('webhooks')
        if not wh.has_remote_method('spoollink_resolve_spool'):
            raise web_request.error('spoollink not supported')

        channel = web_request.get_int('channel')
        message = web_request.get_str('message', '')
        status = web_request.get_str('status', 'ok')

        if status == 'error':
            logging.warning('[spoollink] ch%d error: %s', channel, message)
            self.gcode.respond_raw('!! %s' % message)
            web_request.send({})
            return

        if message:
            logging.info('[spoollink] ch%d: %s', channel, message)
        ptc = self.printer.lookup_object('print_task_config')
        if status == 'clear':
            try:
                self._clear_spool(ptc, channel)
            except Exception as e:
                # Any other exception type would shut Klipper down
                raise web_request.error('spoollink clear failed: %s' % e)
        else:
            raw_info = web_request.get('info', {})
            if not isinstance(raw_info, dict):
                raise web_request.error('info must be a dict')
            try:
                info = dict(filament_protocol.FILAMENT_INFO_STRUCT)
                info.update(raw_info)
                ptc._rfid_filament_info_update_cb(channel, info, is_clear=True)
            except Exception as e:
                # Any other exception type would shut Klipper down
                raise web_request.error('spoollink set failed: %s' % e)
        self.gcode.respond_raw('// %s' % message)
        web_request.send({})

    # Does what `SET_PRINT_FILAMENT_CONFIG CONFIG_EXTRUDER=<channel>
    # FILAMENT_SPOOL_ID=0 FORCE=1` does, except for its `FLOW_RESET_K`: that is
    # G-code, and would wait for a running load or print. The filament type is
    # unchanged, so the flow calibration still applies.
    def _clear_spool(self, ptc, channel):
        if not 0 <= channel < print_task_config.PHYSICAL_EXTRUDER_NUM:
            raise ValueError('channel[%d] is out of range' % channel)
        # Replaced in one step, as the command does. Nothing here yields to the
        # reactor, so a running G-code command cannot interleave.
        config = ptc.get_print_task_config()
        config['filament_official'][channel] = False
        config['filament_sku'][channel] = 0
        config['filament_spool_id'][channel] = 0
        ptc.print_task_config = config
        ptc.backup_filament_info(channel)
        ptc.update_filament_edit_flag()
        if not self.printer.update_snapmaker_config_file(
                ptc.config_path, ptc.print_task_config,
                print_task_config.DEFAULT_PRINT_TASK_CONFIG):
            logging.error('[spoollink] save print_task_config failed')

def load_config(config):
    return SpoolLink(config)
