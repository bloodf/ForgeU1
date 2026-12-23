#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

if [[ -z "${CREATE_FIRMWARE:-}" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -euo pipefail

MAINSAIL_THEMES="$ROOTFS_DIR/home/lava/mainsail/img/themes"
SVG_SRC="$ROOTFS_DIR/usr/local/share/firmware-config/html/theme/u1.svg"

if [[ -d "$MAINSAIL_THEMES" && -f "$SVG_SRC" ]]; then
  echo ">> Installing Snapmaker U1 emblem into Mainsail themes..."
  install -m 0644 "$SVG_SRC" "$MAINSAIL_THEMES/sidebarLogo-u1.svg"
fi
