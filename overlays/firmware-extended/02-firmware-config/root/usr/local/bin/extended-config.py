#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import configparser
import contextlib
import fcntl
import os
import re
import shutil
import sys
import tempfile

ANY_SECTION_RE = re.compile(r"^\s*\[.+\]\s*([#;].*)?$")
COMMENTED_SECTION_RE = re.compile(r"^\s*#\s*\[.+\]\s*$")
COMMENT_RE = re.compile(r"^\s*[#;]")
# Config keys start in lower case here, so labels such as `# Example: ...` stay comments.
# `(?!//)` does the same for URLs.
COMMENTED_KEY_RE = re.compile(r"^#\s*[a-z0-9_][A-Za-z0-9_.-]*\s*[=:](?!//)")

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)

def section_header_re(section):
    return re.compile(rf"^\s*\[\s*{re.escape(section)}\s*\]\s*([#;].*)?$")

def get_value(cfg_file, section, key, default=None):
    """Print a value from the config file."""
    # RawConfigParser: values may contain `%`. Not strict: duplicates must not hide every other value.
    cfg = configparser.RawConfigParser(strict=False)
    try:
        # `cfg.read()` would skip a file that it cannot open.
        with open(cfg_file, "r", encoding="utf-8") as f:
            cfg.read_file(f)
    except FileNotFoundError:
        pass
    except (configparser.Error, OSError, UnicodeDecodeError) as e:
        if default is None:
            fail(f"Cannot read '{cfg_file}': {e}")
        print(f"WARNING: Cannot read '{cfg_file}', using default '{default}' for [{section}] {key}: {e}", file=sys.stderr)
        print(default.strip())
        return

    if default is None:
        if not cfg.has_section(section):
            fail(f"Section '{section}' not found in config")
        if not cfg.has_option(section, key):
            fail(f"Key '{key}' not found in section '{section}'")

    print(cfg.get(section, key, fallback=default).strip())

def read_lines(cfg_file):
    with open(cfg_file, "r", encoding="utf-8", errors="surrogateescape") as f:
        lines = f.readlines()
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return lines

def write_lines(cfg_file, lines):
    """Replace the file in one step, so a reader or a power loss never sees half of it."""
    st = os.stat(cfg_file)
    tmp = tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", errors="surrogateescape", delete=False,
        dir=os.path.dirname(cfg_file), prefix=f".{os.path.basename(cfg_file)}.", suffix=".tmp"
    )
    try:
        with tmp:
            tmp.writelines(lines)
            tmp.flush()
            os.fsync(tmp.fileno())
        shutil.copymode(cfg_file, tmp.name)
        if os.geteuid() == 0:
            os.chown(tmp.name, st.st_uid, st.st_gid)
        os.replace(tmp.name, cfg_file)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp.name)
        raise

@contextlib.contextmanager
def locked(cfg_file):
    """Hold the config lock for a read and write. Yields the path to use, with symlinks resolved."""
    cfg_file = os.path.realpath(cfg_file)
    if not os.path.exists(cfg_file):
        fail(f"Config file '{cfg_file}' does not exist")
    lock_path = os.path.join(os.path.dirname(cfg_file), f".{os.path.basename(cfg_file)}.lock")
    fd = os.open(lock_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o644)
    try:
        if os.geteuid() == 0:
            # The owner of the config must be able to take the lock too.
            st = os.stat(cfg_file)
            os.fchown(fd, st.st_uid, st.st_gid)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield cfg_file
    finally:
        os.close(fd)

def section_end(lines, start):
    """Index of the first section header after `start`, or the end of the file."""
    return next((i for i in range(start, len(lines)) if ANY_SECTION_RE.match(lines[i])), len(lines))

def insert_position(lines, start, end):
    """Where a new key goes in the section body `lines[start:end]`: after its last non-blank line."""
    body_end = end
    if end < len(lines):
        # Comments right above the next header describe that section, when a blank line sets them apart.
        while body_end > start and COMMENT_RE.match(lines[body_end - 1]):
            body_end -= 1
        if body_end > start and lines[body_end - 1].strip():
            body_end = end
    while body_end > start and not lines[body_end - 1].strip():
        body_end -= 1
    return body_end

