#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
"""Tests which configs make 20-smart-flow-vars.sh link its [save_variables] section."""

import os
import pathlib
import subprocess
import tempfile
import unittest

HOOK = (pathlib.Path(__file__).resolve().parents[1]
        / "root/etc/hooks/klipper.d/20-smart-flow-vars.sh")
SECTION = "[save_variables]\nfilename: /tmp/vars.cfg\n"


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.config = pathlib.Path(tmp.name)
        self.klipper = self.config / "extended/klipper"
        self.klipper.mkdir(parents=True)
        self.link = self.klipper / "smart_flow_save_variables.cfg"
        self.write("printer.cfg", "[include extended/klipper/*.cfg]\n")
        self.write("extended/klipper/smart_flow_calibration.cfg", "[gcode_macro X]\ngcode:\n")

    def write(self, name, text):
        (self.config / name).parent.mkdir(parents=True, exist_ok=True)
        (self.config / name).write_text(text)

    def linked(self, action="start"):
        # S60klipper sources the hook, so do the same
        subprocess.run(["sh", "-c", 'set -- "$1" "$2"; hook=$2; . "$hook"', "S60klipper", action, str(HOOK)],
                       env={**os.environ, "SMART_FLOW_CONFIG_DIR": str(self.config)},
                       check=True, stdout=subprocess.DEVNULL)
        return self.link.is_symlink()

    def test_links_when_enabled(self):
        self.assertTrue(self.linked())
        self.assertTrue(self.linked())  # its own link is not a conflict
        self.assertTrue(self.linked("restart"))

    def test_removes_the_link_when_disabled(self):
        self.linked()
        (self.klipper / "smart_flow_calibration.cfg").unlink()
        self.assertFalse(self.linked())

    def test_stop_changes_nothing(self):
        self.assertFalse(self.linked("stop"))

    def test_other_section_wins(self):
        for name in ("printer.cfg", "extended/klipper/custom.cfg", "macros/deep/vars.cfg"):
            with self.subTest(name):
                self.setUp()
                self.linked()
                self.write(name, SECTION)
                self.assertFalse(self.linked())

    def test_ignores_comments_and_default_files(self):
        self.write("extended/klipper/custom.cfg", "#" + SECTION)
        self.write("printer.cfg.default", SECTION)
        self.assertTrue(self.linked())

    def test_multiace(self):
        self.write("extended/ace.cfg", SECTION)
        ace_link = self.klipper / "multiace.cfg"
        ace_link.symlink_to(self.config / "extended/ace.cfg")
        self.assertFalse(self.linked())
        ace_link.unlink()  # multiACE disabled: ace.cfg stays, but is not loaded
        self.assertTrue(self.linked())
        self.write("printer.cfg", "[include extended/ace.cfg]\n")
        self.assertFalse(self.linked())


if __name__ == "__main__":
    unittest.main()
