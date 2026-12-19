#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for USB `enable-ssh.txt` handling in `S49extended-config`."""

import configparser
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
INIT_SCRIPT = os.path.join(OVERLAY_DIR, "root/etc/init.d/S49extended-config")
EXTENDED_CONFIG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-config.py")
DEFAULT_DIR = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/extended")
FORCE_CLEANUP = os.path.join(
    OVERLAY_DIR, "root/usr/local/share/firmware-config/force-cleanup.sha256"
)


class UsbEnableSshTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="test-usb-enable-ssh-")
        self.udisk = os.path.join(self.tmpdir, "udisk")
        self.oem = os.path.join(self.tmpdir, "oem")
        self.extended = os.path.join(self.tmpdir, "extended")
        os.makedirs(self.udisk)
        os.makedirs(self.oem)

        # Wrapper so the script invokes `extended-config.py` with the active Python
        # interpreter and without writing bytecode.
        self.config_wrapper = os.path.join(self.tmpdir, "extended-config-wrapper.sh")
        with open(self.config_wrapper, "w", encoding="utf-8") as f:
            f.write(
                "#!/bin/sh\n"
                f"exec {shlex.quote(sys.executable)} -B "
                f"{shlex.quote(EXTENDED_CONFIG_PY)} \"$@\"\n"
            )
        os.chmod(self.config_wrapper, 0o755)

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _run_init_script(self, config_cmd=None):
        with open(INIT_SCRIPT, "r", encoding="utf-8") as f:
            script = f.read()

        replacements = [
            ("/usr/local/share/firmware-config/extended", DEFAULT_DIR),
            ("/usr/local/share/firmware-config/force-cleanup.sha256", FORCE_CLEANUP),
            ("/home/lava/printer_data/config/extended", self.extended),
            ("/usr/local/bin/extended-config.py", config_cmd or self.config_wrapper),
            ("/mnt/udisk", self.udisk),
            ("/oem", self.oem),
            ('chown -R lava:lava "$EXTENDED_DIR"', "true"),
        ]
        for old, new in replacements:
            self.assertIn(old, script, f"Expected literal {old!r} in S49extended-config")
            script = script.replace(old, new)

        run_script = os.path.join(self.tmpdir, "S49extended-config")
        with open(run_script, "w", encoding="utf-8") as f:
            f.write(script)
        os.chmod(run_script, 0o755)

        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run(
            ["bash", run_script, "start"],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"S49extended-config exited {result.returncode}\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        return result

    def _get_ssh_value(self):
        cfg_path = os.path.join(self.extended, "extended2.cfg")

        # Verify strict INI parsing (catches duplicate keys or malformed sections).
        parser = configparser.ConfigParser(strict=True)
        with open(cfg_path, "r", encoding="utf-8") as f:
            parser.read_file(f)
        parsed = parser.get("remote_access", "ssh").strip()

        # Verify the exact command S50dropbear runs.
        res = subprocess.run(
            [sys.executable, "-B", EXTENDED_CONFIG_PY, "get", cfg_path, "remote_access", "ssh", "false"],
            capture_output=True,
            text=True,
            check=True,
        )
        cli_val = res.stdout.strip()
        self.assertEqual(parsed, cli_val)
        return cli_val

    def _touch(self, path):
        with open(path, "w", encoding="utf-8"):
            pass

    def test_enable_ssh_txt(self):
        trigger = os.path.join(self.udisk, "enable-ssh.txt")
        self._touch(trigger)

        result = self._run_init_script()

        self.assertIn("Enabling SSH from USB trigger...", result.stdout)
        self.assertEqual(self._get_ssh_value(), "true")
        self.assertFalse(os.path.exists(trigger))
        self.assertTrue(os.path.exists(os.path.join(self.extended, "extended2.cfg.default")))

    def test_enable_ssh_double_extension(self):
        trigger = os.path.join(self.udisk, "enable-ssh.txt.txt")
        self._touch(trigger)

        result = self._run_init_script()

        self.assertIn("Enabling SSH from USB trigger...", result.stdout)
        self.assertEqual(self._get_ssh_value(), "true")
        self.assertFalse(os.path.exists(trigger))

    def test_extended_recover_with_enable_ssh(self):
        # Seed an existing customized extended config before recovery.
        os.makedirs(self.extended)
        old_cfg = os.path.join(self.extended, "extended2.cfg")
        with open(old_cfg, "w", encoding="utf-8") as f:
            f.write("[web]\nfrontend: mainsail\n\n[remote_access]\nssh: false\n")
        marker = os.path.join(self.extended, "custom-marker.txt")
        self._touch(marker)

        recover_trigger = os.path.join(self.udisk, "extended-recover.txt")
        ssh_trigger = os.path.join(self.udisk, "enable-ssh.txt")
        self._touch(recover_trigger)
        self._touch(ssh_trigger)

        self._run_init_script()

        backup_dir = f"{self.extended}.backup.1"
        self.assertTrue(os.path.isdir(backup_dir))
        self.assertTrue(os.path.exists(os.path.join(backup_dir, "custom-marker.txt")))
        self.assertFalse(os.path.exists(marker))

        # Defaults restored while SSH is enabled.
        parser = configparser.ConfigParser(strict=True)
        with open(os.path.join(self.extended, "extended2.cfg"), "r", encoding="utf-8") as f:
            parser.read_file(f)
        self.assertEqual(parser.get("web", "frontend").strip(), "fluidd")
        self.assertEqual(self._get_ssh_value(), "true")

        self.assertFalse(os.path.exists(recover_trigger))
        self.assertFalse(os.path.exists(ssh_trigger))

    def test_default_without_triggers(self):
        self._run_init_script()

        self.assertEqual(self._get_ssh_value(), "false")

    def test_keeps_trigger_when_config_update_fails(self):
        failing_cmd = os.path.join(self.tmpdir, "fail-config.sh")
        with open(failing_cmd, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(failing_cmd, stat.S_IRWXU)

        trigger = os.path.join(self.udisk, "enable-ssh.txt")
        self._touch(trigger)

        result = self._run_init_script(config_cmd=failing_cmd)

        self.assertTrue(os.path.exists(trigger))
        self.assertIn("Warning: failed to enable SSH", result.stderr)
        self.assertEqual(self._get_ssh_value(), "false")


if __name__ == "__main__":
    unittest.main(verbosity=2)
