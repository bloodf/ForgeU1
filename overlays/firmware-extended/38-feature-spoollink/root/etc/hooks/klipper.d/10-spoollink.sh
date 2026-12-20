# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

# Reconcile the Klipper `[spoollink]` include with the Spoolman configuration.
#
# `[spoolman] host` in `extended2.cfg` is the single source of truth for whether
# the integration is enabled. Symlink the Klipper snippet into the extended
# config directory when a host is configured, and remove the symlink otherwise,
# so enabling/disabling Spoolman from `firmware-config` does not have to manage
# the Klipper side directly.
#
# The `SET_SPOOL_ID` macro is a separate snippet: AFC-Klipper-Add-On registers a
# command of that name itself, and Klipper would not start with both.
if [ "$1" = start ]; then
    EXTENDED_CFG="/oem/printer_data/config/extended/extended2.cfg"
    KLIPPER_CFG_SRC="/usr/local/share/spoollink/klipper.cfg"
    KLIPPER_CFG_LINK="/oem/printer_data/config/extended/klipper/spoollink.cfg"
    MACRO_CFG_SRC="/usr/local/share/spoollink/klipper_set_spool_id.cfg"
    MACRO_CFG_LINK="/oem/printer_data/config/extended/klipper/spoollink_set_spool_id.cfg"
    AFC_MARKER="/home/lava/klipper/klippy/extras/AFC_utils.py"

    if [ -n "$(/usr/local/bin/extended-config.py get "$EXTENDED_CFG" spoolman host "" 2>/dev/null)" ]; then
        if [ ! -L "$KLIPPER_CFG_LINK" ]; then
            ln -sf "$KLIPPER_CFG_SRC" "$KLIPPER_CFG_LINK"
            chown -h lava:lava "$KLIPPER_CFG_LINK"
        fi
        if [ -e "$AFC_MARKER" ]; then
            rm -f "$MACRO_CFG_LINK"
        elif [ ! -L "$MACRO_CFG_LINK" ]; then
            ln -sf "$MACRO_CFG_SRC" "$MACRO_CFG_LINK"
            chown -h lava:lava "$MACRO_CFG_LINK"
        fi
    else
        rm -f "$KLIPPER_CFG_LINK" "$MACRO_CFG_LINK"
    fi
fi
