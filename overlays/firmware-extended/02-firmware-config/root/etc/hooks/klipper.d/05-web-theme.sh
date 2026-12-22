# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf
# Sourced by S60klipper: do not call exit, change shell options, or leave variables set.

case "${1:-}" in
	start|restart)
		(
			WEB_THEME_HELPER="${WEB_THEME_HELPER:-/usr/local/share/firmware-config/bin/web-theme}"
			if [ -x "$WEB_THEME_HELPER" ]; then
				"$WEB_THEME_HELPER" sync >/dev/null || echo "WARNING: Could not publish web theme" >&2
			fi
		)
		;;
esac
