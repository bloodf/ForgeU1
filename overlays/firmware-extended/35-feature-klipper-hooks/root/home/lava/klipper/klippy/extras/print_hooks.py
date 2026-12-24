# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Error-isolated execution of print lifecycle gcode_macro hooks."""

import logging


class PrintHooks:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.enabled = config.getboolean("enabled", True)
        self.gcode = self.printer.lookup_object("gcode")
        self.gcode.register_command(
            "RUN_PRINT_HOOKS",
            self.cmd_RUN_PRINT_HOOKS,
            desc=self.cmd_RUN_PRINT_HOOKS_help,
        )

    def get_status(self, eventtime):
        return {"enabled": self.enabled}

    cmd_RUN_PRINT_HOOKS_help = (
        "Run matching gcode_macro hooks in sorted order with per-hook error isolation"
    )

    def cmd_RUN_PRINT_HOOKS(self, gcmd):
        prefix = gcmd.get("PREFIX").strip()
        if not prefix:
            raise gcmd.error("PREFIX must not be empty")
        if not self.enabled:
            return

        section_prefix = ("gcode_macro " + prefix).lower()
        macros = sorted(
            section_name[len("gcode_macro "):].strip()
            for section_name, _ in self.printer.lookup_objects("gcode_macro")
            if section_name.lower().startswith(section_prefix)
        )

        for macro_name in macros:
            try:
                self.gcode.run_script_from_command(macro_name)
            except Exception as exc:
                logging.exception("print_hooks: hook '%s' failed", macro_name)
                self.gcode.respond_info(
                    "print_hooks: hook '%s' failed: %s" % (macro_name, exc)
                )
                if hasattr(self.printer, "is_shutdown") and self.printer.is_shutdown():
                    break


def load_config(config):
    return PrintHooks(config)
