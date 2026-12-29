---
title: "攝影機支援"
---

# 攝影機支援 {#camera-support}


ForgeU1 包含支援 WebRTC 串流的硬體加速攝影機功能。

## 功能 {#features}

- 支援 WebRTC 串流的硬體加速攝影機系統（Rockchip MPP/VPU）
- 支援 MIPI CSI 內建攝影機及 USB 攝影機
- 低延遲 WebRTC 串流（最佳品質與效能）
- USB 攝影機熱插拔偵測
- 可設定解析度／影格率預設值（僅 `v4l2-mpp` 服務）
- 網頁攝影機控制，設定可持久保存
- 選用的 RTSP 串流支援
- 相容 AI 偵測及 Snapmaker Cloud 功能

## 存取攝影機 {#accessing-cameras}

### 內部攝影機 {#internal-camera}

存取位址：`http://<printer-ip>/webcam/`

內建攝影機會自動設定並啟用。

### USB 攝影機 {#usb-camera}

存取位址：`http://<printer-ip>/webcam2/`

USB 攝影機必須先啟用。設定說明請參閱下方 [USB 攝影機設定](#usb-camera-configuration)。

## 攝影機控制 {#camera-controls}

**注意：攝影機控制及 RTSP 串流僅適用於硬體加速（`v4l2-mpp`）攝影機服務。**

`v4l2-mpp` 攝影機服務包含網頁介面，可即時調整攝影機設定。可用控制項取決於攝影機硬體能力。

### 存取攝影機控制 {#accessing-camera-controls}

攝影機控制可透過以下位址存取：
- 內建攝影機：`http://<printer-ip>/webcam/control`
- USB 攝影機：`http://<printer-ip>/webcam2/control`

對應攝影機設為**硬體加速（`v4l2-mpp`）**（`extended2.cfg` 中的 `paxx12`）時，韌體設定也會在攝影機串流連結旁提供**內建攝影機控制**及 **USB 攝影機控制**快速連結。

若要不重新開機便重新啟動已啟用的 `v4l2-mpp` 攝影機串流服務（`S99v4l2-mpp-mipi` 和 `S99v4l2-mpp-usb`），請在韌體設定的**操作 → 服務**下執行**重新啟動攝影機串流**。

### 設定持久保存 {#settings-persistence}

攝影機設定會自動儲存，重新開機後仍保留：
- 內建攝影機：`/oem/printer_data/config/extended/camera/case.json`
- USB 攝影機：`/oem/printer_data/config/extended/camera/usb.json`

若要將攝影機設定重設為預設值，請刪除對應的 JSON 檔案並重新啟動印表機。

## 設定 {#configuration}

### 內建攝影機選擇 {#internal-camera-selection}

ForgeU1 預設使用自訂硬體加速攝影機服務（`paxx12` / `v4l2-mpp`）。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的攝影機區段，選擇偏好的內建攝影機服務或將其停用（列印期間無法變更攝影機驅動程式及串流模式）：
- **硬體加速（`v4l2-mpp`）**（為相容性使用 INI 值 `paxx12`）會停止 `S90lmd`、重新啟動 `S99v4l2-mpp-mipi`、再次啟動 `S90lmd` 以便 `20-camera-selection.sh` 預載 `libv4l2-imposter.so` 並保持觸控螢幕運作，然後重新啟動 Moonraker。
- **Snapmaker**（`snapmaker`）會停止 `S99v4l2-mpp-mipi`、在原廠攝影機路徑重新啟動 `S90lmd`，並重新啟動 Moonraker，使 `/etc/hooks/moonraker.d/14-internal-camera.sh` 從 `02_internal_camera.cfg` 清除 `[webcam case]`，而非留下無法連線的網路攝影機項目。
- **停用**（`none`）會要求確認、將 `[camera] internal: none` 寫入 `extended2.cfg`、從 `02_internal_camera.cfg` 清除 `[webcam case]`，並停止 `S99v4l2-mpp-mipi` 和 `S90lmd`。停止 `lmd` 會關閉觸控螢幕（包括 HelixScreen）及 AI 缺陷偵測，重新開機後仍然如此，直到重新啟用內建攝影機。

當 `camera-internal` 設為 `paxx12` 或 `paxx12-ai` 時，攝影機區段也會顯示**內建攝影機串流模式**（`camera-internal-stream-mode`），選項包括 `WebRTC`（預設）、`H.264` 和 `MJPEG`。變更後會將 `[camera] internal_stream_mode` 儲存至 `extended2.cfg` 並重新啟動 Moonraker，使 `/etc/hooks/moonraker.d/14-internal-camera.sh` 直接更新 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` 中唯一的 `[webcam case]` 項目，不會建立重複的網路攝影機。

#### 手動設定（進階） {#manual-setup-advanced}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg`。

若要切換至 Snapmaker 原廠攝影機服務：
```ini
[camera]
internal: snapmaker
```

若要完全停用內建攝影機（也會停用縮時攝影）：
```ini
[camera]
internal: none
```

**步驟 2：**（選用）在 `/home/lava/printer_data/config/extended/extended2.cfg` 的 `[camera]` 下設定 `internal_stream_mode`：
```ini
[camera]
internal_stream_mode: webrtc
```

Moonraker 掛鉤 `/etc/hooks/moonraker.d/14-internal-camera.sh` 會在 Moonraker 啟動時重新產生 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg`，其中只有一個 `[webcam case]` 區段。任何沒有 `# Managed by ` 的既有檔案會備份一次至 `02_internal_camera.cfg.bak`。

**可用串流模式：**
- `webrtc` - WebRTC 串流（`webrtc-camerastreamer`、`/webcam/webrtc`，預設）
- `h264` - H264/MJPEG iframe 串流（`iframe`、`/webcam/player`）
- `mjpeg` - MJPEG 串流（`mjpegstreamer-adaptive`、`/webcam/stream.mjpg`）

**步驟 3：** 重新啟動印表機以套用變更。

注意：內建攝影機同一時間只能運作一個攝影機服務及一種串流模式。

### USB 攝影機設定 {#usb-camera-configuration}

USB 攝影機支援預設停用（僅 `v4l2-mpp` 服務）。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred-1}

