#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

if [[ -z "${CREATE_FIRMWARE:-}" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -euo pipefail

ASSETS="$ROOTFS_DIR/home/lava/fluidd/assets"

# `topbar.js` copies the Fluidd login to the `moonraker_token` cookie. It finds the token with
# the `config/getTokenKeys` getter and watches `auth.currentUser`. Fail the build if a Fluidd
# update renames either, or Web Authentication breaks for cameras and Firmware Config.
grep -rqE --include='*.js' 'getTokenKeys:.{0,200}return ?\{userToken:[`"'"'"']user-token-' "$ASSETS" || {
  echo "ERROR: Fluidd getTokenKeys no longer returns userToken, update topbar.js"
  exit 1
}
grep -rqE --include='*.js' 'setCurrentUser\([^)]*\)\{[A-Za-z0-9_$]+\.currentUser=' "$ASSETS" || {
  echo "ERROR: Fluidd auth store no longer sets currentUser, update topbar.js"
  exit 1
}
echo ">> Fluidd exposes the token key and auth state that topbar.js reads"
