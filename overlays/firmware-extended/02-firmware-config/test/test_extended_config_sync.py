#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Isolated tests for how `S49extended-config` and `S49modular-layer` fill the extended config."""

import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

OVERLAY = Path(__file__).resolve().parents[1]
EXTENDED_INIT = OVERLAY / "root/etc/init.d/S49extended-config"
MODULAR_INIT = OVERLAY.parent / "04-modular-updates/root/etc/init.d/S49modular-layer"
SYNC_CONFIG = OVERLAY / "root/usr/local/share/firmware-config/bin/sync-extended-config"
EXTENDED_CONFIG_PY = OVERLAY / "root/usr/local/bin/extended-config.py"


class ExtendedConfigSyncTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name).resolve()
        self.default = self.tmp / "default"
        (self.default / "klipper").mkdir(parents=True)
        (self.default / "extended2.cfg").write_text("[remote_access]\nssh: false\n")
        (self.default / "klipper/00_keep.cfg").write_text("default\n")
        self.extended = self.tmp / "oem/printer_data/config/extended"
        self.extended.parent.mkdir(parents=True)
        self.outside = self.tmp / "outside"
        self.outside.mkdir()
        self.victim = self.tmp / "victim"
        self.victim.write_text("root only\n")
        self.udisk = self.tmp / "udisk"
        self.udisk.mkdir()
        (self.tmp / "force-cleanup.sha256").touch()
        (self.tmp / "active.json").touch()
        self.chown_log = self.tmp / "chown.log"
        self.chown_log.touch()
        (self.tmp / "bin").mkdir()
        self.stub("chown", f'echo "$*" >> {shlex.quote(str(self.chown_log))}')
        self.stub("extended-module", "exit 0")
        self.stub("sync-config", f'exec {shlex.quote(sys.executable)} -B {shlex.quote(str(SYNC_CONFIG))} "$@"')
        self.stub("extended-config", f'exec {shlex.quote(sys.executable)} -B {shlex.quote(str(EXTENDED_CONFIG_PY))} "$@"')

    def stub(self, name, body):
        path = self.tmp / "bin" / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def run_init(self, init):
        script = init.read_text()
        for old, new in (
            ("/usr/local/share/firmware-config/bin/sync-extended-config", "bin/sync-config"),
            ("/usr/local/share/firmware-config/extended", "default"),
            ("/usr/local/share/firmware-config/force-cleanup.sha256", "force-cleanup.sha256"),
            ("/usr/local/bin/extended-config.py", "bin/extended-config"),
            ("/usr/local/bin/extended-module", "bin/extended-module"),
            ("/run/modular-layer/active.json", "active.json"),
            ("/run/forgeu1-https-recover", "https-recover"),
            ("/etc/init.d/S99syncthing", "syncthing"),
            ("/mnt/udisk", "udisk"),
            ("/oem", "oem"),
        ):
            # `\0` keeps a path that was already replaced from being replaced again.
            script = script.replace(old, f"\0/{new}")
        script = script.replace("\0", str(self.tmp))
        script = script.replace('log_usb_ssh </dev/null', 'echo "$SSH_RESULT" > "$EXTENDED_DIR.ssh" </dev/null')
        result = subprocess.run(["bash", "-c", script, init.name, "start"], capture_output=True, text=True, timeout=20,
                                env={**os.environ, "PATH": f"{self.tmp}/bin:{os.environ['PATH']}"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual([str(p) for p in self.tmp.rglob(".*.tmp")], [])
        return result.stderr

    def files(self):
        return {str(p.relative_to(self.extended)): p.read_text() for p in self.extended.rglob("*") if p.is_file()}

    def assert_outside_untouched(self):
        self.assertEqual(self.victim.read_text(), "root only\n")
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_defaults_are_copied_once(self):
        for init in (EXTENDED_INIT, MODULAR_INIT):
            with self.subTest(init.name):
                self.assertEqual(self.run_init(init).count("Warning"), 0)
                self.assertEqual(self.files(), {
                    "extended2.cfg": "[remote_access]\nssh: false\n", "klipper/00_keep.cfg": "default\n"})
                self.assertEqual((self.extended / "extended2.cfg").stat().st_mode & 0o777, 0o644)
                self.assertEqual(self.chown_log.read_text(), f"-R lava:lava {self.extended}\n")
                self.chown_log.write_text("")
                (self.extended / "klipper/00_keep.cfg").write_text("mine\n")
                self.run_init(init)
                self.assertEqual((self.extended / "klipper/00_keep.cfg").read_text(), "mine\n")
                self.chown_log.write_text("")
                subprocess.run(["rm", "-r", str(self.extended)], check=True)

    def test_default_files_follow_user_changes(self):
        self.run_init(EXTENDED_INIT)
        keep = self.extended / "klipper/00_keep.cfg"
        keep.write_text("mine\n")
        (self.extended / "klipper/user.cfg").write_text("user\n")
        (self.extended / "gone.cfg.default").write_text("stale\n")
        self.run_init(EXTENDED_INIT)
        self.assertEqual(self.files(), {
            "extended2.cfg": "[remote_access]\nssh: false\n",
            "klipper/00_keep.cfg": "mine\n",
            "klipper/00_keep.cfg.default": "default\n",
            "klipper/user.cfg": "user\n",
        })
        keep.write_text("default\n")
        self.run_init(EXTENDED_INIT)
        self.assertFalse((self.extended / "klipper/00_keep.cfg.default").exists())

    def test_symlinked_path_is_refused(self):
        for init in (EXTENDED_INIT, MODULAR_INIT):
            for link in (self.extended, self.extended.parent, self.extended.parent.parent):
                with self.subTest(init.name, link=link.name):
                    saved = self.tmp / "saved"
                    if link.exists():
                        link.rename(saved)
                    link.symlink_to(self.outside)
                    self.assertIn("symlink" if init == EXTENDED_INIT else "Cannot update", self.run_init(init))
                    self.assert_outside_untouched()
                    self.assertEqual(self.chown_log.read_text(), "")
                    link.unlink()
                    if saved.exists():
                        saved.rename(link)

    def test_symlinked_folder_is_skipped(self):
        for init in (EXTENDED_INIT, MODULAR_INIT):
            with self.subTest(init.name):
                self.extended.mkdir(exist_ok=True)
                if not (self.extended / "klipper").is_symlink():
                    (self.extended / "klipper").symlink_to(self.outside)
                self.assertIn("skipping klipper", self.run_init(init))
                self.assert_outside_untouched()
                self.assertTrue((self.extended / "extended2.cfg").is_file())

    def test_planted_default_symlink_does_not_reach_its_target(self):
        planted = self.outside / "00_keep.cfg.default"
        planted.symlink_to(self.victim)
        (self.outside / "00_keep.cfg").write_text("differs\n")
        self.extended.mkdir()
        (self.extended / "klipper").symlink_to(self.outside)
        self.run_init(EXTENDED_INIT)
        self.assertEqual(self.victim.read_text(), "root only\n")
        self.assertTrue(planted.is_symlink())

        # In a real folder the symlink is replaced by the default.
        (self.extended / "klipper").unlink()
        self.outside.rename(self.extended / "klipper")
        self.run_init(EXTENDED_INIT)
        default = self.extended / "klipper/00_keep.cfg.default"
        self.assertFalse(default.is_symlink())
        self.assertEqual(default.read_text(), "default\n")
        self.assertEqual(self.victim.read_text(), "root only\n")

    def test_symlinked_config_file_is_kept_and_not_written(self):
        self.extended.mkdir()
        link = self.extended / "extended2.cfg"
        link.symlink_to(self.victim)
        self.run_init(EXTENDED_INIT)
        self.assertTrue(link.is_symlink())
        self.assertEqual(self.victim.read_text(), "root only\n")
        self.assertTrue((self.extended / "extended2.cfg.default").is_file())

    def test_special_files_do_not_block_boot(self):
        (self.extended / "klipper").mkdir(parents=True)
        os.mkfifo(self.extended / "klipper/00_keep.cfg")
        self.assertIn("skipping klipper/00_keep.cfg: not a regular file", self.run_init(EXTENDED_INIT))

    def test_usb_ssh_does_not_write_through_a_symlinked_folder(self):
        config = self.outside / "extended2.cfg"
        config.write_text("[remote_access]\nssh: false\n")
        self.extended.symlink_to(self.outside)
        trigger = self.udisk / "enable-ssh.txt"
        trigger.touch()
        self.assertIn("keeping USB trigger file", self.run_init(EXTENDED_INIT))
        self.assertTrue(trigger.exists())
        self.assertEqual(config.read_text(), "[remote_access]\nssh: false\n")

        # Recovery moves the symlink away and starts from the defaults.
        (self.udisk / "extended-recover.txt").touch()
        self.run_init(EXTENDED_INIT)
        self.assertFalse(trigger.exists())
        self.assertFalse(self.extended.is_symlink())
        self.assertTrue(Path(f"{self.extended}.backup.1").is_symlink())
        self.assertEqual((self.extended / "extended2.cfg").read_text(), "[remote_access]\nssh: true\n")
        self.assertEqual(config.read_text(), "[remote_access]\nssh: false\n")

    def test_recovery_skips_a_symlink_with_a_backup_name(self):
        self.extended.mkdir()
        (self.extended / "user.cfg").write_text("user\n")
        planted = Path(f"{self.extended}.backup.1")
        for target in (self.tmp / "missing", self.victim):
            with self.subTest(target.name):
                planted.symlink_to(target)
                (self.udisk / "extended-recover.txt").touch()
                self.run_init(EXTENDED_INIT)
                backup = Path(f"{self.extended}.backup.2")
                self.assertEqual((backup / "user.cfg").read_text(), "user\n")
                self.assertTrue(planted.is_symlink())
                self.assertFalse((self.extended / "user.cfg").exists())
                self.assertTrue((self.extended / "extended2.cfg").is_file())
                # Start over with the other target.
                planted.unlink()
                subprocess.run(["rm", "-r", str(self.extended)], check=True)
                backup.rename(self.extended)


if __name__ == "__main__":
    unittest.main(verbosity=2)
