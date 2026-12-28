---
title: "Bespok3d 플러그인"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d 플러그인 {#bespok3d-plugins}

ForgeU1에는 클린룸 방식으로 개발한 GPL-3.0 패키지 관리자 `bespok3d-pkg`이 포함됩니다. 펌웨어 설정에서 [Bespok3d](https://github.com/Bespok3d) 카탈로그의 호환 커뮤니티 `.b3` 플러그인을 둘러보고 설치할 수 있습니다.

Bespok3d 기여자가 `.b3` 형식과 인덱스를 `AGPL-3.0-or-later`에 따라 관리합니다. ForgeU1에는 Bespok3d 소스 코드나 `.b3` 아카이브가 포함되지 않습니다. 필요한 패키지는 프린터가 HTTPS로 다운로드합니다.

## ForgeU1에서의 작동 방식 {#how-it-works-on-forgeu1}

[펌웨어 설정](firmware_config.md)에서 **업데이트 및 플러그인**을 열고 **Bespok3d** 섹션을 선택하세요.

1. **카탈로그 새로 고침**을 클릭해 `Bespok3d/main-index`에서 `index.json`을 가져오세요.
2. `panda-pwr`, `u1-audio`, `layer-intervalometer`처럼 **호환됨**으로 표시된 항목을 둘러보세요.
3. 웹 UI에서 바로 설치, 업데이트, 서비스 제어(`start`, `stop`, `restart`) 또는 제거를 수행할 수 있습니다.

ForgeU1은 순정 `S90lmd`을 그대로 두고 `S99bespok3d-plugins`에서 플러그인의 백그라운드 서비스를 실행합니다. cgroup 메모리 한도는 `96M`이며 선택적으로 `fake-service`로 감독할 수 있습니다.

## 충돌 방지 및 검증 {#conflict-guards-and-verification}

`bespok3d-pkg`는 `.b3` 아카이브를 설치하기 전에 다음을 수행합니다.

- ForgeU1에 이미 내장된 플러그인을 거부합니다(`fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*`, `rfid-*` 포함).
- `install.instrument` diff, `kernel-module` 배치 및 패키지가 소유하지 않는 경로와의 파일 충돌을 거부합니다.
- HTTPS가 아닌 URL, 크기 제한(`> 48 MB`)을 넘는 아카이브, 절대 경로, `..` 경로 탐색, ZIP 심볼릭 링크, `manifest.json["files"]` 목록에 없는 파일을 거부합니다(`manifest.json`와 `manifest.json.sig` 제외).
- 카탈로그의 변경 감지 다이제스트 `fingerprint`이 있으면 확인하고 `manifest.json["files"]`에 나열된 모든 `sha256` 항목을 검증합니다. 분리형 GPG 서명(`manifest.json.sig`)은 아직 검증하지 않습니다.

설치된 모든 파일과 서비스 설명자를 `/oem/bespok3d/installed/<name>.json`에 기록하므로 제거 시 설치한 심볼릭 링크와 설명자를 모두 깔끔하게 지울 수 있습니다.

## 활성 모듈형 레이어 요구 사항 및 nginx 검사 {#active-modular-layer-requirement-and-nginx-checks}

- **쓰기 가능한 rootfs 오버레이:** `/etc/nginx/fluidd.d`(`web-location`), `/home/lava/klipper/klippy/extras`(`klipper-extra`) 또는 `/home/lava/moonraker/moonraker/components`(`moonraker-component`)에 배치하려면 활성 [모듈형 확장 레이어](modular_updates.md)가 필요합니다. 그러면 `extended-module boot-activate`이 해당 디렉터리를 tmpfs 기반의 쓰기 가능한 `overlayfs`로 마운트합니다. 활성 모듈형 레이어 없이 기본 SquashFS로 부팅하면 이 디렉터리는 읽기 전용으로 유지되며 `bespok3d-pkg`이 쓰기 가능 여부를 사전 검사할 때 설치를 거부합니다.
- **Nginx 검증:** `bespok3d-pkg`은 설치 및 업데이트 시 `nginx -t`로 nginx 설정을 검증하고 오류가 나면 롤백합니다. 부팅 시 `S49zbespok3d-relink` 중에도 검증하며, `/var/log/nginx`와 `/var/cache/nginx`가 없으면 만들고 검증에 실패하면 `bespok3d-*` 설정 조각의 연결을 해제해 `S50nginx`이 시작될 수 있게 합니다. 설치하거나 제거한 뒤 실행 중인 `nginx`을 자동으로 다시 불러오지 않습니다. 추가하거나 제거한 경로를 적용하려면 `S50nginx`을 다시 불러오거나 재부팅하세요.

## 설정 {#configuration}

**설정 → 연동 → Bespok3d 플러그인(.b3)** 또는 `extended2.cfg`에서 Bespok3d 플러그인 지원을 켜거나 끄세요.

```ini
[components]
bespok3d_plugins: true
```

프린터에서 사용할 CLI 명령은 다음과 같습니다.

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
