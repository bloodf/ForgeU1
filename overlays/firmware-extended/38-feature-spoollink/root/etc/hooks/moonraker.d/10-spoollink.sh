# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

# Render the Moonraker `[spoolman]` and `[spoollink]` config from the Spoolman
# configuration.
#
# `[spoolman] host` in `extended2.cfg` is the single source of truth. When a host
# is configured, generate the Moonraker `[spoolman]` block (built-in usage
# tracking) and the `[spoollink]` block (the SpoolLink component that bridges
# Spoolman to the AFC/RFID stack) into the extended config directory pointing at
# it; otherwise remove the generated config.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "$1" = start ]; then
    # `lava` owns these directories, so a symlink in them could point root at any
    # file. True if the path, its directory or a printer_data parent is a symlink.
    _spoollink_linked() {
        [ -L "$1" ] && return 0
        set -- "${1%/*}"
        while [ ! -L "$1" ]; do
            case "$1" in
                */printer_data|*/config|*/extended|*/moonraker|*/klipper|*/snapmaker) set -- "${1%/*}" ;;
                *) return 1 ;;
            esac
        done
        return 0
    }
    # Replace file $1 with stdin. The temporary file stays in a root-only directory
    # on the same filesystem, so `lava` cannot swap it for a symlink.
    # The body is a subshell, so its variables do not leak.
    _spoollink_write() (
        if _spoollink_linked "$1" || [ -d "$1" ]; then
            logger -s -p user.warning -t "moonraker[$$]" -- "Refusing to write $1: symlink in path or not a file"
            return 1
        fi
        stage="${U1_HOOK_TMP_DIR:-/oem/.hook-tmp}"
        tmp=""
        { [ -d "$stage" ] || mkdir -m 700 "$stage"; } &&
            [ ! -L "$stage" ] && [ -O "$stage" ] && chmod 700 "$stage" &&
            mkdir -p "${1%/*}" && tmp=$(mktemp "$stage/.tmp.XXXXXX") &&
            cat > "$tmp" && chmod 644 "$tmp" &&
            { chown -h lava:lava "$tmp" 2>/dev/null || true; } &&
            mv -f "$tmp" "$1" && return 0
        [ -z "$tmp" ] || rm -f "$tmp"
        logger -s -p user.warning -t "moonraker[$$]" -- "Failed to write $1"
        return 1
    )
    EXTENDED_CFG="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    MOONRAKER_CFG="${U1_SPOOLLINK_MOONRAKER_CFG:-/oem/printer_data/config/extended/moonraker/spoollink.cfg}"
    CACHE_DIR="${U1_SPOOLLINK_CACHE_DIR:-/oem/printer_data/config/extended/spoollink}"
    EXTENDED_CONFIG_BIN="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"

    SPOOLMAN_HOST=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman host "" 2>/dev/null)
    FORCE_GENERIC_VENDOR=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman force_generic_vendor false 2>/dev/null)
    TAG_STORE=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman tag_store card_uids 2>/dev/null)
    MIRROR_LOCATION=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman mirror_location false 2>/dev/null)
    PRINTER_NAME=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman printer_name "" 2>/dev/null)
    DUPLICATE_UID_GUARD=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman duplicate_uid_guard true 2>/dev/null)
    EXTENDED_COLORS=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman extended_colors true 2>/dev/null)
    LOG_SPOOL_DROPS=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman log_spool_drops false 2>/dev/null)
    CACHE_RECONCILE=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman cache_reconcile true 2>/dev/null)
    KEEP_TAG_SUBTYPE=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman keep_tag_subtype true 2>/dev/null)
    FLUIDD_ASSIGN=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman fluidd_assign false 2>/dev/null)
    CLEAR_MISSING_CARD=$("$EXTENDED_CONFIG_BIN" get "$EXTENDED_CFG" spoolman clear_missing_card true 2>/dev/null)

    if [ -n "$SPOOLMAN_HOST" ]; then
        if _spoollink_linked "$CACHE_DIR"; then
            logger -s -p user.warning -t "moonraker[$$]" -- "Refusing to set up $CACHE_DIR: symlink in path"
        else
            mkdir -p "$CACHE_DIR"
            if [ ! -L "$CACHE_DIR" ] && [ -d "$CACHE_DIR" ]; then
                chown -h lava:lava "$CACHE_DIR"
            fi
        fi
        _spoollink_write "$MOONRAKER_CFG" <<EOF
# Spoolman Integration (generated from extended2.cfg [spoolman] host).
# See: https://moonraker.readthedocs.io/en/latest/configuration/#spoolman
[spoolman]
server: $SPOOLMAN_HOST
sync_rate: 5

# SpoolLink component: bridges Spoolman to the Snapmaker AFC/RFID stack.
[spoollink]
server: $SPOOLMAN_HOST
cache_dir: $CACHE_DIR
force_generic_vendor: $FORCE_GENERIC_VENDOR
tag_store: ${TAG_STORE:-card_uids}
mirror_location: ${MIRROR_LOCATION:-false}
printer_name: $PRINTER_NAME
duplicate_uid_guard: ${DUPLICATE_UID_GUARD:-true}
extended_colors: ${EXTENDED_COLORS:-true}
log_spool_drops: ${LOG_SPOOL_DROPS:-false}
cache_reconcile: ${CACHE_RECONCILE:-true}
keep_tag_subtype: ${KEEP_TAG_SUBTYPE:-true}
fluidd_assign: ${FLUIDD_ASSIGN:-false}
clear_missing_card: ${CLEAR_MISSING_CARD:-true}
EOF
    elif _spoollink_linked "${MOONRAKER_CFG%/*}"; then
        logger -s -p user.warning -t "moonraker[$$]" -- "Refusing to remove $MOONRAKER_CFG: symlink in path"
    else
        rm -f "$MOONRAKER_CFG"
    fi
    unset EXTENDED_CFG MOONRAKER_CFG CACHE_DIR EXTENDED_CONFIG_BIN SPOOLMAN_HOST FORCE_GENERIC_VENDOR \
        TAG_STORE MIRROR_LOCATION PRINTER_NAME DUPLICATE_UID_GUARD EXTENDED_COLORS LOG_SPOOL_DROPS \
        CACHE_RECONCILE KEEP_TAG_SUBTYPE FLUIDD_ASSIGN CLEAR_MISSING_CARD
    unset -f _spoollink_linked _spoollink_write
fi
