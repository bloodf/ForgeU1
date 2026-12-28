# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @xtronets
#
# S90lmd sources this file. Return from functions instead of exiting.
gui_i18n_unmount() {
    while grep -Fq " $1 " /proc/mounts; do
        umount "$1" 2>/dev/null || umount -l "$1" 2>/dev/null || return 1
    done
}

gui_i18n_mount_pair() {
    mount -o ro --bind "$1" "$3" || return 1
    if ! mount -o ro --bind "$2" "$4"; then
        gui_i18n_unmount "$3"
        return 1
    fi
}

gui_i18n_apply() {
    local share=/usr/local/share/gui-i18n
    local cfg=/oem/printer_data/config/extended/extended2.cfg
    local resource=/home/lava/resource
    local ui="$resource/locales/en-GB.json" errors="$resource/text/exception_en-GB.json"
    local language gui tmp

    # Remove both previous mounts before reading English for the merge.
    gui_i18n_unmount "$ui" && gui_i18n_unmount "$errors" || return 1
    language=$(/usr/local/bin/extended-config.py get "$cfg" components gui_language stock) || return 1
    gui=$(/usr/local/bin/extended-config.py get "$cfg" components gui snapmaker) || return 1
    if [ "$language" = stock ] || [ "$gui" = helixscreen ]; then
        return 0
    fi

    if expr "$language" : '[a-z][a-z]-[A-Z][A-Z]$' >/dev/null &&
        [ -f "$share/locales/$language.json" ] && [ -f "$share/text/exception_$language.json" ]; then
        gui_i18n_mount_pair "$share/locales/$language.json" "$share/text/exception_$language.json" "$ui" "$errors" || return 1
    else
        tmp=$(mktemp -d /run/gui-i18n.XXXXXX) || return 1
        if ! "$share/bin/gui-i18n.py" prepare -- "$language" "$resource" "$tmp" ||
            ! gui_i18n_mount_pair "$tmp/ui.json" "$tmp/errors.json" "$ui" "$errors"; then
            rm -rf "$tmp"
            return 1
        fi
        # Bind mounts keep the files alive until the next unmount.
        rm -rf "$tmp"
    fi
    GUII18N_APPLIED=$language
    logger -p user.info -t "lmd[$$]" -- "Touchscreen language $language shown in place of English"
}

if [ "$1" = start ]; then
    unset GUII18N_APPLIED
    gui_i18n_apply || logger -p user.warn -t "lmd[$$]" -- "Could not apply touchscreen translation"
fi
