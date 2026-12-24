# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

if [ "$1" = start ]; then
    EXTENDED_CFG="${EXTENDED_CFG:-/home/lava/printer_data/config/extended/extended2.cfg}"
    EXTENDED_CONFIG_PY="${EXTENDED_CONFIG_PY:-/usr/local/bin/extended-config.py}"
    UPGRADE_URL_FILE="${FIRMWARE_UPGRADE_URL_FILE:-/etc/FIRMWARE_UPGRADE_URL}"
    SOURCE_URL_FILE="${FIRMWARE_SOURCE_URL_FILE:-/etc/FIRMWARE_SOURCE_URL}"
    VERSION_FILE="${VERSION_FILE:-/etc/VERSION}"
    FULLVERSION_FILE="${FULLVERSION_FILE:-/etc/FULLVERSION}"
    BUILD_VERSION_FILE="${BUILD_VERSION_FILE:-/etc/BUILD_VERSION}"
    BUILD_PROFILE_FILE="${BUILD_PROFILE_FILE:-/etc/BUILD_PROFILE}"
    DEFAULT_FORK_UPGRADE_URL="https://forgeu1.vercel.app/api/device/firmware/latest"

    FIRMWARE_IMPOSTER=$("$EXTENDED_CONFIG_PY" get "$EXTENDED_CFG" components fork_upgrade "" 2>/dev/null || true)
    if [ -z "$FIRMWARE_IMPOSTER" ]; then
        FIRMWARE_IMPOSTER=$("$EXTENDED_CONFIG_PY" get "$EXTENDED_CFG" components upgrade auto 2>/dev/null || echo "auto")
    fi

    FULLVERSION=$(cat "$FULLVERSION_FILE" 2>/dev/null || true)
    ACTIVE_LAYER_STATUS_FILE="${ACTIVE_LAYER_STATUS_FILE:-/run/modular-layer/active.json}"
    if [ -f "$ACTIVE_LAYER_STATUS_FILE" ]; then
        LAYER_VER=$(sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$ACTIVE_LAYER_STATUS_FILE" | head -n 1)
        if [ -n "$LAYER_VER" ]; then
            FULLVERSION="$LAYER_VER"
        fi
    fi
    if [ "$FIRMWARE_IMPOSTER" = "auto" ]; then
        case "$FULLVERSION" in
            *-develop-*) FIRMWARE_IMPOSTER=develop ;;
            *) FIRMWARE_IMPOSTER=stable ;;
        esac
    elif [ "$FIRMWARE_IMPOSTER" = "rolling" ]; then
        FIRMWARE_IMPOSTER=develop
    fi

    SOURCE_URL=$(cat "$SOURCE_URL_FILE" 2>/dev/null || true)
    if [ -e "$UPGRADE_URL_FILE" ]; then
        UPGRADE_URL=$(cat "$UPGRADE_URL_FILE")
        case "$UPGRADE_URL" in
            *snapmakeru1-extended-firmware.pages.dev*|*paxx12*)
                case "$SOURCE_URL" in
                    *paxx12*) ;;
                    *)
                        echo "Refusing upstream firmware upgrade mirror ($UPGRADE_URL) on fork build."
                        FIRMWARE_IMPOSTER=none
                        ;;
                esac
                ;;
        esac
    else
        case "$SOURCE_URL" in
            ""|*bloodf/ForgeU1*|*bloodf/SnapmakerU1-Extended-Firmware*)
                UPGRADE_URL="$DEFAULT_FORK_UPGRADE_URL"
                ;;
            *)
                echo "Firmware upgrades are not available for this build."
                FIRMWARE_IMPOSTER=none
                ;;
        esac
    fi

    export LD_PRELOAD="/usr/local/lib/libfirmware-imposter.so${LD_PRELOAD:+:$LD_PRELOAD}"
    export FW_UPDATE_URL="/api/device/firmware/latest"

    case "$FIRMWARE_IMPOSTER" in
        stable|testing|develop)
            echo "Starting lmd with firmware-upgrade imposter (channel=$FIRMWARE_IMPOSTER)!"
            VERSION=$(cat "$VERSION_FILE" 2>/dev/null || true)
            BUILD_VERSION=$(cat "$BUILD_VERSION_FILE" 2>/dev/null || true)
            BUILD_PROFILE=$(cat "$BUILD_PROFILE_FILE" 2>/dev/null || true)
            export FW_UPDATE_REWRITE_URL="$UPGRADE_URL?channel=$FIRMWARE_IMPOSTER&version=$VERSION&fullversion=$FULLVERSION&build_version=$BUILD_VERSION&build_profile=$BUILD_PROFILE"
            ;;
        *)
            echo "Starting lmd with firmware-upgrade check disabled!"
            export FW_UPDATE_BLOCK=1
            ;;
    esac
fi
