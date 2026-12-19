#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for Klipper print_hooks extra."""

import importlib.util
import logging
import pathlib
import unittest


MODULE_PATH = (
    pathlib.Path(__file__).resolve().parents[1]
    / "root/home/lava/klipper/klippy/extras/print_hooks.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("print_hooks", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeCommandError(Exception):
    pass


class FakeGCodeCommand:
    error = FakeCommandError

    def __init__(self, params):
        self._params = dict(params)

    def get(self, name, default=None):
        if name in self._params:
            return self._params[name]
        if default is not None:
            return default
        raise FakeCommandError("Missing parameter '%s'" % (name,))


class FakeGCode:
    def __init__(self, script_handler=None):
        self.commands = {}
        self.executed = []
        self.responses = []
        self._script_handler = script_handler

    def register_command(self, name, func, desc=None):
        self.commands[name] = (func, desc)

    def run_script_from_command(self, script):
        self.executed.append(script)
        if self._script_handler is not None:
            self._script_handler(script)

    def respond_info(self, msg, log=True):
        self.responses.append(msg)


class FakePrinter:
    def __init__(self, gcode, objects=None, shutdown=False):
        self.gcode = gcode
        self._objects = list(objects or [])
        self._shutdown = shutdown

    def lookup_object(self, name, default=None):
        if name == "gcode":
            return self.gcode
        return default

    def lookup_objects(self, module=None):
        if module is None:
            return list(self._objects)
        prefix = module + " "
        return [
            (name, obj)
            for name, obj in self._objects
            if name == module or name.startswith(prefix)
        ]

    def is_shutdown(self):
        return self._shutdown


class FakeConfig:
    def __init__(self, printer, options=None):
        self._printer = printer
        self._options = dict(options or {})

    def get_printer(self):
        return self._printer

    def getboolean(self, option, default=None):
        return self._options.get(option, default)


class PrintHooksTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_sorted_execution_and_prefix_filtering(self):
        gcode = FakeGCode()
        printer = FakePrinter(
            gcode,
            objects=[
                ("gcode_macro", object()),
                ("gcode_macro _PRINT_END_20_SECOND", object()),
                ("gcode_macro _PRINT_START_00_OTHER", object()),
                ("gcode_macro _PRINT_END_10_FIRST", object()),
                ("gcode_macro _PRINT_END_30_THIRD", object()),
                ("heater_bed", object()),
            ],
        )
        hooks = self.mod.load_config(FakeConfig(printer))

        self.assertEqual(hooks.get_status(0.0), {"enabled": True})
        self.assertIn("RUN_PRINT_HOOKS", gcode.commands)

        hooks.cmd_RUN_PRINT_HOOKS(FakeGCodeCommand({"PREFIX": "_PRINT_END_"}))

        self.assertEqual(
            gcode.executed,
            [
                "_PRINT_END_10_FIRST",
                "_PRINT_END_20_SECOND",
                "_PRINT_END_30_THIRD",
            ],
        )
        self.assertEqual(gcode.responses, [])

    def test_failing_hook_is_isolated_and_logged(self):
        def run_handler(macro):
            if macro == "_CANCEL_PRINT_20_BROKEN":
                raise FakeCommandError("boom in hook")

        gcode = FakeGCode(script_handler=run_handler)
        printer = FakePrinter(
            gcode,
            objects=[
                ("gcode_macro _CANCEL_PRINT_30_AFTER", object()),
                ("gcode_macro _CANCEL_PRINT_10_BEFORE", object()),
                ("gcode_macro _CANCEL_PRINT_20_BROKEN", object()),
            ],
        )
        hooks = self.mod.load_config(FakeConfig(printer))

        with self.assertLogs(level=logging.ERROR) as captured:
            hooks.cmd_RUN_PRINT_HOOKS(FakeGCodeCommand({"PREFIX": "_CANCEL_PRINT_"}))
            caller_continued = True

        self.assertTrue(caller_continued)
        self.assertEqual(
            gcode.executed,
            [
                "_CANCEL_PRINT_10_BEFORE",
                "_CANCEL_PRINT_20_BROKEN",
                "_CANCEL_PRINT_30_AFTER",
            ],
        )
        self.assertEqual(len(gcode.responses), 1)
        self.assertIn("_CANCEL_PRINT_20_BROKEN", gcode.responses[0])
        self.assertIn("boom in hook", gcode.responses[0])
        self.assertTrue(
            any("_CANCEL_PRINT_20_BROKEN" in line for line in captured.output)
        )

    def test_disabled_skips_all_hooks(self):
        gcode = FakeGCode()
        printer = FakePrinter(
            gcode,
            objects=[
                ("gcode_macro _PRINT_START_10_A", object()),
                ("gcode_macro _PRINT_START_20_B", object()),
            ],
        )
        hooks = self.mod.load_config(FakeConfig(printer, {"enabled": False}))

        self.assertEqual(hooks.get_status(0.0), {"enabled": False})
        hooks.cmd_RUN_PRINT_HOOKS(FakeGCodeCommand({"PREFIX": "_PRINT_START_"}))

        self.assertEqual(gcode.executed, [])
        self.assertEqual(gcode.responses, [])

    def test_empty_prefix_raises_command_error(self):
        gcode = FakeGCode()
        printer = FakePrinter(gcode)
        hooks = self.mod.load_config(FakeConfig(printer))

        with self.assertRaises(FakeCommandError):
            hooks.cmd_RUN_PRINT_HOOKS(FakeGCodeCommand({"PREFIX": "   "}))

    def test_stops_after_printer_shutdown(self):
        printer_holder = {}

        def run_handler(macro):
            if macro == "_PRINT_END_10_SHUTDOWN":
                printer_holder["printer"]._shutdown = True
                raise RuntimeError("emergency stop")

        gcode = FakeGCode(script_handler=run_handler)
        printer = FakePrinter(
            gcode,
            objects=[
                ("gcode_macro _PRINT_END_10_SHUTDOWN", object()),
                ("gcode_macro _PRINT_END_20_NEVER", object()),
            ],
        )
        printer_holder["printer"] = printer
        hooks = self.mod.load_config(FakeConfig(printer))

        with self.assertLogs(level=logging.ERROR):
            hooks.cmd_RUN_PRINT_HOOKS(FakeGCodeCommand({"PREFIX": "_PRINT_END_"}))

        self.assertEqual(gcode.executed, ["_PRINT_END_10_SHUTDOWN"])


if __name__ == "__main__":
    unittest.main()
