#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for the USB trigger files that `S49extended-config` handles."""

import configparser
import os
import shlex
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
INIT_SCRIPT = os.path.join(OVERLAY_DIR, "root/etc/init.d/S49extended-config")
EXTENDED_CONFIG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-config.py")
DEFAULT_DIR = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/extended")
SYNC_CONFIG = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/bin/sync-extended-config")
FORCE_CLEANUP = os.path.join(
    OVERLAY_DIR, "root/usr/local/share/firmware-config/force-cleanup.sha256"
)


class UsbEnableSshTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="test-usb-enable-ssh-")
        self.udisk = os.path.join(self.tmpdir, "udisk")
        self.oem = os.path.join(self.tmpdir, "oem")
        self.extended = os.path.join(self.oem, "printer_data/config/extended")
        os.makedirs(self.udisk)
        os.makedirs(os.path.dirname(self.extended))

        self.log = Path(self.udisk, "enable-ssh-log.txt")
        self.ips = Path(self.tmpdir, "addresses")
        self.ips.touch()
        fake_ip = Path(self.tmpdir, "ip")
        fake_ip.write_text(f"#!/bin/sh\ncat {shlex.quote(str(self.ips))}\n")
        fake_ip.chmod(0o755)
        fake_sync = Path(self.tmpdir, "sync")
        fake_sync.write_text("#!/bin/sh\nexit 0\n")
        fake_sync.chmod(0o755)
        self.listener = socket.socket()
        self.addCleanup(self.listener.close)
        self.listener.bind(("127.0.0.1", 0))
        self.listener.settimeout(3)

        # Wrapper so the script invokes `extended-config.py` with the active Python
        # interpreter and without writing bytecode.
        self.reboots = os.path.join(self.tmpdir, "reboots")
        self.reboot_cmd = os.path.join(self.tmpdir, "reboot.sh")
        with open(self.reboot_cmd, "w", encoding="utf-8") as f:
            f.write(f"#!/bin/sh\necho reboot >> {shlex.quote(self.reboots)}\n")
        os.chmod(self.reboot_cmd, 0o755)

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

    def _run_init_script(self, config_cmd=None, background=False, timeout=None):
        with open(INIT_SCRIPT, "r", encoding="utf-8") as f:
            script = f.read()

        # Keep the real socket probe on an isolated port. Shorten retries for tests.
        if timeout is None:
            timeout = 5 if background else 0.2
        replacements = [
            ('("127.0.0.1", 22)', repr(self.listener.getsockname())),
            ("time.monotonic() + 90", f"time.monotonic() + {timeout}"),
            ("min(2, deadline", "min(0.05, deadline"),
            ("python3 - <<", f"{shlex.quote(sys.executable)} - <<"),
            ("/usr/local/share/firmware-config/bin/sync-extended-config", SYNC_CONFIG),
            ("/usr/local/share/firmware-config/extended", DEFAULT_DIR),
            ("/usr/local/share/firmware-config/force-cleanup.sha256", FORCE_CLEANUP),
            ("/usr/local/bin/extended-config.py", config_cmd or self.config_wrapper),
            ("/mnt/udisk", self.udisk),
            ("/run/forgeu1-https-recover", os.path.join(self.tmpdir, "https-recover")),
            ("/etc/init.d/S99syncthing", os.path.join(self.tmpdir, "syncthing")),
            ("/oem", self.oem),
            ("/sbin/reboot", self.reboot_cmd),
            ('chown -R lava:lava "$EXTENDED_DIR"', "true"),
        ]
        for old, new in replacements:
            self.assertIn(old, script, f"Expected literal {old!r} in S49extended-config")
            script = script.replace(old, new)

        if not background:
            script = script.replace("\nexit 0", "\nwait\nexit 0")

        run_script = os.path.join(self.tmpdir, "S49extended-config")
        with open(run_script, "w", encoding="utf-8") as f:
            f.write(script)
        os.chmod(run_script, 0o755)

        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PATH"] = f"{self.tmpdir}:{env.get('PATH', '')}"
        result = subprocess.run(
            ["bash", run_script, "start"],
            capture_output=True,
            text=True,
            env=env,
            timeout=3,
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

    def test_reseed_dangling_config_before_enabling_ssh(self):
        os.mkdir(self.extended)
        cfg = Path(self.extended, "extended2.cfg")
        cfg.symlink_to("missing.cfg")
        trigger = Path(self.udisk, "enable-ssh.txt")
        trigger.touch()
        self._run_init_script()
        self.assertTrue(cfg.is_file())
        self.assertFalse(cfg.is_symlink())
        self.assertEqual(self._get_ssh_value(), "true")
        defaults = configparser.ConfigParser()
        with Path(DEFAULT_DIR, cfg.name).open(encoding="utf-8") as f:
            defaults.read_file(f)
        defaults["remote_access"]["ssh"] = "true"
        reseeded = configparser.ConfigParser()
        with cfg.open(encoding="utf-8") as f:
            reseeded.read_file(f)
        self.assertEqual(reseeded, defaults)
        self.assertFalse(os.path.lexists(trigger))

    def test_enable_ssh_txt(self):
        trigger = os.path.join(self.udisk, "enable-ssh.txt")
        self._touch(trigger)

        self.ips.write_text(
            "2: eth0    inet 192.168.1.42/24 brd 192.168.1.255 scope global eth0\n"
            "3: wlan0   inet 10.0.0.15/24 brd 10.0.0.255 scope global wlan0\n"
        )
        result = self._run_init_script()

        self.assertIn("Enabling SSH from USB trigger...", result.stdout)
        self.assertEqual(self._get_ssh_value(), "true")
        self.assertFalse(os.path.exists(trigger))
        self.assertTrue(os.path.exists(os.path.join(self.extended, "extended2.cfg.default")))

        log_path = os.path.join(self.udisk, "enable-ssh-log.txt")
        self.assertTrue(os.path.isfile(log_path))
        with open(log_path, "r", encoding="utf-8") as f:
            log_text = f.read()
        self.assertIn("timestamp:", log_text)
        self.assertIn("UTC", log_text)
        self.assertIn("ssh_enable: ok (remote_access.ssh=true)", log_text)
        self.assertIn("eth0: 192.168.1.42", log_text)
        self.assertIn("wlan0: 10.0.0.15", log_text)
        self.assertIn("diagnostics: timed out", log_text)
        self.assertIn("dropbear: not ready", log_text)

    def _answer(self, banner=b"SSH-2.0-dropbear_2022.83"):
        conn, _ = self.listener.accept()
        with conn:
            conn.sendall(banner + b"\r\n")

    def _finished_log(self):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if self.log.exists() and "wlan0:" in self.log.read_text():
                return self.log.read_text()
            time.sleep(0.01)
        self.fail("USB diagnostics did not finish")

    def test_boot_returns_before_dropbear_answers(self):
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))
        self.ips.write_text("2: eth0 inet 192.0.2.7/24 scope global eth0\n")
        self.listener.listen()
        self._run_init_script(background=True)

        # S50dropbear can only answer after S49 exits and releases the boot pipes.
        self.assertEqual(self._get_ssh_value(), "true")
        self._answer(b"not an SSH banner")
        self._answer()
        log = self._finished_log()
        self.assertIn("dropbear: ready", log)
        self.assertIn("eth0: 192.0.2.7", log)
        self.assertNotIn("timed out", log)

    def test_slow_banner_cannot_extend_deadline(self):
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))
        self.ips.write_text("2: eth0 inet 192.0.2.7/24 scope global eth0\n")
        self.listener.listen()
        self._run_init_script(background=True, timeout=1)

        conn, _ = self.listener.accept()
        with conn:
            conn.sendall(b"SSH-2.0-dropbear_")
            # Keep each read active past the total budget without completing the line.
            for _ in range(25):
                if "diagnostics: timed out" in self.log.read_text():
                    break
                try:
                    conn.sendall(b"x")
                except OSError:
                    break
                time.sleep(0.1)
            else:
                self.fail("Slow banner extended the diagnostic deadline")
        log = self._finished_log()
        self.assertIn("diagnostics: timed out", log)
        self.assertIn("dropbear: not ready", log)

    def test_waits_for_dhcp_after_dropbear_answers(self):
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))
        self.ips.write_text("1: lo inet 127.0.0.1/8 scope host lo\n")
        self.listener.listen()
        self._run_init_script(background=True)

        # The first address lookup has finished. Hold its reply until DHCP is visible.
        conn, _ = self.listener.accept()
        with conn:
            self.ips.write_text("3: wlan0 inet 192.0.2.8/24 scope global wlan0\n")
            conn.sendall(b"SSH-2.0-dropbear_2022.83\r\n")
        self._answer()
        log = self._finished_log()
        self.assertIn("dropbear: ready", log)
        self.assertIn("eth0: none", log)
        self.assertIn("wlan0: 192.0.2.8", log)
        self.assertNotIn("timed out", log)

    def test_log_replaced_while_waiting_does_not_redirect_output(self):
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))
        self.ips.write_text("2: eth0 inet 192.0.2.7/24 scope global eth0\n")
        self.listener.listen()
        self._run_init_script(background=True)

        outside = Path(self.tmpdir, "outside")
        outside.write_text("original\n")
        self._answer(b"not ready")
        original = self.log
        self.log = original.rename(original.with_suffix(".saved"))
        original.symlink_to(outside)
        self._answer()

        self.assertIn("dropbear: ready", self._finished_log())
        self.assertEqual(outside.read_text(), "original\n")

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

    def _read_only_udisk(self):
        os.chmod(self.udisk, 0o555)
        self.addCleanup(shutil.rmtree, self.tmpdir, ignore_errors=True)
        self.addCleanup(os.chmod, self.udisk, 0o755)

    def test_recovery_disables_optional_services_and_preserves_syncthing_files(self):
        service = os.path.join(self.tmpdir, "syncthing")
        calls = os.path.join(self.tmpdir, "calls")
        with open(service, "w") as f:
            f.write(f'#!/bin/sh\necho "$1" >> {shlex.quote(calls)}\n')
        os.chmod(service, 0o755)
        data = os.path.join(self.oem, "printer_data", "syncthing")
        os.makedirs(data)
        self._touch(os.path.join(data, "keep"))
        recovery = os.path.join(self.tmpdir, "https-recover")
        for trigger in ("extended-recover.txt", "full-recover.txt"):
            with self.subTest(trigger=trigger):
                for flag in (".persist_udev", ".debug"):
                    self._touch(os.path.join(self.oem, flag))
                self._touch(os.path.join(self.udisk, trigger))
                self._run_init_script()
                self.assertTrue(os.path.isfile(recovery))
                self.assertTrue(os.path.isfile(os.path.join(data, "keep")))
                with open(calls) as f:
                    self.assertEqual(f.read(), "stop\n")
                for flag in (".persist_udev", ".debug"):
                    self.assertFalse(os.path.exists(os.path.join(self.oem, flag)))
                os.unlink(calls)
                os.unlink(recovery)

    def test_full_recover_reboots_once(self):
        trigger = os.path.join(self.udisk, "full-recover.txt")
        self._touch(trigger)
        self._touch(os.path.join(self.oem, ".printer_data"))
        os.makedirs(self.extended)

        self._run_init_script()
        self.assertTrue(os.path.exists(self.reboots))
        self.assertFalse(os.path.exists(trigger))
        self.assertFalse(os.path.exists(os.path.join(self.oem, ".printer_data")))

        os.unlink(self.reboots)
        self._run_init_script()
        self.assertFalse(os.path.exists(self.reboots))
        self.assertTrue(os.path.isdir(f"{self.extended}.backup.1"))

    @unittest.skipIf(os.geteuid() == 0, "root can delete from a read-only folder")
    def test_read_only_recovery_triggers_do_not_loop(self):
        for name in ("full-recover.txt", "full-recover.txt.txt", "extended-recover.txt"):
            self._touch(os.path.join(self.udisk, name))
        self._touch(os.path.join(self.oem, ".printer_data"))
        self._read_only_udisk()

        for _ in range(2):
            result = self._run_init_script()
            self.assertIn("Warning: cannot delete full-recover.txt", result.stderr)
            self.assertIn("Warning: cannot delete extended-recover.txt", result.stderr)

        self.assertFalse(os.path.exists(self.reboots))
        self.assertTrue(os.path.exists(os.path.join(self.oem, ".printer_data")))
        self.assertFalse(os.path.exists(f"{self.extended}.backup.1"))

    @unittest.skipIf(os.geteuid() == 0, "root can delete from a read-only folder")
    def test_oem_flag_still_recovers_once_with_a_read_only_trigger(self):
        os.makedirs(self.extended)
        self._touch(os.path.join(self.udisk, "extended-recover.txt"))
        self._touch(os.path.join(self.oem, ".extended-recover"))
        self._read_only_udisk()

        self._run_init_script()
        self._run_init_script()

        self.assertTrue(os.path.isdir(f"{self.extended}.backup.1"))
        self.assertFalse(os.path.exists(f"{self.extended}.backup.2"))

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

        log_path = os.path.join(self.udisk, "enable-ssh-log.txt")
        self.assertTrue(os.path.isfile(log_path))
        with open(log_path, "r", encoding="utf-8") as f:
            log_text = f.read()
        self.assertIn("ssh_enable: failed", log_text)

    def test_keeps_trigger_when_config_does_not_parse(self):
        os.makedirs(self.extended)
        with open(os.path.join(self.extended, "extended2.cfg"), "w", encoding="utf-8") as f:
            f.write("[web]\nthis line does not parse\n\n[remote_access]\nssh: false\n")
        trigger = os.path.join(self.udisk, "enable-ssh.txt")
        self._touch(trigger)

        result = self._run_init_script()

        self.assertTrue(os.path.exists(trigger))
        self.assertIn("Warning: SSH is not enabled", result.stderr)
        with open(os.path.join(self.udisk, "enable-ssh-log.txt"), "r", encoding="utf-8") as f:
            log_lines = f.read().splitlines()
        ssh_line = next(line for line in log_lines if line.startswith("ssh_enable:"))
        self.assertIn("ssh_enable: failed", ssh_line)
        self.assertIn("this line does not parse", ssh_line)
        self.assertIn("extended-recover.txt", ssh_line)

    def test_enable_ssh_log_replaces_symlink(self):
        outside = os.path.join(self.tmpdir, "outside-target.txt")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("original\n")
        log_path = os.path.join(self.udisk, "enable-ssh-log.txt")
        os.symlink(outside, log_path)
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))

        self._run_init_script()

        self.assertFalse(os.path.islink(log_path))
        with open(outside, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), "original\n")

    @unittest.skipIf(os.geteuid() == 0, "root can write to a read-only folder")
    def test_read_only_udisk_enable_ssh_does_not_fail(self):
        self._touch(os.path.join(self.udisk, "enable-ssh.txt"))
        self._read_only_udisk()

        self._run_init_script()

        self.assertEqual(self._get_ssh_value(), "true")
        self.assertFalse(os.path.exists(os.path.join(self.udisk, "enable-ssh-log.txt")))

    def test_extended_recover_clears_modular_state(self):
        mod_ext = os.path.join(self.oem, "modules", "extended")
        mod_pkg = os.path.join(self.oem, "modules", "extended-pkg")
        os.makedirs(mod_ext)
        os.makedirs(mod_pkg)
        active = os.path.join(mod_ext, "active")
        os.symlink("layer-2.2.0-bloodf-2", active)
        pending = os.path.join(mod_ext, ".boot-pending")
        override = os.path.join(mod_pkg, "helixscreen.override")
        self._touch(pending)
        self._touch(override)
        self._touch(os.path.join(self.udisk, "extended-recover.txt"))

        self._run_init_script()

        self.assertFalse(os.path.lexists(active))
        self.assertFalse(os.path.exists(pending))
        self.assertFalse(os.path.exists(override))


if __name__ == "__main__":
    unittest.main(verbosity=2)
