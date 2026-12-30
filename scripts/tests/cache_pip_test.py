#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
# SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

"""Exercise cache_pip.sh with stubs for the chroot and pip, without network."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[1] / "helpers/cache_pip.sh"
HASH = "--hash=sha256:" + "0" * 64

# Logs each call and the staged files, then fails or runs the command unchrooted.
CHROOT_STUB = """#!/usr/bin/env bash
echo call >> "$STUB_LOG/chroot"
cat "$1"/tmp/* >> "$STUB_LOG/staged" 2>/dev/null
[[ "$(wc -l < "$STUB_LOG/chroot")" -eq "$FAIL_CHROOT_CALL" ]] && exit 7
shift
"$@"
"""

# Logs its arguments and fails the first $FAIL_PIP_CALLS calls.
PIP_STUB = """#!/usr/bin/env bash
echo "$*" >> "$STUB_LOG/pip"
[[ "$(wc -l < "$STUB_LOG/pip")" -gt "$FAIL_PIP_CALLS" ]]
"""


class CachePipTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="u1-cache-pip-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rootfs = self.root / "rootfs"
        (self.rootfs / "tmp").mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for name, text in (("chroot_firmware.sh", CHROOT_STUB), ("pip3", PIP_STUB)):
            (self.bin / name).write_text(text)
            (self.bin / name).chmod(0o755)

    def run_helper(self, *args, fail_chroot_call=0, fail_pip_calls=0):
        env = dict(os.environ, PATH=f"{self.bin}:{os.environ['PATH']}",
                   STUB_LOG=str(self.root), FAIL_CHROOT_CALL=str(fail_chroot_call),
                   FAIL_PIP_CALLS=str(fail_pip_calls))
        result = subprocess.run(["bash", str(HELPER), str(self.rootfs), *args],
                                capture_output=True, text=True, timeout=10, env=env)
        self.assertEqual(list((self.rootfs / "tmp").iterdir()), [], "staged files left behind")
        return result

    def log(self, name):
        path = self.root / name
        return path.read_text().splitlines() if path.exists() else []

    def pip_steps(self):
        return [(line.split()[0], "--require-hashes" in line) for line in self.log("pip")]

    def test_failed_verified_install_stops_before_dependencies(self):
        result = self.run_helper("pkg==1.0", HASH, fail_chroot_call=1)
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertEqual(len(self.log("chroot")), 1)
        self.assertEqual(self.log("staged"), [f"pkg==1.0 {HASH}"])

    def test_verified_install_then_dependencies(self):
        wheel = "/cache/pip/pkg-1.0-py3-none-any.whl"
        result = self.run_helper(wheel, HASH)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pip_steps(), [("install", True), ("install", False)])
        # The stub logs the staged file once per chroot call.
        self.assertEqual(self.log("staged"), [f"{wheel} {HASH}"] * 2)
        self.assertEqual(self.log("pip")[1], f"install --no-index --find-links=/cache/pip {wheel}")

    def test_verified_install_retries_after_download(self):
        result = self.run_helper("pkg==1.0", HASH, fail_pip_calls=1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pip_steps(), [
            ("install", True), ("download", True), ("install", True), ("install", False)])

    def test_failed_verified_download_stops_before_dependencies(self):
        result = self.run_helper("pkg==1.0", HASH, fail_pip_calls=2)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.pip_steps(), [("install", True), ("download", True)])

    def test_plain_requirement(self):
        result = self.run_helper("pkg", fail_pip_calls=1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pip_steps(), [
            ("install", False), ("download", False), ("install", False)])

    def test_plain_failure_is_returned(self):
        result = self.run_helper("pkg", fail_chroot_call=1)
        self.assertEqual(result.returncode, 7, result.stderr)

    def test_requirements_file_is_staged(self):
        requirements = self.root / "requirements.txt"
        requirements.write_text("pkg==1.0\n")
        result = self.run_helper("--require-hashes", "-r", str(requirements))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log("staged"), ["pkg==1.0"])
        self.assertEqual(self.pip_steps(), [("install", True)])

    def test_missing_requirements_file_stops_before_pip(self):
        result = self.run_helper("-r", str(self.root / "missing.txt"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.log("chroot"), [])


if __name__ == "__main__":
    unittest.main()
