# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Check init script launch results without starting any daemons."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


OVERLAYS = Path(__file__).resolve().parents[2]
SCRIPTS = (
    ("61-app-remote-screen", "S99fb-http"),
    ("64-app-openrfid", "S99openrfid"),
    ("65-app-cloud", "S99cloud"),
    ("66-app-vpn", "S99vpn"),
    ("67-app-monitoring", "S99prometheus-klipper-exporter"),
)


class InitLaunchTests(unittest.TestCase):
    def test_launch_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            stubs = {
                "extended-config.py": (
                    'case "$4" in\n'
                    '  remote_screen) echo true ;;\n'
                    '  rfid) echo openrfid ;;\n'
                    '  cloud) echo octoeverywhere ;;\n'
                    '  vpn) echo tailscale ;;\n'
                    '  klipper_exporter) echo 127.0.0.1:9100 ;;\n'
                    '  service_supervisor) echo "$SUPERVISED" ;;\n'
                    '  *) echo "$5" ;;\n'
                    'esac\n'
                ),
                "limits-helper.sh": (
                    'limits_enter() { :; }\n'
                    'service_supervisor_enabled() { [ "$SUPERVISED" = true ]; }\n'
                ),
                "fake-service": "exit 99\n",
                "rfid_reader_mapping.py": "exit 0\n",
                "insmod": "exit 0\n",
                "start-stop-daemon": (
                    '[ "$1" = -S ] || exit 99\n'
                    'echo "Launch requested"\n'
                    'exit "$LAUNCH_STATUS"\n'
                ),
            }
            for name, body in stubs.items():
                stub = work / name
                stub.write_text("#!/bin/sh\n" + body, encoding="utf-8")
                stub.chmod(0o755)

            for overlay, name in SCRIPTS:
                script = (OVERLAYS / overlay / "root/etc/init.d" / name).read_text(encoding="utf-8")
                # Route printer files and absolute helper calls into the fixture.
                for old, new in (
                    ("/home/lava/printer_data", "./printer_data"),
                    ("/oem/printer_data", "./printer_data"),
                    ("/var/run/", "./run/"),
                    ("/run/remote-screen-view-only", "./remote-screen-view-only"),
                    ("/usr/local/bin/extended-config.py", "./extended-config.py"),
                    ("/usr/local/sbin/limits-helper.sh", "./limits-helper.sh"),
                    ("/usr/local/bin/rfid_reader_mapping.py", "./rfid_reader_mapping.py"),
                    ("/usr/local/bin/fake-service", "./fake-service"),
                ):
                    script = script.replace(old, new)

                for supervised in ("true", "false"):
                    for status in ("0", "2"):
                        with self.subTest(script=name, supervised=supervised, status=status):
                            result = subprocess.run(
                                ["sh", "-c", script, name, "start"],
                                cwd=tmp,
                                env={
                                    **os.environ,
                                    "PATH": tmp + os.pathsep + os.defpath,
                                    "SUPERVISED": supervised,
                                    "LAUNCH_STATUS": status,
                                },
                                capture_output=True,
                                text=True,
                                check=False,
                            )
                            output = result.stdout + result.stderr
                            self.assertIn("Launch requested", output)
                            if status == "0":
                                self.assertEqual(result.returncode, 0, output)
                                self.assertIn("OK", output)
                                self.assertNotIn("FAIL", output)
                            else:
                                self.assertNotEqual(result.returncode, 0, output)
                                self.assertIn("FAIL", output)
                                self.assertNotIn("OK", output)
                            if name == "S99vpn":
                                self.assertEqual("Now run 'tailscale up'" in output, status == "0")


if __name__ == "__main__":
    unittest.main()