前往 [firmware-config](firmware_config.md) 網頁介面的攝影機區段，啟用 USB 攝影機支援。這會自動設定攝影機服務及 Moonraker 串流設定。

#### 手動設定（進階） {#manual-setup-advanced-1}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg` 以啟用 USB 攝影機：
```ini
[camera]
usb: paxx12
```

**步驟 2：**（選用）在 `/home/lava/printer_data/config/extended/extended2.cfg` 的 `[camera]` 下設定 `usb_stream_mode`：
```ini
[camera]
usb_stream_mode: webrtc
```

Moonraker 掛鉤 `/etc/hooks/moonraker.d/15-usb-camera.sh` 會在 Moonraker 啟動時重新產生 `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg`，其中只有一個 `[webcam usb]` 區段。任何沒有 `# Managed by ` 的既有檔案會備份一次至 `03_usb_camera.cfg.bak`。

**可用串流模式：**
- `webrtc` - WebRTC 串流（`webrtc-camerastreamer`、`/webcam2/webrtc`，預設）
- `h264` - H264/MJPEG iframe 串流（`iframe`、`/webcam2/player`）
- `mjpeg` - MJPEG 串流（`mjpegstreamer-adaptive`、`/webcam2/stream.mjpg`）

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**步驟 3：** 重新啟動印表機以套用變更。

若要停用 USB 攝影機，請在 extended2.cfg 中設定 `usb: none`。

