#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Wait for lmd to leave before starting it again.
set -eu

/etc/init.d/S90lmd stop
for seconds in $(seq 30); do
    pidof lmd >/dev/null || break
    sleep 1
done
if pidof lmd >/dev/null; then
    start-stop-daemon -K -s KILL -x /usr/bin/lmd -o
    sleep 2
fi
/etc/init.d/S90lmd start
sleep 3
pidof lmd >/dev/null

cfg=/oem/printer_data/config/extended/extended2.cfg
language=$(/usr/local/bin/extended-config.py get "$cfg" components gui_language stock)
gui=$(/usr/local/bin/extended-config.py get "$cfg" components gui snapmaker)
resource=/home/lava/resource
ui="$resource/locales/en-GB.json"
errors="$resource/text/exception_en-GB.json"
if [ "$language" = stock ] || [ "$gui" = helixscreen ]; then
    ! grep -Fq " $ui " /proc/mounts && ! grep -Fq " $errors " /proc/mounts || exit 1
else
    grep -Fq " $ui " /proc/mounts && grep -Fq " $errors " /proc/mounts || exit 1
    case "$language" in
        ar-SA|ro-RO)
            grep -Fq " $resource/font/Roboto-Medium.ttf " /proc/mounts &&
                grep -Fq " $resource/font/Roboto-Bold.ttf " /proc/mounts || exit 1
            ;;
    esac
fi
