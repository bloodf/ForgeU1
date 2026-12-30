#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @noon92

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

set -eo pipefail

# pushraker (https://github.com/noon92/pushraker): push notifications as a
# Moonraker component. Pinned; a new firmware brings a new pushraker.
# pip pulls in its dependencies (Apprise, requests, Pillow) that the image
# doesn't have yet at this step.
# PyPI's index no longer lists this release, so the wheel comes from its direct
# PyPI file URL and pip installs it by path.
# The sha256 is PyPI's for the wheel: cache_file.sh and pip refuse any other file.
PUSHRAKER_VERSION=0.4.9
PUSHRAKER_SHA256=6de9ac3194470be55b87fc915c3d9f8e0c2fe387eb28159350e2bbc7f5af8d8e
PUSHRAKER_WHEEL="pushraker-$PUSHRAKER_VERSION-py3-none-any.whl"
PUSHRAKER_URL="https://files.pythonhosted.org/packages/37/be/2b42e472f09dfce526e700aa46bdf1b41878c7e88d81b287c17c8b82a202/$PUSHRAKER_WHEEL"

echo ">> Installing pushraker $PUSHRAKER_VERSION via pip3"
cache_file.sh "$ROOTFS_DIR/cache/pip/$PUSHRAKER_WHEEL" "$PUSHRAKER_URL" "$PUSHRAKER_SHA256"
cache_pip.sh "$ROOTFS_DIR" "/cache/pip/$PUSHRAKER_WHEEL" --hash=sha256:$PUSHRAKER_SHA256

# The Klipper macros and the settings page come from the package: link them
# where the extended config and nginx expect them. find_spec locates the
# package without running its code.
PKG_DIR=$(chroot_firmware.sh "$ROOTFS_DIR" python3 -c \
  'import importlib.util; print(importlib.util.find_spec("pushraker").submodule_search_locations[0])')
test -n "$PKG_DIR"
test -e "$ROOTFS_DIR$PKG_DIR/klipper/pushraker.cfg"
test -e "$ROOTFS_DIR$PKG_DIR/web/index.html"
test -f "$ROOTFS_DIR/usr/local/share/pushraker/moonraker.cfg"
ln -sfn "$PKG_DIR/klipper/pushraker.cfg" "$ROOTFS_DIR/usr/local/share/pushraker/klipper.cfg"
ln -sfn "$PKG_DIR/web" "$ROOTFS_DIR/usr/local/share/pushraker/web"
