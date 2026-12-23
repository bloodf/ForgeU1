#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

if [[ -z "${CREATE_FIRMWARE:-}" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -euo pipefail

echo ">> Bundling offline Help & Docs JSON..."
PYTHONDONTWRITEBYTECODE=1 python3 -B "$ROOT_DIR/scripts/build_docs_bundle.py" \
  --repo-root "$ROOT_DIR" \
  --output-dir "$ROOTFS_DIR/usr/local/share/firmware-config/html"
