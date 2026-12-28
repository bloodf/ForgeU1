#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Install only the two supported USB rules. Never pass free-form commands to udev."""

import os
from pathlib import Path
import re
import stat
import subprocess
import sys

SOURCE = Path("/oem/printer_data/config/extended/udev.d")
FLAG = Path("/oem/.persist_udev")
TARGET = Path("/run/udev/rules.d/99-forgeu1.rules")
UDEVADM = "/usr/bin/udevadm"
TTY = 'SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"'
HUB = re.compile(r'SUBSYSTEM=="usb", ATTR\{idVendor\}=="([0-9a-f]{4})", '
                 r'ATTR\{idProduct\}=="([0-9a-f]{4})", ATTR\{power/control\}="on"')


def read_rules():
    rules = {}
    directory = os.open(SOURCE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        names = sorted(name for name in os.listdir(directory) if name.endswith(".rules"))
        if len(names) > 16:
            raise ValueError("Too many USB rule files (maximum 16).")
        for name in names:
            fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    raise ValueError("Expected a regular USB rule file.")
                data = os.read(fd, 4097)
            finally:
                os.close(fd)
            if len(data) > 4096:
                raise ValueError("USB rule file exceeds 4096 bytes.")
            for number, line in enumerate(data.decode().splitlines(), 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if line == TTY:
                    rules[TTY] = ("--subsystem-match=tty", "--sysname-match=ttyUSB*")
                elif match := HUB.fullmatch(line):
                    vendor, product = match.groups()
                    rules[line] = ("--subsystem-match=usb", f"--attr-match=idVendor={vendor}",
                                   f"--attr-match=idProduct={product}")
                else:
                    raise ValueError(f"Unsupported USB rule in {name!r} on line {number}.")
                if len(rules) > 16:
                    raise ValueError("Too many USB rules (maximum 16).")
    finally:
        os.close(directory)
    if not rules:
        raise ValueError("Add at least one supported rule in extended/udev.d first.")
    return rules


def apply(action):
    if action == "boot":
        if not FLAG.is_file():
            return
        # Recovery on older Base images moves extended/ but does not know our flag.
        if not SOURCE.is_dir():
            FLAG.unlink(missing_ok=True)
            return
    rules = read_rules()
    if action == "enable":
        FLAG.touch(mode=0o600)
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    pending = TARGET.with_suffix(".tmp")
    pending.write_text("\n".join(rules) + "\n")
    pending.replace(TARGET)
    try:
        subprocess.run([UDEVADM, "control", "--reload-rules"], check=True, timeout=5)
        for filters in rules.values():
            subprocess.run([UDEVADM, "trigger", "--action=change", *filters], check=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        TARGET.unlink(missing_ok=True)
        subprocess.run([UDEVADM, "control", "--reload-rules"], timeout=5)
        raise


if __name__ == "__main__":
    if sys.argv[1:] not in (["enable"], ["boot"]):
        sys.exit("Usage: udev-rules.py enable|boot")
    try:
        apply(sys.argv[1])
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
