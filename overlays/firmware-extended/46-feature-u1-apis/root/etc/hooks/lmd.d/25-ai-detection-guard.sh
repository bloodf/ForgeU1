# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Keep stock AI defect detection configuration intact and warn when camera settings
# disable `lmd`, regardless of which touchscreen GUI (`snapmaker`, `helixscreen`) is active.
# Sourced by S90lmd between 20-camera-selection.sh and 30-helixscreen.sh: never call exit.
if [ "${1:-}" = "start" ]; then
    # `lava` owns these directories, so a symlink in them could point root at any
    # file. True if the path, its directory or a printer_data parent is a symlink.
    _u1_ai_linked() {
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
    _u1_ai_write() (
        if _u1_ai_linked "$1" || [ -d "$1" ]; then
            logger -s -p user.warning -t "lmd[$$]" -- "Refusing to write $1: symlink in path or not a file"
            return 1
        fi
        stage="${U1_HOOK_TMP_DIR:-/oem/.hook-tmp}"
        tmp=""
        { [ -d "$stage" ] || mkdir -m 700 "$stage"; } &&
            [ ! -L "$stage" ] && [ -O "$stage" ] && chmod 700 "$stage" &&
            mkdir -p "${1%/*}" &&
            if [ ! -L "${1%/*}" ] && [ -d "${1%/*}" ]; then
                chown -h lava:lava "${1%/*}" 2>/dev/null || true
            fi &&
            tmp=$(mktemp "$stage/.tmp.XXXXXX") &&
            cat > "$tmp" && chmod 644 "$tmp" &&
            { chown -h lava:lava "$tmp" 2>/dev/null || true; } &&
            mv -f "$tmp" "$1" && return 0
        [ -z "$tmp" ] || rm -f "$tmp"
        logger -s -p user.warning -t "lmd[$$]" -- "Failed to write $1"
        return 1
    )
    _u1_ai_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_ai_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    _u1_ai_defect_json="${U1_DEFECT_JSON:-/home/lava/printer_data/config/snapmaker/defect_detection.json}"
    # /home/lava/printer_data is a stock symlink to /oem/printer_data that `lava`
    # could repoint, so use the real path.
    case "$_u1_ai_defect_json" in
        /home/lava/printer_data/*) _u1_ai_defect_json="/oem${_u1_ai_defect_json#/home/lava}" ;;
    esac
    _u1_ai_cam="paxx12"
    _u1_ai_gui="snapmaker"
    if [ -x "$_u1_ai_helper" ] || [ -f "$_u1_ai_helper" ]; then
        _u1_ai_cam=$("$_u1_ai_helper" get "$_u1_ai_cfg" camera internal paxx12 2>/dev/null || echo "paxx12")
        _u1_ai_gui=$("$_u1_ai_helper" get "$_u1_ai_cfg" components gui snapmaker 2>/dev/null || echo "snapmaker")
    fi
    if [ ! -f "$_u1_ai_defect_json" ]; then
        _u1_ai_write "$_u1_ai_defect_json" <<'EOF'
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
    fi
    if [ "$_u1_ai_cam" = "none" ]; then
        logger -p user.warning -t "lmd[$$]" -- "AI defect detection requires [camera] internal=paxx12 or snapmaker (active gui=$_u1_ai_gui)"
    else
        logger -p user.info -t "lmd[$$]" -- "AI defect detection active with gui=$_u1_ai_gui camera=$_u1_ai_cam"
    fi
    unset _u1_ai_cfg _u1_ai_helper _u1_ai_defect_json _u1_ai_cam _u1_ai_gui
    unset -f _u1_ai_linked _u1_ai_write
fi