啟用後，可透過 `http://<printer-ip>/webcam2/` 存取 USB 攝影機，Moonraker 的 `03_usb_camera.cfg` 會由 `/etc/hooks/moonraker.d/15-usb-camera.sh` 根據 `[camera] usb` 和 `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）自動同步，始終重用唯一的 `[webcam usb]` 區段。未設定 `[camera] usb_stream_mode` 時，掛鉤會從 `03_usb_camera.cfg` 遷移任何舊版 `h264` 或 `mjpeg` 項目，並持久儲存至 `extended2.cfg`。

JSON 攝影機控制 API 位於 `/webcam/api/controls`（內建）及 `/webcam2/api/controls`（USB），由 `/server/camera_controls/*` 提供支援（參閱 [U1 擴充 API 與約定](u1_apis.md)）。

注意：每個攝影機同一時間只能啟用一種串流模式。

### 解析度與影格率 {#resolution--framerate}

僅適用於硬體加速（`v4l2-mpp`）攝影機服務。

內建攝影機固定為 1080p（AI 偵測需要），只能降低影格率。USB 攝影機可同時降低解析度及影格率，以減少頻寬／CPU 使用量。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred-2}

前往 [firmware-config](firmware_config.md) 網頁介面的攝影機區段，選擇**內建攝影機解析度**及／或 **USB 攝影機解析度**。內建攝影機設為 `paxx12` 或 `paxx12-ai` 時會顯示**內建攝影機解析度**；USB 攝影機設為 `paxx12` 時會顯示 **USB 攝影機解析度**。

#### 手動設定（進階） {#manual-setup-advanced-2}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg`：
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

內建攝影機選項：`1080p30`、`1080p25`（預設）、`1080p15`、`1080p5`。

USB 攝影機選項：`1080p30`、`1080p25`（預設）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`。

**步驟 2：** 重新啟動對應攝影機服務（`S99v4l2-mpp-mipi` 或 `S99v4l2-mpp-usb`）或重新啟動印表機，以套用變更。

### 內建攝影機曝光 {#internal-camera-exposure}

手動曝光需要 ForgeU1 `1.1.0` 基礎映像檔。 `paxx12` 內建攝影機預設使用自動曝光。在 firmware-config 中選擇**內建攝影機曝光**以保留攝影機控制的 `exposure` 和 `analogue_gain`，或在 `extended2.cfg` 的 `[camera]` 下設定 `internal_exposure: manual`。重新開機以套用設定。手動曝光也會影響 AI 偵測及縮時攝影使用的影像。請依照光線條件設定曝光。

此設定不適用於 `snapmaker` 或 `paxx12-ai`。選擇 `manual` 時，在 firmware-config 中變更內建攝影機模式會重新啟動印表機以套用正確調整。若透過編輯設定檔變更模式，請在之後重新開機。

### RTSP 串流 {#rtsp-streaming}

RTSP 串流預設停用（僅 `v4l2-mpp` 服務）。

在 Base `1.1.0` 中，每個 RTSP 用戶端都有獨立的佇列。佇列滿時，該用戶端會從下一個含有 SPS 和 PPS 的 H.264 關鍵影格（IDR）恢復播放。HTTP 串流維持不變。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred-3}

前往 [firmware-config](firmware_config.md) 網頁介面的攝影機區段，啟用 RTSP 串流。

#### 手動設定（進階） {#manual-setup-advanced-3}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg` 以啟用 RTSP：
```ini
[camera]
rtsp: true
```

**步驟 2：** 重新啟動印表機以套用變更。

RTSP 串流可透過以下位址存取：
- 內建攝影機：`rtsp://<printer-ip>:8554/stream`
- USB 攝影機：`rtsp://<printer-ip>:8555/stream`

### Fluidd 攝影機修改 {#fluidd-camera-mods}

Fluidd 攝影機畫面的選用附加功能，預設關閉：
- **縮放** - 捲動可將攝影機影像放大至 8 倍，拖曳可平移，連按兩下可重設
- **縮放 + 疊加資訊** - 除縮放外，還在攝影機畫面顯示狀態面板：列印狀態、檔案、進度、剩餘時間及預計完成時間（切片估計與進度的綜合值）、噴嘴／熱床／腔體溫度、各工具及其線材顏色與作用中工具標示、燈光開關、FPS 及停止按鈕

這些功能僅適用於 Fluidd；Mainsail 不受影響。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred-4}

前往 [firmware-config](firmware_config.md) 網頁介面的網頁區段，選擇 **Fluidd 攝影機修改**。重新載入 Fluidd（Ctrl+F5）以套用。

#### 手動設定（進階） {#manual-setup-advanced-4}

編輯 `/home/lava/printer_data/config/extended/extended2.cfg`：
```ini
[web]
camera_mods: overlay
```

選項：`off`（預設）、`zoom`、`overlay`。重新載入 Fluidd 以套用。

### 攝影機記錄 {#camera-logging}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg` 以啟用記錄：
```ini
[camera]
logs: syslog
```

**步驟 2：** 重新啟動印表機以套用變更。

記錄位於 `/var/log/messages`。

## 縮時攝影支援 {#timelapse-support}

請在 Snapmaker 列印偏好設定中啟用縮時攝影。原廠韌體使用內建攝影機錄影，USB 攝影機的即時影像無法取代它。如果 Fluidd 顯示黑畫面，請另外開啟 `/webcam/` 檢查即時影像。

Moonraker 相容模組將攝影機資料夾以 `timelapse` 的名稱提供給 Fluidd 和 Mainsail。它一律傳回 `enabled: false`，不會儲存設定。請參照[列印調整](tweaks.md)檢查切片軟體產生的 G-code。

如果 MP4 無法播放，請嘗試透過 SSH 執行 `fix_timelapse broken.mp4 recovered.mp4`。只能復原已錄製的畫格。
