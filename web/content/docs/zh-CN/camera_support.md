---
title: "摄像头支持"
---

# 摄像头支持 {#camera-support}


ForgeU1 包含支持 WebRTC 流传输的硬件加速摄像头功能。

## 功能 {#features}

- 带 WebRTC 流传输的硬件加速摄像头栈（Rockchip MPP/VPU）
- 支持 MIPI CSI 内置摄像头和 USB 摄像头
- 低延迟 WebRTC 流传输（最佳画质和性能）
- USB 摄像头热插拔检测
- 可配置分辨率/帧率预设（仅 `v4l2-mpp` 服务）
- 基于网页的摄像头控制，设置可持久保存
- 可选 RTSP 流传输支持
- 兼容 AI 检测和 Snapmaker Cloud 功能

## 访问摄像头 {#accessing-cameras}

### 内置摄像头 {#internal-camera}

访问地址：`http://<printer-ip>/webcam/`

内置摄像头自动配置并启用。

### USB 摄像头 {#usb-camera}

访问地址：`http://<printer-ip>/webcam2/`

USB 摄像头必须先启用。设置说明参见下方的 [USB 摄像头配置](#usb-camera-configuration)。

## 摄像头控制 {#camera-controls}

**注意：摄像头控制和 RTSP 流传输仅在硬件加速（`v4l2-mpp`）摄像头服务下可用。**

`v4l2-mpp` 摄像头服务包含用于实时调整摄像头设置的网页界面。可用控件取决于摄像头硬件能力。

### 访问摄像头控制 {#accessing-camera-controls}

摄像头控制可通过以下地址访问：
- 内置摄像头：`http://<printer-ip>/webcam/control`
- USB 摄像头：`http://<printer-ip>/webcam2/control`

对应摄像头设为**硬件加速（`v4l2-mpp`）**（`extended2.cfg` 中的 `paxx12`）时，Firmware Config 还会在摄像头视频流链接旁显示**内置摄像头控制**和 **USB 摄像头控制**快捷链接。

如需在不重启设备的情况下重启已启用的 `v4l2-mpp` 摄像头流服务（`S99v4l2-mpp-mipi` 和 `S99v4l2-mpp-usb`），请在 Firmware Config 的**操作 → 服务**下运行**重启摄像头流**。

### 设置持久化 {#settings-persistence}

摄像头设置会自动保存，重启后保留：
- 内置摄像头：`/oem/printer_data/config/extended/camera/case.json`
- USB 摄像头：`/oem/printer_data/config/extended/camera/usb.json`

要将摄像头设置重置为默认值，请删除相应 JSON 文件并重启打印机。

## 配置 {#configuration}

### 内置摄像头选择 {#internal-camera-selection}

默认情况下，ForgeU1 使用自定义硬件加速摄像头服务（`paxx12` / `v4l2-mpp`）。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的摄像头部分，选择首选的内置摄像头服务或将其禁用（打印期间禁止更改摄像头驱动和流模式）：
- **硬件加速（`v4l2-mpp`）**（为兼容性使用 INI 值 `paxx12`）会停止 `S90lmd`、重启 `S99v4l2-mpp-mipi`、再次启动 `S90lmd`，使 `20-camera-selection.sh` 预加载 `libv4l2-imposter.so` 并保持触摸屏活动，然后重启 Moonraker。
- **Snapmaker**（`snapmaker`）停止 `S99v4l2-mpp-mipi`，在原厂摄像头路径上重启 `S90lmd`，并重启 Moonraker，使 `/etc/hooks/moonraker.d/14-internal-camera.sh` 从 `02_internal_camera.cfg` 中清除 `[webcam case]`，而不是留下无法连接的摄像头条目。
- **禁用**（`none`）会请求确认，向 `extended2.cfg` 写入 `[camera] internal: none`，从 `02_internal_camera.cfg` 清除 `[webcam case]`，并停止 `S99v4l2-mpp-mipi` 和 `S90lmd`。停止 `lmd` 会关闭触摸屏（包括 HelixScreen）和 AI 缺陷检测，重启后仍保持关闭，直到重新启用内置摄像头。

当 `camera-internal` 设为 `paxx12` 或 `paxx12-ai` 时，摄像头部分还会显示**内置摄像头流模式**（`camera-internal-stream-mode`），提供 `WebRTC`（默认）、`H.264` 和 `MJPEG` 选项。更改时会将 `[camera] internal_stream_mode` 保存到 `extended2.cfg` 并重启 Moonraker，使 `/etc/hooks/moonraker.d/14-internal-camera.sh` 原位更新 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` 中的单个 `[webcam case]` 条目，不会创建重复摄像头。

#### 手动设置（高级） {#manual-setup-advanced}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg`。

切换到 Snapmaker 原厂摄像头服务：
```ini
[camera]
internal: snapmaker
```

完全禁用内置摄像头（也会禁用延时摄影）：
```ini
[camera]
internal: none
```

**步骤 2：**（可选）在 `/home/lava/printer_data/config/extended/extended2.cfg` 的 `[camera]` 下设置 `internal_stream_mode`：
```ini
[camera]
internal_stream_mode: webrtc
```

Moonraker 钩子 `/etc/hooks/moonraker.d/14-internal-camera.sh` 在 Moonraker 启动时重新生成 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg`，其中包含单个 `[webcam case]` 部分。任何不含 `# Managed by ` 的现有文件会备份一次到 `02_internal_camera.cfg.bak`。

**可用流模式：**
- `webrtc` - WebRTC 流传输（`webrtc-camerastreamer`，`/webcam/webrtc`，默认）
- `h264` - H264/MJPEG iframe 流传输（`iframe`，`/webcam/player`）
- `mjpeg` - MJPEG 流传输（`mjpegstreamer-adaptive`，`/webcam/stream.mjpg`）

**步骤 3**：重启打印机以使更改生效。

注意：内置摄像头同一时间只能运行一个摄像头服务和一种流模式。

### USB 摄像头配置 {#usb-camera-configuration}

USB 摄像头支持默认禁用（仅 `v4l2-mpp` 服务）。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred-1}

