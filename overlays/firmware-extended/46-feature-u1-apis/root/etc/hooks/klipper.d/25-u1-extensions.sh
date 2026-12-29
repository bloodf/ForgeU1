# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Enable Wave 7 Klipper extras and read-only diagnostic macros.
# Sourced by S60klipper: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    # `lava` owns these directories, so a symlink in them could point root at any
    # file. True if the path, its directory or a printer_data parent is a symlink.
    _u1_ext_linked() {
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
    _u1_ext_write() (
        if _u1_ext_linked "$1" || [ -d "$1" ]; then
            logger -s -p user.warning -t "klipper[$$]" -- "Refusing to write $1: symlink in path or not a file"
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
        logger -s -p user.warning -t "klipper[$$]" -- "Failed to write $1"
        return 1
    )
    _u1_ext_cfg="${U1_EXTENSIONS_KLIPPER_CFG:-/oem/printer_data/config/extended/klipper/25_u1_extensions.cfg}"
    _u1_ext_write "$_u1_ext_cfg" <<'EOF'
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
    unset _u1_ext_cfg
    unset -f _u1_ext_linked _u1_ext_write
fi
