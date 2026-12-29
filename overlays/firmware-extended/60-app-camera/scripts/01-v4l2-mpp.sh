#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

GIT_URL=https://github.com/paxx12/v4l2-mpp.git
GIT_SHA=a6ee1476280310a8a2da8701811a0d60e7042613

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -eo pipefail

SOURCE_DIR="$CACHE_DIR/v4l2-mpp"
TARGET_DIR="$BUILD_DIR/v4l2-mpp"
PATCH_DIR="$(dirname "$0")/../v4l2-mpp-patches"
cache_git.sh "$SOURCE_DIR" "$GIT_URL" "$GIT_SHA"

# Keep compiled dependencies in the cache and patch a fresh copy of the apps.
if [[ "$(git -C "$SOURCE_DIR" rev-parse HEAD)" != "$GIT_SHA" ]]; then
  echo "Error: refresh $SOURCE_DIR at $GIT_SHA (including submodules)." >&2
  exit 1
fi
mkdir "$TARGET_DIR"
git -C "$SOURCE_DIR" archive "$GIT_SHA" Makefile apps common tests | tar -xf - -C "$TARGET_DIR"
ln -s "$SOURCE_DIR/deps" "$TARGET_DIR/deps"
patch -F 0 --no-backup-if-mismatch -d "$TARGET_DIR" -p1 < "$PATCH_DIR/01-rtsp-recovery.patch"
patch -F 0 --no-backup-if-mismatch -d "$TARGET_DIR" -p1 < "$PATCH_DIR/02-webrtc-ice-servers.patch"
patch -F 0 --no-backup-if-mismatch -d "$TARGET_DIR" -p1 < "$PATCH_DIR/03-capture-fps-pacer.patch"
install -m 644 "$PATCH_DIR/frame_pacer.h" "$TARGET_DIR/common/capture-common/"
install -m 644 "$PATCH_DIR/rtsp_queue.h" "$TARGET_DIR/apps/stream-rtsp/"

echo ">> Setting up cross-compilation environment..."
export CROSS_COMPILE=aarch64-linux-gnu-
export CC="${CROSS_COMPILE}gcc"
export CXX="${CROSS_COMPILE}g++"
export AR="${CROSS_COMPILE}ar"
export RANLIB="${CROSS_COMPILE}ranlib"
export STRIP="${CROSS_COMPILE}strip"

echo ">> Compiling dependencies..."
make -C "$TARGET_DIR" deps

echo ">> Compiling v4l2-mpp applications..."
make -C "$TARGET_DIR" install DESTDIR="$1"

echo ">> Validate binaries..."
stat "$1/usr/local/bin/capture-v4l2-jpeg-mpp" >/dev/null
stat "$1/usr/local/bin/capture-v4l2-raw-mpp" >/dev/null
stat "$1/usr/local/bin/stream-rtsp" >/dev/null
stat "$1/usr/local/bin/stream-webrtc" >/dev/null
stat "$1/usr/local/bin/stream-http.py" >/dev/null
stat "$1/usr/local/bin/control-v4l2.py" >/dev/null

echo ">> Patching stream-http.py to serve pages requested with a query string..."
STREAM_HTTP="$1/usr/local/bin/stream-http.py"
if ! grep -qF 'ALLOWED_PATHS[path]' "$STREAM_HTTP"; then
  echo "ERROR: ALLOWED_PATHS[path] not found in $STREAM_HTTP, check whether this patch is still needed"
  exit 1
fi
sed -i 's/ALLOWED_PATHS\[path\]/ALLOWED_PATHS[parsed_path]/' "$STREAM_HTTP"
grep -qF 'ALLOWED_PATHS[parsed_path]' "$STREAM_HTTP" || { echo "ERROR: could not patch $STREAM_HTTP"; exit 1; }

echo ">> v4l2-mpp installation completed successfully."
