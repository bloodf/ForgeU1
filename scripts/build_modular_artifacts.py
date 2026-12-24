#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Build-time snapshot and packaging tool for modular extended firmware layers."""

import argparse
import hashlib
import io
import json
import os
import posixpath
import stat
import sys
import tarfile
import tempfile

# Keep in sync with `overlays/firmware-extended/04-modular-updates/root/usr/local/bin/extended-module`.
BIND_DIRS = (
    "home/lava/fluidd",
    "home/lava/mainsail",
    "usr/local/share/firmware-config",
    "usr/local/filament-ui",
    "usr/local/share/spoollink",
    "usr/local/share/openrfid",
    "usr/local/share/gui-i18n",
    "etc/hooks",
    "etc/nginx/fluidd.d",
)

OVERLAY_DIRS = (
    "home/lava/klipper/klippy",
    "home/lava/moonraker/moonraker",
    "home/lava/origin_printer_data/config",
)

# Keep as a subset of `ALLOWED_BIND_FILES` in `extended-module`.
# Omit `usr/local/bin/extended-diag` and `etc/init.d/S99firmware-config` from
# packaged layers so `v1.0.0`/`v1.0.1` Base images accept newer layer archives.
BIND_FILES = (
    "usr/local/bin/firmware-config.py",
    "usr/local/bin/extended-config.py",
    "usr/local/bin/fork-firmware-upgrade.py",
    "usr/local/bin/openrfid.py",
    "usr/local/bin/rfid_reader_mapping.py",
    "usr/local/bin/spoollink_migrate.py",
    "usr/local/bin/extended-pkg",
    "usr/local/bin/bespok3d-pkg",
    "usr/local/sbin/octoeverywhered",
)

SKIP_DIR_NAMES = {"__pycache__", ".omc"}
SKIP_FILE_NAMES = {".DS_Store"}


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_text(path: str, default: str = "") -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return default


def _should_skip_file(name: str) -> bool:
    return name in SKIP_FILE_NAMES or name.endswith(".pyc") or name.endswith(".pyo")


def _skip_unsafe_symlink(full_path: str, rel_path: str) -> bool:
    """Skip the symlinks that `_safe_extract_layer` in `extended-module` refuses."""
    if not os.path.islink(full_path):
        return False
    target = os.readlink(full_path)
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel_path), target))
    if not (resolved.startswith("/") or resolved == ".." or resolved.startswith("../")):
        return False
    print(f"Skipping symlink that points outside the layer: {rel_path} -> {target}")
    return True


def _tar_owner(rel_path: str):
    if rel_path == "home/lava" or rel_path.startswith("home/lava/"):
        return 1000, 1000, "lava", "lava"
    return 0, 0, "root", "root"


def _add_path(tar: tarfile.TarFile, full_path: str, rel_path: str) -> None:
    st = os.lstat(full_path)
    uid, gid, uname, gname = _tar_owner(rel_path)

    info = tarfile.TarInfo(name=rel_path)
    info.uid = uid
    info.gid = gid
    info.uname = uname
    info.gname = gname
    info.mtime = 0

    if stat.S_ISLNK(st.st_mode):
        info.type = tarfile.SYMTYPE
        info.linkname = os.readlink(full_path)
        info.mode = 0o777
        tar.addfile(info)
        return

    if stat.S_ISDIR(st.st_mode):
        info.type = tarfile.DIRTYPE
        info.mode = stat.S_IMODE(st.st_mode) & ~0o6000
        tar.addfile(info)
        return

    if stat.S_ISREG(st.st_mode):
        info.type = tarfile.REGTYPE
        info.mode = stat.S_IMODE(st.st_mode) & ~0o6000
        info.size = st.st_size
        with open(full_path, "rb") as f:
            tar.addfile(info, f)
        return

    raise RuntimeError(f"Refusing non-regular entry in modular layer: {rel_path}")


def cmd_snapshot(rootfs: str, output: str) -> int:
    rootfs = os.path.abspath(rootfs)
    snapshot = {}
    for rel_dir in OVERLAY_DIRS:
        base_dir = os.path.join(rootfs, rel_dir)
        if not os.path.isdir(base_dir):
            continue
        for cur, dirs, files in os.walk(base_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIR_NAMES)
            for fname in sorted(files):
                if _should_skip_file(fname):
                    continue
                full = os.path.join(cur, fname)
                if os.path.islink(full) or not os.path.isfile(full):
                    continue
                rel = os.path.relpath(full, rootfs).replace(os.sep, "/")
                snapshot[rel] = _sha256_file(full)

    parent = os.path.dirname(os.path.abspath(output))
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".stock-manifest-", suffix=".json", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, sort_keys=True, indent=2)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, output)
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise
    print(f"Snapshot wrote {len(snapshot)} file hashes to {output}")
    return 0


