# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

# Keep 03_usb_camera.cfg consistent with [camera] usb and [camera] usb_stream_mode
# so /webcam2/ is reliably registered in Moonraker /server/webcams/list.
# Sourced by S61moonraker: never call exit and unset temporary variables.
if [ "${1:-}" = "start" ]; then
    _u1_usb_ext_cfg="${U1_EXTENDED_CFG:-/oem/printer_data/config/extended/extended2.cfg}"
    _u1_usb_mr_cfg="${U1_USB_CAMERA_CFG:-/oem/printer_data/config/extended/moonraker/03_usb_camera.cfg}"
    _u1_usb_helper="${U1_EXTENDED_CONFIG_BIN:-/usr/local/bin/extended-config.py}"
    if [ -x "$_u1_usb_helper" ] || [ -f "$_u1_usb_helper" ]; then
        _u1_usb_driver=$("$_u1_usb_helper" get "$_u1_usb_ext_cfg" camera usb none 2>/dev/null || echo "none")
        _u1_usb_mode=$("$_u1_usb_helper" get "$_u1_usb_ext_cfg" camera usb_stream_mode "" 2>/dev/null || echo "")
    else
        _u1_usb_driver="none"
        _u1_usb_mode=""
    fi

    if [ -z "$_u1_usb_mode" ]; then
        if [ -f "$_u1_usb_mr_cfg" ]; then
            if grep -Eq '^[[:space:]]*\[webcam[[:space:]]+(usb_)?h264\]|^[[:space:]]*stream_url[[:space:]]*:[[:space:]]*/webcam2/player' "$_u1_usb_mr_cfg"; then
                _u1_usb_mode="h264"
            elif grep -Eq '^[[:space:]]*\[webcam[[:space:]]+(usb_)?mjpeg\]|^[[:space:]]*service[[:space:]]*:[[:space:]]*mjpegstreamer' "$_u1_usb_mr_cfg"; then
                _u1_usb_mode="mjpeg"
            else
                _u1_usb_mode="webrtc"
            fi
        else
            _u1_usb_mode="webrtc"
        fi
        if [ -w "$_u1_usb_ext_cfg" ] && { [ -x "$_u1_usb_helper" ] || [ -f "$_u1_usb_helper" ]; }; then
            "$_u1_usb_helper" add "$_u1_usb_ext_cfg" camera usb_stream_mode "$_u1_usb_mode" >/dev/null 2>&1 || true
        fi
    fi
    mkdir -p "$(dirname "$_u1_usb_mr_cfg")"
    if [ "$_u1_usb_driver" = "paxx12" ]; then
        if [ -f "$_u1_usb_mr_cfg" ] && ! grep -q '^# Managed by ' "$_u1_usb_mr_cfg" && [ ! -e "${_u1_usb_mr_cfg}.bak" ]; then
            cp -p "$_u1_usb_mr_cfg" "${_u1_usb_mr_cfg}.bak" 2>/dev/null || true
        fi
        case "$_u1_usb_mode" in
            h264)
                cat > "$_u1_usb_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/15-usb-camera.sh
[webcam usb]
enabled: true
service: iframe
stream_url: /webcam2/player
snapshot_url: /webcam2/snapshot.jpg
aspect_ratio: 16:9
target_fps: 15
EOF
                ;;
            mjpeg)
                cat > "$_u1_usb_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/15-usb-camera.sh
[webcam usb]
enabled: true
service: mjpegstreamer-adaptive
stream_url: /webcam2/stream.mjpg
snapshot_url: /webcam2/snapshot.jpg
target_fps: 5
target_fps_idle: 1
EOF
                ;;
            *)
                cat > "$_u1_usb_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/15-usb-camera.sh
[webcam usb]
enabled: true
service: webrtc-camerastreamer
stream_url: /webcam2/webrtc
snapshot_url: /webcam2/snapshot.jpg
aspect_ratio: 16:9
EOF
                ;;
        esac
    else
        if [ -f "$_u1_usb_mr_cfg" ] && ! grep -q '^# Managed by ' "$_u1_usb_mr_cfg" && [ ! -e "${_u1_usb_mr_cfg}.bak" ]; then
            cp -p "$_u1_usb_mr_cfg" "${_u1_usb_mr_cfg}.bak" 2>/dev/null || true
        fi
        cat > "$_u1_usb_mr_cfg" <<'EOF'
# Managed by /etc/hooks/moonraker.d/15-usb-camera.sh
# USB camera is disabled ([camera] usb: none).
EOF
    fi
    chown lava:lava "$_u1_usb_mr_cfg" 2>/dev/null || true
    unset _u1_usb_ext_cfg _u1_usb_mr_cfg _u1_usb_helper _u1_usb_driver _u1_usb_mode
fi
