#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2025 @paxx12

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

ABBRV=$(git describe --abbrev --always)

mv "$ROOTFS_DIR/etc/FULLVERSION" "$ROOTFS_DIR/etc/BASE_VERSION"

if [[ "$GIT_VERSION" == *"-$ABBRV" ]]; then
  # 0.9.0-paxx12-1-gabcdef0
  echo "${GIT_VERSION#v}" > "$ROOTFS_DIR/etc/FULLVERSION"
  echo "${GIT_VERSION#v}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
elif [[ -n "$GIT_VERSION" ]]; then
  # 0.9.0-paxx12-1-gabcdef0
  echo "${GIT_VERSION#v}" > "$ROOTFS_DIR/etc/FULLVERSION"
  echo "${GIT_VERSION#v}-${ABBRV}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
else
  # <git-branch-name>-<abbr>
  GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
  echo "${GIT_BRANCH}" > "$ROOTFS_DIR/etc/FULLVERSION"
  echo "${GIT_BRANCH}-${ABBRV}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
fi

if [[ -n "$PROFILE" ]]; then
  echo "$PROFILE" > "$ROOTFS_DIR/etc/BUILD_PROFILE"
fi

# Default to this fork's repository so local, PR, rolling, and release builds
# all update from our base instead of upstream.
if [[ -z "$FORK_SOURCE_URL" ]] && [[ -f "$ROOT_DIR/vars.mk" ]]; then
  FORK_SOURCE_URL=$(sed -n 's/^FORK_SOURCE_URL=//p' "$ROOT_DIR/vars.mk" | head -n 1)
fi
FIRMWARE_SOURCE_URL="${FIRMWARE_SOURCE_URL:-$FORK_SOURCE_URL}"
if [[ -n "$FIRMWARE_SOURCE_URL" ]]; then
  echo "$FIRMWARE_SOURCE_URL" > "$ROOTFS_DIR/etc/FIRMWARE_SOURCE_URL"
fi

# Upgrade mirror endpoint. Refuse upstream mirrors on fork builds.
if [[ -n "$FIRMWARE_UPGRADE_URL" ]]; then
  case "$FIRMWARE_UPGRADE_URL" in
    *snapmakeru1-extended-firmware.pages.dev*|*paxx12*)
      echo "Error: Refusing upstream FIRMWARE_UPGRADE_URL '$FIRMWARE_UPGRADE_URL' in fork build." >&2
      exit 1
      ;;
  esac
  echo "$FIRMWARE_UPGRADE_URL" > "$ROOTFS_DIR/etc/FIRMWARE_UPGRADE_URL"
fi
