# SPDX-License-Identifier: GPL-3.0-or-later
# Run after 35-gui-i18n.sh. Only change fonts when both translation files mounted.
gui_i18n_fonts() {
    local fonts=/home/lava/resource/font
    local medium=Roboto-Medium.ttf bold=Roboto-Bold.ttf source

    gui_i18n_unmount "$fonts/$medium" && gui_i18n_unmount "$fonts/$bold" || return 1
    case "${GUII18N_APPLIED:-}" in
        ar-SA|ro-RO)
            source=/usr/local/share/gui-i18n/fonts/$GUII18N_APPLIED
            gui_i18n_mount_pair "$source/$medium" "$source/$bold" "$fonts/$medium" "$fonts/$bold"
            ;;
    esac
}

if [ "$1" = start ]; then
    if ! gui_i18n_fonts; then
        gui_i18n_unmount /home/lava/resource/locales/en-GB.json
        gui_i18n_unmount /home/lava/resource/text/exception_en-GB.json
        logger -p user.warn -t "lmd[$$]" -- "Could not apply touchscreen fonts"
    fi
fi
unset GUII18N_APPLIED
unset -f gui_i18n_apply gui_i18n_fonts gui_i18n_mount_pair gui_i18n_unmount
