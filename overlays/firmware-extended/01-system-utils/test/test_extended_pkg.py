#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for the `extended-pkg` install swap.

The script runs against a temporary app directory and a stub download tool, so
the tests cover the `latest` symlink swap, the rollback of a failed install and
the state directories that `download` must keep.
"""

import hashlib
import io
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
EXTENDED_PKG = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-pkg")


def make_archive(path, version, marker):
    """Write a tarball with one top-level directory and a `bin/app` file."""
    with tarfile.open(path, "w:gz") as tar:
        for name, data, mode in (
            (f"app-{version}/bin/app", f"#!/bin/sh\necho {marker}\n".encode(), 0o755),
        ):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = mode
            tar.addfile(info, io.BytesIO(data))


class ExtendedPkgTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test-extended-pkg-")
        self.app_dir = os.path.join(self.tmp, "apps", "demo")
        self.state_dir = os.path.join(self.tmp, "state")
        self.share_dir = os.path.join(self.tmp, "share")
        self.override_dir = os.path.join(self.tmp, "overrides")
        self.bin_dir = os.path.join(self.tmp, "bin")
        self.archives = os.path.join(self.tmp, "archives")
        for d in (self.share_dir, self.override_dir, self.bin_dir, self.archives):
            os.makedirs(d)

        # Stub download tool: copies `<archives>/<basename of URL>` to `-o`.
        # With `FAIL_DOWNLOAD` set it fails like a dead connection.
        self.curl = os.path.join(self.bin_dir, "curl")
        self._write_exec(
            self.curl,
            "#!/bin/sh\n"
            '[ -z "$FAIL_DOWNLOAD" ] || exit 22\n'
            'while [ $# -gt 0 ]; do\n'
            '  case "$1" in\n'
            '    -o) out=$2; shift 2 ;;\n'
            '    -*) shift ;;\n'
            '    *) url=$1; shift ;;\n'
            '  esac\n'
            'done\n'
            f'cp "{self.archives}/$(basename "$url")" "$out"\n',
        )
        # macOS has no GNU `sha256sum -c`; `shasum` takes the same input.
        if sys.platform == "darwin":
            self._write_exec(
                os.path.join(self.bin_dir, "sha256sum"),
                '#!/bin/sh\nexec shasum -a 256 "$@"\n',
            )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def _write_exec(path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(path, 0o755)

    def _define(self, version, marker, post_install=None):
        """Publish version `version` of the `demo` package."""
        name = f"demo-{version}.tgz"
        archive = os.path.join(self.archives, name)
        make_archive(archive, version, marker)
        with open(archive, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        text = (
            'PKG_LABEL="Demo"\n'
            f'PKG_VERSION={version}\n'
            f'PKG_URL="https://example.invalid/{name}"\n'
            f"PKG_SHA256={digest}\n"
            'PKG_PREFIX="app"\n'
            f'PKG_APP_DIR={shlex.quote(self.app_dir)}\n'
            'PKG_BINARIES="bin/app"\n'
            f'PKG_CLEAN_PATHS={shlex.quote(self.state_dir)}\n'
        )
        if post_install:
            text += f"pkg_post_install() {{\n{post_install}\n}}\n"
        with open(os.path.join(self.share_dir, "demo"), "w", encoding="utf-8") as f:
            f.write(text)

    def _run(self, command, fail_download=False, package="demo"):
        env = dict(os.environ)
        env["PATH"] = self.bin_dir + os.pathsep + env["PATH"]
        env["PKG_SHARE_DIR"] = self.share_dir
        env["PKG_OVERRIDE_DIR"] = self.override_dir
        env["PKG_CURL"] = self.curl
        if fail_download:
            env["FAIL_DOWNLOAD"] = "1"
        return subprocess.run(
            ["bash", EXTENDED_PKG, package, command],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def _latest(self):
        link = os.path.join(self.app_dir, "latest")
        return os.readlink(link) if os.path.islink(link) else None

    def _entries(self):
        return sorted(os.listdir(self.app_dir)) if os.path.isdir(self.app_dir) else []

    def _marker(self):
        with open(os.path.join(self.app_dir, "latest", "bin", "app"), encoding="utf-8") as f:
            return f.read().splitlines()[-1].split()[-1]

    def test_upgrade_swaps_latest_and_removes_old_version(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)
        self.assertEqual(self._latest(), "app-1.0")

        self._define("2.0", "two")
        result = self._run("upgrade")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self._latest(), "app-2.0")
        self.assertEqual(self._marker(), "two")
        self.assertEqual(self._entries(), ["app-2.0", "latest"])

    def test_failed_install_keeps_current_version(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)

        self._define("2.0", "two", post_install="return 1")
        result = self._run("upgrade")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self._latest(), "app-1.0")
        self.assertEqual(self._marker(), "one")
        self.assertEqual(self._entries(), ["app-1.0", "latest"])

    def test_failed_download_keeps_current_version(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)

        self._define("2.0", "two")
        result = self._run("upgrade", fail_download=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self._latest(), "app-1.0")
        self.assertEqual(self._entries(), ["app-1.0", "latest"])

    def test_same_version_reinstall_replaces_directory(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)

        self._define("1.0", "one-again")
        result = self._run("upgrade")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self._latest(), "app-1.0")
        self.assertEqual(self._marker(), "one-again")
        self.assertEqual(self._entries(), ["app-1.0", "latest"])

    def test_failed_same_version_reinstall_keeps_install(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)

        self._define("1.0", "one-again", post_install="return 1")
        self.assertNotEqual(self._run("upgrade").returncode, 0)
        self.assertEqual(self._marker(), "one")
        self.assertEqual(self._entries(), ["app-1.0", "latest"])

    def test_download_keeps_clean_paths(self):
        os.makedirs(self.state_dir)
        state_file = os.path.join(self.state_dir, "node.state")
        with open(state_file, "w", encoding="utf-8") as f:
            f.write("identity")

        self._define("1.0", "one")
        result = self._run("download")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self._latest(), "app-1.0")
        self.assertTrue(os.path.exists(state_file))

    def test_failed_download_command_keeps_clean_paths(self):
        os.makedirs(self.state_dir)
        state_file = os.path.join(self.state_dir, "node.state")
        with open(state_file, "w", encoding="utf-8") as f:
            f.write("identity")

        self._define("1.0", "one")
        self.assertNotEqual(self._run("download", fail_download=True).returncode, 0)
        self.assertTrue(os.path.exists(state_file))

    def test_clean_still_removes_clean_paths(self):
        os.makedirs(self.state_dir)
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)
        self.assertEqual(self._run("clean").returncode, 0)
        self.assertFalse(os.path.exists(self.state_dir))
        self.assertFalse(os.path.exists(self.app_dir))

    def test_failed_clean_does_not_report_removal(self):
        self._define("1.0", "one")
        self._write_exec(os.path.join(self.bin_dir, "rm"), "#!/bin/sh\nexit 1\n")

        result = self._run("clean")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("Removed.", result.stdout + result.stderr)
        self.assertIn("Failed to remove Demo installation.", result.stderr)

    def test_valid_override_updates_version_and_installs(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)
        self.assertEqual(self._latest(), "app-1.0")
        self.assertNotEqual(self._run("needs_upgrade").returncode, 0)

        name = "demo-2.0.tgz"
        archive = os.path.join(self.archives, name)
        make_archive(archive, "2.0", "two")
        with open(archive, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        with open(os.path.join(self.override_dir, "demo.override"), "w", encoding="utf-8") as f:
            f.write(
                "# Modular app manifest override\n"
                "PKG_VERSION=2.0\n"
                f"PKG_URL=https://example.invalid/{name}\n"
                f"PKG_SHA256={digest}\n"
                "PKG_STRIP_COMPONENTS=1\n"
            )

        self.assertEqual(self._run("needs_upgrade").returncode, 0)
        result = self._run("upgrade")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self._latest(), "app-2.0")
        self.assertEqual(self._marker(), "two")

    def test_override_older_than_the_firmware_is_ignored(self):
        for base, override, used in (
            ("1.1.6", "1.1.5", False), ("1.1.6", "1.1.7", True), ("1.9.0", "1.10.0", True), ("1.10.0", "1.9.0", False),
            ("2.01.1", "2.1.0", False), ("1.0.0", "1.0.0-rc1", False), ("1.0.0-rc2", "1.0.0-rc10", True),
            ("1.0.0-beta2", "1.0.0-develop-abc", False), ("1.0.0-rc1", "1.0.0", True),
            ("1.0.0-develop-aaa", "1.0.0-develop-abc", True),
            # Not semantic versions, so the override decides.
            ("5.4", "5.3", True),
        ):
            with self.subTest(base=base, override=override):
                self._define(base, "base")
                app = os.path.join(self.app_dir, f"app-{base}")
                shutil.rmtree(self.app_dir, ignore_errors=True)
                os.makedirs(app)
                os.symlink(f"app-{base}", os.path.join(self.app_dir, "latest"))
                with open(os.path.join(self.override_dir, "demo.override"), "w", encoding="utf-8") as f:
                    f.write(f"PKG_VERSION={override}\n")
                self.assertEqual(self._run("needs_upgrade").returncode == 0, used)

    def test_multiace_skips_stale_overrides_for_two_part_releases(self):
        self._define("2.02", "base")
        os.rename(os.path.join(self.share_dir, "demo"), os.path.join(self.share_dir, "multiace"))
        os.makedirs(os.path.join(self.app_dir, "app-2.02"))
        os.symlink("app-2.02", os.path.join(self.app_dir, "latest"))
        for version, expected in (("2.01.1", 1), ("2.01", 1), ("2.02.1", 0), ("2.03", 0)):
            with self.subTest(version=version):
                with open(os.path.join(self.override_dir, "multiace.override"), "w", encoding="utf-8") as f:
                    f.write(f"PKG_VERSION={version}\n")
                result = self._run("needs_upgrade", package="multiace")
                self.assertEqual(result.returncode, expected, result.stderr)

    def test_invalid_overrides_are_ignored_without_execution(self):
        self._define("1.0", "one")
        self.assertEqual(self._run("upgrade").returncode, 0)
        marker_file = os.path.join(self.tmp, "pwned")
        bad_cases = [
            f"PKG_VERSION=$(touch {marker_file})\n",
            "PKG_VERSION=2.0\nPKG_URL=http://example.invalid/demo-2.0.tgz\n",
            "PKG_VERSION=2.0\nPKG_SHA256=not-a-sha256\n",
            f"PKG_APP_DIR={self.tmp}/evil\nPKG_VERSION=2.0\n",
        ]
        override_path = os.path.join(self.override_dir, "demo.override")
        for body in bad_cases:
            with open(override_path, "w", encoding="utf-8") as f:
                f.write(body)
            self.assertNotEqual(self._run("needs_upgrade").returncode, 0)
            self.assertFalse(os.path.exists(marker_file))
            self.assertEqual(self._latest(), "app-1.0")


if __name__ == "__main__":
    unittest.main()
