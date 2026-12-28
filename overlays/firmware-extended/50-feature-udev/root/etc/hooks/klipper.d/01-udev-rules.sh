# SPDX-License-Identifier: GPL-3.0-or-later

# S60klipper sources this after USB recovery. Never delay startup on a bad rule.
if [ "${1:-}" = start ] && [ ! -e /run/forgeu1-udev-checked ]; then
    touch /run/forgeu1-udev-checked
    if [ -f /oem/.persist_udev ]; then
        /usr/bin/python3 -B /usr/local/share/firmware-config/udev-rules.py boot ||
            echo "ForgeU1 skipped custom USB device rules." >&2
    fi
fi
