# SPDX-License-Identifier: GPL-3.0-or-later

import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest


HOOK = Path(__file__).resolve().parents[1] / "root/etc/hooks/lmd.d/30-helixscreen.sh"


class HelixScreenWifiHookTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.commands = self.directory / "bin"
        self.commands.mkdir()
        self.stock = self.directory / "etc/wpa_supplicant.conf"
        self.stock.parent.mkdir()
        self.stock.write_text("stock config\n")
        self.stock.chmod(0o644)
        self.wifi = self.directory / "oem/printer_data/gui/wpa_supplicant.conf"

        self.stub("extended-config.py", "echo helixscreen")
        for name in ("logger", "chown", "wpa_supplicant", "killall", "mount"):
            self.stub(name, f'printf "%s\\n" "{name} $*"')
        for name in ("ps", "sleep"):
            self.stub(name, ":")

        screen = self.directory / "oem/apps/helixscreen/latest/bin/helix-screen"
        screen.parent.mkdir(parents=True)
        screen.touch(mode=0o755)
        proc = self.directory / "proc"
        proc.mkdir()
        (proc / "mounts").touch()

        source = HOOK.read_text().replace(
            "/usr/local/bin/extended-config.py", "extended-config.py"
        )
        for prefix in ("/oem/", "/etc/", "/proc/", "/usr/bin/"):
            source = source.replace(prefix, f"${{TEST_ROOT}}{prefix}")
        source = source.replace(" -L /oem ]", ' -L "${TEST_ROOT}/oem" ]')
        self.hook = self.directory / HOOK.name
        self.hook.write_text(source)

    def stub(self, name, body):
        command = self.commands / name
        command.write_text(f"#!/bin/sh\n{body}\n")
        command.chmod(0o755)

    def run_hook(self):
        return subprocess.run(
            ["sh", "-c", 'umask 022; hook=$1; shift; . "$hook"', "sh", self.hook, "start"],
            env={**os.environ, "PATH": f"{self.commands}:{os.defpath}", "TEST_ROOT": str(self.directory)},
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()

    def test_refuses_symlink_and_leaves_target_untouched(self):
        target = self.directory / "other.conf"
        target.write_text("other config\n")
        target.chmod(0o644)
        self.wifi.parent.mkdir(parents=True)
        self.wifi.symlink_to(target)

        calls = self.run_hook()

        warning = (
            f"HelixScreen: refusing symlink in path to {self.wifi}; "
            "skipping wpa_supplicant restart"
        )
        self.assertTrue(
            any(call.startswith("logger -p user.warning -t lmd[")
                and call.endswith(f" -- {warning}") for call in calls),
            calls,
        )
        self.assertFalse(any(call.startswith(("wpa_supplicant ", "killall ")) for call in calls), calls)
        config_dir = self.directory / "oem/printer_data/config/extended/helixscreen"
        self.assertEqual([call for call in calls if call.startswith("chown ")],
                         [f"chown -hR lava:lava {config_dir}"])
        self.assertEqual(self.wifi.readlink(), target)
        self.assertEqual(target.read_text(), "other config\n")
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_refuses_symlinked_gui_directory(self):
        target_dir = self.directory / "other"
        target_dir.mkdir()
        target = target_dir / self.wifi.name
        target.write_text("other config\n")
        target.chmod(0o644)
        self.wifi.parent.parent.mkdir(parents=True)
        self.wifi.parent.symlink_to(target_dir)

        calls = self.run_hook()

        self.assertTrue(any(
            call.startswith("logger -p user.warning -t lmd[")
            and "refusing symlink" in call for call in calls
        ), calls)
        self.assertNotIn(f"chown lava:lava {self.wifi}", calls)
        self.assertFalse(any(call.startswith(("wpa_supplicant ", "killall ")) for call in calls), calls)
        self.assertEqual(target.read_text(), "other config\n")
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_refuses_symlink_in_config_path(self):
        config_dir = self.directory / "oem/printer_data/config/extended/helixscreen"
        for link in (config_dir, config_dir.parent, config_dir.parent.parent):
            with self.subTest(link=link.name):
                target = self.directory / f"other-{link.name}"
                tree = target / config_dir.relative_to(link)
                tree.mkdir(parents=True)
                tree.chmod(0o700)
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(target)

                calls = self.run_hook()

                self.assertTrue(any("skipping permission repair" in call for call in calls), calls)
                self.assertFalse(any(call.startswith("chown -hR") for call in calls), calls)
                self.assertEqual(stat.S_IMODE(tree.stat().st_mode), 0o700)
                self.assertEqual(list(tree.iterdir()), [])
                link.unlink()
                if link.parent != self.directory / "oem/printer_data":
                    link.parent.rmdir()

    def assert_permission_failure_skips_restart(self, command):
        self.stub(command, f'printf "%s\\n" "{command} $*"; exit 1')

        calls = self.run_hook()

        self.assertTrue(any(call.startswith(f"{command} ") and call.endswith(f" {self.wifi}")
                            for call in calls), calls)
        self.assertTrue(any(
            call.startswith("logger -p user.warning -t lmd[")
            and "failed to set permissions" in call
            and call.endswith("skipping wpa_supplicant restart") for call in calls
        ), calls)
        self.assertFalse(any(call.startswith(("wpa_supplicant ", "killall ")) for call in calls), calls)

    def test_failed_chmod_skips_restart(self):
        self.assert_permission_failure_skips_restart("chmod")

    def test_failed_chown_skips_restart(self):
        self.assert_permission_failure_skips_restart("chown")

    def test_seeds_private_config_and_starts_supplicant(self):
        calls = self.run_hook()

        self.assertEqual(self.wifi.read_text(), self.stock.read_text())
        self.assertEqual(stat.S_IMODE(self.wifi.stat().st_mode), 0o600)
        chown = f"chown lava:lava {self.wifi}"
        start = f"wpa_supplicant -B -i wlan0 -c {self.wifi}"
        self.assertIn(chown, calls)
        self.assertIn(start, calls)
        self.assertLess(calls.index(chown), calls.index(start))

    def test_tightens_permissions_on_existing_config(self):
        self.wifi.parent.mkdir(parents=True)
        self.wifi.write_text("existing config\n")
        self.wifi.chmod(0o644)

        self.run_hook()

        self.assertEqual(self.wifi.read_text(), "existing config\n")
        self.assertEqual(stat.S_IMODE(self.wifi.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