def set_value(cfg_file, section, key, value, create_section=True, create_key=True):
    """Set a key in a section."""
    if any(c in text for text in (section, key, value) for c in "\r\n"):
        fail("Section, key and value must be a single line")

    section_re = section_header_re(section)
    key_re = re.compile(rf"^\s*{re.escape(key)}\s*[=:]", re.IGNORECASE)
    new_line = f"{key}: {value}\n"

    with locked(cfg_file) as path:
        lines = read_lines(path)
        bodies = [(i + 1, section_end(lines, i + 1)) for i, line in enumerate(lines) if section_re.match(line)]
        keys = [i for start, end in bodies for i in range(start, end) if key_re.match(lines[i])]

        if not bodies and not create_section:
            fail(f"Section '{section}' does not exist for update")
        if not keys and not create_key:
            fail(f"Key '{key}' does not exist in section '{section}' for update")

        if keys:
            # Earlier versions could add a key twice. Keep one.
            duplicates = set(keys[1:])
            if duplicates:
                print(f"WARNING: Removing duplicate '{key}' in section '{section}'", file=sys.stderr)
            lines = [new_line if i == keys[0] else line for i, line in enumerate(lines) if i not in duplicates]
        elif bodies:
            pos = insert_position(lines, *bodies[0])
            lines = [*lines[:pos], new_line, *lines[pos:]]
        else:
            blank = ["\n"] if lines and lines[-1].strip() else []
            lines = [*lines, *blank, f"[{section}]\n", new_line]

        write_lines(path, lines)

    print(f"[{section}] {key}: {value}")

def comment_section(cfg_file, section_name):
    """Comment out a section header and all its keys."""
    section_re = section_header_re(section_name)

    with locked(cfg_file) as path:
        lines = read_lines(path)
        changed = {}
        for start, header in enumerate(lines):
            if not section_re.match(header):
                continue
            for i in range(start, section_end(lines, start + 1)):
                if lines[i].strip() and not COMMENT_RE.match(lines[i]):
                    changed[i] = f"# {lines[i]}"
        if changed:
            write_lines(path, [changed.get(i, line) for i, line in enumerate(lines)])

    report_changes(changed, "comment")

def uncomment_section(cfg_file, section_name):
    """Uncomment a section header and its keys. Other comments stay as they are."""
    header_re = re.compile(rf"^\s*#\s*\[\s*{re.escape(section_name)}\s*\]\s*$")

    with locked(cfg_file) as path:
        lines = read_lines(path)
        changed = {}
        start = next((i for i, line in enumerate(lines) if header_re.match(line)), None)
        if start is not None:
            changed[start] = re.sub(r"^\s*#\s*", "", lines[start])
            for i in range(start + 1, len(lines)):
                if ANY_SECTION_RE.match(lines[i]) or COMMENTED_SECTION_RE.match(lines[i]):
                    break
                if COMMENTED_KEY_RE.match(lines[i]):
                    changed[i] = re.sub(r"^#\s*", "", lines[i])
            write_lines(path, [changed.get(i, line) for i, line in enumerate(lines)])

    report_changes(changed, "uncomment")

def report_changes(changed, operation):
    if changed:
        print("OK")
        print("".join(line for _, line in sorted(changed.items())).rstrip())
    else:
        print(f"No section found to {operation}")

def has_section(cfg_file, section):
    """Check if a section exists in the config file."""
    if not os.path.exists(cfg_file):
        fail(f"Config file '{cfg_file}' does not exist")

    section_re = section_header_re(section)
    if any(section_re.match(line) for line in read_lines(cfg_file)):
        print("yes")
        return

    print("no")
    sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Usage: extended-config.py <operation> <cfg_file> <section> [key] [value]", file=sys.stderr)
        print("  get <cfg_file> <section> <key> [default]  - Get a config value", file=sys.stderr)
        print("  add <cfg_file> <section> <key> <value>    - Set a config value (creates if missing)", file=sys.stderr)
        print("  update <cfg_file> <section> <key> <value> - Set a config value in an existing section", file=sys.stderr)
        print("  comment <cfg_file> <section>              - Comment a section header and its keys", file=sys.stderr)
        print("  uncomment <cfg_file> <section>            - Uncomment a section header and its keys", file=sys.stderr)
        print("  has <cfg_file> <section>                  - Check if section exists (exit 0=yes, 1=no)", file=sys.stderr)
        sys.exit(1)

    operation, args = sys.argv[1], sys.argv[2:]
    try:
        if operation == 'get' and len(args) in (3, 4):
            get_value(*args)
        elif operation == 'add' and len(args) == 4:
            set_value(*args)
        elif operation == 'update' and len(args) == 4:
            set_value(*args, create_section=False)
        elif operation == 'comment' and len(args) == 2:
            comment_section(*args)
        elif operation == 'uncomment' and len(args) == 2:
            uncomment_section(*args)
        elif operation == 'has' and len(args) == 2:
            has_section(*args)
        else:
            fail("Invalid arguments")
    except OSError as e:
        fail(str(e))

if __name__ == "__main__":
    main()
