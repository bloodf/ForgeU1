---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![최신 릴리스](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![사전 릴리스](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1)은 툴헤드가 4개인 Snapmaker U1 3D 프린터용 오픈 소스 모듈형 사용자 지정 펌웨어로, 순정 `2.2.0.262`을 기반으로 합니다. 문서는 [forgeu1.vercel.app](https://forgeu1.vercel.app)에서 볼 수 있습니다.

ForgeU1은 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware)의 포크이며 `GPL-3.0-or-later` 라이선스를 따릅니다. ForgeU1은 독립 프로젝트이며 Snapmaker와 제휴 관계가 없습니다.

![ForgeU1 펌웨어 설정 스튜디오](screenshots/firmware-config.png)

> **경고**: 사용자 지정 펌웨어를 설치한다고 제품 보증이 자동으로 무효화되지는 않습니다. 다만 사용자 지정 펌웨어의 설치 또는 사용으로 인해 발생하거나 그에 기인한 손상은 보증 대상이 아닙니다. 사용에 따른 책임은 사용자에게 있습니다. 자세한 내용은 [Snapmaker 이용 약관](https://www.snapmaker.com/terms-of-use)을 참조하세요.
>
> 사용자 지정 펌웨어는 적절한 기술 지식을 갖춘 사용자를 대상으로 합니다. 진행 전에 어떤 영향이 있는지 이해했는지 확인하세요.

## 시작하기 {#getting-started}

### 설치 {#installation}

[ForgeU1 릴리스](https://github.com/bloodf/ForgeU1/releases)에서 펌웨어를 다운로드하세요. [릴리스 노트](https://github.com/bloodf/ForgeU1/releases/latest)를 읽고 [설치 안내서](install.md)를 따르세요.

[펌웨어 설정](firmware_config.md)의 **도움말 및 문서**에서 영어 안내서를 오프라인으로 읽을 수 있습니다. 웹사이트, 펌웨어 설정, 필라멘트 관리자는 15개 언어를 지원합니다.

### 연동 플러그인 {#companion-plugins}

ForgeU1을 [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer), [PeekForge](https://github.com/bloodf/peekforge)와 함께 사용하세요. [연동 플러그인 및 도구](plugins.md)를 참조하세요.

### 소스에서 빌드 {#building-from-source}

Docker 사용 방법은 [빌드 안내서](development.md)를 참조하세요. Vercel용 Next.js 문서 사이트는 `web/`을 사용합니다.

## 커뮤니티 {#community}

[Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536)에 가입한 뒤 **#u1-printer** 채널에서 ForgeU1을 사용하는 다른 사용자와 소통하고, 경험을 공유하고, 도움을 받으세요.

## 기능 {#features}

**웹, API 및 설정:**

- [펌웨어 설정](firmware_config.md) - U1 Studio 웹 인터페이스, 오프라인 문서 또는 `extended2.cfg`로 ForgeU1을 설정합니다
- [ForgeU1 API 및 계약](u1_apis.md) - 지원 기능 핸드셰이크, RFID/카메라/상태/AI API, 출력 예약, 열 안정화, 저소음 모드 및 사전 점검
- [분리형 모듈 업데이트](modular_updates.md) - 기본 `.bin`을 다시 플래시하지 않고 확장 레이어(약 8–15 MB)와 독립 실행형 앱을 업데이트합니다
- [Fluidd 또는 Mainsail](firmware_config.md#web)(선택 가능) - Snapmaker U1 Studio 테마를 적용할 웹 인터페이스를 선택합니다
- [펌웨어 업그레이드 채널](firmware_upgrade.md) - SHA-256 검증과 함께 ForgeU1 GitHub Releases에서 직접 업데이트합니다
- [프린터 호스트 이름](hostname.md) - 프린터 이름이나 사용자 지정 값으로 DHCP 및 로컬 DNS 호스트 이름을 설정합니다
- [연동 플러그인 및 도구](plugins.md) - ForgeU1용 OrcaSlicer 플러그인과 연동 하드웨어 및 데스크톱 도구

**카메라 및 미디어:**

- [카메라 지원](camera_support.md) - 내장 및 USB 카메라의 WebRTC 스트리밍을 지원하는 하드웨어 가속 카메라 구성
- [원격 화면](remote_screen.md) - 프린터 화면을 원격으로 보고 제어합니다. 보기 전용 모드도 선택할 수 있습니다
- [HelixScreen 터치스크린 GUI](helixscreen.md) - 순정 터치스크린 인터페이스를 타사 Klipper UI인 HelixScreen으로 교체합니다
- [터치스크린 번역](touchscreen_translations.md) — 폴란드어, 이탈리아어, 포르투갈어를 선택하거나 사용자 번역 업로드
- [HTTPS](https.md) — 서버 인증서 및 선택적 클라이언트 인증 설정
- [Syncthing](syncthing.md) — 신뢰하는 기기와 선택한 폴더 동기화
- [AI에 질문](assistant.md) — 프린터 상태 확인 및 로컬 안내 검색, 선택적 브라우저 모델 지원
- 타임랩스 지원 - 출력 타임랩스를 기록하고 자동으로 정리합니다
- [타임랩스 복구 도구](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - 재생할 수 없는 타임랩스 동영상을 복구합니다

**Klipper 사용자 지정:**

- [Klipper 및 Moonraker 사용자 지정 포함 파일](klipper_includes.md) - Fluidd/Mainsail에서 사용자 지정 설정 파일을 추가합니다
- [Klipper 출력 후크](klipper_hooks.md) - 순정 매크로를 수정하지 않고 `PRINT_START`, `PRINT_END`, `CANCEL_PRINT`에 반응합니다
- [스큐 보정](skew_correction.md) - Klipper의 `skew_correction` 및 출력 후크로 XY 프레임의 직각 오차를 보정합니다
- [Klipper 세부 조정](tweaks.md) - 실험적 [TMC 드라이버 최적화](tweaks.md#tmc-autotune), [전류 감소](tweaks.md#tmc-reduced-current), [가열 베드 선택](tweaks.md#heated-bed-type), [적응형 메시용 개체 처리](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite 스텁](afc-lite.md) - Fluidd/Mainsail용 실험적 AFC UI 호환 레이어
- [multiACE를 통한 Anycubic ACE 지원](multiace.md) - `extended-multiace` 릴리스 프로필의 실험적 Anycubic ACE 지원
- [Panda Breath 챔버 히터](panda_breath.md) - Klipper `heater_generic`를 통한 BIQU Panda Breath 300 W 챔버 히터와 공기 필터 연동
- [필라멘트 공급기](filament_feeders.md) - `filament_feed.py`이나 `printer.cfg`를 직접 편집하지 않고 공급기 구성을 선택합니다. [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini)의 더 긴 필라멘트 사전 공급도 지원합니다
- [고장 난 툴헤드 우회](faulty_toolhead.md) - 고장 난 툴헤드 서미스터 하나를 임시로 우회하여 나머지 툴헤드를 계속 사용할 수 있습니다
- [출력 중 툴헤드 전환](switch_print_extruder.md) - `SWITCH_PRINT_EXTRUDER`로 진행 중인 출력을 수동으로 다른 툴헤드로 옮깁니다
- [예비 툴헤드](backup_toolhead.md) - 스풀이 걸리거나 소진되면 다른 툴헤드로 출력을 계속합니다
- [RFID 필라멘트 태그 지원](design/rfid.md) - [OpenSpool 형식](design/openspool.md)의 NTAG213/215/216 지원
- [대체 필라멘트 감지](design/rfid.md#enabling-openrfid) - Bambu, Creality, Anycubic 등의 스풀과 태그까지 지원하는 대체 감지 방식
- [Spoolman 연동](spoolman.md) - Spoolman으로 필라멘트 메타데이터를 자동 동기화하고 스풀을 추적합니다. 스풀 ID나 RFID 카드 UID로 식별하며 [커뮤니티 연동 앱](spoolman.md#apps)으로 태그를 붙이고 스풀과 연결할 수 있습니다
- [NFC 태그 및 Spoolman 설정 안내서](nfc_spoolman_setup.md) - 스풀에 태그를 붙이고 Spoolman에서 추적하는 단계별 안내

**모니터링 및 알림:**

- [모니터링](monitoring.md) - Prometheus, Home Assistant, DataDog 및 기타 모니터링 시스템과 연동합니다
- [푸시 알림](notifications.md) - [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, 이메일 또는 웹훅을 통해 카메라 스냅샷과 오류 코드를 포함한 출력, 진행률 및 오류 알림을 전송합니다. 펌웨어 설정에서 구성할 수 있습니다
- Moonraker Apprise 알림 - Discord, Telegram, Slack 등 90개 이상의 서비스로 출력 알림을 전송합니다([사용자 지정 알림 서비스](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**원격 접속:**

- [VPN 원격 접속](vpn.md) - Tailscale을 통해 안전하게 원격으로 접속합니다
- [클라우드 원격 접속](cloud.md) - 3D 프린터용 클라우드 원격 접속 서비스

## 지원 {#support}

GitHub에서 [ForgeU1 이슈](https://github.com/bloodf/ForgeU1/issues)를 신고하세요. 릴리스 기여자는 [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md)에서 확인하세요.
