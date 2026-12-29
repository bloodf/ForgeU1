---
title: "펌웨어 업그레이드 채널"
---

# 펌웨어 업그레이드 채널 {#firmware-upgrade-channels}

ForgeU1은 펌웨어 설정을 통해 [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) GitHub Releases에서 직접 업데이트하고 업스트림 Snapmaker 및 `paxx12`의 OTA 확인을 차단합니다.

## ForgeU1 GitHub Releases 업데이트 {#forgeu1-github-releases-updates}

모든 `bloodf/ForgeU1` 빌드(로컬, 풀 리퀘스트, 롤링 및 릴리스)는 `/etc/FIRMWARE_SOURCE_URL`에 `https://github.com/bloodf/ForgeU1`를 포함하고 `/etc/FIRMWARE_UPGRADE_URL`는 제외합니다. 빌드 시(`01_store_version.sh`)와 부팅 시(`10-firmware-imposter.sh`)에 업스트림 `paxx12` 미러 URL을 거부합니다. 기존 `bloodf/SnapmakerU1-Extended-Firmware` 소스 URL로 플래시한 프린터도 `bloodf/ForgeU1`에서 검증된 릴리스 파일을 다운로드할 수 있습니다.

펌웨어 설정의 **연동 → 펌웨어 업그레이드 채널**에서 채널을 설정하세요. 설정은 `extended/extended2.cfg`에 저장됩니다.

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto**(기본값) — `/etc/FULLVERSION`에 `-develop-`이 포함되면 `rolling`을, 릴리스 빌드에서는 `stable`를 확인합니다.
- **stable** — `https://api.github.com/repos/<owner>/<repo>/releases/latest`에서 사전 릴리스가 아닌 최신 빌드를 조회합니다.
- **testing** — `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10`을 조회하여 `rolling`을 제외한 최신 비초안 릴리스를 선택합니다.
- **rolling** — `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling`에서 롤링 `develop` 빌드를 조회합니다.
- **none** — ForgeU1 업데이트 확인을 끄고 **펌웨어 업그레이드 확인**을 숨깁니다.

이 업데이트 도구는 펌웨어 설정(`fork-firmware-upgrade.py`)에서 `/usr/local/bin/curl`(설치된 경우)와 `--proto =https --proto-redir =https`을 사용하여 실행됩니다. Snapmaker Cloud가 필요하지 않으며 채널을 변경할 때 재부팅할 필요가 없습니다.

1. **펌웨어 업그레이드 확인**은 `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE`(`extended`, `extended-afc` 또는 `extended-multiace`), `/etc/FULLVERSION`을 읽고 현재 프로필과 일치하는 `U1_<profile>_*_upgrade.bin` 파일을 찾습니다. 다운로드 URL이 허용된 `bloodf/ForgeU1` 접두사 또는 기기에 설정된 GitHub 저장소 접두사와 일치하는지 확인하고 릴리스 노트의 `## Checksums` 표에서 바이트 크기와 SHA256 다이제스트를 읽습니다. 릴리스 버전을 `/etc/FULLVERSION`과 비교하며 업데이트가 있으면 `/run/fork-upgrade/pending.json`을 권한 모드 `0700`인 디렉터리에 기록합니다.
2. **펌웨어 업그레이드 설치**는 `/run/fork-upgrade/pending.json`이 있으면 표시됩니다. `pending.json`가 `/etc/BUILD_PROFILE` 및 `github.com`의 허용된 저장소 `releases/download/` 접두사와 일치하는지 검증하고, 일치하는 `.bin` 파일을 HTTPS로만 다운로드합니다. 정확한 바이트 크기와 SHA256 다이제스트를 확인한 릴리스 메타데이터와 대조하며 불일치하면 임시 파일을 제거하고 중단합니다. 검증에 성공하면 `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`을 실행합니다.

펌웨어 설정과 터치스크린 업데이트 API는 릴리스 변경 사항 앞에 `## Notice` 섹션의 문단과 글머리 기호 목록을 표시합니다. 기본 이미지나 모듈형 레이어를 설치하기 전에 이 경고를 확인하세요.

기존 **펌웨어 업그레이드 설치** 작업이 있는 빌드에서는 프린터가 `curl` 명령을 실행하기 전에 저장된 다운로드 URL을 확인합니다. `/etc/FIRMWARE_SOURCE_URL` 파일에 지정된 GitHub 저장소의 릴리스 파일만 HTTPS를 통해 받습니다. 이 파일이 없으면 기본 저장소로 `bloodf/ForgeU1`를 사용합니다.

`firmware-upgrade-install`과 `fork-firmware-upgrade-install` 모두 `block_while_printing: true`을 설정하므로 진행 중인 출력이 있으면 펌웨어 설정에서 업그레이드 시작을 거부합니다.

구현은 [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware)을 참조하세요.

전체 `.bin` 이미지를 다시 플래시하지 않고 약 8–15 MB의 작은 업데이트를 적용하려면 [분리형 모듈 펌웨어 업데이트](modular_updates.md)를 참조하세요.

## MCU 펌웨어 {#mcu-firmware}

순정 펌웨어는 업그레이드할 때마다 메인 MCU와 모든 프린트 헤드 MCU를 플래시합니다. **연동 → 최신 MCU 플래시 건너뛰기**(`extended/extended2.cfg`의 `[components] skip_current_mcu_flash: true`)를 활성화하면 `systemUpgrade.sh`이 각 MCU의 현재 버전을 먼저 읽고 업그레이드 파일과 같은 버전을 실행 중인 MCU는 건너뜁니다. 버전이 다르거나 읽을 수 없는 MCU는 플래시하면서 같은 순정 기반 빌드 간 업그레이드 시간을 줄입니다.

기본값(`skip_current_mcu_flash: false`)에서는 `systemUpgrade.sh`가 순정과 동일하게 모든 MCU를 플래시합니다.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

업그레이드는 현재 실행 중인 펌웨어가 수행하므로 이 옵션은 다음 펌웨어 업그레이드부터 적용됩니다.

구현은 [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu)을 참조하세요.

## 터치스크린 GUI의 OTA 엔드포인트 {#touchscreen-gui-ota-endpoint}

순정 펌웨어는 Snapmaker Cloud에 로그인되어 있을 때 새 빌드가 있는지 `https://id.snapmaker.com/api/device/firmware/latest`에 주기적으로 확인합니다.

ForgeU1은 `unisrv` 업데이트 확인을 `libfirmware-imposter.so`(`10-firmware-imposter.sh`)를 거쳐 `https://forgeu1.vercel.app/api/device/firmware/latest`로 전달합니다(`[components] fork_upgrade`가 `none`인 경우 제외). 개인 정보가 아닌 빌드 매개변수 `channel`, `version`, `fullversion`(기본 `/etc/FULLVERSION`), `build_version`, `build_profile`만 보냅니다. `libfirmware-imposter.so`은 재작성된 `/latest` 요청과 같은 출처에 대한 후속 요청(`/api/device/firmware/upgrade_desc` 및 `/api/device/firmware/current` 등) 모두에서 `Authorization` 헤더를 제거합니다.

ForgeU1은 `/etc/FIRMWARE_UPGRADE_URL`을 제외하고 펌웨어 설정에서 기존 `components.upgrade`를 숨기며, 빌드 시와 부팅 시 모두 `paxx12` / `snapmakeru1-extended-firmware.pages.dev` 미러 URL을 거부합니다.
