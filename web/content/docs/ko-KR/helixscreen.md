---
title: "HelixScreen 터치스크린 인터페이스(실험 기능)"
---

# HelixScreen 터치스크린 인터페이스(실험 기능) {#helixscreen-touchscreen-gui-experimental}

순정 Snapmaker 터치스크린 인터페이스를 타사 Klipper 터치스크린 UI인 [HelixScreen](https://github.com/prestonbrown/helixscreen)으로 바꿉니다.

> **참고:** HelixScreen은 사용자가 선택했을 때 다운로드합니다.
> [타사 통합 설계](design/third_party.md)에서 외부 구성 요소의
> 관리 방식을 확인할 수 있습니다.

> **경고:** 실험 기능이며 순정 화면을 완전히 대체합니다.
> HelixScreen에 포함되지 않은 Snapmaker 화면 기능은
> 선택한 동안 사용할 수 없습니다. 설정 하나를 바꾸면 순정 화면으로 돌아갈 수 있습니다.

## 옵션 {#options}

- **snapmaker** — 순정 Snapmaker 터치스크린 UI(기본값)
- **helixscreen** — HelixScreen

## 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면의 Snapmaker 구성 요소 섹션에서 터치스크린 GUI를 HelixScreen으로 선택하세요. HelixScreen을 `/oem/apps/helixscreen`에 다운로드해 설치한 뒤(약 46 MB) 적용을 위해 재부팅합니다. GUI 교체는 `lmd`이 시작될 때만 이루어집니다.

Snapmaker를 다시 선택하면 `/oem/apps/helixscreen`을 제거하고 재부팅합니다. HelixScreen으로 돌아가려면 다시 다운로드해야 합니다.

## 수동 설정(고급) {#manual-setup-advanced}

프린터에 [SSH로 접속](ssh_access.md)할 수 있어야 합니다.

**1단계:** HelixScreen을 다운로드하세요(인터넷 연결 필요).

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**2단계:** `extended/extended2.cfg`을 편집해 `gui`를 설정하세요.

```ini
[components]
gui: helixscreen
```

**3단계:** 프린터를 다시 시작하세요.

## 작동 방식 {#how-it-works}

순정 UI인 `/usr/bin/gui`은 `/usr/bin/lmd`가 바이너리에 컴파일된 경로에서 시작하고 감시합니다. 경로를 바꿀 수 있는 초기화 스크립트나 런처가 없습니다. 따라서 `/etc/hooks/lmd.d/30-helixscreen.sh` 훅은 `lmd`이 시작되기 전에 `helix-screen` 바이너리를 `/usr/bin/gui` 위에 바인드 마운트합니다. 그러면 `lmd`이 순정 UI와 같은 방식으로 HelixScreen을 실행하고 감시합니다. 순정 바이너리가 실행되지 않아 DRM 마스터 권한을 가져가지 않고 화면이 순조롭게 전환됩니다.

바인드 마운트는 `lmd`이 시작될 때마다 적용되며 메모리에만 유지됩니다. `snapmaker`를 선택하거나 해당 설정 없이 재부팅하면 디스크에서 되돌릴 작업 없이 순정 동작으로 돌아갑니다.

[원격 화면](remote_screen.md)은 계속 작동합니다. HelixScreen은 DRM을 통해 렌더링하고 `fb-http`가 캡처하는 프레임버퍼에는 기록하지 않습니다. 따라서 렌더링한 각 프레임을 `/dev/fb0`에 복제하도록 설정합니다.

## 설정 {#settings}

HelixScreen은 설정, 테마, 스풀 할당을 `printer_data/config/extended/helixscreen/`에 저장하므로 재부팅하거나 펌웨어를 업그레이드해도 유지됩니다. 기본 방식대로라면 자체 설치 디렉터리에 저장하지만, 이 디렉터리는 새 버전을 다운로드할 때마다 교체됩니다.

이 디렉터리는 다른 확장 설정과 함께 `extended-recover`에서 다른 위치로 옮겨지고 `full-recover`에서 삭제됩니다. [데이터 유지](data_persistence.md)를 참고하세요.

## AI 결함 감지 {#ai-defect-detection}

`gui: helixscreen`을 선택해도 프린터의 AI 결함 감지(`defect_detection.py` 및 `lmd` 카메라 백엔드)는 활성 상태로 유지됩니다. HelixScreen에는 순정 AI 설정 메뉴가 없으므로 펌웨어 설정의 **AI 결함 감지**에서 전체 감지, 스파게티 감지, 빌드 플레이트 확인, 노즐 뭉침 감지를 켜거나 끄세요. `/server/ai_detection/status` 및 `/server/ai_detection/config`로도 제어할 수 있습니다. [U1 확장 API 및 규약](u1_apis.md)을 참고하세요.

## 알려진 제한 {#known-limitations}

- **카메라를 비활성화로 설정하면 안 됩니다.** 비활성화하면 `lmd`이 아예
  시작되지 않아 GUI를 실행할 수 없습니다. 순정 UI에도 적용됩니다.
