---
title: "카메라 지원"
---

# 카메라 지원 {#camera-support}


ForgeU1은 WebRTC 스트리밍이 가능한 하드웨어 가속 카메라를 지원합니다.

## 기능 {#features}

- WebRTC 스트리밍을 지원하는 하드웨어 가속 카메라 구성(Rockchip MPP/VPU)
- MIPI CSI 내장 카메라 및 USB 카메라 지원
- 지연 시간이 짧은 WebRTC 스트리밍(최고 화질 및 성능)
- USB 카메라의 핫플러그 감지
- 해상도 및 프레임 속도 프리셋 설정(`v4l2-mpp` 서비스만 해당)
- 웹 카메라 제어 및 설정 유지
- 선택적 RTSP 스트리밍 지원
- AI 감지 및 Snapmaker Cloud 기능과 호환

## 카메라에 접속하기 {#accessing-cameras}

### 내장 카메라 {#internal-camera}

접속 주소는 `http://<printer-ip>/webcam/`입니다.

내부 카메라는 자동으로 설정되고 활성화됩니다.

### USB 카메라 {#usb-camera}

접속 주소는 `http://<printer-ip>/webcam2/`입니다.

USB 카메라는 먼저 활성화해야 합니다. 아래 [USB 카메라 설정](#usb-camera-configuration)을 참고하세요.

## 카메라 제어 {#camera-controls}

**참고: 카메라 제어와 RTSP 스트리밍은 하드웨어 가속(`v4l2-mpp`) 카메라 서비스에서만 사용할 수 있습니다.**

`v4l2-mpp` 카메라 서비스는 실시간으로 카메라 설정을 바꿀 수 있는 웹 화면을 제공합니다. 사용할 수 있는 항목은 카메라 하드웨어의 기능에 따라 다릅니다.

### 카메라 제어에 접속하기 {#accessing-camera-controls}

다음 주소에서 카메라를 제어할 수 있습니다.
- 내부 카메라: `http://<printer-ip>/webcam/control`
- USB 카메라: `http://<printer-ip>/webcam2/control`

해당 카메라를 **하드웨어 가속(`v4l2-mpp`)**(`extended2.cfg`의 `paxx12`)으로 설정하면 펌웨어 설정에 카메라 스트림 링크와 함께 **내부 카메라 제어** 및 **USB 카메라 제어** 바로가기가 표시됩니다.

프린터를 재부팅하지 않고 활성 `v4l2-mpp` 카메라 스트림 서비스(`S99v4l2-mpp-mipi` 및 `S99v4l2-mpp-usb`)를 다시 시작하려면 펌웨어 설정의 **작업 → 서비스**에서 **카메라 스트림 다시 시작**을 실행하세요.

### 설정 유지 {#settings-persistence}

카메라 설정은 자동 저장되며 재부팅 후에도 유지됩니다.
- 내부 카메라: `/oem/printer_data/config/extended/camera/case.json`
- USB 카메라: `/oem/printer_data/config/extended/camera/usb.json`

카메라 설정을 기본값으로 되돌리려면 해당 JSON 파일을 삭제한 뒤 프린터를 다시 시작하세요.

## 설정 {#configuration}

### 내부 카메라 선택 {#internal-camera-selection}

ForgeU1은 기본적으로 사용자 지정 하드웨어 가속 카메라 서비스(`paxx12` / `v4l2-mpp`)를 사용합니다.

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면의 카메라 섹션에서 원하는 내부 카메라 서비스를 선택하거나 카메라를 끄세요. 출력 중에는 카메라 드라이버와 스트림 모드를 바꿀 수 없습니다.
- **하드웨어 가속(`v4l2-mpp`)**(호환성을 위한 INI 값 `paxx12`)은 `S90lmd`을 중지하고 `S99v4l2-mpp-mipi`를 다시 시작합니다. 이어서 `S90lmd`를 다시 시작해 `20-camera-selection.sh`이 `libv4l2-imposter.so`을 미리 불러오고 터치스크린을 활성 상태로 유지하게 한 뒤 Moonraker를 다시 시작합니다.
- **Snapmaker**(`snapmaker`)는 `S99v4l2-mpp-mipi`를 중지하고 `S90lmd`을 순정 카메라 경로에서 다시 시작합니다. 이어 Moonraker를 다시 시작해 `/etc/hooks/moonraker.d/14-internal-camera.sh`가 `02_internal_camera.cfg`의 `[webcam case]`를 지우도록 합니다. 이로써 작동하지 않는 웹캠이 연결 중으로 남지 않습니다.
- **비활성화**(`none`)는 확인을 요청한 뒤 `extended2.cfg`에 `[camera] internal: none`를 기록하고 `02_internal_camera.cfg`에서 `[webcam case]`를 지운 다음 `S99v4l2-mpp-mipi`과 `S90lmd`을 모두 중지합니다. `lmd`을 중지하면 내부 카메라를 다시 켤 때까지 터치스크린(HelixScreen 포함)과 AI 결함 감지가 꺼집니다. 재부팅해도 꺼진 상태가 유지됩니다.

`camera-internal`을 `paxx12` 또는 `paxx12-ai`으로 설정하면 카메라 섹션에 **내부 카메라 스트림 모드**(`camera-internal-stream-mode`)가 표시됩니다. `WebRTC`(기본값), `H.264`, `MJPEG` 중 선택할 수 있습니다. 바꾸면 `extended2.cfg`에 `[camera] internal_stream_mode`을 저장하고 Moonraker를 다시 시작합니다. `/etc/hooks/moonraker.d/14-internal-camera.sh`이 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg`의 기존 `[webcam case]` 항목 하나를 갱신하므로 웹캠이 중복 생성되지 않습니다.

#### 수동 설정(고급) {#manual-setup-advanced}

**1단계:** `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.

Snapmaker 순정 카메라 서비스로 전환하려면 다음과 같이 설정하세요.
```ini
[camera]
internal: snapmaker
```

내부 카메라를 완전히 끄려면 다음과 같이 설정하세요. 타임랩스도 꺼집니다.
```ini
[camera]
internal: none
```

**2단계:** (선택 사항) `/home/lava/printer_data/config/extended/extended2.cfg`의 `[camera]` 아래에 `internal_stream_mode`을 설정하세요.
```ini
[camera]
internal_stream_mode: webrtc
```

Moonraker 훅 `/etc/hooks/moonraker.d/14-internal-camera.sh`은 Moonraker가 시작될 때 `[webcam case]` 섹션 하나가 든 `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg`를 다시 생성합니다. 기존 파일에 `# Managed by `가 없으면 `02_internal_camera.cfg.bak`에 한 번 백업합니다.

**지원하는 스트리밍 모드**
- `webrtc` — WebRTC 스트리밍(`webrtc-camerastreamer`, `/webcam/webrtc`, 기본값)
- `h264` — H264/MJPEG iframe 스트리밍(`iframe`, `/webcam/player`)
- `mjpeg` — MJPEG 스트리밍(`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**3단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

참고: 내부 카메라는 한 번에 카메라 서비스 하나와 스트리밍 모드 하나만 사용할 수 있습니다.

### USB 카메라 설정 {#usb-camera-configuration}

USB 카메라 지원은 기본적으로 꺼져 있습니다(`v4l2-mpp` 서비스만 해당).

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred-1}

[펌웨어 설정](firmware_config.md) 웹 화면의 카메라 섹션에서 USB 카메라 지원을 켜세요. 카메라 서비스와 Moonraker 스트리밍 설정이 자동으로 구성됩니다.

#### 수동 설정(고급) {#manual-setup-advanced-1}

**1단계:** USB 카메라를 켜려면 `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[camera]
usb: paxx12
```

**2단계:** (선택 사항) `/home/lava/printer_data/config/extended/extended2.cfg`의 `[camera]` 아래에 `usb_stream_mode`을 설정하세요.
```ini
[camera]
usb_stream_mode: webrtc
```

Moonraker 훅 `/etc/hooks/moonraker.d/15-usb-camera.sh`은 Moonraker가 시작될 때 `[webcam usb]` 섹션 하나가 든 `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg`를 다시 생성합니다. 기존 파일에 `# Managed by `가 없으면 `03_usb_camera.cfg.bak`에 한 번 백업합니다.

**지원하는 스트리밍 모드**
- `webrtc` — WebRTC 스트리밍(`webrtc-camerastreamer`, `/webcam2/webrtc`, 기본값)
- `h264` — H264/MJPEG iframe 스트리밍(`iframe`, `/webcam2/player`)
- `mjpeg` — MJPEG 스트리밍(`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd의 USB 카메라 설정" width="300"/>

**3단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

USB 카메라를 끄려면 extended2.cfg에 `usb: none`을 설정하세요.

활성화하면 `http://<printer-ip>/webcam2/`에서 USB 카메라에 접속할 수 있습니다. `/etc/hooks/moonraker.d/15-usb-camera.sh`은 `[camera] usb` 및 `[camera] usb_stream_mode`(`webrtc`, `h264`, `mjpeg`)를 바탕으로 Moonraker의 `03_usb_camera.cfg`를 자동으로 동기화하며 항상 `[webcam usb]` 섹션 하나를 재사용합니다. `[camera] usb_stream_mode`이 설정되지 않은 경우 이 훅은 `03_usb_camera.cfg`의 기존 `h264` 또는 `mjpeg` 항목을 옮겨 `extended2.cfg`에 저장합니다.

JSON 카메라 제어 API는 `/webcam/api/controls`(내부) 및 `/webcam2/api/controls`(USB)에서 제공됩니다. `/server/camera_controls/*`을 사용합니다. [U1 확장 API 및 규약](u1_apis.md)을 참고하세요.

참고: 카메라마다 한 번에 스트리밍 모드 하나만 사용할 수 있습니다.

### 해상도 및 프레임 속도 {#resolution--framerate}

하드웨어 가속(`v4l2-mpp`) 카메라 서비스에서만 사용할 수 있습니다.

내부 카메라는 AI 감지에 1080p가 필요해 해상도가 고정되어 있습니다. 프레임 속도만 낮출 수 있습니다. USB 카메라는 대역폭과 CPU 사용량을 줄이기 위해 해상도와 프레임 속도를 모두 낮출 수 있습니다.

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred-2}

[펌웨어 설정](firmware_config.md) 웹 화면의 카메라 섹션에서 **내부 카메라 해상도** 또는 **USB 카메라 해상도**를 선택하세요. 내부 카메라가 `paxx12` 또는 `paxx12-ai`으로 설정된 경우 **내부 카메라 해상도**가 표시됩니다. USB 카메라가 `paxx12`로 설정된 경우 **USB 카메라 해상도**가 표시됩니다.

#### 수동 설정(고급) {#manual-setup-advanced-2}

**1단계:** `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

내부 카메라 옵션: `1080p30`, `1080p25`(기본값), `1080p15`, `1080p5`.

USB 카메라 옵션: `1080p30`, `1080p25`(기본값), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**2단계:** 변경 사항을 적용하려면 해당 카메라 서비스(`S99v4l2-mpp-mipi` 또는 `S99v4l2-mpp-usb`)를 다시 시작하거나 프린터를 재부팅하세요.

### 내부 카메라 노출 {#internal-camera-exposure}

수동 노출에는 ForgeU1 `1.1.0` 베이스 이미지가 필요합니다. `paxx12` 내부 카메라는 기본적으로 자동 노출을 사용합니다. 카메라 제어에 지정한 `exposure`와 `analogue_gain`을 유지하려면 펌웨어 설정에서 **내부 카메라 노출**을 선택하거나 `extended2.cfg`의 `[camera]` 아래에 `internal_exposure: manual`를 설정하세요. 적용하려면 재부팅하세요. 수동 노출은 AI 감지와 타임랩스에 쓰이는 영상에도 영향을 줍니다. 조명 조건에 맞춰 노출을 설정하세요.

이 설정은 `snapmaker`이나 `paxx12-ai`에 적용되지 않습니다. `manual`을 선택한 상태에서 펌웨어 설정의 내부 카메라 모드를 바꾸면 올바른 튜닝을 적용하기 위해 프린터가 재부팅됩니다. 설정 파일을 편집해 모드를 바꾼 경우에는 편집 후 재부팅하세요.

### RTSP 스트리밍 {#rtsp-streaming}

RTSP 스트리밍은 기본적으로 꺼져 있습니다(`v4l2-mpp` 서비스만 해당).

Base `1.1.0`에서는 RTSP 클라이언트마다 별도의 대기열을 사용합니다. 대기열이 가득 차면 해당 클라이언트는 SPS와 PPS가 포함된 다음 H.264 키 프레임(IDR)부터 재생을 재개합니다. HTTP 스트리밍은 그대로 유지됩니다.

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred-3}

[펌웨어 설정](firmware_config.md) 웹 화면의 카메라 섹션에서 RTSP 스트리밍을 켜세요.

#### 수동 설정(고급) {#manual-setup-advanced-3}

**1단계:** RTSP를 켜려면 `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[camera]
rtsp: true
```

**2단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

다음 주소에서 RTSP 스트림을 볼 수 있습니다.
- 내부 카메라: `rtsp://<printer-ip>:8554/stream`
- USB 카메라: `rtsp://<printer-ip>:8555/stream`

### Fluidd 카메라 추가 기능 {#fluidd-camera-mods}

Fluidd 카메라 화면에 다음 기능을 추가할 수 있습니다. 기본값은 꺼짐입니다.
- **확대** — 스크롤로 최대 8배 확대하고, 드래그로 화면을 이동하고, 두 번 클릭해 원래 크기로 돌아갑니다.
- **확대 + 오버레이** — 확대 기능에 상태 패널을 더합니다. 출력 상태, 파일, 진행률, 남은 시간과 완료 예상 시각(슬라이서 예상치와 진행률을 함께 반영), 노즐·베드·챔버 온도, 툴의 필라멘트 색상 및 활성 툴, 조명 스위치, FPS, 중지 버튼을 표시합니다.

Fluidd에서만 사용할 수 있으며 Mainsail에는 적용되지 않습니다.

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred-4}

[펌웨어 설정](firmware_config.md) 웹 화면의 웹 섹션에서 **Fluidd 카메라 추가 기능**을 선택하세요. 적용하려면 Fluidd를 새로 고치세요(Ctrl+F5).

#### 수동 설정(고급) {#manual-setup-advanced-4}

`/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[web]
camera_mods: overlay
```

옵션은 `off`(기본값), `zoom`, `overlay`입니다. 적용하려면 Fluidd를 새로 고치세요.

### 카메라 로그 {#camera-logging}

**1단계:** 로그를 켜려면 `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[camera]
logs: syslog
```

**2단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

`/var/log/messages`에서 로그를 볼 수 있습니다.

## 타임랩스 지원 {#timelapse-support}

Snapmaker 인쇄 환경설정에서 타임랩스를 켜세요. 기본 펌웨어는 내장 카메라로 녹화합니다. USB 카메라의 실시간 영상으로 대체할 수 없습니다. Fluidd에 검은 화면이 나타나면 `/webcam/`에서 실시간 영상을 따로 확인하세요.

Moonraker 호환 모듈은 Fluidd와 Mainsail에 카메라 폴더를 `timelapse`로 표시합니다. 항상 `enabled: false`를 반환하며 설정을 저장하지 않습니다. [인쇄 설정](tweaks.md)을 참고해 슬라이서의 G-code를 확인하세요.

MP4가 재생되지 않으면 SSH에서 `fix_timelapse broken.mp4 recovered.mp4` 명령을 실행해 보세요. 이미 기록된 프레임만 복구할 수 있습니다.
