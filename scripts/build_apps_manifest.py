#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Generate `U1_apps_manifest_<version>.json` from pinned `extended-pkg` definitions."""

import argparse
import glob
import json
import os
import re
import sys
import tempfile
from urllib.parse import urlparse

ASSIGN_RE = re.compile(r"^([A-Z0-9_]+)=(.*)$")
VERSION_RE = re.compile(r"^[A-Za-z0-9._-]+$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def parse_pkg_definition(path: str) -> dict:
    raw = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            m = ASSIGN_RE.match(stripped)
            if not m:
                continue
            key, val = m.group(1), m.group(2).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            raw[key] = val

    name = os.path.basename(path)
    version = raw.get("PKG_VERSION", "").strip()
    if not VERSION_RE.match(version):
        raise ValueError(f"Package '{name}' has invalid PKG_VERSION '{version}'")

    url = raw.get("PKG_URL", "").strip()
    url = url.replace("${PKG_VERSION}", version).replace("$PKG_VERSION", version)
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or any(ch.isspace() for ch in url):
        raise ValueError(f"Package '{name}' has invalid PKG_URL '{url}'")

    sha256 = raw.get("PKG_SHA256", "").strip().lower()
    if not SHA256_RE.match(sha256):
        raise ValueError(f"Package '{name}' has invalid PKG_SHA256 '{sha256}'")

    strip_raw = raw.get("PKG_STRIP_COMPONENTS", "1").strip()
    if strip_raw not in ("0", "1"):
        raise ValueError(f"Package '{name}' has invalid PKG_STRIP_COMPONENTS '{strip_raw}'")

    return {
        "label": raw.get("PKG_LABEL", name).strip() or name,
        "version": version,
        "url": url,
        "sha256": sha256,
        "strip_components": int(strip_raw),
    }


def build_manifest(overlays_dir: str, version: str, source_url: str) -> dict:
    pattern = os.path.join(overlays_dir, "**", "root", "usr", "local", "share", "extended-pkg", "*")
    packages = {}
    for path in sorted(glob.glob(pattern, recursive=True)):
        if not os.path.isfile(path):
            continue
        name = os.path.basename(path)
        packages[name] = parse_pkg_definition(path)

    if not packages:
        raise RuntimeError(f"No extended-pkg definitions found under {overlays_dir}")

    return {
        "schema": 1,
        "type": "apps-manifest",
        "version": version,
        "source_url": source_url.strip(),
        "packages": packages,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Build modular extended-pkg apps manifest JSON."
    )
    parser.add_argument("--overlays-dir", default="overlays")
    parser.add_argument("--version", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)

    manifest = build_manifest(args.overlays_dir, args.version, args.source_url)
    parent = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".apps-manifest-", suffix=".json", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(manifest, f, sort_keys=True, indent=2)
            f.write("\n")
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, args.output)
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise

    print(f"Wrote {len(manifest['packages'])} package entries to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
