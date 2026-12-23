#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

if [[ -z "${CREATE_FIRMWARE:-}" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -euo pipefail

THEME_DIR="$ROOTFS_DIR/usr/local/share/firmware-config/html/theme"
echo ">> Generating default U1 dark web theme stylesheet..."
{
  printf ':root { --u1-request: dark; }\n'
  cat "$THEME_DIR/u1.css"
} > "$THEME_DIR/u1-dark-default.css"
chmod 0644 "$THEME_DIR/u1-dark-default.css"
