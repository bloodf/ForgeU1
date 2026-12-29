# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Enable Wave 7 Moonraker APIs in extended/moonraker/20_u1_apis.cfg.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    # `lava` owns these directories, so a symlink in them could point root at any
    # file. True if the path, its directory or a printer_data parent is a symlink.
    _u1_api_linked() {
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
    _u1_api_write() (
        if _u1_api_linked "$1" || [ -d "$1" ]; then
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
    _u1_api_cfg="${U1_APIS_MOONRAKER_CFG:-/oem/printer_data/config/extended/moonraker/20_u1_apis.cfg}"
    _u1_ext_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_ext_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    _u1_rs_vo_flag="${U1_REMOTE_SCREEN_VIEW_ONLY_FLAG:-/run/remote-screen-view-only}"
    _u1_api_write "$_u1_api_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/20-u1-apis.sh
[rfid_api]
[print_schedule]
[calibration_api]
[u1_health]
[camera_controls]
[ai_detection]
[print_preflight]
[night_mode]
EOF
    for _u1_bl in /sys/class/backlight/backlight/brightness /sys/class/backlight/backlight/bl_power; do
        if [ -e "$_u1_bl" ]; then
            chgrp lava "$_u1_bl" 2>/dev/null || true
            chmod g+w "$_u1_bl" 2>/dev/null || true
        fi
    done
    _u1_rs_vo="false"
    if [ -x "$_u1_ext_helper" ] || [ -f "$_u1_ext_helper" ]; then
        _u1_rs_vo=$("$_u1_ext_helper" get "$_u1_ext_cfg" web remote_screen_view_only false 2>/dev/null || echo "false")
    fi
    mkdir -p "$(dirname "$_u1_rs_vo_flag")" 2>/dev/null || true
    if [ "$_u1_rs_vo" = "true" ]; then
        printf '{"view_only":true}' > "$_u1_rs_vo_flag" 2>/dev/null || true
    else
        rm -f "$_u1_rs_vo_flag" 2>/dev/null || true
    fi
    unset _u1_api_cfg _u1_ext_cfg _u1_ext_helper _u1_rs_vo_flag _u1_bl _u1_rs_vo
    unset -f _u1_api_linked _u1_api_write
fi
