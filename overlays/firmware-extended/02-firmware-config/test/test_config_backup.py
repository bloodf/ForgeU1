#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Tests for the `export-extended-config` action, run as in `20_actions_troubleshooting.yaml`."""

import importlib.util
import os
import socket
import stat
import subprocess
import tarfile
import tempfile
import unittest

import yaml

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FIRMWARE_CONFIG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/firmware-config.py")
ACTIONS_YAML = os.path.join(
    OVERLAY_DIR, "root/usr/local/share/firmware-config/functions/20_actions_troubleshooting.yaml"
)

spec = importlib.util.spec_from_file_location("firmware_config", FIRMWARE_CONFIG_PY)
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)

with open(ACTIONS_YAML, encoding="utf-8") as f:
    CMD = yaml.safe_load(f)["actions"]["recovery"]["items"]["export-extended-config"]["cmd"]

# Reports another owner for the files in `FOREIGN_INODES`, because `chown` needs root.
FAKE_OWNER = """
import os
real_fstat = os.fstat
def fake_fstat(fd):
    st = real_fstat(fd)
    if str(st.st_ino) in os.environ["FOREIGN_INODES"].split():
        fields = list(st[:10])
        fields[4] += 1
        st = os.stat_result(fields)
    return st
os.fstat = fake_fstat
"""


