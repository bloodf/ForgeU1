#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -eo pipefail

GIT_URL=https://github.com/scross01/prometheus-klipper-exporter.git
GIT_SHA=4ed58e69dd51b5e6c4c9c8ddc4dab495f55d43df

SOURCE_DIR="$CACHE_DIR/prometheus-klipper-exporter"
TARGET_DIR="$BUILD_DIR/prometheus-klipper-exporter"
PATCH_DIR="$(dirname "$0")/../exporter-patches"

cache_git.sh "$SOURCE_DIR" "$GIT_URL" "$GIT_SHA"
mkdir "$TARGET_DIR"
git -C "$SOURCE_DIR" archive "$GIT_SHA" | tar -xf - -C "$TARGET_DIR"
patch -F 0 --no-backup-if-mismatch -d "$TARGET_DIR" -p1 < "$PATCH_DIR/01-validate-filament-color.patch"
patch -F 0 --no-backup-if-mismatch -d "$TARGET_DIR" -p1 < "$PATCH_DIR/02-omit-missing-extruder-readings.patch"
install -Dm644 "$TARGET_DIR/LICENSE" "$1/usr/local/share/licenses/prometheus-klipper-exporter/LICENSE"

echo ">> Compiling prometheus-klipper-exporter..."
# Note: Requires Go toolchain in build environment
# GOTOOLCHAIN=auto lets Debian Trixie's go 1.24 fetch the go 1.25 toolchain required by go.mod.
GOTOOLCHAIN=auto GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go -C "$TARGET_DIR" build -buildvcs=false -o "$1/usr/local/bin/prometheus-klipper-exporter" .

echo ">> Validate binaries..."
stat "$1/usr/local/bin/prometheus-klipper-exporter" >/dev/null
