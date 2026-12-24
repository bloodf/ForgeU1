# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Keep stock AI defect detection configuration intact and warn when camera settings
# disable `lmd`, regardless of which touchscreen GUI (`snapmaker`, `helixscreen`) is active.
# Sourced by S90lmd between 20-camera-selection.sh and 30-helixscreen.sh: never call exit.
if [ "${1:-}" = "start" ]; then
    _u1_ai_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_ai_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    _u1_ai_defect_json="${U1_DEFECT_JSON:-/home/lava/printer_data/config/snapmaker/defect_detection.json}"
    _u1_ai_cam="paxx12"
    _u1_ai_gui="snapmaker"
    if [ -x "$_u1_ai_helper" ] || [ -f "$_u1_ai_helper" ]; then
        _u1_ai_cam=$("$_u1_ai_helper" get "$_u1_ai_cfg" camera internal paxx12 2>/dev/null || echo "paxx12")
        _u1_ai_gui=$("$_u1_ai_helper" get "$_u1_ai_cfg" components gui snapmaker 2>/dev/null || echo "snapmaker")
    fi
    if [ ! -f "$_u1_ai_defect_json" ]; then
        mkdir -p "$(dirname "$_u1_ai_defect_json")"
        chown lava:lava "$(dirname "$_u1_ai_defect_json")" 2>/dev/null || true
        cat > "$_u1_ai_defect_json" <<'EOF'
{
  "main_enable": true,
  "sen_high_factor": 0.2,
  "sen_medium_factor": 0.3,
  "sen_low_factor": 0.5,
  "clean_bed": {
    "enable": true,
    "check_window": 3,
    "sensitivity": "low"
  },
  "noodle": {
    "enable": true,
    "check_window": 10,
    "sensitivity": "low"
  },
  "nozzle": {
    "enable": false,
    "sensitivity": "low"
  },
  "wraphead": {
    "enable": false,
    "check_window": 10,
    "sensitivity": "medium"
  }
}
EOF
        chown lava:lava "$_u1_ai_defect_json" 2>/dev/null || true
        chmod 644 "$_u1_ai_defect_json" 2>/dev/null || true
    fi
    if [ "$_u1_ai_cam" = "none" ]; then
        logger -p user.warning -t "lmd[$$]" -- "AI defect detection requires [camera] internal=paxx12 or snapmaker (active gui=$_u1_ai_gui)"
    else
        logger -p user.info -t "lmd[$$]" -- "AI defect detection active with gui=$_u1_ai_gui camera=$_u1_ai_cam"
    fi
    unset _u1_ai_cfg _u1_ai_helper _u1_ai_defect_json _u1_ai_cam _u1_ai_gui
fi
