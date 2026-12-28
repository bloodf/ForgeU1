#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later

set -euo pipefail
: "${CREATE_FIRMWARE:?Run inside create_firmware.sh}"

crontab="$ROOTFS_DIR/etc/crontabs/root"
test -x "$ROOTFS_DIR/etc/init.d/S01crond"
install -d "$(dirname "$crontab")"
touch "$crontab"
chmod 600 "$crontab"
printf '\n17 3,15 * * * /usr/local/sbin/forgeu1-https cron\n' >> "$crontab"
