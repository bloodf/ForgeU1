#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run the boot hook with a temporary filesystem and a recording udevadm."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1] / "root"
SHARE = ROOT / "usr/local/share/firmware-config"
HUB = 'SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"'
TTY = 'SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"'


class USBRulesTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.tmp = Path(work.name)
        self.source = self.tmp / "oem/printer_data/config/extended/udev.d"
        self.source.mkdir(parents=True)
        self.rule = self.source / "hub.rules"
        self.flag = self.tmp / "oem/.persist_udev"
        self.target = self.tmp / "run/udev/rules.d/99-forgeu1.rules"
        self.log = self.tmp / "calls"
        (self.tmp / "run").mkdir()
        command = self.tmp / "usr/bin/udevadm"
        command.parent.mkdir(parents=True)
        command.write_text(f'#!/bin/sh\necho "$*" >> "{self.log}"\n')
        command.chmod(0o755)
        script = self.tmp / "rules.py"

        def local(text):
            return (text.replace("/usr/bin/python3", sys.executable)
                    .replace("/usr/local/share/firmware-config/udev-rules.py", str(script))
                    .replace("/usr/bin/udevadm", str(command))
                    .replace("/oem/", str(self.tmp / "oem") + "/")
                    .replace("/run/", str(self.tmp / "run") + "/"))

        script.write_text(local((SHARE / "udev-rules.py").read_text()))
        self.hook = local((ROOT / "etc/hooks/klipper.d/01-udev-rules.sh").read_text())
        settings = yaml.safe_load(local((SHARE / "functions/34_settings_udev.yaml").read_text()))
        self.setting = settings["settings"]["tweaks"]["items"]["usb-device-rules"]
        self.enable = self.setting["options"]["enabled"]["cmd"]

    def test_older_base_recovery_moves_extended_directory(self):
        self.rule.write_text(TTY)
        subprocess.run(self.enable, check=True)
        self.source.parent.rename(self.source.parent.with_name("extended.backup.1"))
        subprocess.run(["sh", "-c", self.hook, "hook", "start"], check=True)
        self.assertFalse(self.flag.exists())
        self.assertFalse(self.target.exists())
        self.assertFalse(self.log.exists())

    def test_approved_rules_load_once_at_boot(self):
        self.assertTrue(self.setting["block_while_printing"])
        self.assertEqual(self.setting["default"], "disabled")
        self.rule.write_text(f"# USB\n{HUB}\n{TTY}\n{TTY}\n")
        subprocess.run(self.enable, check=True)
        self.assertTrue(self.flag.exists())
        self.assertFalse(self.target.exists())
        for action in ("stop", "start", "start"):
            subprocess.run(["sh", "-c", self.hook, "hook", action], check=True)
        self.assertEqual(self.target.read_text(), f"{HUB}\n{TTY}\n")
        self.assertEqual(self.log.read_text().splitlines(), [
            "control --reload-rules",
            "trigger --action=change --subsystem-match=usb --attr-match=idVendor=2148 --attr-match=idProduct=7022",
            "trigger --action=change --subsystem-match=tty --sysname-match=ttyUSB*",
        ])
        subprocess.run(self.setting["options"]["disabled"]["cmd"], check=True)
        self.assertFalse(self.flag.exists())
        self.assertFalse((self.tmp / "oem/.debug").exists())

    def test_revalidate_at_boot_and_reject_whole_set_on_error(self):
        self.rule.write_text(HUB)
        subprocess.run(self.enable, check=True)
        (self.source / "invalid.rules").write_text('RUN+="unsupported"')
        subprocess.run(["sh", "-c", self.hook, "hook", "start"], check=True, capture_output=True)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.log.exists())

    def test_no_symlinks_or_unsuitable_rules(self):
        for content in ("", TTY.replace("0660", "0666"), HUB + ', RUN+="unsupported"', "#" * 4097):
            self.rule.write_text(content)
            self.assertNotEqual(subprocess.run(self.enable, capture_output=True).returncode, 0)
        other = self.tmp / "other"
        other.write_text(HUB)
        self.rule.unlink()
        self.rule.symlink_to(other)
        self.assertNotEqual(subprocess.run(self.enable, capture_output=True).returncode, 0)
        self.assertFalse(self.flag.exists())
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