进入 [firmware-config](firmware_config.md) 网页界面的摄像头部分，启用 USB 摄像头支持。这会自动配置摄像头服务和 Moonraker 流设置。

#### 手动设置（高级） {#manual-setup-advanced-1}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg` 以启用 USB 摄像头：
```ini
[camera]
usb: paxx12
```

**步骤 2：**（可选）在 `/home/lava/printer_data/config/extended/extended2.cfg` 的 `[camera]` 下设置 `usb_stream_mode`：
```ini
[camera]
usb_stream_mode: webrtc
```

Moonraker 钩子 `/etc/hooks/moonraker.d/15-usb-camera.sh` 在 Moonraker 启动时重新生成 `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg`，其中包含单个 `[webcam usb]` 部分。任何不含 `# Managed by ` 的现有文件会备份一次到 `03_usb_camera.cfg.bak`。

**可用流模式：**
- `webrtc` - WebRTC 流传输（`webrtc-camerastreamer`，`/webcam2/webrtc`，默认）
- `h264` - H264/MJPEG iframe 流传输（`iframe`，`/webcam2/player`）
- `mjpeg` - MJPEG 流传输（`mjpegstreamer-adaptive`，`/webcam2/stream.mjpg`）

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**步骤 3**：重启打印机以使更改生效。

如需禁用 USB 摄像头，在 extended2.cfg 中设置 `usb: none`。

