#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import configparser
import contextlib
import errno
import fcntl
import os
import re
import stat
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

def open_config(cfg_file, flags=0, errors=None):
    """Open a config file for reading. Anything but a regular file is refused, so a FIFO cannot block."""
    def opener(path, mode):
        fd = os.open(path, mode | os.O_NONBLOCK | flags)
        st = os.fstat(fd)
        if stat.S_ISREG(st.st_mode):
            return fd
        os.close(fd)
        if stat.S_ISDIR(st.st_mode):
            raise IsADirectoryError(errno.EISDIR, os.strerror(errno.EISDIR), path)
        raise OSError(errno.EINVAL, "Not a regular file", path)
    return open(cfg_file, "r", encoding="utf-8", errors=errors, opener=opener)

def get_value(cfg_file, section, key, default=None):
    """Print a value from the config file."""
    # RawConfigParser: values may contain `%`. Not strict: duplicates must not hide every other value.
    cfg = configparser.RawConfigParser(strict=False)
    try:
        # `cfg.read()` would skip a file that it cannot open.
        with open_config(cfg_file) as f:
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

def read_lines(cfg_file, flags=0):
    with open_config(cfg_file, flags, errors="surrogateescape") as f:
        lines = f.readlines()
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return lines

def write_lines(cfg_file, lines):
    """Replace the file in one step, so a reader or a power loss never sees half of it."""
    st = os.lstat(cfg_file)
    tmp = tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", errors="surrogateescape", delete=False,
        dir=os.path.dirname(cfg_file), prefix=f".{os.path.basename(cfg_file)}.", suffix=".tmp"
    )
    try:
        with tmp:
            tmp.writelines(lines)
            tmp.flush()
            # On the open file: `lava` can replace the name with a symlink.
            if os.geteuid() == 0:
                os.fchown(tmp.fileno(), st.st_uid, st.st_gid)
            os.fchmod(tmp.fileno(), stat.S_IMODE(st.st_mode))
            os.fsync(tmp.fileno())
        os.replace(tmp.name, cfg_file)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp.name)
        raise

def open_lock(lock_path):
    """Open or create the lock file. Returns the descriptor and whether this call created the file."""
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    # The file can disappear between the two calls.
    for _ in range(8):
        with contextlib.suppress(FileExistsError):
            return os.open(lock_path, flags | os.O_CREAT | os.O_EXCL, 0o644), True
        with contextlib.suppress(FileNotFoundError):
            return os.open(lock_path, flags), False
    fail(f"Cannot open '{lock_path}': it keeps changing")

@contextlib.contextmanager
def locked(cfg_file):
    """Hold the config lock for a read and write. Yields the path to use.

    Root refuses a symlinked config file. Other users get the path that the symlink points to.
    """
    if os.geteuid() == 0:
        # `lava` owns the folder and could point root at any file.
        if os.path.islink(cfg_file):
            fail(f"Refusing to write '{cfg_file}' as root: it is a symlink")
        # Leave the file itself unresolved, in case it is replaced after the check.
        folder, name = os.path.split(cfg_file)
        cfg_file = os.path.join(os.path.realpath(folder), name)
    else:
        cfg_file = os.path.realpath(cfg_file)
    if not os.path.exists(cfg_file):
        fail(f"Config file '{cfg_file}' does not exist")
    lock_path = os.path.join(os.path.dirname(cfg_file), f".{os.path.basename(cfg_file)}.lock")
    fd, created = open_lock(lock_path)
    try:
        lock_st = os.fstat(fd)
        if not stat.S_ISREG(lock_st.st_mode) or lock_st.st_nlink != 1:
            fail(f"Refusing to use '{lock_path}': not a regular file with a single link")
        if created and os.geteuid() == 0:
            # Never for an existing file: `lava` can hard-link a root file here, and remove the
            # link before the check above. The lock only needs read access.
            st = os.lstat(cfg_file)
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
        lines = read_lines(path, os.O_NOFOLLOW)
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
        lines = read_lines(path, os.O_NOFOLLOW)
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
        lines = read_lines(path, os.O_NOFOLLOW)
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
