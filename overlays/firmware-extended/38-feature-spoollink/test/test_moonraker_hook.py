#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Isolated tests for `moonraker.d/10-spoollink.sh`, which `S61moonraker` sources as root."""

import os
import re
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "root"
HOOK = ROOT / "etc/hooks/moonraker.d/10-spoollink.sh"
EXTENDED_CONFIG = ROOT.parents[1] / "02-firmware-config/root/usr/local/bin/extended-config.py"
HOST = "http://spoolman:7912"


class MoonrakerHookTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.extended = self.tmp / "printer_data/config/extended"
        self.extended.mkdir(parents=True)
        self.target = self.extended / "moonraker/spoollink.cfg"
        self.cache = self.extended / "spoollink"
        self.staging = self.tmp / "staging"
        self.chown_log = self.tmp / "chown.log"
        self.chown_log.touch()
        (self.tmp / "bin").mkdir()
        for name, body in (("chown", f'printf "%s\\n" "$*" >> "{self.chown_log}"'),
                           ("logger", 'printf "%s\\n" "$*" >&2')):
            stub = self.tmp / "bin" / name
            stub.write_text(f"#!/bin/sh\n{body}\n")
            stub.chmod(0o755)

    def run_hook(self, host=HOST):
        (self.extended / "extended2.cfg").write_text(f"[spoolman]\nhost: {host}\n")
        names = " ".join(sorted(set(re.findall(r"^\s+([A-Z_]+)=", HOOK.read_text(), re.M))))
        script = f'''
            unset {names}
            set -- start
            . "$HOOK"
            for name in {names} tmp; do
                eval "[ -z \\"\\${{$name+x}}\\" ]" || echo "leaked: $name"
            done
            for name in _spoollink_linked _spoollink_write; do
                if type "$name" >/dev/null 2>&1; then echo "leaked: $name"; fi
            done
            echo sourced
        '''
        result = subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=True, env={
            **{k: v for k, v in os.environ.items() if k != "tmp"},
            "PATH": f"{self.tmp}/bin:{os.environ['PATH']}",
            "HOOK": str(HOOK),
            "U1_EXTENDED_CFG": str(self.extended / "extended2.cfg"),
            "U1_EXTENDED_CONFIG_BIN": str(EXTENDED_CONFIG),
            "U1_SPOOLLINK_MOONRAKER_CFG": str(self.target),
            "U1_SPOOLLINK_CACHE_DIR": str(self.cache),
            "U1_HOOK_TMP_DIR": str(self.staging),
        })
        self.assertEqual(result.stdout, "sourced\n")
        self.assertEqual(list(self.tmp.rglob(".tmp.*")), [])
        return result.stderr

    def test_writes_and_removes_config(self):
        self.assertEqual(self.run_hook(), "")
        text = self.target.read_text()
        self.assertEqual(text.count(f"server: {HOST}\n"), 2)
        self.assertIn(f"cache_dir: {self.cache}\n", text)
        self.assertIn("tag_store: card_uids\n", text)
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o644)
        cache_chown, target_chown = self.chown_log.read_text().splitlines()
        self.assertEqual(cache_chown, f"-h lava:lava {self.cache}")
        self.assertTrue(target_chown.startswith(f"-h lava:lava {self.staging}/.tmp."))
        self.assertEqual(stat.S_IMODE(self.staging.stat().st_mode), 0o700)
        self.assertEqual(self.run_hook(host=""), "")
        self.assertFalse(self.target.exists())

    def test_refuses_symlinked_config(self):
        victim = self.tmp / "victim"
        victim.write_text("root only\n")
        victim.chmod(0o600)
        self.target.parent.mkdir()
        self.target.symlink_to(victim)
        self.assertIn("Refusing to write", self.run_hook())
        self.assertTrue(self.target.is_symlink())
        self.assertEqual(victim.read_text(), "root only\n")
        self.assertEqual(stat.S_IMODE(victim.stat().st_mode), 0o600)
        self.assertEqual(self.chown_log.read_text().splitlines(), [f"-h lava:lava {self.cache}"])

    def test_refuses_symlinked_staging_directory(self):
        victim = self.tmp / "victim"
        victim.mkdir(mode=0o755)
        self.staging.symlink_to(victim)
        self.assertIn("Failed to write", self.run_hook())
        self.assertFalse(self.target.exists())
        self.assertEqual(stat.S_IMODE(victim.stat().st_mode), 0o755)
        self.assertEqual(list(victim.iterdir()), [])
        self.assertEqual(self.chown_log.read_text().splitlines(), [f"-h lava:lava {self.cache}"])

    def test_refuses_symlinked_cache_dir(self):
        victim = self.tmp / "victim"
        victim.mkdir()
        self.cache.symlink_to(victim)
        self.assertIn("Refusing to set up", self.run_hook())
        self.assertNotIn(str(self.cache), self.chown_log.read_text())
        self.assertEqual(list(victim.iterdir()), [])
        self.assertTrue(self.target.is_file())

    def test_refuses_symlinked_config_directory(self):
        victim = self.tmp / "victim"
        victim.mkdir()
        other = victim / self.target.name
        other.write_text("keep\n")
        self.target.parent.symlink_to(victim)
        self.assertIn("Refusing to write", self.run_hook())
        self.assertIn("Refusing to remove", self.run_hook(host=""))
        self.assertEqual(other.read_text(), "keep\n")


if __name__ == "__main__":
    unittest.main()
