# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

# Keep 02_internal_camera.cfg on a single `[webcam case]` section synced with
# [camera] internal and [camera] internal_stream_mode in extended2.cfg so
# switching between WebRTC, H.264, and MJPEG updates the camera in place.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    # `lava` owns these directories, so a symlink in them could point root at any
    # file. True if the path, its directory or a printer_data parent is a symlink.
    _u1_int_linked() {
        [ -L "$1" ] && return 0
        set -- "${1%/*}"
        while [ ! -L "$1" ]; do
            case "$1" in
                */printer_data|*/config|*/extended|*/moonraker|*/klipper|*/snapmaker) set -- "${1%/*}" ;;
                *) return 1 ;;
            esac
        done
        return 0
    }
    # Print a new temporary file in a root-only directory on the same filesystem,
    # so `lava` cannot swap it for a symlink.
    _u1_int_mktemp() (
        stage="${U1_HOOK_TMP_DIR:-/oem/.hook-tmp}"
        { [ -d "$stage" ] || mkdir -m 700 "$stage"; } &&
            [ ! -L "$stage" ] && [ -O "$stage" ] && chmod 700 "$stage" &&
            mktemp "$stage/.tmp.XXXXXX"
    )
    # Replace file $1 with stdin.
    # The body is a subshell, so `tmp` does not leak.
    _u1_int_write() (
        if _u1_int_linked "$1" || [ -d "$1" ]; then
            logger -s -p user.warning -t "moonraker[$$]" -- "Refusing to write $1: symlink in path or not a file"
            return 1
        fi
        tmp=""
        mkdir -p "${1%/*}" && tmp=$(_u1_int_mktemp) &&
            cat > "$tmp" && chmod 644 "$tmp" &&
            { chown -h lava:lava "$tmp" 2>/dev/null || true; } &&
            mv -f "$tmp" "$1" && return 0
        [ -z "$tmp" ] || rm -f "$tmp"
        logger -s -p user.warning -t "moonraker[$$]" -- "Failed to write $1"
        return 1
    )
    # Keep one copy of an unmanaged config. Fails if the copy is needed but cannot
    # be made, so the caller does not overwrite the only version.
    _u1_int_backup() (
        if [ ! -f "$1" ] || _u1_int_linked "$1" || grep -q '^# Managed by ' "$1"; then
            return 0
        fi
        if [ -L "$1.bak" ]; then
            logger -s -p user.warning -t "moonraker[$$]" -- "Refusing to replace $1: $1.bak is a symlink"
            return 1
        fi
        [ ! -e "$1.bak" ] || return 0
        # The hard link pins the file, so `cp` cannot follow a symlink swapped in later.
        tmp=$(_u1_int_mktemp) &&
            ln -P "$1" "$tmp.src" && [ -f "$tmp.src" ] && [ ! -L "$tmp.src" ] &&
            cp -p "$tmp.src" "$tmp" && rm -f "$tmp.src" && chmod 644 "$tmp" &&
            { chown -h lava:lava "$tmp" 2>/dev/null || true; } &&
            mv -n "$tmp" "$1.bak" && [ ! -e "$tmp" ] && return 0
        [ -z "$tmp" ] || rm -f "$tmp" "$tmp.src"
        logger -s -p user.warning -t "moonraker[$$]" -- "Failed to back up $1"
        return 1
    )
    _u1_int_ext_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_int_mr_cfg="${U1_INTERNAL_CAMERA_CFG:-/oem/printer_data/config/extended/moonraker/02_internal_camera.cfg}"
    _u1_int_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    if [ -x "$_u1_int_helper" ] || [ -f "$_u1_int_helper" ]; then
        _u1_int_driver=$("$_u1_int_helper" get "$_u1_int_ext_cfg" camera internal paxx12 2>/dev/null || echo "paxx12")
        _u1_int_mode=$("$_u1_int_helper" get "$_u1_int_ext_cfg" camera internal_stream_mode "" 2>/dev/null || echo "")
    else
        _u1_int_driver="paxx12"
        _u1_int_mode=""
    fi

    if [ -z "$_u1_int_mode" ]; then
        if [ -f "$_u1_int_mr_cfg" ]; then
            if grep -Eq '^[[:space:]]*\[webcam[[:space:]]+h264\]|^[[:space:]]*stream_url[[:space:]]*:[[:space:]]*/webcam/player' "$_u1_int_mr_cfg"; then
                _u1_int_mode="h264"
            elif grep -Eq '^[[:space:]]*\[webcam[[:space:]]+mjpeg\]|^[[:space:]]*service[[:space:]]*:[[:space:]]*mjpegstreamer' "$_u1_int_mr_cfg"; then
                _u1_int_mode="mjpeg"
            else
                _u1_int_mode="webrtc"
            fi
        else
            _u1_int_mode="webrtc"
        fi
        if [ -w "$_u1_int_ext_cfg" ] && ! _u1_int_linked "$_u1_int_ext_cfg" && { [ -x "$_u1_int_helper" ] || [ -f "$_u1_int_helper" ]; }; then
            "$_u1_int_helper" add "$_u1_int_ext_cfg" camera internal_stream_mode "$_u1_int_mode" >/dev/null 2>&1 || true
        fi
    fi

    if [ "$_u1_int_driver" = "paxx12" ] || [ "$_u1_int_driver" = "paxx12-ai" ]; then
        _u1_int_backup "$_u1_int_mr_cfg" && case "$_u1_int_mode" in
            h264)
                _u1_int_write "$_u1_int_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/14-internal-camera.sh
[webcam case]
enabled: true
service: iframe
stream_url: /webcam/player
snapshot_url: /webcam/snapshot.jpg
aspect_ratio: 16:9
target_fps: 15
EOF
                ;;
            mjpeg)
                _u1_int_write "$_u1_int_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/14-internal-camera.sh
[webcam case]
enabled: true
service: mjpegstreamer-adaptive
stream_url: /webcam/stream.mjpg
snapshot_url: /webcam/snapshot.jpg
target_fps: 5
target_fps_idle: 1
EOF
                ;;
            *)
                _u1_int_write "$_u1_int_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/14-internal-camera.sh
[webcam case]
enabled: true
service: webrtc-camerastreamer
stream_url: /webcam/webrtc
snapshot_url: /webcam/snapshot.jpg
aspect_ratio: 16:9
EOF
                ;;
        esac
    elif [ "$_u1_int_driver" = "none" ] || [ "$_u1_int_driver" = "snapmaker" ]; then
        _u1_int_backup "$_u1_int_mr_cfg" && _u1_int_write "$_u1_int_mr_cfg" <<EOF
# Managed by /etc/hooks/moonraker.d/14-internal-camera.sh
# Internal Moonraker webcam is disabled ([camera] internal: $_u1_int_driver).
EOF
    fi
    unset _u1_int_ext_cfg _u1_int_mr_cfg _u1_int_helper _u1_int_driver _u1_int_mode
    unset -f _u1_int_linked _u1_int_mktemp _u1_int_write _u1_int_backup
fi
