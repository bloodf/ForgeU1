#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -eo pipefail

SW="$ROOTFS_DIR/home/lava/fluidd/sw.js"

# Keep standalone pages and camera routes outside the app shell (HTTPS only).
# Older Fluidd used a catch-all route with `denylist:[`. Fluidd v1.39.0+
# restricts navigation to a root-only allowlist that excludes subpaths.
# Fail the build if neither pattern appears once.
if [[ "$(grep -o -F 'denylist:[' "$SW" | wc -l)" -eq 1 ]]; then
  sed -i 's#denylist:\[#&/^\\/(firmware-config|https-check|screen|syncthing|ai-assistant|webcam[234]?)(\\/|\\?|$)/,#' "$SW"
elif [[ "$(grep -o -E 'allowlist:\[RegExp\(`\^\$\{[A-Za-z0-9_$]+\}\(index\\\\\.html\)\?\(\\\\\?\|\$\)`\)\]' "$SW" | wc -l)" -eq 1 ]]; then
  echo ">> Service worker already limits navigation to root index.html"
else
  echo "ERROR: neither service worker denylist nor root-only allowlist found once in $SW"
  exit 1
fi

# Verify the exact Fluidd manifest suffix used by nginx sub_filter occurs once.
[[ "$(grep -o -F '<link rel="manifest" href="./manifest.webmanifest"></head>' "$ROOTFS_DIR/home/lava/fluidd/index.html" | wc -l)" -eq 1 ]] || { echo "ERROR: Fluidd manifest suffix not found once in index.html"; exit 1; }

# A new revision for each firmware build: the service worker keeps serving its
# cached index.html until the revision changes, so browsers fetch it again after
# an upgrade, with what nginx injects into it.
[[ "$(grep -o -E '"revision":"[0-9a-f]+","url":"index\.html"' "$SW" | wc -l)" -eq 1 ]] || { echo "ERROR: index.html revision not found once in $SW"; exit 1; }
REV="$({ git -C "$ROOT_DIR" rev-parse HEAD; cat "$ROOTFS_DIR/home/lava/fluidd/index.html" "$ROOTFS_DIR/etc/nginx/fluidd.d/firmware-config.conf" "$ROOTFS_DIR/usr/local/share/firmware-config/html/topbar.js"; } | md5sum | cut -d' ' -f1)"
sed -i -E 's#"revision":"[0-9a-f]+"(,"url":"index\.html")#"revision":"'"$REV"'"\1#' "$SW"
