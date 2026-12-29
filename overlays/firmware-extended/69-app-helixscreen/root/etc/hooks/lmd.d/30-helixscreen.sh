# Swap the touchscreen GUI for HelixScreen when `[components] gui` selects it.
#
# `lmd` forks `/usr/bin/gui` from a compiled-in path, so HelixScreen is bind-
# mounted over that path instead of patching a launcher. `lmd` validates its
# child against `/proc/<pid>/exe`, which a `#!` script would fail — bind the
# ELF directly instead of upstream's launcher script.
#
# Ordered after `20-camera-selection.sh`, which aborts when there's no GUI to
# set up. Upstream's `platform/hooks.sh` is not sourced: it re-launches `lmd`
# (racing our own init script) and starts `fb-http` (we leave that alone).
if [ "$1" = start ]; then
	HELIX_ROOT=/oem/apps/helixscreen/latest
	HELIX_CFG=/oem/printer_data/config/extended/extended2.cfg
	HELIX_CFG_DIR=/oem/printer_data/config/extended/helixscreen
	HELIX_GUI=/usr/bin/gui

	HELIX_SELECTED=$(/usr/local/bin/extended-config.py get "$HELIX_CFG" components gui snapmaker 2>/dev/null)
	grep -q " $HELIX_GUI " /proc/mounts && HELIX_BOUND=yes || HELIX_BOUND=

	if [ "$HELIX_SELECTED" = helixscreen ] && [ -x "$HELIX_ROOT/bin/helix-screen" ]; then
		# Restart wpa_supplicant with GUI controlled `wpa_supplicant.conf`
		# only when a config exists and wpa_supplicant is not already using it.
		HELIX_WPA_CONF=/oem/printer_data/gui/wpa_supplicant.conf
		HELIX_WPA_RUNNING=
		if [ -L /oem ] || [ -L /oem/printer_data ] ||
		   [ -L /oem/printer_data/gui ] || [ -L "$HELIX_WPA_CONF" ]; then
			logger -p user.warning -t "lmd[$$]" -- "HelixScreen: refusing symlink in path to $HELIX_WPA_CONF; skipping wpa_supplicant restart"
		elif [ ! -f /etc/wpa_supplicant.conf ] && [ ! -f "$HELIX_WPA_CONF" ]; then
			logger -p user.warning -t "lmd[$$]" -- "HelixScreen: missing /etc/wpa_supplicant.conf and $HELIX_WPA_CONF; skipping wpa_supplicant restart"
		else
			mkdir -p "$(dirname "$HELIX_WPA_CONF")"
			if [ ! -e "$HELIX_WPA_CONF" ] && [ ! -L "$HELIX_WPA_CONF" ] && [ -f /etc/wpa_supplicant.conf ]; then
				(umask 077 && cp -n /etc/wpa_supplicant.conf "$HELIX_WPA_CONF")
			fi
			if [ ! -f "$HELIX_WPA_CONF" ] || [ -L "$HELIX_WPA_CONF" ]; then
				logger -p user.warning -t "lmd[$$]" -- "HelixScreen: $HELIX_WPA_CONF unavailable; skipping wpa_supplicant restart"
			elif ! chmod 600 "$HELIX_WPA_CONF" || ! chown lava:lava "$HELIX_WPA_CONF"; then
				logger -p user.warning -t "lmd[$$]" -- "HelixScreen: failed to set permissions or owner on $HELIX_WPA_CONF; skipping wpa_supplicant restart"
			else
				for HELIX_CMDLINE in /proc/[0-9]*/cmdline; do
					[ -r "$HELIX_CMDLINE" ] || continue
					case "$(tr '\0' ' ' < "$HELIX_CMDLINE" 2>/dev/null)" in
						*wpa_supplicant*" -c $HELIX_WPA_CONF"|*wpa_supplicant*" -c $HELIX_WPA_CONF "*|*wpa_supplicant*" -c$HELIX_WPA_CONF"|*wpa_supplicant*" -c$HELIX_WPA_CONF "*)
							HELIX_WPA_RUNNING=yes
							break
							;;
					esac
				done
				if [ -z "$HELIX_WPA_RUNNING" ]; then
					if (ps w 2>/dev/null || ps -ef 2>/dev/null) | grep '[w]pa_supplicant' | grep -q -F -- "-c $HELIX_WPA_CONF"; then
						HELIX_WPA_RUNNING=yes
					fi
				fi
				if [ -z "$HELIX_WPA_RUNNING" ]; then
					killall wpa_supplicant 2>/dev/null
					sleep 1
					if ! wpa_supplicant -B -i wlan0 -c "$HELIX_WPA_CONF"; then
						logger -p user.warning -t "lmd[$$]" -- "HelixScreen: failed to restart wpa_supplicant with $HELIX_WPA_CONF"
					fi
				fi
			fi
		fi
		unset HELIX_WPA_CONF HELIX_WPA_RUNNING HELIX_CMDLINE

		# Assets resolve from `/proc/self/exe`, which the bind mount makes `/usr/bin/gui`.
		export HELIX_DATA_DIR="$HELIX_ROOT"
		# An in-app restart exits for `lmd` to respawn, instead of forking a second instance.
		export HELIX_SUPERVISED=1
		# Skip connector auto-detection, which can race the DRM device at boot.
		export HELIX_DRM_DEVICE=/dev/dri/card0
		export HELIX_CACHE_DIR=/userdata/helixscreen/cache
		# Keep settings under the extended config dir, which survives a firmware upgrade;
		# `$HELIX_ROOT` doesn't.
		export HELIX_CONFIG_DIR="$HELIX_CFG_DIR"
		# HelixScreen runs as root and creates subdirectories (notably
		# `themes/`, on first theme save) with mode 750 under a root
		# umask of 027; Moonraker runs as `lava` and cannot list them,
		# so its recursive config scan aborts on `os.listdir()` with
		# PermissionError (#860, #716). Pre-create the known subdir here
		# so HelixScreen never has to create it itself, and repair the
		# whole tree on every start. S61moonraker starts before S90lmd, so
		# a tree that is already bad may still fail the scan on this boot;
		# the next Moonraker start finds it repaired.
		# `lava` owns the parent directories, so a symlink there could make
		# this change the owner of a tree elsewhere.
		if [ -L /oem ] || [ -L /oem/printer_data ] ||
		   [ -L /oem/printer_data/config ] ||
		   [ -L /oem/printer_data/config/extended ] || [ -L "$HELIX_CFG_DIR" ]; then
			logger -p user.warning -t "lmd[$$]" -- "HelixScreen: refusing symlink in path to $HELIX_CFG_DIR; skipping permission repair"
		else
			mkdir -p "$HELIX_CFG_DIR/themes"
			chown -hR lava:lava "$HELIX_CFG_DIR"
			find "$HELIX_CFG_DIR" -type d -exec chmod 755 {} \;
			find "$HELIX_CFG_DIR" -type f -exec chmod 644 {} \;
		fi

		# HelixScreen never writes to `/dev/fb0`, so mirror its frames there for `fb-http`.
		export HELIX_REMOTE_SCREEN_FB0=/dev/fb0

		if [ -z "$HELIX_BOUND" ]; then
			if mount -o ro --bind "$HELIX_ROOT/bin/helix-screen" "$HELIX_GUI"; then
				logger -p user.info -t "lmd[$$]" -- "HelixScreen bound over $HELIX_GUI"
			fi
		fi
	elif [ -n "$HELIX_BOUND" ]; then
		umount "$HELIX_GUI" || umount -l "$HELIX_GUI"
		logger -p user.info -t "lmd[$$]" -- "Restored stock $HELIX_GUI"
	fi

	unset HELIX_ROOT HELIX_CFG HELIX_CFG_DIR HELIX_GUI HELIX_SELECTED HELIX_BOUND
fi
