---
title: Camera Support
---

# Camera Support


ForgeU1 includes hardware-accelerated camera support with WebRTC streaming.

## Features

- Hardware-accelerated camera stack (Rockchip MPP/VPU) with WebRTC streaming
- MIPI CSI internal camera and USB camera support
- Low-latency WebRTC streaming (best quality and performance)
- Hot-plug detection for USB cameras
- Configurable resolution/framerate presets (`v4l2-mpp` service only)
- Web-based camera controls with settings persistence
- Optional RTSP streaming support
- Compatible with AI detection and Snapmaker Cloud features

## Accessing Cameras

### Internal Camera

Access at: `http://<printer-ip>/webcam/`

The internal camera is automatically configured and enabled.

### USB Camera

Access at: `http://<printer-ip>/webcam2/`

USB cameras must be enabled first. See [USB Camera Configuration](#usb-camera-configuration) below for setup instructions.

## Camera Controls

**Note: Camera controls and RTSP streaming are only available with the Hardware Accelerated (`v4l2-mpp`) camera service.**

The `v4l2-mpp` camera service includes a web-based interface for adjusting camera settings in real-time. Available controls depend on your camera hardware capabilities.

### Accessing Camera Controls

Camera controls are accessible at:
- Internal camera: `http://<printer-ip>/webcam/control`
- USB camera: `http://<printer-ip>/webcam2/control`

When the corresponding camera is set to **Hardware Accelerated (`v4l2-mpp`)** (`paxx12` in `extended2.cfg`), Firmware Config also exposes **Internal Camera Controls** and **USB Camera Controls** quick links alongside the camera stream links.

To restart enabled `v4l2-mpp` camera stream services (`S99v4l2-mpp-mipi` and `S99v4l2-mpp-usb`) without rebooting, run **Restart Camera Streams** under **Actions → Services** in Firmware Config.

### Settings Persistence

Camera settings are automatically saved across reboots:
- Internal camera: `/oem/printer_data/config/extended/camera/case.json`
- USB camera: `/oem/printer_data/config/extended/camera/usb.json`

To reset camera settings to defaults, delete the corresponding JSON file and reboot the printer.

## Configuration

### Internal Camera Selection

By default, ForgeU1 uses a custom hardware-accelerated camera service (`paxx12` / `v4l2-mpp`).

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Camera section, and select your preferred internal camera service or disable it (camera driver and stream mode changes are blocked while printing):
- **Hardware Accelerated (`v4l2-mpp`)** (INI value `paxx12` for compatibility) stops `S90lmd`, restarts `S99v4l2-mpp-mipi`, starts `S90lmd` again so `20-camera-selection.sh` preloads `libv4l2-imposter.so` and keeps the touchscreen active, and restarts Moonraker.
- **Snapmaker** (`snapmaker`) stops `S99v4l2-mpp-mipi`, restarts `S90lmd` on the stock camera path, and restarts Moonraker so `/etc/hooks/moonraker.d/14-internal-camera.sh` clears `[webcam case]` from `02_internal_camera.cfg` instead of leaving a dead connecting webcam entry.
- **Disabled** (`none`) prompts for confirmation, writes `[camera] internal: none` to `extended2.cfg`, clears `[webcam case]` from `02_internal_camera.cfg`, and stops both `S99v4l2-mpp-mipi` and `S90lmd`. Stopping `lmd` turns off the touchscreen (including HelixScreen) and AI defect detection across reboots until the internal camera is re-enabled.

When `camera-internal` is set to `paxx12` or `paxx12-ai`, **Internal Camera Stream Mode** (`camera-internal-stream-mode`) also appears in the Camera section with `WebRTC` (default), `H.264`, and `MJPEG` options. Changing it saves `[camera] internal_stream_mode` in `extended2.cfg` and restarts Moonraker so `/etc/hooks/moonraker.d/14-internal-camera.sh` updates the single `[webcam case]` entry in `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` in place without creating duplicate webcams.

#### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg`.

To switch to Snapmaker's original camera service:
```ini
[camera]
internal: snapmaker
```

To disable the internal camera entirely (also disables timelapses):
```ini
[camera]
internal: none
```

**Step 2:** (Optional) Set `internal_stream_mode` under `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

The Moonraker hook `/etc/hooks/moonraker.d/14-internal-camera.sh` regenerates `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` on Moonraker start with a single `[webcam case]` section. Any pre-existing file without `# Managed by ` is backed up once to `02_internal_camera.cfg.bak`.

**Available streaming modes:**
- `webrtc` - WebRTC streaming (`webrtc-camerastreamer`, `/webcam/webrtc`, default)
- `h264` - H264/MJPEG iframe streaming (`iframe`, `/webcam/player`)
- `mjpeg` - MJPEG streaming (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Step 3:** Reboot the printer for changes to take effect.

Note: Only one camera service and one streaming mode can be operational at a time for the internal camera.

### USB Camera Configuration

USB camera support is disabled by default (`v4l2-mpp` service only).

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Camera section, and enable USB camera support. This will automatically configure both the camera service and Moonraker streaming settings.

#### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg` to enable USB camera:
```ini
[camera]
usb: paxx12
```

**Step 2:** (Optional) Set `usb_stream_mode` under `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

The Moonraker hook `/etc/hooks/moonraker.d/15-usb-camera.sh` regenerates `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` on Moonraker start with a single `[webcam usb]` section. Any pre-existing file without `# Managed by ` is backed up once to `03_usb_camera.cfg.bak`.

**Available streaming modes:**
- `webrtc` - WebRTC streaming (`webrtc-camerastreamer`, `/webcam2/webrtc`, default)
- `h264` - H264/MJPEG iframe streaming (`iframe`, `/webcam2/player`)
- `mjpeg` - MJPEG streaming (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Step 3:** Reboot the printer for changes to take effect.

To disable USB camera, set `usb: none` in extended2.cfg.

When enabled, USB cameras are accessible at `http://<printer-ip>/webcam2/`, and Moonraker's `03_usb_camera.cfg` is synced automatically by `/etc/hooks/moonraker.d/15-usb-camera.sh` from `[camera] usb` and `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), always reusing the single `[webcam usb]` section. When `[camera] usb_stream_mode` is unset, the hook migrates any legacy `h264` or `mjpeg` entry from `03_usb_camera.cfg` and persists it to `extended2.cfg`.

JSON camera control APIs are available at `/webcam/api/controls` (internal) and `/webcam2/api/controls` (USB), backed by `/server/camera_controls/*` (see [U1 Extended APIs and Contracts](u1_apis.md)).

Note: Only one streaming mode can be active per camera.

### Resolution & Framerate

Available for the Hardware Accelerated (`v4l2-mpp`) camera service only.

The internal camera is fixed at 1080p (required for AI detection); only framerate can be lowered. The USB camera can be lowered in both resolution and framerate to reduce bandwidth/CPU usage.

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Camera section, and select **Internal Camera Resolution** and/or **USB Camera Resolution**. **Internal Camera Resolution** appears when the internal camera is set to `paxx12` or `paxx12-ai`; **USB Camera Resolution** appears when the USB camera is set to `paxx12`.

#### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Internal camera options: `1080p30`, `1080p25` (default), `1080p15`, `1080p5`.

USB camera options: `1080p30`, `1080p25` (default), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Step 2:** Restart the relevant camera service (`S99v4l2-mpp-mipi` or `S99v4l2-mpp-usb`) or reboot the printer for changes to take effect.

### Internal camera exposure

Manual exposure requires the ForgeU1 `1.1.0` Base image. The `paxx12` internal camera uses automatic exposure by default. Select **Internal Camera Exposure** in firmware-config to keep `exposure` and `analogue_gain` from the camera controls, or set `internal_exposure: manual` under `[camera]` in `extended2.cfg`. Reboot to apply the setting. Manual exposure also affects the image used for AI detection and timelapse. Set exposure for the lighting conditions.

The setting does not apply to `snapmaker` or `paxx12-ai`. When `manual` is selected, changing the internal camera mode in firmware-config reboots the printer to apply the correct tuning. If changing the mode by editing the configuration file, reboot afterwards.

### RTSP Streaming

RTSP streaming is disabled by default (`v4l2-mpp` service only).

Base `1.1.0` gives each RTSP client its own queue. If the queue fills, that client resumes at the next H.264 keyframe (IDR) with SPS and PPS. HTTP streaming is unchanged.

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Camera section, and enable RTSP streaming.

#### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg` to enable RTSP:
```ini
[camera]
rtsp: true
```

**Step 2:** Reboot the printer for changes to take effect.

RTSP streams will be available at:
- Internal camera: `rtsp://<printer-ip>:8554/stream`
- USB camera: `rtsp://<printer-ip>:8555/stream`

### Fluidd Camera Mods

Optional additions to Fluidd's camera views, off by default:
- **Zoom** - scroll to zoom the camera up to 8x, drag to pan, double-click to reset
- **Zoom + Overlay** - zoom, plus a status panel on the camera: print state, file, progress, time left and ETA (slicer estimate blended with progress), nozzle/bed/chamber temperatures, the tools with their filament colours and the active one marked, a light switch, the FPS and a stop button

They're Fluidd only; Mainsail is unchanged.

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Web section, and select **Fluidd Camera Mods**. Reload Fluidd (Ctrl+F5) to apply.

#### Manual Setup (advanced)

Edit `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Options: `off` (default), `zoom`, `overlay`. Reload Fluidd to apply.

### Camera Logging

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg` to enable logging:
```ini
[camera]
logs: syslog
```

**Step 2:** Reboot the printer for changes to take effect.

Logs are available in `/var/log/messages`.

## Timelapse Support

Enable timelapse in Snapmaker’s print preferences. The stock recorder uses the internal camera. A USB live feed cannot replace it. If Fluidd shows a black screen, check the live feed at `/webcam/` separately.

The Moonraker stub exposes the camera folder as `timelapse` in Fluidd and Mainsail. It always returns `enabled: false` and saves no settings. Check the slicer G-code in [Print tweaks](tweaks.md).

If an MP4 won’t play, try `fix_timelapse broken.mp4 recovered.mp4` over SSH. This can salvage existing frames only.
