#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise only the config filter. Never collect diagnostics from the test host."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

OVERLAY = Path(__file__).resolve().parents[1]


class DiagnosticsTest(unittest.TestCase):
    def test_panel_ships_its_own_filter_and_ignores_legacy_archives(self):
        panel = "usr/local/share/firmware-config"
        config = OVERLAY / "root" / panel / "functions/60_settings_monitoring_memory.yaml"
        action = yaml.safe_load(config.read_text())["actions"]["troubleshooting"]["items"]["collect-extended-diag"]
        cmd, archive = action["cmd"]
        self.assertEqual(archive, action["download_file"])
        self.assertNotEqual(archive, "/userdata/extended-diag.tar.gz")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / panel).mkdir(parents=True)
            cli = root / "usr/local/bin/extended-diag"
            cli.parent.mkdir()
            cli.write_bytes((OVERLAY / "root/usr/local/bin/extended-diag").read_bytes())
            subprocess.run([OVERLAY / "scripts/02-panel-diagnostics.sh", root], check=True)
            installed = root / cmd.lstrip("/")
            self.assertEqual(installed.parent, root / panel)
            self.assertTrue(os.access(installed, os.X_OK))
            self.assertEqual(installed.read_bytes(), cli.read_bytes())

    def test_wifi_credentials_are_removed(self):
        script = (OVERLAY / "root/usr/local/bin/extended-diag").read_text()
        redact = script[script.index("redact_cfg() {"):script.index('redact_cfg > "$BUNDLE')]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "extended2.cfg"
            config.write_text("[network]\npsk: synthetic1\n  synthetic2\nPSK=synthetic3\n"
                              "password: synthetic4\nurl: https://user:synthetic5@example.org\nmode: auto\n")
            out = subprocess.check_output(["sh", "-c", redact + "redact_cfg"],
                                          env={**os.environ, "EXTENDED_CFG": str(config)}, text=True)
        self.assertNotIn("synthetic", out)
        self.assertIn("mode: auto", out)
        self.assertIn("https://[redacted]@example.org", out)


if __name__ == "__main__":
    unittest.main()
