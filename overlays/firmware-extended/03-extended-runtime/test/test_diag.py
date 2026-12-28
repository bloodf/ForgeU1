#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise only the config filter. Never collect diagnostics from the test host."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class DiagnosticsTest(unittest.TestCase):
    def test_wifi_credentials_are_removed(self):
        script = (Path(__file__).resolve().parents[1] / "root/usr/local/bin/extended-diag").read_text()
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
