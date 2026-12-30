#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Regression tests for staged firmware startup safeguards."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SHEBANG_CHECK = ROOT / "scripts/helpers/check_shebangs.py"
BUILD_ENVIRONMENT_CHECK = ROOT / "scripts/helpers/check_build_environment.sh"
PATCH_CHECK = ROOT / "scripts/check_patches.sh"


class ShebangGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="u1-shebang-test-")
        self.addCleanup(self.temp.cleanup)
        self.rootfs = Path(self.temp.name) / "rootfs"
        self.rootfs.mkdir()

    def run_check(self):
        return subprocess.run(
            [sys.executable, str(SHEBANG_CHECK), str(self.rootfs)],
            capture_output=True, text=True, timeout=10,
        )

    def test_lf_shebangs_and_crlf_data_are_accepted(self):
        init_script = self.rootfs / "etc/init.d/S99example"
        init_script.parent.mkdir(parents=True)
        init_script.write_bytes(b"#!/bin/sh\nexec true\n")
        helper = self.rootfs / "usr/local/bin/helper.py"
        helper.parent.mkdir(parents=True)
        helper.write_bytes(b"#!/usr/bin/env python3\npass\n")
        (self.rootfs / "etc/settings.json").write_bytes(
            b'{"value": true}\r\n'
        )

        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_crlf_shebang_is_rejected_with_path(self):
        script = self.rootfs / "etc/init.d/S10broken"
        script.parent.mkdir(parents=True)
        script.write_bytes(b"#!/bin/sh\r\necho broken\r\n")

        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("CRLF shebang", result.stderr)
        self.assertIn("S10broken", result.stderr)

    def test_missing_rootfs_fails_the_scan(self):
        self.rootfs.rmdir()
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Could not complete", result.stderr)

    def test_non_shebang_crlf_file_is_not_rejected(self):
        config = self.rootfs / "etc/example.conf"
        config.parent.mkdir(parents=True)
        config.write_bytes(b"option=value\r\n")

        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class PartitionSizeTests(unittest.TestCase):
    def test_image_must_fit_each_slot_even_when_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory)
            tool = src / "afptool"
            subprocess.run(
                ["cc", ROOT / "tools/rk2918_tools/afptool.c", "-o", tool], check=True,
            )
            (src / "package-file").write_text("system_a rootfs.img\nsystem_b rootfs.img\n")
            for size, sectors_b, oversized in (
                (4096, 8, None), (4097, 8, "system_a"), (4096, 4, "system_b"),
            ):
                with self.subTest(size=size, sectors_b=sectors_b):
                    (src / "rootfs.img").write_bytes(bytes(size))
                    (src / "parameter.txt").write_text(
                        f"CMDLINE: mtdparts=:8@1000(system_a),{sectors_b}@2000(system_b)\n"
                    )
                    result = subprocess.run(
                        [tool, "-pack", src, src / "out.img"], capture_output=True, text=True,
                    )
                    if oversized:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(oversized, result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class BuildEnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="u1-build-env-test-")
        self.addCleanup(self.temp.cleanup)
        self.temp_dir = Path(self.temp.name)
        self.mock_bin = self.temp_dir / "bin"
        self.mock_bin.mkdir()
        self.findmnt = self.mock_bin / "findmnt"
        self.findmnt.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$MOCK_MOUNT_TYPE"\n',
            encoding="utf-8",
        )
        self.findmnt.chmod(0o755)

    def run_check(self, mount_type):
        env = os.environ.copy()
        env["WSL_DISTRO_NAME"] = "Ubuntu"
        env["MOCK_MOUNT_TYPE"] = mount_type
        env["PATH"] = str(self.mock_bin) + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            ["bash", str(BUILD_ENVIRONMENT_CHECK), str(self.temp_dir)],
            capture_output=True, text=True, timeout=10, env=env,
        )

    def test_windows_mounted_wsl_filesystems_are_rejected(self):
        for mount_type in ("drvfs", "9p"):
            with self.subTest(mount_type=mount_type):
                result = self.run_check(mount_type)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Windows-mounted filesystem", result.stderr)
                self.assertIn("~/src", result.stderr)

    def test_linux_filesystem_is_allowed(self):
        result = self.run_check("ext4")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class PatchCheckTests(unittest.TestCase):
    # The empty context line has no leading space, and the changed lines look
    # like file headers. Neither may hide the second file.
    PATCH = (
        "--- a/first.txt\n+++ b/first.txt\n@@ -1,3 +1,3 @@\n"
        " one\n\n--- old\n+++ new\n"
        "--- a/second.txt\n+++ b/second.txt\n@@ -1 +1 @@\n"
        "-before\n+after\n"
    )

    def run_check(self, files):
        with tempfile.TemporaryDirectory(prefix="u1-check-patches-test-") as directory:
            rootfs = Path(directory) / "rootfs"
            patches = Path(directory) / "overlay/patches"
            rootfs.mkdir()
            patches.mkdir(parents=True)
            for name, content in files.items():
                (rootfs / name).write_text(content)
            (patches / "01-two-files.patch").write_text(self.PATCH)
            return subprocess.run(
                ["bash", str(PATCH_CHECK), str(rootfs), str(patches.parent)],
                capture_output=True, text=True, timeout=10,
            )

    def test_unprefixed_empty_context_keeps_the_next_file(self):
        files = {"first.txt": "one\n\n-- old\n", "second.txt": "before\n"}
        result = self.run_check(files)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 passed, 0 skipped, 0 failed", result.stdout)

        del files["second.txt"]
        result = self.run_check(files)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing target: second.txt", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