启用后，可通过 `http://<printer-ip>/webcam2/` 访问 USB 摄像头，Moonraker 的 `03_usb_camera.cfg` 由 `/etc/hooks/moonraker.d/15-usb-camera.sh` 根据 `[camera] usb` 和 `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）自动同步，始终复用单个 `[webcam usb]` 部分。未设置 `[camera] usb_stream_mode` 时，钩子会从 `03_usb_camera.cfg` 迁移任何旧版 `h264` 或 `mjpeg` 条目，并将其持久保存到 `extended2.cfg`。

JSON 摄像头控制 API 位于 `/webcam/api/controls`（内置）和 `/webcam2/api/controls`（USB），由 `/server/camera_controls/*` 提供（参见 [U1 扩展 API 和约定](u1_apis.md)）。

注意：每个摄像头同一时间只能启用一种流模式。

### 分辨率和帧率 {#resolution--framerate}

仅适用于硬件加速（`v4l2-mpp`）摄像头服务。

内置摄像头固定为 1080p（AI 检测需要），只能降低帧率。USB 摄像头的分辨率和帧率均可降低，以减少带宽和 CPU 占用。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred-2}

进入 [firmware-config](firmware_config.md) 网页界面的摄像头部分，选择**内置摄像头分辨率**和/或 **USB 摄像头分辨率**。内置摄像头设为 `paxx12` 或 `paxx12-ai` 时显示**内置摄像头分辨率**；USB 摄像头设为 `paxx12` 时显示 **USB 摄像头分辨率**。

#### 手动设置（高级） {#manual-setup-advanced-2}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg`：
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

内置摄像头选项：`1080p30`、`1080p25`（默认）、`1080p15`、`1080p5`。

USB 摄像头选项：`1080p30`、`1080p25`（默认）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`。

**步骤 2**：重启相应摄像头服务（`S99v4l2-mpp-mipi` 或 `S99v4l2-mpp-usb`）或重启打印机，以使更改生效。

### 内置摄像头曝光 {#internal-camera-exposure}

手动曝光需要 ForgeU1 `1.1.0` 基础镜像。 `paxx12` 内置摄像头默认使用自动曝光。在 firmware-config 中选择**内置摄像头曝光**以保留摄像头控制中的 `exposure` 和 `analogue_gain`，或在 `extended2.cfg` 的 `[camera]` 下设置 `internal_exposure: manual`。重启以应用设置。手动曝光也影响 AI 检测和延时摄影使用的图像。请根据光照条件设置曝光。

该设置不适用于 `snapmaker` 或 `paxx12-ai`。选择 `manual` 时，在 firmware-config 中更改内置摄像头模式会重启打印机以应用正确的调校。如果通过编辑配置文件更改模式，请在之后重启。

### RTSP 流传输 {#rtsp-streaming}

RTSP 流传输默认禁用（仅 `v4l2-mpp` 服务）。

在 Base `1.1.0` 中，每个 RTSP 客户端都有独立的队列。队列满时，该客户端会从下一个包含 SPS 和 PPS 的 H.264 关键帧（IDR）恢复播放。HTTP 流传输保持不变。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred-3}

进入 [firmware-config](firmware_config.md) 网页界面的摄像头部分，启用 RTSP 流传输。

#### 手动设置（高级） {#manual-setup-advanced-3}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg` 以启用 RTSP：
```ini
[camera]
rtsp: true
```

**步骤 2**：重启打印机以使更改生效。

RTSP 流将在以下地址可用：
- 内置摄像头：`rtsp://<printer-ip>:8554/stream`
- USB 摄像头：`rtsp://<printer-ip>:8555/stream`

### Fluidd 摄像头修改 {#fluidd-camera-mods}

Fluidd 摄像头视图的可选增强功能，默认关闭：
- **缩放** - 滚动以将摄像头画面放大至 8 倍，拖动平移，双击重置
- **缩放 + 叠加层** - 除缩放外，还在摄像头画面上显示状态面板：打印状态、文件、进度、剩余时间和预计完成时间（切片估计与进度结合）、喷嘴/热床/腔体温度、工具及其耗材颜色并标记活动工具、灯光开关、FPS 和停止按钮

这些功能仅适用于 Fluidd；Mainsail 不变。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred-4}

进入 [firmware-config](firmware_config.md) 网页界面的网页部分，选择 **Fluidd 摄像头修改**。重新加载 Fluidd（Ctrl+F5）以应用。

#### 手动设置（高级） {#manual-setup-advanced-4}

编辑 `/home/lava/printer_data/config/extended/extended2.cfg`：
```ini
[web]
camera_mods: overlay
```

选项：`off`（默认）、`zoom`、`overlay`。重新加载 Fluidd 以应用。

### 摄像头日志 {#camera-logging}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg` 以启用日志：
```ini
[camera]
logs: syslog
```

**步骤 2**：重启打印机以使更改生效。

日志位于 `/var/log/messages`。

## 延时摄影支持 {#timelapse-support}

请在 Snapmaker 打印偏好设置中启用延时摄影。原厂固件使用内置摄像头录制，USB 摄像头的实时画面无法替代它。如果 Fluidd 显示黑屏，请单独访问 `/webcam/` 检查实时画面。

Moonraker 兼容模块将摄像头文件夹以 `timelapse` 的名称提供给 Fluidd 和 Mainsail。它始终返回 `enabled: false`，不会保存设置。请参照[打印调整](tweaks.md)检查切片软件生成的 G-code。

如果 MP4 无法播放，请尝试通过 SSH 运行 `fix_timelapse broken.mp4 recovered.mp4`。只能恢复已录制的帧。
