# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Enable Wave 7 Moonraker APIs in extended/moonraker/20_u1_apis.cfg.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    _u1_api_cfg="${U1_APIS_MOONRAKER_CFG:-/oem/printer_data/config/extended/moonraker/20_u1_apis.cfg}"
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
EOF
    chown lava:lava "$_u1_api_cfg" 2>/dev/null || true
    unset _u1_api_cfg
fi
