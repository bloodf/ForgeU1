# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

# Keep 02_internal_camera.cfg on a single `[webcam case]` section synced with
# [camera] internal and [camera] internal_stream_mode in extended2.cfg so
# switching between WebRTC, H.264, and MJPEG updates the camera in place.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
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
        if [ -w "$_u1_int_ext_cfg" ] && { [ -x "$_u1_int_helper" ] || [ -f "$_u1_int_helper" ]; }; then
            "$_u1_int_helper" add "$_u1_int_ext_cfg" camera internal_stream_mode "$_u1_int_mode" >/dev/null 2>&1 || true
        fi
    fi

    mkdir -p "$(dirname "$_u1_int_mr_cfg")"
    if [ "$_u1_int_driver" = "paxx12" ] || [ "$_u1_int_driver" = "paxx12-ai" ]; then
        if [ -f "$_u1_int_mr_cfg" ] && ! grep -q '^# Managed by ' "$_u1_int_mr_cfg" && [ ! -e "${_u1_int_mr_cfg}.bak" ]; then
            cp -p "$_u1_int_mr_cfg" "${_u1_int_mr_cfg}.bak" 2>/dev/null || true
        fi
        case "$_u1_int_mode" in
            h264)
                cat > "$_u1_int_mr_cfg" <<'EOF'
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
                cat > "$_u1_int_mr_cfg" <<'EOF'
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
                cat > "$_u1_int_mr_cfg" <<'EOF'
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
        chown lava:lava "$_u1_int_mr_cfg" 2>/dev/null || true
    elif [ "$_u1_int_driver" = "none" ] || [ "$_u1_int_driver" = "snapmaker" ]; then
        if [ -f "$_u1_int_mr_cfg" ] && ! grep -q '^# Managed by ' "$_u1_int_mr_cfg" && [ ! -e "${_u1_int_mr_cfg}.bak" ]; then
            cp -p "$_u1_int_mr_cfg" "${_u1_int_mr_cfg}.bak" 2>/dev/null || true
        fi
        cat > "$_u1_int_mr_cfg" <<EOF
# Managed by /etc/hooks/moonraker.d/14-internal-camera.sh
# Internal Moonraker webcam is disabled ([camera] internal: $_u1_int_driver).
EOF
        chown lava:lava "$_u1_int_mr_cfg" 2>/dev/null || true
    fi
    unset _u1_int_ext_cfg _u1_int_mr_cfg _u1_int_helper _u1_int_driver _u1_int_mode
fi
