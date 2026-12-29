# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import importlib.util
import io
import logging
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "root"
SPEC = importlib.util.spec_from_file_location("openrfid", ROOT / "usr/local/bin/openrfid.py")
openrfid = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(openrfid)


class OpenRFIDWrapperTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name).resolve()

    def configure_logging(self, log_path):
        root = logging.getLogger()
        original_handlers = root.handlers
        original_level = root.level

        def restore_logging():
            for handler in root.handlers:
                handler.close()
            root.handlers = original_handlers
            root.setLevel(original_level)

        stderr = io.StringIO()
        with (
            patch.object(openrfid, "LOG_FILE", str(log_path)),
            patch.object(logging.handlers, "SysLogHandler", return_value=logging.NullHandler()),
            patch("sys.stderr", stderr),
        ):
            openrfid.configure_logging()
        self.addCleanup(restore_logging)
        handlers = [
            handler for handler in root.handlers
            if isinstance(handler, logging.handlers.TimedRotatingFileHandler)
        ]
        return handlers, stderr.getvalue()

    def test_write_config_merges_sources_and_sets_mode(self):
        base = self.directory / "base.cfg"
        base.write_text("[reader]\nSlot = 1\nPower = stock\n")
        override = self.directory / "override.cfg"
        override.write_text("[reader]\nPower = reduced\n")
        target = self.directory / "merged.cfg"

        for mode in (None, 0o644):
            with self.subTest(existing_mode=mode):
                if mode is not None:
                    target.chmod(mode)
                openrfid.write_config(target, [base, override])
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
                self.assertEqual(target.read_text(), "[reader]\nSlot = 1\nPower = reduced\n\n")

    def test_write_config_rejects_symlink(self):
        protected = self.directory / "protected.cfg"
        protected.write_text("keep this\n")
        target = self.directory / "merged.cfg"
        target.symlink_to(protected)

        with self.assertRaises(OSError):
            openrfid.write_config(target, [])
        self.assertTrue(target.is_symlink())
        self.assertEqual(protected.read_text(), "keep this\n")

    def test_log_file_symlink_skips_file_handler(self):
        protected = self.directory / "protected.log"
        protected.write_text("keep this\n")
        log_path = self.directory / "openrfid.log"
        log_path.symlink_to(protected)

        handlers, stderr = self.configure_logging(log_path)
        self.assertEqual(handlers, [])
        self.assertIn("OpenRFID file logging disabled", stderr)
        self.assertTrue(log_path.is_symlink())
        self.assertEqual(protected.read_text(), "keep this\n")

    def test_log_ancestor_symlink_skips_file_handler(self):
        protected = self.directory / "protected"
        protected.mkdir()
        data_path = self.directory / "printer_data"
        data_path.symlink_to(protected, target_is_directory=True)

        handlers, stderr = self.configure_logging(data_path / "logs" / "openrfid.log")
        self.assertEqual(handlers, [])
        self.assertIn("OpenRFID file logging disabled", stderr)
        self.assertEqual(list(protected.iterdir()), [])

    def test_nonregular_log_file_skips_file_handler(self):
        log_path = self.directory / "openrfid.log"
        log_path.mkdir()

        handlers, stderr = self.configure_logging(log_path)
        self.assertEqual(handlers, [])
        self.assertIn("log path is not a regular file", stderr)

    def test_fifo_log_file_is_rejected_after_open(self):
        log_path = self.directory / "openrfid.log"
        handlers, _ = self.configure_logging(log_path)
        log_path.unlink()
        os.mkfifo(log_path)
        # Keep a reader open so the writer reaches fstat.
        reader = os.open(log_path, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, reader)

        with self.assertRaisesRegex(OSError, "log path is not a regular file"):
            handlers[0]._open()
        self.assertTrue(stat.S_ISFIFO(log_path.lstat().st_mode))

    def test_reopen_rejects_ancestor_replaced_with_fifo(self):
        data_path = self.directory / "printer_data"
        handlers, _ = self.configure_logging(data_path / "logs" / "openrfid.log")
        data_path.rename(self.directory / "old_printer_data")
        os.mkfifo(data_path)

        with self.assertRaises(NotADirectoryError):
            handlers[0]._open()

    def test_rollover_rejects_log_replaced_with_symlink(self):
        log_path = self.directory / "openrfid.log"
        handlers, _ = self.configure_logging(log_path)
        protected = self.directory / "protected.log"
        protected.write_text("keep this\n")
        log_path.unlink()
        log_path.symlink_to(protected)

        with self.assertRaises(OSError):
            handlers[0].doRollover()

        self.assertTrue(log_path.is_symlink())
        self.assertEqual(protected.read_text(), "keep this\n")
        self.assertEqual(list(self.directory.glob("openrfid.log.*")), [])

    def test_rotate_rejects_symlink_at_destination(self):
        log_path = self.directory / "openrfid.log"
        handlers, _ = self.configure_logging(log_path)
        protected = self.directory / "protected.log"
        protected.write_text("keep this\n")
        destination = self.directory / "openrfid.log.2000-01-01"
        destination.symlink_to(protected)

        with self.assertRaises(OSError):
            handlers[0].rotate(log_path, destination)

        self.assertTrue(log_path.is_file())
        self.assertTrue(destination.is_symlink())
        self.assertEqual(protected.read_text(), "keep this\n")

    def test_rollover_keeps_seven_regular_backups(self):
        log_path = self.directory / "openrfid.log"
        handlers, _ = self.configure_logging(log_path)
        handlers[0].stream.write("rotate this\n")
        backups = [self.directory / f"openrfid.log.2000-01-{day:02d}" for day in range(1, 8)]
        for backup in backups:
            backup.touch()
        symlink = self.directory / "openrfid.log.1999-01-01"
        symlink.symlink_to(backups[-1])

        handlers[0].doRollover()

        self.assertEqual(log_path.read_text(), "")
        self.assertFalse(backups[0].exists())
        self.assertTrue(symlink.is_symlink())
        rotated = set(self.directory.glob("openrfid.log.*")) - set(backups) - {symlink}
        self.assertEqual(len(rotated), 1)
        self.assertEqual(rotated.pop().read_text(), "rotate this\n")

    def test_regular_log_path_attaches_file_handler(self):
        log_path = self.directory / "logs" / "openrfid.log"

        handlers, stderr = self.configure_logging(log_path)
        self.assertEqual(len(handlers), 1)
        self.assertTrue(log_path.is_file())
        self.assertEqual(stderr, "")

    def test_open_closes_descriptor_once_on_invalid_encoding(self):
        log_path = self.directory / "openrfid.log"
        handler = openrfid.SafeRotatingFileHandler(
            str(log_path), when="midnight", interval=1, backupCount=7,
            encoding="no-such-encoding", delay=True,
        )
        opened = []
        real_open = os.open

        def record_open(path, flags, *args, **kwargs):
            fd = real_open(path, flags, *args, **kwargs)
            if path == log_path.name:
                opened.append(fd)
            return fd

        with patch.object(openrfid.os, "open", side_effect=record_open):
            with self.assertRaises(LookupError):
                handler._open()

        self.assertEqual(len(opened), 1)
        with self.assertRaises(OSError):
            os.fstat(opened[0])

    def test_init_script_uses_runtime_config(self):
        init_script = ROOT / "etc/init.d/S99openrfid"
        self.assertIn(
            "set -- /usr/bin/python3 /usr/local/bin/openrfid.py \\\n        /var/run/openrfid.cfg \\\n",
            init_script.read_text(),
        )
        for shell in ("sh", "bash"):
            with self.subTest(shell=shell):
                subprocess.run([shell, "-n", init_script], check=True)


if __name__ == "__main__":
    unittest.main()
