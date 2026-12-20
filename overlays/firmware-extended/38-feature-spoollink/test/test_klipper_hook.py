#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Run the real `klipper.d/10-spoollink.sh` with its paths moved to a temporary
directory, and check which Klipper snippets it links. Stdlib only."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "root"
EXTENDED_CONFIG = ROOT.parents[1] / "02-firmware-config/root/usr/local/bin/extended-config.py"
SNIPPETS = "/usr/local/share/spoollink/"
LINKS = "oem/printer_data/config/extended/klipper"
ROUTER = {"spoollink.cfg": "klipper.cfg"}
MACRO = {"spoollink_set_spool_id.cfg": "klipper_set_spool_id.cfg"}


class KlipperHookTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.links = self.tmp / LINKS
        self.links.mkdir(parents=True)
        self.afc = self.tmp / "home/lava/klipper/klippy/extras/AFC_utils.py"
        self.afc.parent.mkdir(parents=True)
        self.chown_log = self.tmp / "chown.log"
        stub = self.tmp / "bin/chown"
        stub.parent.mkdir()
        stub.write_text(f'#!/bin/sh\necho "$@" >> "{self.chown_log}"\n')
        stub.chmod(0o755)
        hook = (ROOT / "etc/hooks/klipper.d/10-spoollink.sh").read_text()
        hook = hook.replace("/usr/local/bin/extended-config.py", f'"{sys.executable}" -B "{EXTENDED_CONFIG}"')
        self.hook = self.tmp / "hook.sh"
        self.hook.write_text(re.sub(r'="/(oem|home)/', rf'="{self.tmp}/\1/', hook))

    def run_hook(self, host="", afc=False, action="start"):
        (self.links.parent / "extended2.cfg").write_text(f"[spoolman]\nhost: {host}\n" if host else "[spoolman]\n")
        if afc:
            self.afc.touch()
        else:
            self.afc.unlink(missing_ok=True)
        self.chown_log.write_text("")
        result = subprocess.run(["sh", str(self.hook), action], capture_output=True, text=True,
                                env={**os.environ, "PATH": f"{self.hook.parent}/bin:{os.environ['PATH']}"})
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return {p.name: os.readlink(p).replace(SNIPPETS, "") for p in self.links.iterdir()}

    def test_links_follow_the_config(self):
        host = "http://spoolman:7912"
        for step, args, want in (
                ("host unset", {}, {}),
                ("host set", {"host": host}, {**ROUTER, **MACRO}),
                ("AFC installed", {"host": host, "afc": True}, ROUTER),
                ("AFC removed", {"host": host}, {**ROUTER, **MACRO}),
                ("host removed", {}, {}),
                ("host set with AFC", {"host": host, "afc": True}, ROUTER),
                ("host removed with AFC", {"afc": True}, {})):
            with self.subTest(step):
                self.assertEqual(self.run_hook(**args), want)

    def test_new_links_belong_to_lava(self):
        self.run_hook("http://spoolman:7912")
        self.assertEqual(self.chown_log.read_text().splitlines(),
                         [f"-h lava:lava {self.links}/{name}" for name in (*ROUTER, *MACRO)])

    def test_stop_changes_nothing(self):
        self.assertEqual(self.run_hook("http://spoolman:7912", action="stop"), {})

    def test_only_the_macro_snippet_has_the_macro(self):
        found = {name: re.findall(r"^\[(.+)\]$", (ROOT / SNIPPETS[1:] / name).read_text(), re.M)
                 for name in ("klipper.cfg", "klipper_set_spool_id.cfg")}
        self.assertEqual(found, {"klipper.cfg": ["spoollink"],
                                 "klipper_set_spool_id.cfg": ["gcode_macro SET_SPOOL_ID"]})


if __name__ == "__main__":
    unittest.main()
