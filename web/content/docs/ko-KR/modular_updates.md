---
title: "분리형 모듈 펌웨어 업데이트"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 분리형 모듈 펌웨어 업데이트 {#split-modular-firmware-updates}

ForgeU1은 업데이트를 세 레이어로 나눕니다. 기본 `.bin`을 플래시한 뒤 [ForgeU1 릴리스](https://github.com/bloodf/ForgeU1/releases)에서 확장 기능과 포함된 앱을 따로 업데이트할 수 있습니다.

## 레이어 {#layers}

| 레이어 | 릴리스 파일 | 일반적인 크기 | 업데이트 대상 |
|---|---|---|---|
| 기본 `.bin` | `U1_<profile>_<version>_upgrade.bin` | 약 260 MB | 순정 Snapmaker OS 버전 변경, 커널 및 모듈 업데이트, MCU 플래시 또는 초기 부팅 및 복구 스크립트 변경 |
| 확장 레이어 | `U1_layer_<profile>_<version>.tar.gz` | 약 8–15 MB | 펌웨어 설정 UI 및 백엔드, SpoolLink, 필라멘트 관리자, OpenRFID 설정, Fluidd/Mainsail, nginx 설정 조각, 후크 및 패치된 Klipper/Moonraker Python 파일 |
| 독립 실행형 앱 | `U1_apps_manifest_<version>.json` + `extended-pkg` | 각각 2–25 MB | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

매니페스트는 설치된 기본 이미지에 정의된 앱만 업데이트합니다. [Syncthing](syncthing.md)에는 ForgeU1 Base `v1.1.0` 이상이 필요하고 MultiACE에는 `extended-multiace` 프로필이 필요합니다.

핵심 부팅 구성 요소, SSH(`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` 및 복구 스크립트는 항상 읽기 전용 SquashFS 기본 이미지에 남으며 모듈형 레이어에서 덮어쓸 수 없습니다.

## 작동 방식 {#how-it-works}

1. 펌웨어 설정의 **개요** 또는 **업데이트 및 백업**에서 **모듈 업데이트 확인**을 클릭하세요(`[components] fork_upgrade` 사용, 기본값 `auto`).
   - 릴리스에 `U1_apps_manifest_<version>.json`이 있으면 `extended-module`가 저장소 URL 접두사, 바이트 크기 및 SHA256 다이제스트를 검증합니다. 또한 각 항목의 HTTPS 호스트 이름을 기본 패키지 정의와 대조하고 `/oem/modules/extended-pkg/<name>.override`에 데이터만 포함된 재정의 항목을 기록합니다.
   - 릴리스에 `/etc/BUILD_PROFILE`와 일치하는 `U1_layer_<profile>_<version>.tar.gz` 및 새 버전이 있으면 `extended-module`이 `/run/modular-upgrade/pending-layer.json`를 기록합니다.
2. **모듈형 확장 레이어 설치**를 클릭하면 다운로드하고 크기와 SHA256을 검증한 뒤 `/oem/modules/extended/layer-<version>`에 안전하게 압축을 풉니다. 이어 `manifest.json`(`profile` 및 `base_version`)를 검증하고 `active`/`previous` 심볼릭 링크를 원자적으로 갱신한 뒤 재부팅합니다.
3. 부팅 시 `S49modular-layer`이 `S49extended-config` 이후, `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` 및 `S90lmd` 이전에 `extended-module boot-activate`를 실행합니다.
   - 읽기 전용 바인드 마운트가 `bind_dirs`과 `bind_files`를 대체합니다. 단, `etc/nginx/fluidd.d`은 `bespok3d-pkg`가 `web-location` 심볼릭 링크를 배치할 수 있도록 먼저 tmpfs 기반의 쓰기 가능한 `overlayfs`를 사용해 보고, `overlayfs`을 사용할 수 없으면 읽기 전용 바인드 마운트로 대체합니다.
   - `overlay_dirs`(`klippy`, `moonraker`, `origin_printer_data/config`)은 먼저 tmpfs 기반의 쓰기 가능한 `overlayfs`를, 그다음 읽기 전용 `overlayfs`를 시도합니다. `overlayfs`을 사용할 수 없으면 파일별 읽기 전용 바인드 마운트로 대체합니다.
4. `S99modular-confirm`은 백그라운드에서 3초 간격으로 30회, 총 약 90초 동안 확인합니다. Moonraker가 `http://127.0.0.1:7125/server/info`에서 HTTP `200` 또는 `401`로 응답하고, `[web] firmware_config`이 `true`이며 `/oem/printer_data/.fluidd`이 있을 때 펌웨어 설정이 `http://127.0.0.1:9091/api/enabled`에서 HTTP `200`으로 응답하며, Klipper(`klippy.py`)가 실행 중이면 `extended-module confirm-boot`를 실행합니다. Klipper의 `ready` 상태는 요구하지 않으며 `S50nginx`이나 `S90lmd`도 검사하지 않습니다. 이 검사를 통과해도 다른 서비스가 실패하면 **모듈형 레이어 롤백** 또는 `extended-module rollback`를 직접 사용하세요.

## 안전 및 복구 {#safety-and-recovery}

- **기본 버전 잠금:** 레이어는 `/etc/BASE_VERSION`과 정확히 일치해야 합니다. 기본 버전이 다른 최신 전체 `.bin`을 플래시하면 `boot-activate`이 이전 레이어를 비활성화하고 기본 이미지로 부팅합니다.
- **부팅 반복 방지:** 두 번 연속 부팅에서 `confirm-boot`에 도달하지 못하면 `S49modular-layer`가 `active`을 `previous`로 자동 롤백합니다. `previous`가 없으면 레이어를 비활성화하고 기본 이미지로 부팅합니다.
- **수동 롤백:** 펌웨어 설정에서 **모듈형 레이어 롤백**을 클릭하거나 SSH로 `extended-module rollback`을 실행하세요.
- **USB 복구:** `extended-recover.txt`은 `active`, `.boot-pending` 및 `/oem/modules/extended-pkg/*.override`를 지웁니다. `full-recover.txt`는 `/oem/modules`을 완전히 제거합니다.
- **재정의 보안:** `extended-pkg`은 `.override` 파일을 `source`로 실행하지 않습니다. `PKG_VERSION`, `PKG_URL`(`https://`), `PKG_SHA256`(16진수 64자리), `PKG_STRIP_COMPONENTS`(`0` 또는 `1`)만 해석합니다.

## 로컬에서 모듈 파일 빌드 {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## 모듈 업데이트 비활성화 {#disabling-modular-updates}

<strong>연동 → 모듈 업데이트(레이어 및 앱)</strong>를 **비활성화됨**으로 설정하세요(`extended2.cfg`의 `[components] modular_updates: false`).
