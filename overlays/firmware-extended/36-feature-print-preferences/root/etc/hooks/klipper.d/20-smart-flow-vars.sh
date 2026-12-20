# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

# Link the `[save_variables]` section for Smart Flow Calibration when the
# feature is enabled and no other config defines that section. Runs after
# 10-multiace.sh, which can add its own.
case "${1:-}" in
    start|restart)
        SMART_FLOW_CONFIG="${SMART_FLOW_CONFIG_DIR:-/oem/printer_data/config}"
        SMART_FLOW_KLIPPER="$SMART_FLOW_CONFIG/extended/klipper"
        SMART_FLOW_LINK="$SMART_FLOW_KLIPPER/smart_flow_save_variables.cfg"
        SMART_FLOW_OTHER=""

        if [ -e "$SMART_FLOW_KLIPPER/smart_flow_calibration.cfg" ]; then
            SMART_FLOW_OTHER=$(find -L "$SMART_FLOW_CONFIG" -type f -name '*.cfg' \
                ! -name smart_flow_save_variables.cfg \
                -exec grep -lE '^[[:space:]]*\[save_variables\]' {} + 2>/dev/null)
            # multiACE keeps its ace.cfg after it is disabled and only removes
            # the link to it, so ignore the file when nothing includes it.
            if [ "$SMART_FLOW_OTHER" = "$SMART_FLOW_CONFIG/extended/ace.cfg" ] &&
                ! find -L "$SMART_FLOW_CONFIG" -type f -name '*.cfg' \
                    -exec grep -hE '^[[:space:]]*\[include .*ace.*\.cfg\]' {} + 2>/dev/null | grep -q .; then
                SMART_FLOW_OTHER=""
            fi
            if [ -z "$SMART_FLOW_OTHER" ]; then
                ln -sf /usr/local/share/firmware-config/tweaks/klipper/smart_flow_save_variables.cfg "$SMART_FLOW_LINK"
                chown -h lava:lava "$SMART_FLOW_LINK" 2>/dev/null || true
            else
                rm -f "$SMART_FLOW_LINK"
                echo "Smart Flow Calibration uses the [save_variables] section in:" $SMART_FLOW_OTHER
            fi
        else
            rm -f "$SMART_FLOW_LINK"
        fi
        unset SMART_FLOW_CONFIG SMART_FLOW_KLIPPER SMART_FLOW_LINK SMART_FLOW_OTHER
        ;;
esac
