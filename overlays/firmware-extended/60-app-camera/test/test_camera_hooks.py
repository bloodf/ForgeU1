#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Isolated tests for the camera hooks that `S61moonraker` sources as root."""

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

OVERLAY = Path(__file__).resolve().parents[1]
HOOKS = OVERLAY / "root/etc/hooks/moonraker.d"
EXTENDED_CONFIG = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"
# hook, config key, target variable, `stream_url` prefix
CAMERAS = (
    ("14-internal-camera.sh", "internal", "U1_INTERNAL_CAMERA_CFG", "/webcam/"),
    ("15-usb-camera.sh", "usb", "U1_USB_CAMERA_CFG", "/webcam2/"),
)
STREAMS = {"webrtc": "webrtc", "h264": "player", "mjpeg": "stream.mjpg"}
UNMANAGED = "[webcam mine]\nservice: iframe\n"
SECRET = "root only\n"


class CameraHooksTest(unittest.TestCase):
    def each_camera(self):
        for camera in CAMERAS:
            with self.subTest(hook=camera[0]), tempfile.TemporaryDirectory() as tmp:
                self.hook, self.key, self.variable, self.prefix = camera
                self.tmp = Path(tmp)
                self.extended = self.tmp / "printer_data/config/extended"
                self.target = self.extended / "moonraker/camera.cfg"
                self.backup = Path(f"{self.target}.bak")
                self.staging = self.tmp / "staging"
                self.target.parent.mkdir(parents=True)
                self.config = self.extended / "extended2.cfg"
                self.victim = self.tmp / "victim"
                self.victim.write_text(SECRET)
                self.victim.chmod(0o600)
                self.chown_log = self.tmp / "chown.log"
                (self.tmp / "bin").mkdir()
                self.stub("chown", f'printf "%s\\n" "$*" >> "{self.chown_log}"')
                self.stub("logger", 'printf "%s\\n" "$*" >&2')
                yield

    def stub(self, name, body):
        path = self.tmp / "bin" / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def run_hook(self, driver="paxx12", mode="webrtc"):
        mode_line = f"{self.key}_stream_mode: {mode}\n" if mode else ""
        self.config.write_text(f"[camera]\n{self.key}: {driver}\n{mode_line}")
        # `set` lists variables, and functions too where the shell supports it.
        script = '''
            set -- start
            before= after=
            before=$(set | grep -E "^(_u1_|tmp=)")
            . "$HOOK"
            after=$(set | grep -E "^(_u1_|tmp=)")
            [ "$before" = "$after" ] || echo "leaked: $after"
            for name in linked mktemp write backup; do
                for prefix in _u1_int _u1_usb; do
                    if type "${prefix}_$name" >/dev/null 2>&1; then echo "leaked: ${prefix}_$name"; fi
                done
            done
            echo sourced
        '''
        result = subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=True, env={
            **os.environ,
            "PATH": f"{self.tmp}/bin:{os.environ['PATH']}",
            "HOOK": str(HOOKS / self.hook),
            "U1_EXTENDED_CFG": str(self.config),
            "U1_EXTENDED_CONFIG_BIN": str(EXTENDED_CONFIG),
            "U1_HOOK_TMP_DIR": str(self.staging),
            self.variable: str(self.target),
        })
        self.assertEqual(result.stdout, "sourced\n")
        self.assertEqual(list(self.tmp.rglob(".tmp.*")), [])
        return result.stderr

    def assert_victim_untouched(self):
        self.assertEqual(self.victim.read_text(), SECRET)
        self.assertEqual(stat.S_IMODE(self.victim.stat().st_mode), 0o600)

    def test_modes(self):
        for _ in self.each_camera():
            for mode, stream in STREAMS.items():
                self.assertEqual(self.run_hook(mode=mode), "")
                text = self.target.read_text()
                self.assertIn(f"stream_url: {self.prefix}{stream}\n", text)
                self.assertEqual(text.count("[webcam "), 1)
                self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o644)
            self.assertFalse(self.backup.exists())
            self.assertEqual(stat.S_IMODE(self.staging.stat().st_mode), 0o700)
            for line in self.chown_log.read_text().splitlines():
                self.assertTrue(line.startswith(f"-h lava:lava {self.staging}/.tmp."), line)

    def test_disabled(self):
        for _ in self.each_camera():
            self.assertEqual(self.run_hook(driver="none"), "")
            self.assertIn("disabled", self.target.read_text())
            self.assertNotIn("[webcam", self.target.read_text())

    def test_missing_mode_is_detected_and_saved(self):
        for _ in self.each_camera():
            self.target.write_text("[webcam h264]\n")
            self.run_hook(mode="")
            self.assertIn(f"{self.prefix}player", self.target.read_text())
            self.assertIn(f"{self.key}_stream_mode: h264", self.config.read_text())

    def test_missing_mode_is_not_saved_through_symlink(self):
        for _ in self.each_camera():
            real = self.tmp / "real.cfg"
            real.touch()
            self.config.symlink_to(real)
            self.run_hook(mode="")
            self.assertNotIn("stream_mode", real.read_text())

    def test_backs_up_unmanaged_config_once(self):
        for driver in ("paxx12", "none"):
            for _ in self.each_camera():
                self.target.write_text(UNMANAGED)
                self.run_hook(driver=driver)
                self.assertEqual(self.backup.read_text(), UNMANAGED)
                self.assertEqual(stat.S_IMODE(self.backup.stat().st_mode), 0o644)
                for line in self.chown_log.read_text().splitlines():
                    self.assertTrue(line.startswith(f"-h lava:lava {self.staging}/.tmp."), line)
                self.assertIn("# Managed by ", self.target.read_text())
                self.target.write_text("[webcam other]\n")
                self.run_hook(driver=driver)
                self.assertEqual(self.backup.read_text(), UNMANAGED)

    def test_refuses_symlinked_target(self):
        for driver in ("paxx12", "none"):
            for _ in self.each_camera():
                self.target.symlink_to(self.victim)
                self.assertIn("Refusing to write", self.run_hook(driver=driver))
                self.assertTrue(self.target.is_symlink())
                self.assertFalse(self.backup.exists())
                self.assertFalse(self.chown_log.exists())
                self.assert_victim_untouched()

    def test_refuses_symlinked_backup(self):
        for driver in ("paxx12", "none"):
            for dangling in (False, True):
                for _ in self.each_camera():
                    missing = self.tmp / "missing"
                    self.backup.symlink_to(missing if dangling else self.victim)
                    self.target.write_text(UNMANAGED)
                    self.assertIn("is a symlink", self.run_hook(driver=driver))
                    self.assertEqual(self.target.read_text(), UNMANAGED)
                    self.assertFalse(missing.exists())
                    self.assertFalse(self.chown_log.exists())
                    self.assert_victim_untouched()

    def test_refuses_symlinked_parent_directories(self):
        for parent in ("moonraker", "extended", "config"):
            for _ in self.each_camera():
                directory = next(p for p in self.target.parents if p.name == parent)
                real = self.tmp / "real"
                directory.rename(real)
                directory.symlink_to(real)
                self.target.write_text(UNMANAGED)
                self.assertIn("Refusing to write", self.run_hook())
                self.assertEqual(self.target.read_text(), UNMANAGED)
                self.assertFalse(self.backup.exists())
                self.assertFalse(self.chown_log.exists())

    def test_refuses_symlinked_staging_directory(self):
        for old, warning in (("# Managed by test\n", "Failed to write"), (UNMANAGED, "Failed to back up")):
            for _ in self.each_camera():
                real = self.tmp / "real"
                real.mkdir(mode=0o755)
                self.staging.symlink_to(real)
                self.target.write_text(old)
                self.assertIn(warning, self.run_hook())
                self.assertEqual(self.target.read_text(), old)
                self.assertEqual(stat.S_IMODE(real.stat().st_mode), 0o755)
                self.assertEqual(list(real.iterdir()), [])
                self.assertFalse(self.backup.exists())
                self.assertFalse(self.chown_log.exists())

    def test_backup_does_not_copy_a_swapped_in_symlink(self):
        for _ in self.each_camera():
            self.target.write_text(UNMANAGED)
            # Swap the config for a symlink after the hook has checked it.
            self.stub("ln", f'rm -f "{self.target}"; /bin/ln -s "{self.victim}" "{self.target}"; exec /bin/ln "$@"')
            self.assertIn("Failed to back up", self.run_hook())
            self.assertFalse(self.backup.exists())
            self.assertFalse(self.chown_log.exists())
            self.assert_victim_untouched()

    def test_failed_write_keeps_config_and_removes_temporary_file(self):
        for command in ("mktemp", "chmod", "mv"):
            for _ in self.each_camera():
                old = "# Managed by test\n"
                self.target.write_text(old)
                self.stub(command, "exit 1")
                self.assertIn("Failed to write", self.run_hook())
                self.assertEqual(self.target.read_text(), old)


if __name__ == "__main__":
    unittest.main()
