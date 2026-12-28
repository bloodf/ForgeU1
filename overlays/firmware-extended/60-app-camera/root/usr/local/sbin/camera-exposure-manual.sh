#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @RrrrobertB1992

# Apply before lmd or capture opens the camera. rkaiq reads tuning at startup.
IQ_DIR=/etc/iqfiles
grep -q " $IQ_DIR/" /proc/mounts && exit 0
MANUAL_DIR=$(mktemp -d /tmp/camera-iq-manual.XXXXXX) || exit 1
mounted=""
rollback() {
    for f in $mounted; do umount "$f" || true; done
}
for f in "$IQ_DIR"/*.json; do
    [ -f "$f" ] && [ ! -L "$f" ] || continue
    grep -q '"AecOpType":[[:space:]]*"RK_AIQ_OP_MODE_AUTO"' "$f" || continue
    sed 's/"AecOpType":\([[:space:]]*\)"RK_AIQ_OP_MODE_AUTO"/"AecOpType":\1"RK_AIQ_OP_MODE_MANUAL"/g' "$f" > "$MANUAL_DIR/${f##*/}" || exit 1
done
[ -n "$(ls -A "$MANUAL_DIR")" ] || { rmdir "$MANUAL_DIR"; exit 1; }
/etc/init.d/S40rkaiq_3A stop >/dev/null 2>&1
n=0
while pidof rkaiq_3A_server >/dev/null; do
    if [ "$n" -ge 10 ]; then
        echo "rkaiq_3A_server did not stop" >&2
        exit 1
    fi
    sleep 1
    n=$((n + 1))
done
result=0
for f in "$MANUAL_DIR"/*.json; do
    target="$IQ_DIR/${f##*/}"
    if mount --bind "$f" "$target"; then
        mounted="$mounted $target"
    else
        rollback
        result=1
        break
    fi
done
rm -f /tmp/.rkaiq_3A
/etc/init.d/S40rkaiq_3A start || result=1
exit "$result"
