#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import configparser
from contextlib import contextmanager
import io
import logging
import logging.handlers
import os
from pathlib import Path
import runpy
import stat
import sys
import time


LOG_FILE = "/oem/printer_data/logs/openrfid.log"
MAX_ROTATIONS = 7


class SafeRotatingFileHandler(logging.handlers.TimedRotatingFileHandler):
    @contextmanager
    def _log_directory(self):
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        directory_fd = os.open("/", flags)
        try:
            for part in Path(self.baseFilename).parent.parts[1:]:
                try:
                    child_fd = os.open(part, flags, dir_fd=directory_fd)
                except FileNotFoundError:
                    try:
                        os.mkdir(part, 0o755, dir_fd=directory_fd)
                    except FileExistsError:
                        pass
                    child_fd = os.open(part, flags, dir_fd=directory_fd)
                try:
                    os.close(directory_fd)
                finally:
                    directory_fd = child_fd
            yield directory_fd
        finally:
            os.close(directory_fd)

    def _open(self):
        # A FIFO opened for writing can block before fstat can reject it.
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK
        with self._log_directory() as directory_fd:
            try:
                fd = os.open(Path(self.baseFilename).name, flags, 0o644, dir_fd=directory_fd)
            except IsADirectoryError as error:
                raise OSError(f"log path is not a regular file: {self.baseFilename}") from error
            stream = None
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    raise OSError(f"log path is not a regular file: {self.baseFilename}")
                stream = io.FileIO(fd, self.mode, closefd=True)
                fd = -1
                stream = io.BufferedWriter(stream)
                return io.TextIOWrapper(stream, encoding=self.encoding)
            except BaseException:
                if stream is not None:
                    stream.close()
                elif fd >= 0:
                    os.close(fd)
                raise

    def shouldRollover(self, record):
        return int(time.time()) >= self.rolloverAt

    def rotate(self, source, dest):
        source_name = Path(source).name
        dest_name = Path(dest).name
        with self._log_directory() as directory_fd:
            for name in (source_name, dest_name):
                try:
                    mode = os.lstat(name, dir_fd=directory_fd).st_mode
                except FileNotFoundError:
                    if name == source_name:
                        return
                    continue
                if not stat.S_ISREG(mode):
                    raise OSError(f"log path is not a regular file: {name}")
            os.replace(source_name, dest_name, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)

        # Reopen after replace so overlayfs sees the newly renamed backup.
        prefix = source_name + "."
        with self._log_directory() as directory_fd:
            with os.scandir(directory_fd) as entries:
                backups = sorted(
                    entry.name for entry in entries
                    if entry.name.startswith(prefix)
                    and self.extMatch.fullmatch(entry.name[len(prefix):])
                    and entry.is_file(follow_symlinks=False)
                )
            for name in backups[:max(0, len(backups) - self.backupCount)]:
                try:
                    os.unlink(name, dir_fd=directory_fd)
                except FileNotFoundError:
                    pass

    def doRollover(self):
        now = int(time.time())
        start = self.rolloverAt - self.interval
        interval_start = time.localtime(start)
        daylight_saving = time.localtime(now).tm_isdst
        if daylight_saving != interval_start.tm_isdst:
            interval_start = time.localtime(start + (3600 if daylight_saving else -3600))
        destination = self.baseFilename + "." + time.strftime(self.suffix, interval_start)

        if self.stream:
            self.stream.close()
            self.stream = None
        self.rotate(self.baseFilename, destination)
        self.stream = self._open()
        self.rolloverAt = self.computeRollover(now)


def configure_logging():
    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handlers = [
        logging.handlers.SysLogHandler(address="/dev/log"),
        logging.StreamHandler(sys.stderr),
    ]
    for handler in handlers:
        handler.setFormatter(formatter)
    logging.root.handlers = handlers
    logging.root.setLevel(logging.INFO)

    try:
        file_handler = SafeRotatingFileHandler(
            LOG_FILE, when="midnight", interval=1, backupCount=MAX_ROTATIONS,
        )
    except OSError as error:
        logging.warning("OpenRFID file logging disabled: %s", error)
        return
    file_handler.setFormatter(formatter)
    logging.root.addHandler(file_handler)


def write_config(target, sources):
    config = configparser.RawConfigParser()
    config.optionxform = str
    config.read(sources)

    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", closefd=False) as output:
            config.write(output)
    finally:
        os.close(fd)


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <target.cfg> [source.cfg ...]")
        sys.exit(1)

    configure_logging()
    target = sys.argv[1]
    write_config(target, sys.argv[2:])

    sys.argv = [sys.argv[0], target]
    sys.path.insert(0, "/usr/local/share/openrfid")
    os.chdir("/usr/local/share/openrfid")
    runpy.run_path("main.py", run_name="__main__")


if __name__ == "__main__":
    main()
