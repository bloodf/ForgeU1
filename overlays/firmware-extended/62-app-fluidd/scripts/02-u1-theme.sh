#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

if [[ -z "${CREATE_FIRMWARE:-}" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -euo pipefail

FLUIDD_DIR="$ROOTFS_DIR/home/lava/fluidd"
SVG_SRC="$ROOTFS_DIR/usr/local/share/firmware-config/html/theme/u1.svg"

if [[ -d "$FLUIDD_DIR" && -f "$SVG_SRC" ]]; then
  echo ">> Installing Snapmaker U1 emblem and preset into Fluidd..."
  install -m 0644 "$SVG_SRC" "$FLUIDD_DIR/logo_snapmaker_u1.svg"

  python3 -B - "$FLUIDD_DIR/config.json" <<'PY'
import json
import os
import sys
import tempfile

path = sys.argv[1]
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

presets = data.setdefault("themePresets", [])
preset = {
    "name": "Snapmaker U1",
    "color": "#6486FF",
    "isDark": True,
    "logo": {"src": "logo_snapmaker_u1.svg"},
}
if not any(p.get("name") == "Snapmaker U1" for p in presets):
    presets.append(preset)

fd, tmp = tempfile.mkstemp(prefix=".fluidd-config-", suffix=".json", dir=os.path.dirname(path))
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)
except BaseException:
    try:
        os.remove(tmp)
    except FileNotFoundError:
        pass
    raise
PY
fi
