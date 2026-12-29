#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Tests for the `extended-config.py` command line on temporary config files."""

import concurrent.futures
import configparser
import errno
import fcntl
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
EXTENDED_CONFIG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-config.py")
DEFAULT_CFG = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/extended/extended2.cfg")


class ExtendedConfigTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cfg = os.path.join(tmp.name, "test.cfg")

    def write(self, text):
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self):
        with open(self.cfg, encoding="utf-8") as f:
            return f.read()

    def command(self, operation, *args):
        return [sys.executable, "-B", EXTENDED_CONFIG_PY, operation, self.cfg, *args]

    def run_config(self, operation, *args, code=0):
        result = subprocess.run(self.command(operation, *args), capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result

    def get(self, *args):
        return self.run_config("get", *args).stdout.strip()

    def parse(self):
        parser = configparser.RawConfigParser(strict=True)
        with open(self.cfg, encoding="utf-8") as f:
            parser.read_file(f)
        return {section: dict(parser[section]) for section in parser.sections()}

    # add

    def test_add_without_trailing_newline(self):
        self.write("[web]\nfrontend: fluidd")
        self.run_config("add", "web", "remote_screen", "true")
        self.assertEqual(self.read(), "[web]\nfrontend: fluidd\nremote_screen: true\n")
        self.write("[web]\nfrontend: fluidd")
        self.run_config("add", "camera", "usb", "none")
        self.assertEqual(self.read(), "[web]\nfrontend: fluidd\n\n[camera]\nusb: none\n")

    def test_add_updates_a_key_after_a_blank_line(self):
        self.write("[web]\nfrontend: fluidd\n\nremote_screen: false\n\n[camera]\nusb: none\n")
        self.run_config("add", "web", "remote_screen", "true")
        self.assertEqual(self.read(), "[web]\nfrontend: fluidd\n\nremote_screen: true\n\n[camera]\nusb: none\n")

    def test_add_puts_a_new_key_after_the_last_line_of_the_section(self):
        self.write("[web]\nfrontend: fluidd\n\na: 1\n\n\n[camera]\nusb: none\n")
        self.run_config("add", "web", "b", "2")
        self.assertEqual(self.read(), "[web]\nfrontend: fluidd\n\na: 1\nb: 2\n\n\n[camera]\nusb: none\n")

    def test_add_keeps_the_comments_of_the_next_section_in_place(self):
        self.write("[web]\n# web key\n# a: 1\n\n# About the camera\n[camera]\nusb: none\n")
        self.run_config("add", "web", "a", "2")
        self.assertEqual(self.read(), "[web]\n# web key\n# a: 1\na: 2\n\n# About the camera\n[camera]\nusb: none\n")

    def test_add_to_an_empty_file_and_an_empty_section(self):
        self.write("")
        self.run_config("add", "web", "a", "1")
        self.assertEqual(self.read(), "[web]\na: 1\n")
        self.write("[web]\n\n[camera]\n")
        self.run_config("add", "web", "a", "1")
        self.assertEqual(self.read(), "[web]\na: 1\n\n[camera]\n")

    def test_add_removes_duplicates(self):
        # What `add` left behind before, when the key came after a blank line.
        self.write("[web]\na: 1\nb: 1\n\nb: 2\n\n[web]\nb: 3\n")
        self.run_config("add", "web", "b", "4")
        self.assertEqual(self.read(), "[web]\na: 1\nb: 4\n\n\n[web]\n")
        self.assertEqual(self.get("web", "b"), "4")

    def test_add_refuses_more_than_one_line(self):
        self.write("[web]\na: 1\n")
        self.run_config("add", "web", "a", "2\n[remote_access]\nssh: true", code=1)
        self.assertEqual(self.read(), "[web]\na: 1\n")

    def test_update_needs_the_section(self):
        self.write("[web]\na: 1\n")
        self.run_config("update", "camera", "usb", "none", code=1)
        self.run_config("update", "web", "a", "2")
        self.assertEqual(self.read(), "[web]\na: 2\n")

    # get

    def test_get_returns_percent_values(self):
        self.write("[web]\na: 50% of %(b)s\n")
        self.assertEqual(self.get("web", "a"), "50% of %(b)s")
        self.run_config("add", "web", "a", "100%")
        self.assertEqual(self.get("web", "a", "x"), "100%")

    def test_get_survives_duplicates(self):
        self.write("[web]\na: 1\na: 2\n[web]\nb: 3\n")
        self.assertEqual(self.get("web", "a", "x"), "2")
        self.assertEqual(self.get("web", "b"), "3")

    def test_get_from_a_broken_file(self):
        for content in (b"no section\n", b"[web]\na: 1\nbroken line\n", b"[web]\na: \xff\xfe\n"):
            with self.subTest(content):
                with open(self.cfg, "wb") as f:
                    f.write(content)
                result = self.run_config("get", "web", "a", " fallback ")
                self.assertEqual(result.stdout, "fallback\n")
                self.assertIn("WARNING:", result.stderr)
                result = self.run_config("get", "web", "a", code=1)
                self.assertEqual(result.stdout, "")
                self.assertIn("ERROR:", result.stderr)

    def assert_unreadable(self, error):
        result = self.run_config("get", "web", "a", " fallback ")
        self.assertEqual(result.stdout, "fallback\n")
        self.assertIn("WARNING:", result.stderr)
        self.assertIn(error, result.stderr)
        result = self.run_config("get", "web", "a", code=1)
        self.assertEqual(result.stdout, "")
        self.assertIn(error, result.stderr)

    def test_get_reports_a_directory(self):
        os.mkdir(self.cfg)
        self.assert_unreadable("Is a directory")

    def test_a_fifo_is_refused_without_blocking(self):
        os.mkfifo(self.cfg)
        self.assert_unreadable("Not a regular file")
        self.assertIn("Not a regular file", self.run_config("has", "web", code=1).stderr)
        self.assertIn("Not a regular file", self.run_config("add", "web", "a", "1", code=1).stderr)

    @unittest.skipIf(os.geteuid() == 0, "root can read every file")
    def test_get_reports_a_file_without_read_permission(self):
        self.write("[web]\na: 1\n")
        os.chmod(self.cfg, 0)
        self.assert_unreadable("Permission denied")

    def test_get_from_a_missing_file(self):
        result = self.run_config("get", "web", "a", "x")
        self.assertEqual((result.stdout, result.stderr), ("x\n", ""))
        self.assertIn("Section 'web' not found", self.run_config("get", "web", "a", code=1).stderr)

    def test_get_missing_values(self):
        self.write("[web]\na: 1\n")
        self.assertEqual(self.get("web", "b", "x"), "x")
        self.assertEqual(self.get("other", "b", ""), "")
        self.assertIn("Key 'b' not found", self.run_config("get", "web", "b", code=1).stderr)
        self.assertIn("Section 'other' not found", self.run_config("get", "other", "b", code=1).stderr)

    # comment, uncomment

    def test_comment_covers_the_section_and_nothing_else(self):
        self.write("[a]\nx: 1\n\n# prose\ny: 2\n[b]\nz: 3\n")
        self.run_config("comment", "a")
        self.assertEqual(self.read(), "# [a]\n# x: 1\n\n# prose\n# y: 2\n[b]\nz: 3\n")
        self.run_config("uncomment", "a")
        self.assertEqual(self.read(), "[a]\nx: 1\n\n# prose\ny: 2\n[b]\nz: 3\n")

    def test_uncomment_keeps_prose(self):
        self.write("# About a: the first\n# [a]\n# Enable this on the printer\n# Example: x: 5\n"
                   "# https://example.com\n# - x - the first\n# x: 1\n\n# y = 2\n\n"
                   "# [b]\n# z: 3\n\n[c]\n# w: 4\n")
        self.run_config("uncomment", "a")
        self.assertEqual(self.read(), "# About a: the first\n[a]\n# Enable this on the printer\n# Example: x: 5\n"
                                      "# https://example.com\n# - x - the first\nx: 1\n\ny = 2\n\n"
                                      "# [b]\n# z: 3\n\n[c]\n# w: 4\n")
        self.assertEqual(self.parse(), {"a": {"x": "1", "y": "2"}, "c": {}})

    def test_uncomment_without_a_match_changes_nothing(self):
        self.write("[a]\n# x: 1\n")
        self.assertIn("No section found", self.run_config("uncomment", "a").stdout)
        self.assertEqual(self.read(), "[a]\n# x: 1\n")

    def test_sections_of_the_default_config_survive_a_round_trip(self):
        with open(DEFAULT_CFG, encoding="utf-8") as f:
            self.write(f.read())
        before = self.parse()
        for section in before:
            with self.subTest(section):
                self.run_config("comment", section)
                self.assertEqual(self.parse(), {name: keys for name, keys in before.items() if name != section})
                self.assertNotEqual(self.run_config("uncomment", section).stdout, "")
                after = self.parse()
                self.assertEqual({**after[section], **before[section]}, after[section])
                with open(DEFAULT_CFG, encoding="utf-8") as f:
                    self.write(f.read())

    # writing

    @unittest.skipIf(os.geteuid() == 0, "root refuses symlinks")
    def test_write_keeps_the_mode_and_symlinks(self):
        self.write("[web]\na: 1\n")
        os.chmod(self.cfg, 0o640)
        target, self.cfg = self.cfg, f"{self.cfg}.link"
        os.symlink(target, self.cfg)
        self.run_config("add", "web", "a", "2")
        self.assertTrue(os.path.islink(self.cfg))
        self.assertEqual(stat.S_IMODE(os.stat(target).st_mode), 0o640)
        self.assertEqual(self.read(), "[web]\na: 2\n")
        self.assertEqual(sorted(os.listdir(os.path.dirname(target))), [".test.cfg.lock", "test.cfg", "test.cfg.link"])

    def as_root(self, setup, *args):
        """Run the script with a fake root, after `setup`. `fchown` calls are printed, not made."""
        code = ("import os, runpy, sys\n"
                "os.geteuid = lambda: 0\n"
                "os.fchown = lambda fd, uid, gid: print('fchown', uid, gid)\n"
                f"{setup}\n"
                f"sys.argv = {['extended-config.py', args[0], self.cfg, *args[1:]]!r}\n"
                f"runpy.run_path({EXTENDED_CONFIG_PY!r}, run_name='__main__')\n")
        return subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=10)

    def test_root_writes_a_regular_file(self):
        self.write("[web]\na: 1\n")
        os.chmod(self.cfg, 0o640)
        st = os.stat(self.cfg)
        result = self.as_root("", "add", "web", "a", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        # The lock file and the new config get the owner of the config.
        self.assertEqual(result.stdout.count(f"fchown {st.st_uid} {st.st_gid}\n"), 2)
        self.assertEqual(self.read(), "[web]\na: 2\n")
        self.assertEqual(stat.S_IMODE(os.stat(self.cfg).st_mode), 0o640)

    def test_root_refuses_a_symlinked_config(self):
        self.write("[web]\na: 1\n")
        target, self.cfg = self.cfg, f"{self.cfg}.link"
        os.symlink(target, self.cfg)
        # The second run hides the symlink from the first check, as if it was planted after it.
        for setup, error in (("", "it is a symlink"), ("os.path.islink = lambda path: False", f"Errno {errno.ELOOP}")):
            for args in (("add", "web", "a", "2"), ("update", "web", "a", "2"), ("comment", "web"), ("uncomment", "web")):
                with self.subTest(args, setup=setup):
                    result = self.as_root(setup, *args)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(error, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
        self.assertTrue(os.path.islink(self.cfg))
        self.assertEqual(self.read(), "[web]\na: 1\n")
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(target), ".test.cfg.lock")))

    def test_root_changes_the_owner_of_a_new_lock_only(self):
        self.write("[web]\na: 1\n")
        lock_path = os.path.join(os.path.dirname(self.cfg), ".test.cfg.lock")
        # Name the inode, to tell the lock from the new config.
        setup = "os.fchown = lambda fd, uid, gid: print('fchown', os.fstat(fd).st_ino, uid, gid)"
        result = self.as_root(setup, "add", "web", "a", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        st, lock = os.stat(self.cfg), os.stat(lock_path).st_ino
        self.assertIn(f"fchown {lock} {st.st_uid} {st.st_gid}\n", result.stdout)
        # A single link does not prove that the file is ours: a hard link to a root file may
        # have been removed after the open.
        result = self.as_root(setup, "add", "web", "a", "3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(os.stat(lock_path).st_ino, lock)
        self.assertNotIn(f"fchown {lock} ", result.stdout)
        self.assertEqual(self.read(), "[web]\na: 3\n")

    def test_root_does_not_change_the_owner_when_a_planted_link_is_removed(self):
        self.write("[web]\na: 1\n")
        lock_path = os.path.join(os.path.dirname(self.cfg), ".test.cfg.lock")
        victim = f"{self.cfg}.victim"
        with open(victim, "w") as f:
            f.write("root only")
        os.link(victim, lock_path)
        # Remove the planted link right after it was opened.
        setup = ("real_open = os.open\n"
                 "def racing_open(path, *args, **kwargs):\n"
                 "    fd = real_open(path, *args, **kwargs)\n"
                 f"    if path == os.path.realpath({os.path.dirname(lock_path)!r}) + '/.test.cfg.lock':\n"
                 "        os.unlink(path)\n"
                 "    return fd\n"
                 "os.open = racing_open\n"
                 "os.fchown = lambda fd, uid, gid: print('fchown', os.fstat(fd).st_ino)")
        result = self.as_root(setup, "add", "web", "a", "2")
        self.assertFalse(os.path.exists(lock_path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(f"fchown {os.stat(victim).st_ino}\n", result.stdout)

    def test_lock_that_keeps_changing_is_an_error(self):
        self.write("[web]\na: 1\n")
        setup = ("real_open = os.open\n"
                 "def failing_open(path, flags, *args, **kwargs):\n"
                 "    if str(path).endswith('.lock'):\n"
                 "        raise FileExistsError if flags & os.O_EXCL else FileNotFoundError\n"
                 "    return real_open(path, flags, *args, **kwargs)\n"
                 "os.open = failing_open")
        result = self.as_root(setup, "add", "web", "a", "2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("it keeps changing", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.read(), "[web]\na: 1\n")

    def test_root_refuses_a_hard_linked_lock(self):
        self.write("[web]\na: 1\n")
        victim = f"{self.cfg}.victim"
        with open(victim, "w") as f:
            f.write("root only")
        os.link(victim, os.path.join(os.path.dirname(self.cfg), ".test.cfg.lock"))
        result = self.as_root("", "add", "web", "a", "2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("single link", result.stderr)
        self.assertNotIn("fchown", result.stdout)
        self.assertEqual(self.read(), "[web]\na: 1\n")

    def test_root_refuses_a_fifo_lock_without_blocking(self):
        self.write("[web]\na: 1\n")
        lock_path = os.path.join(os.path.dirname(self.cfg), ".test.cfg.lock")
        os.mkfifo(lock_path)

        def assert_refused(error):
            result = self.as_root("", "add", "web", "a", "2")
            self.assertEqual(result.returncode, 1)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn("fchown", result.stdout)
            self.assertEqual(self.read(), "[web]\na: 1\n")

        assert_refused("not a regular file")
        reader = os.open(lock_path, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, reader)
        assert_refused("not a regular file")

    def test_concurrent_writers_do_not_lose_changes(self):
        self.write("[web]\n")
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda i: self.run_config("add", "web", f"key{i}", str(i)), range(24)))
        self.assertEqual(self.parse(), {"web": {f"key{i}": str(i) for i in range(24)}})

    def test_writer_rejects_symlinked_lock(self):
        self.write("[web]\na: 1\n")
        target = self.cfg + ".target"
        with open(target, "w") as f:
            f.write("untouched")
        os.symlink(target, os.path.join(os.path.dirname(self.cfg), ".test.cfg.lock"))
        before = os.stat(target)
        result = self.run_config("add", "web", "a", "2", code=1)
        self.assertIn(".test.cfg.lock", result.stderr)
        self.assertEqual(os.stat(target), before)
        self.assertEqual(self.read(), "[web]\na: 1\n")

    def test_writer_waits_for_the_lock(self):
        self.write("[web]\na: 1\n")
        lock_path = os.path.join(os.path.dirname(self.cfg), f".{os.path.basename(self.cfg)}.lock")
        with open(lock_path, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with subprocess.Popen(self.command("add", "web", "a", "2"), stdout=subprocess.DEVNULL) as writer:
                time.sleep(0.5)
                self.assertIsNone(writer.poll())
                self.assertEqual(self.read(), "[web]\na: 1\n")
                fcntl.flock(lock, fcntl.LOCK_UN)
                self.assertEqual(writer.wait(timeout=10), 0)
        self.assertEqual(self.read(), "[web]\na: 2\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