class ConfigBackupTest(unittest.TestCase):
    def setUp(self):
        # A short path, because a Unix socket path has a length limit.
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        # As on the printer, a parent of `extended` is a symlink.
        os.makedirs(self.path("oem/config/extended/klipper"))
        os.symlink("oem", self.path("printer_data"))
        self.config = self.path("printer_data/config/extended")
        self.out = self.path("userdata/backup.tar.gz")
        self.foreign = []
        self.write("userdata/keep", "")
        self.write("share/tweaks/tweak.cfg", "tweak")
        self.write("share-other/secret", "secret")
        self.write("etc/shadow", "secret")
        self.write("oem/config/extended/extended2.cfg", "[web]\n")
        self.write("oem/config/extended/klipper/user.cfg", "user")

    def path(self, name):
        return os.path.join(self.tmp, name)

    def write(self, name, content):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), "w") as f:
            f.write(content)

    def link(self, target, name):
        os.symlink(target, os.path.join(self.config, name))

    def export(self):
        cmd = CMD
        if self.foreign:
            cmd = [*CMD[:-1], FAKE_OWNER + CMD[-1]]
        env = {
            **os.environ,
            "EXTENDED_CONFIG_DIR": self.config,
            "BACKUP_OUT": self.out,
            "ALLOWED_SYMLINK_ROOT": self.path("share"),
            "FOREIGN_INODES": " ".join(str(os.stat(path).st_ino) for path in self.foreign),
        }
        return subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)

    def export_members(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stdout)
        with tarfile.open(self.out) as tar:
            members = tar.getmembers()
            files = {m.name: tar.extractfile(m).read().decode() for m in members if m.isreg()}
        self.assertTrue(all(m.isreg() or m.isdir() for m in members))
        self.assertEqual({m.name for m in members if m.isdir()}, {"extended", "extended/klipper"})
        return files, result.stdout

    def assert_failed(self):
        result = self.export()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("Failed to create the backup", result.stdout)

    def test_files_and_allowed_links_can_be_restored(self):
        self.link(self.path("share/tweaks/tweak.cfg"), "klipper/tweak.cfg")
        self.link("../extended2.cfg", "klipper/relative.cfg")
        self.link(os.path.join(self.config, "klipper/user.cfg"), "absolute.cfg")
        os.link(os.path.join(self.config, "klipper/user.cfg"), os.path.join(self.config, "hard.cfg"))
        files, _ = self.export_members()
        self.assertEqual(files, {
            "extended/extended2.cfg": "[web]\n",
            "extended/absolute.cfg": "user",
            "extended/hard.cfg": "user",
            "extended/klipper/user.cfg": "user",
            "extended/klipper/tweak.cfg": "tweak",
            "extended/klipper/relative.cfg": "[web]\n",
        })
        self.assertEqual(stat.S_IMODE(os.stat(self.out).st_mode), 0o600)
        self.assertEqual(sorted(os.listdir(self.path("userdata"))), ["backup.tar.gz", "keep"])

        os.mkdir(self.path("work"))
        restored = fc.unpack_config_backup(self.out, self.path("work"))
        with open(os.path.join(restored, "klipper/tweak.cfg")) as f:
            self.assertEqual(f.read(), "tweak")

    def test_other_links_and_special_files_are_skipped(self):
        self.link(self.path("etc/shadow"), "leak.cfg")
        self.link("../../../etc/shadow", "relative-leak.cfg")
        self.link(self.path("share-other/secret"), "prefix-leak.cfg")
        self.link(self.path("etc"), "folder")
        self.link(self.path("share/tweaks"), "allowed-folder")
        self.link("klipper", "inner-folder")
        self.link("missing", "broken.cfg")
        self.link("loop.cfg", "loop.cfg")
        # A link in the allowed root that leaves it.
        os.symlink(self.path("etc/shadow"), self.path("share/tweaks/out.cfg"))
        self.link(self.path("share/tweaks/out.cfg"), "chain.cfg")
        os.mkfifo(os.path.join(self.config, "fifo"))
        self.link("fifo", "fifo-link")
        with socket.socket(socket.AF_UNIX) as sock:
            sock.bind(os.path.join(self.config, "socket"))
            files, output = self.export_members()
        self.assertEqual(set(files), {"extended/extended2.cfg", "extended/klipper/user.cfg"})
        for name in ("leak.cfg", "relative-leak.cfg", "prefix-leak.cfg", "folder", "allowed-folder",
                     "inner-folder", "broken.cfg", "loop.cfg", "chain.cfg", "fifo-link"):
            self.assertIn(f"Skipping disallowed symlink: 'extended/{name}'\n", output)
        for name in ("fifo", "socket"):
            self.assertIn(f"Skipping special file: 'extended/{name}'\n", output)

    def test_hard_links_with_another_owner_are_skipped(self):
        user = os.path.join(self.config, "klipper/user.cfg")
        os.link(user, os.path.join(self.config, "hard.cfg"))
        os.link(self.path("etc/shadow"), os.path.join(self.config, "leak.cfg"))
        self.link("leak.cfg", "leak-link.cfg")
        self.write("oem/config/extended/root.cfg", "root")
        # Firmware files may have hard links and belong to root.
        os.link(self.path("share/tweaks/tweak.cfg"), self.path("share/tweaks/second.cfg"))
        self.link(self.path("share/tweaks/tweak.cfg"), "tweak.cfg")
        self.foreign = [self.path(name) for name in
                        ("etc/shadow", "oem/config/extended/root.cfg", "share/tweaks/tweak.cfg")]
        files, output = self.export_members()
        self.assertEqual(files, {
            "extended/extended2.cfg": "[web]\n",
            "extended/klipper/user.cfg": "user",
            "extended/hard.cfg": "user",
            "extended/root.cfg": "root",
            "extended/tweak.cfg": "tweak",
        })
        for name in ("leak.cfg", "leak-link.cfg"):
            self.assertIn(f"Skipping hard link with another owner: 'extended/{name}'\n", output)

    def test_line_break_in_a_name_cannot_fake_a_log_line(self):
        self.link("missing", "x\nCreated fake")
        _, output = self.export_members()
        self.assertIn("Skipping disallowed symlink: 'extended/x\\nCreated fake'\n", output)
        self.assertNotIn("\nCreated fake", output)

    def test_symlinked_config_dir_is_refused(self):
        os.rename(self.config, self.path("moved"))
        os.symlink(self.path("etc"), self.config)
        self.assert_failed()
        self.assertEqual(os.listdir(self.path("userdata")), ["keep"])

    def test_symlinked_output_is_refused(self):
        os.symlink(self.path("etc/shadow"), self.out)
        self.assert_failed()
        self.assertTrue(os.path.islink(self.out))
        with open(self.path("etc/shadow")) as f:
            self.assertEqual(f.read(), "secret")

    def test_symlinked_output_dir_is_refused(self):
        os.symlink("userdata", self.path("linked"))
        self.out = self.path("linked/backup.tar.gz")
        self.assert_failed()
        self.assertEqual(os.listdir(self.path("userdata")), ["keep"])

    @unittest.skipIf(os.geteuid() == 0, "root can read every file")
    def test_failure_keeps_the_last_backup_and_no_temporary_file(self):
        self.write("userdata/backup.tar.gz", "old")
        os.chmod(os.path.join(self.config, "extended2.cfg"), 0)
        self.assert_failed()
        self.assertEqual(sorted(os.listdir(self.path("userdata"))), ["backup.tar.gz", "keep"])
        with open(self.out) as f:
            self.assertEqual(f.read(), "old")


if __name__ == "__main__":
    unittest.main(verbosity=2)