def cmd_package(rootfs: str, snapshot_path: str, output: str) -> int:
    rootfs = os.path.abspath(rootfs)
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)

    included_bind_dirs = []
    included_overlay_dirs = []
    included_bind_files = []
    entries = {}  # rel_path -> full_path

    # 1. Full directory trees for BIND_DIRS.
    for rel_dir in BIND_DIRS:
        base_dir = os.path.join(rootfs, rel_dir)
        if not os.path.isdir(base_dir):
            continue
        included_bind_dirs.append(rel_dir)
        entries[rel_dir] = base_dir
        for cur, dirs, files in os.walk(base_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIR_NAMES)
            for dname in dirs:
                full_d = os.path.join(cur, dname)
                rel_d = os.path.relpath(full_d, rootfs).replace(os.sep, "/")
                if _skip_unsafe_symlink(full_d, rel_d):
                    continue
                entries[rel_d] = full_d
            for fname in sorted(files):
                if _should_skip_file(fname):
                    continue
                full_f = os.path.join(cur, fname)
                rel_f = os.path.relpath(full_f, rootfs).replace(os.sep, "/")
                if _skip_unsafe_symlink(full_f, rel_f):
                    continue
                entries[rel_f] = full_f

    # 2. Only new/modified regular files for OVERLAY_DIRS.
    overlay_files = []
    for rel_dir in OVERLAY_DIRS:
        base_dir = os.path.join(rootfs, rel_dir)
        if not os.path.isdir(base_dir):
            continue
        changed_in_dir = []
        for cur, dirs, files in os.walk(base_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIR_NAMES)
            for fname in sorted(files):
                if _should_skip_file(fname):
                    continue
                full_f = os.path.join(cur, fname)
                if os.path.islink(full_f) or not os.path.isfile(full_f):
                    continue
                rel_f = os.path.relpath(full_f, rootfs).replace(os.sep, "/")
                if snapshot.get(rel_f) != _sha256_file(full_f):
                    changed_in_dir.append((rel_f, full_f))
        if changed_in_dir:
            included_overlay_dirs.append(rel_dir)
            for rel_f, full_f in changed_in_dir:
                overlay_files.append(rel_f)
                entries[rel_f] = full_f

    # 3. Single files for BIND_FILES.
    for rel_file in BIND_FILES:
        full_f = os.path.join(rootfs, rel_file)
        if os.path.isfile(full_f) and not os.path.islink(full_f):
            included_bind_files.append(rel_file)
            entries[rel_file] = full_f

    manifest = {
        "schema": 1,
        "type": "extended-layer",
        "version": _read_text(os.path.join(rootfs, "etc/FULLVERSION"), "unknown"),
        "build_version": _read_text(os.path.join(rootfs, "etc/BUILD_VERSION"), "unknown"),
        "base_version": _read_text(os.path.join(rootfs, "etc/BASE_VERSION"), "unknown"),
        "profile": _read_text(os.path.join(rootfs, "etc/BUILD_PROFILE"), "extended"),
        "source_url": _read_text(os.path.join(rootfs, "etc/FIRMWARE_SOURCE_URL"), ""),
        "bind_dirs": included_bind_dirs,
        "overlay_dirs": included_overlay_dirs,
        "bind_files": included_bind_files,
        "overlay_file_count": len(overlay_files),
    }

    manifest_bytes = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode("utf-8")
    parent = os.path.dirname(os.path.abspath(output))
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".layer-", suffix=".tar.gz", dir=parent)
    os.close(fd)
    try:
        with tarfile.open(tmp_path, "w:gz", compresslevel=6) as tar:
            minfo = tarfile.TarInfo(name="manifest.json")
            minfo.mode = 0o644
            minfo.uid = 0
            minfo.gid = 0
            minfo.uname = "root"
            minfo.gname = "root"
            minfo.mtime = 0
            minfo.size = len(manifest_bytes)
            tar.addfile(minfo, io.BytesIO(manifest_bytes))

            for rel_path in sorted(entries):
                _add_path(tar, entries[rel_path], rel_path)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, output)
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise

    size_mb = os.path.getsize(output) / (1024 * 1024)
    print(
        f"Packaged extended layer {manifest['profile']} {manifest['version']} -> "
        f"{output} ({size_mb:.2f} MB, {len(entries)} entries, {len(overlay_files)} overlay files)"
    )
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Snapshot stock rootfs files and package modular extended layer tarballs."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_snap = sub.add_parser("snapshot")
    p_snap.add_argument("--rootfs", required=True)
    p_snap.add_argument("--output", required=True)

    p_pkg = sub.add_parser("package")
    p_pkg.add_argument("--rootfs", required=True)
    p_pkg.add_argument("--snapshot", required=True)
    p_pkg.add_argument("--output", required=True)

    args = parser.parse_args(argv)
    if args.command == "snapshot":
        return cmd_snapshot(args.rootfs, args.output)
    return cmd_package(args.rootfs, args.snapshot, args.output)


if __name__ == "__main__":
    sys.exit(main())
