# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Enable Wave 7 Moonraker APIs in extended/moonraker/20_u1_apis.cfg.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    _u1_api_cfg="${U1_APIS_MOONRAKER_CFG:-/oem/printer_data/config/extended/moonraker/20_u1_apis.cfg}"
    _u1_ext_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_ext_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    _u1_rs_vo_flag="${U1_REMOTE_SCREEN_VIEW_ONLY_FLAG:-/run/remote-screen-view-only}"
    mkdir -p "$(dirname "$_u1_api_cfg")"
    cat > "$_u1_api_cfg" <<'EOF'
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
    chown lava:lava "$_u1_api_cfg" 2>/dev/null || true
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
fi
