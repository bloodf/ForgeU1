#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2025 @paxx12

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

SHORT_SHA=$(git rev-parse --short HEAD 2>/dev/null || echo "")

mv "$ROOTFS_DIR/etc/FULLVERSION" "$ROOTFS_DIR/etc/BASE_VERSION"

if [[ -n "$GIT_VERSION" ]]; then
  CLEAN_VERSION="${GIT_VERSION#v}"
  echo "$CLEAN_VERSION" > "$ROOTFS_DIR/etc/FULLVERSION"
  if [[ -n "$SHORT_SHA" && ( "$CLEAN_VERSION" == *"-g$SHORT_SHA" || "$CLEAN_VERSION" == *"-$SHORT_SHA" ) ]]; then
    echo "$CLEAN_VERSION" > "$ROOTFS_DIR/etc/BUILD_VERSION"
  elif git tag --points-at HEAD 2>/dev/null | grep -Fxq "v$CLEAN_VERSION" || [[ -z "$SHORT_SHA" ]]; then
    echo "$CLEAN_VERSION" > "$ROOTFS_DIR/etc/BUILD_VERSION"
  else
    echo "${CLEAN_VERSION}-g${SHORT_SHA}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
  fi
else
  # <git-branch-name>-g<sha>
  GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
  echo "${GIT_BRANCH}" > "$ROOTFS_DIR/etc/FULLVERSION"
  if [[ -n "$SHORT_SHA" ]]; then
    echo "${GIT_BRANCH}-g${SHORT_SHA}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
  else
    echo "${GIT_BRANCH}" > "$ROOTFS_DIR/etc/BUILD_VERSION"
  fi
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

# Upgrade mirror endpoint. Refuse upstream mirrors on fork builds, and any URL that is not `https://`.
if [[ -n "$FIRMWARE_UPGRADE_URL" ]]; then
  case "$FIRMWARE_UPGRADE_URL" in
    *snapmakeru1-extended-firmware.pages.dev*|*paxx12*)
      echo "Error: Refusing upstream FIRMWARE_UPGRADE_URL '$FIRMWARE_UPGRADE_URL' in ForgeU1 build." >&2
      exit 1
      ;;
    https://*) ;;
    *)
      echo "Error: FIRMWARE_UPGRADE_URL '$FIRMWARE_UPGRADE_URL' must start with https://." >&2
      exit 1
      ;;
  esac
  echo "$FIRMWARE_UPGRADE_URL" > "$ROOTFS_DIR/etc/FIRMWARE_UPGRADE_URL"
fi
