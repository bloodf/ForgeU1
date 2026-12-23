# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Enable Wave 7 Klipper extras and read-only diagnostic macros.
# Sourced by S60klipper: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    _u1_ext_cfg="${U1_EXTENSIONS_KLIPPER_CFG:-/oem/printer_data/config/extended/klipper/25_u1_extensions.cfg}"
    mkdir -p "$(dirname "$_u1_ext_cfg")"
    cat > "$_u1_ext_cfg" <<'EOF'
# Managed by /etc/hooks/klipper.d/25-u1-extensions.sh
[u1_chamber_soak]
[u1_pause_at_layer]
[u1_quiet_mode]
[u1_toolchange_stats]

[gcode_macro RESULTAT_PHASE_STEPPING]
description: Report active phase stepping calibration status and validity
gcode:
    {% set ps = printer.phase_stepping_calibrate|default({}) %}
    RESPOND TYPE=echo MSG="Phase Stepping: state={ps.state|default('unknown')} auto_enable={ps.auto_enable|default(false)} valid={ps.calibration_valid|default(false)} error={ps.error|default('')}"
EOF
    chown lava:lava "$_u1_ext_cfg" 2>/dev/null || true
    unset _u1_ext_cfg
fi
