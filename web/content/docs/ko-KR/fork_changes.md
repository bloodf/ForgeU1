---
title: "포크의 변경 사항"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 포크의 변경 사항 {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1)은 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware)의 `GPL-3.0-or-later` 포크입니다. Snapmaker U1 순정 펌웨어 `2.2.0.262`에 커뮤니티 패치와 `Snapmaker/u1-klipper` 및 `Snapmaker/u1-moonraker`의 백포트를 적용합니다. ForgeU1은 Snapmaker와 제휴하지 않습니다.

## 포크 정보와 빌드 구성 {#fork-identity-and-build-configuration}

- **저장소**: `bloodf/ForgeU1`(`bloodf/SnapmakerU1-Extended-Firmware`에서 이름 변경. 공지는 [README.md](../README.md), [RELEASE.md](../RELEASE.md), [RELEASE.dev.md](../RELEASE.dev.md) 참고).
- **기준 순정 버전**: `2.2.0.262`(`U1_2.2.0.262_20261207151246_upgrade.bin`, [vars.mk](../vars.mk)에서 설정).
- **버전 체계**: 릴리스에는 [`scripts/next_version.sh`](../scripts/next_version.sh) 및 [`scripts/generate_changelog.py`](../scripts/generate_changelog.py)을 통해 시맨틱 버전 관리(`vMAJOR.MINOR.PATCH`, `v1.0.0`부터 시작, [vars.mk](../vars.mk)의 `FORGEU1_VERSION`에 기본값 설정)를 적용하며, 기존 업스트림 `*-paxx12-*` 태그는 무시합니다. 수동 롤링 프리뷰에는 `v<next>-develop-<sha>`, 풀 리퀘스트에는 `v<next>-pr<num>`을 사용합니다. `GET /firmware-config/api/capabilities`은 `u1control` 호환성을 위해 `"fork": "bloodf"`과 `"codename": "bloodf"`를 유지합니다.
- **OTA 업데이트**: 모든 빌드는 `https://github.com/bloodf/ForgeU1`([vars.mk](../vars.mk)의 `FORK_SOURCE_URL`)을 `/etc/FIRMWARE_SOURCE_URL`에 포함하고 빌드 및 부팅 시 업스트림 `paxx12` 업그레이드 미러를 거부합니다. `bloodf/SnapmakerU1-Extended-Firmware`을 설치한 기존 프린터에서는 계속 `bloodf/ForgeU1` 릴리스 파일을 다운로드할 수 있습니다. 펌웨어 설정의 **펌웨어 업그레이드 채널** 기본값은 `auto`(릴리스 빌드에서는 `stable`, 롤링 빌드에서는 `rolling`)이고, `testing` 및 `none`을 지원합니다. 설치 전에 저장소 접두사, 빌드 프로필, 크기, SHA-256 체크섬을 검증하며 `/usr/local/bin/curl`을 사용해 HTTPS 리디렉션만 허용합니다. [설치 가이드](install.md)의 USB 로컬 업데이트도 계속 사용할 수 있습니다.
- **Cloudflare Pages 배포 제한**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml)은 `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`에서만 실행되므로 포크에 푸시해도 업스트림 문서 배포가 실행되지 않습니다.
- **업스트림 동기화 방식**: `git merge upstream/develop`을 통해 업스트림 변경을 통합하고 포크 전용 파일과 가져온 PR 브랜치를 업스트림 커밋 위에 유지합니다.

## ForgeU1 develop {#forgeu1-develop}

- `64-app-openrfid`에서 OpenRFID가 Creality 재료 코드 `01004`를 Hyper Stardust PLA로 인식합니다. 프로필에 건조 데이터가 지정되어 있지 않으므로 건조 온도와 건조 시간을 모두 `0`으로 보고합니다.
- HelixScreen을 `1.1.6`에서 `1.1.7`로 업데이트했습니다. 새 버전에는 U1의 입력 셰이퍼 화면과 베드 나사 화면에 대한 업스트림 수정이 포함되며, 출력 중에는 이동 화면에서 헤드를 움직일 수 없습니다. HelixScreen이 이미 설치되어 있으면 펌웨어를 업데이트한 후 Firmware Config에서 **HelixScreen 업그레이드**를 실행하세요. 실제 U1에서는 테스트하지 않았습니다.
- Pushraker `0.4.10`은 `0.4.9`를 대체하며, 알림 템플릿의 메모리를 제한하고 출력 시간, 무게, 파일 이름이 비정상적인 G-code 파일에도 알림을 보냅니다.

## ForgeU1 1.3.0 {#forgeu1-130}

`extended-module`의 매니페스트 판독기를 업데이트하려면 프로필에 맞는 전체 Base `.bin` 파일을 설치하세요. 이 버전은 실제 U1에서 아직 테스트하지 않았습니다.

- 실험용 `extended-multiace` 프로필은 이제 multiACE `2.02`를 사용합니다. Firmware Config와 설치 프로그램은 `2.01.1`과 같은 이전 버전을 지정한 로컬 설정을 무시합니다. 프린터가 유휴 상태일 때 패키지를 별도로 업데이트하세요. 프린터가 다시 시작됩니다.
- `64-app-openrfid`에서는 OpenRFID가 TigerTag 브랜드 ID 72개를 추가로 인식하며(총 210개), `vendor` 템플릿에 해당 이름이 표시됩니다. 이전에 알 수 없었던 이 72개 브랜드는 `unique_id`가 변경되므로 사용자 지정 내보내기 도구에 영향이 있습니다.
- TigerTag 재료 ID 10222(MABS)도 이제 인식되어 `ABS`로 보고되며, 나머지 재료 매핑은 변경되지 않습니다. 온도는 계속 태그에서 가져옵니다. 이제 MABS와 ABS의 `unique_id` 값이 서로 다릅니다.
- `64-app-openrfid`에서는 `openrfid_user.cfg`의 `[webhook_exporter]`에 있는 `headers`가 이제 `headers = {"X-Source": "OpenRFID"}`처럼 이름과 값이 텍스트인 JSON 객체를 허용합니다. 헤더가 없으면 이 옵션을 생략하거나 `{}`를 사용하세요. 빈 옵션, `null` 또는 그 밖의 잘못된 값은 해당 webhook 전송만 막으며 서비스는 계속 실행됩니다. 전송 오류는 URL 없이 로그에 기록됩니다.
- `64-app-openrfid`에서는 OpenRFID가 이제 Snapmaker M1 태그의 색상 모드(`MULTI_MODE`)를 유지하므로, 그라데이션이 분할된 색상으로 표시되지 않습니다.
- `64-app-openrfid`에서는 OpenRFID가 이제 하위 유형 코드가 0인 Snapmaker M1 태그에 대해 `Reserved` 대신 순정 펌웨어와 같이 빈 하위 유형을 보고합니다. `unique_id`는 바뀌지 않습니다.
- Firmware Config에서는 설정을 다시 불러오는 즉시 저장이 확인되며, 더 느린 상태 또는 업데이트 확인을 기다리지 않습니다.

## ForgeU1 1.2.0 {#forgeu1-120}

SSH, 부팅 스크립트, 카메라 바이너리, Prometheus 내보내기 도구, HTTPS 도구 및 `rsync`를 업데이트하려면 프로필에 맞는 전체 Base 이미지(`.bin`)를 설치하세요. 이 버전은 아직 실제 U1 프린터에서 테스트하지 않았습니다.

- `64-app-openrfid`에는 `OpenRFID#40`(OpenTag3D 2.004 레이아웃으로, 2.004 태그에서 더 새로운 버전 경고가 더 이상 기록되지 않음)과 `OpenRFID#31`(재료 17개와 브랜드 20개를 추가하는 TigerTag 데이터베이스 업데이트)이 포함됩니다.
- root로 실행되는 서비스 훅(`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`)과 Wi-Fi 설정 유지(`49-feature-wifi-persistence`)는 `lava` 소유 디렉터리 밖의 root 전용 `/oem/.hook-tmp` (`0700`)에서 임시 파일을 준비합니다. 카메라 훅은 `.bak` 백업을 복사하기 전에 기존 설정을 하드 링크로 고정합니다.
- `S49extended-config`와 `S49modular-layer`는 `sync-extended-config`로 기본 파일을 동기화하며 `printer_data`, `config`, `extended` 또는 하위 폴더가 심볼릭 링크인 경로는 건너뛰고, 복구는 심볼릭 링크를 포함해 기존의 모든 `extended.backup.N` 항목을 건너뜁니다. `firmware-config.py`의 설정 복원은 root 전용 `/oem/.firmware-config-restore` (`0700`)에서 파일을 준비하고 `lchown`을 사용하며, 준비 대상이나 교체 대상의 심볼릭 링크를 거부합니다. root로 실행하면 `extended-config.py`는 심볼릭 링크인 설정 파일을 거부하고, 직접 배타적으로 생성한 잠금 파일에만 `fchown`을 호출합니다. 또한 읽거나 잠글 때 FIFO처럼 일반 파일이 아닌 것은 거부합니다. 풀 리퀘스트 CI는 `test_extended_config_sync.py`를 실행합니다.
- `67-app-monitoring`에서 `prometheus-klipper-exporter`를 U1 수집기가 업스트림에 포함된 `v0.19.0`으로 업데이트하고, ForgeU1의 필라멘트 색상 16진수 검증은 유지합니다. `temperature`가 없거나 `null`이어도 익스트루더의 다른 값을 내보내며, 없는 필드는 생략하고 보고된 0은 유지합니다.
- `60-app-camera`는 인코딩 전에 초과 V4L2 프레임을 버려, 내장 카메라 스트림이 요청한 프레임 속도를 유지합니다.
- 원격 화면, OpenRFID, 클라우드, VPN, Prometheus 익스포터의 init 스크립트는 데몬을 실행할 수 없으면 `FAIL`을 보고하고, `extended-pkg`는 패키지를 제거할 수 없으면 실패를 보고합니다.
- `30-feature-ssh`는 `authorized_keys_root`와 `dropbear_ed25519_host_key`를 `lava` 소유인 `/oem/printer_data/` 바깥의 root 전용 `/oem/dropbear/`(`0700`)에 저장합니다. 기존 파일은 한 번만 이전하고, 예전 `/root/.ssh/authorized_keys` 심볼릭 링크는 새 경로를 가리키도록 바꿉니다. `authorized_keys_lava`는 `/oem/printer_data/dropbear/`에 그대로 둡니다. 부팅 중 `S50dropbear`가 멈추지 않도록 FIFO나 디렉터리처럼 일반 파일이 아닌 키 저장소는 거부합니다. 이전한 호스트 키를 다시 생성하는 방법은 [SSH 접속](ssh_access.md)에 설명되어 있습니다.
- root로 실행되는 서비스 훅(`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis`, `69-app-helixscreen`)은 `printer_data` 경로에 심볼릭 링크가 있는지 확인하고 임시 파일을 통해 설정 파일을 원자적으로 기록해, 심볼릭 링크를 통한 덮어쓰기와 재귀 `chown`이 범위를 벗어나는 것을 막습니다.
- 기존 `18_firmware_upgrade.yaml`은 대기 중인 업그레이드 상태를 `/tmp` 대신 root 전용 `/run/firmware-upgrade`(`0700`)에 저장합니다. `export-extended-config`는 Python `tarfile`로 백업을 만들며, 소유자가 다른 하드 링크와 `extended/` 및 `/usr/local/share/` 바깥을 가리키는 심볼릭 링크는 제외합니다.
- PR CI는 `test_init_launch.py`, `test_dropbear_keys.py`(순정 `S50dropbear` 대상 실행 포함), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py`, 그리고 하위 디렉터리의 Moonraker 섬네일을 검사하는 `#941` 테스트 모음(`test_metadata_thumbnails_941.py`, `test_metadata_thumbnails_941_slic3rpe.py`)을 실행합니다.
- `64-app-openrfid`에 `OpenRFID#28`, `OpenRFID#32`의 베드 온도 수정, `OpenRFID#37`의 다중 색상 처리 개선을 반영했습니다. OpenTag3D는 `bed_temp`가 설정되지 않으면 `min_bed_temp` 또는 `max_bed_temp`를 사용합니다. TigerTag는 `0` 대신 태그에 기록된 베드 온도를 반환합니다. OpenSpool은 목록이 아닌 `additional_color_hexes` 값을 무시하고 디코딩된 모든 색상을 `unique_id`의 해시 계산에 포함합니다.
- PR CI는 `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py`, `test_multiace_config_sanitizer.sh`를 실행합니다. 설치된 OpenRFID 패키지를 검사하는 루프에서는 독립 실행형 래퍼 테스트를 건너뜁니다.
- `48-feature-https`에서 `acme.sh`를 `3.1.8`로, `dnspython`을 `2.9.2`로 업데이트했습니다. `forgeu1-https`는 `ec-384` 키를 요청하고 `--issue` 시 `acme.sh`의 단계적 키 교체를 사용해, 예약 갱신이 `--force` 없이 기존 `ec-256` 인증서를 전환하도록 합니다.
- `01-system-utils`에서 OpenSSL 3에 맞춰 `rsync` `3.2.9`(3.2 LTS)를 소스에서 빌드하며, 프로토콜 31을 유지한 채 `3.2.8`과 `3.2.9`의 보안 및 데이터 보호 수정을 포함합니다.

- `octoeverywhered`는 데몬 프로세스 안에서 Moonraker API 키를 읽습니다. 키는 시작 시 전달하는 JSON 인수, 환경 변수, 시작 로그 또는 `syslog`에 남지 않습니다. `octoeverywhere.conf` 파일이 없으면 권한을 `0600`으로 설정해 생성하고 심볼릭 링크는 거부합니다. 연동 서비스 설정을 저장하지 못하면 시작을 중단합니다. Moonraker 인증을 켜고 OctoEverywhere를 사용했다면 업데이트 후 Moonraker API 키를 새로 발급하세요.
- `15_settings_security.yaml` 파일은 Moonraker `admin` 계정의 새 비밀번호를 명령줄 대신 표준 입력(`--data-binary @-`)으로 `curl`에 전달합니다. `extended-config.py` 스크립트는 `O_NOFOLLOW` 플래그로 잠금 파일을 열고 오류가 발생하면 파일 설명자를 닫습니다. `S49extended-config` 스크립트는 기본 파일을 복사하기 전에 끊어진 심볼릭 링크를 삭제해 USB를 통한 SSH 복구가 시작되기 전에 `extended2.cfg` 파일을 복원합니다.
- `30-helixscreen.sh` 스크립트는 파일에 접근하기 전에 `/oem/printer_data/gui/wpa_supplicant.conf` 파일과 상위 디렉터리가 심볼릭 링크인지 확인합니다. 저장한 Wi-Fi 설정 파일의 권한을 `0600`으로 지정하고 `chmod` 또는 `chown`이 실패하면 `wpa_supplicant` 서비스를 다시 시작하지 않습니다.
- `S99openrfid` 스크립트는 `/var/run/openrfid.cfg` 경로를 `openrfid.py`에 전달합니다. 이 프로그램은 `O_NOFOLLOW` 플래그를 사용해 병합한 설정을 쓰고 파일 권한을 `0600`으로 설정합니다. 로그 디렉터리를 `O_DIRECTORY | O_NOFOLLOW`로 열고 `fstat` 호출로 `openrfid.log` 파일을 검사합니다. 자정에 로그를 교체하거나 오래된 백업을 삭제할 때 심볼릭 링크를 따라가지 않습니다. 파일 기록이 거부되어도 `syslog` 및 `stderr`로 계속 출력합니다.
- `OpenRFID#47` OpenRFID는 UID가 비어 있으면 기존 한도까지 읽기를 재시도합니다. 스캔 중에 들어온 요청은 시도 횟수가 차감되지 않습니다.
- `#725` SpoolLink는 스풀별 사용량을 밀리미터 단위로 Moonraker 작업 기록(`spool_usage`)에 저장합니다. Moonraker는 이 작업 기록 필드에 `basic` 추적 전략을 사용합니다.
- `#1031` USB를 통한 SSH 진단은 백그라운드에서 Dropbear 식별 메시지와 `eth0` 또는 `wlan0`의 전역 범위 IPv4 주소(DHCP 또는 고정)를 최대 90초 동안 기다립니다.
- `#1023` `#981` Firmware Config는 자체 프로세스에서 `if_config`를 평가하고 읽기 스레드를 최대 2개로 제한합니다.
- `stream-webrtc`는 Fluidd `v1.39.0`이 나중에 도착한 ICE 후보를 전달할 수 있도록 제안에 `"iceServers": []`를 포함합니다.
- `#553` `#1029` 안내서는 Syncthing `v2.2.0`을 포함한 독립 패키지 5개를 모두 다룹니다. U1이 내장 카메라로 타임랩스를 촬영하는 방식과 `fix_timelapse`로 남아 있는 프레임을 복구하는 방법도 설명합니다.
- 모든 업데이트 클라이언트가 각 `## Notice` 섹션을 유지합니다. 구형 OTA 클라이언트는 다운로드 전에 펌웨어 출처 URL을 확인합니다.
- OctoEverywhere 독립 패키지를 `5.4.1`에서 `5.5.2`로 업데이트했습니다.
- `OpenRFID#36` OpenRFID는 TigerTag 태그에서 두 번째와 세 번째 색상을 읽습니다.
- `OpenRFID#42` OpenRFID는 `PEBA`와 `TPE`를 포함한 Snapmaker 표준 소재 18종을 모두 인식합니다.
- `#1034` SpoolLink 테스트는 구성 요소를 엄격하게 조회하고 Moonraker의 `spoolman` 구성 요소가 없어도 카드를 다시 스캔하면 스풀이 다시 로드되는지 확인합니다.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1은 `upstream/develop`의 `cf0fc0d8`까지 변경 사항을 반영했습니다. HelixScreen `1.1.6`을 유지하고 `#1026` 대신 자체 도우미를 사용합니다.
- Base `1.1.0`은 클라이언트별로 RTSP 스트리밍을 재개합니다. 핫엔드 4개, 활성 도구, 공급기 채널에 대한 Prometheus 지표를 추가했습니다.
- 펌웨어 설정과 필라멘트 관리자는 브라우저 언어 설정을 공유합니다. 웹 패널과 웹사이트는 히브리어를 포함한 15개 언어를 지원합니다. [오프라인 가이드](firmware_config.md)는 영어로 제공됩니다. [사용자 지정 터치스크린 번역](touchscreen_translations.md)은 업스트림 `#1032`을 따릅니다.
- SpoolLink와 필라멘트 관리자는 Spoolman의 결과를 페이지 단위로 조회해 스풀 1,000개 이후의 결과도 가져옵니다. OpenRFID는 Bambu 2색 태그의 두 번째 색상을 올바른 바이트 순서로 읽습니다(`OpenRFID#50`).
- 툴 교체에 실패하면 타이머를 초기화합니다. [스마트 툴 교체 프라이밍](u1_apis.md#smart-toolchange-prime)(`u1-klipper#21`), 드라이버 팬 부스트(`#932`), 노즐 급속 냉각(`#903`)은 직접 활성화해야 합니다. 사용 전에 보드 지원 여부와 출력 중 동작을 확인하세요.
- [USB 장치 규칙](data_persistence.md#usb-device-rules)은 별도로 활성화해야 하며 제한된 규칙 형식을 사용합니다(`#1046`, `#1047`). 저장한 Wi-Fi 네트워크는 재부팅 후에도 유지됩니다(`#592`). 진단 정보에서 `psk` 값은 가려집니다. 내장 카메라 노출의 기본값은 자동입니다(`#862`).
- [HTTPS](https.md)(`#848`), [Syncthing](syncthing.md)(`#1042`), Pushraker `0.4.9`(`#1048`)를 사용하려면 새 Base 이미지를 설치하세요. HTTPS와 Syncthing은 기본적으로 꺼져 있습니다. Pushraker는 큰 출력 파일을 읽을 때 메모리 사용량을 제한합니다.
- 카메라 수동 노출, 재부팅 후 Wi-Fi 네트워크 유지, Ask AI에도 `1.1.0` 베이스 이미지가 필요합니다. 이전 베이스 이미지에서는 Firmware Config로 진단 정보를 수집하세요. 명령줄은 여전히 이전 필터를 사용합니다.
- [AI에 질문](assistant.md)은 독립적인 읽기 전용 기능입니다. 로컬 가이드를 활용하며 선택적으로 브라우저 모델을 사용합니다. 프린터에서 모델을 실행하지 않으며 `paxx12/ai-assistant`의 코드를 포함하지 않습니다.
- 호스트 리소스 패커는 최상위 비트가 설정된 정수와 짧은 파일 이름을 처리합니다. 풀 리퀘스트 검사에서도 `extended-paxx12`을 빌드합니다.

## 통합된 업스트림 풀 리퀘스트 {#integrated-upstream-pull-requests}

다음 업스트림 풀 리퀘스트를 포크의 `develop`에 통합했습니다. 모든 Klipper, `fluidd.cfg` 및 Moonraker 패치는 순정 `2.2.0` 소스에서 모의 적용으로 검증했습니다. 일상적으로 사용하기 전에 실제 프린터에서 테스트해야 합니다.

| PR | 제목 | 비고 |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | [`scripts/create_firmware.sh`](../scripts/create_firmware.sh)에 포함됨. |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID가 시작 시 Moonraker 구독을 재시도합니다. |
| `#827` | `Remote screen: proxy /screen/stream` | [원격 화면 접속](remote_screen.md)을 참고하세요. |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | `topbar.js`에서 포트를 제외한 호스트 이름을 비교합니다. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | 단위 테스트를 포함합니다. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | 새로고침 중에도 작업 확인을 유지하며 응답 없는 읽기는 시간 초과로 종료합니다. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | `printer_v2.cfg`(`gd32h757`)까지 확장했으며 단위 테스트를 포함합니다. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | [Spoolman 연동](spoolman.md)을 참고하세요. |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | HTTP 오류 처리를 개선하고 Spoolman 재연결 시 채널을 복구합니다. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | 장착 시 위치를 바꾸고 탈착 시 `<printer> T<n>`만 지웁니다. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | 일부 변경만 체리픽했습니다. OpenRFID 세부 유형 코드 9–18, 알 수 없는 세부 유형의 대체 처리, `2.2.0` `Gradient`(`19`)가 포함됩니다. |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | 0이 아닌 고정 `SKU`을 사용해 `print_task_config`에서 OpenSpool 교체가 누락되지 않도록 합니다. |
| `#942` | `Add configurable RFID holder mapping` | 홀더 매핑, 교체 미리보기 잠금, 재시작 실패 보고를 추가합니다. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`. 툴 교체 전후에 배율을 적용하지 않은 속도를 유지합니다. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | `11-patch-klipper`에 `11_purifier_startup_detection.patch`로 옮겼습니다. 순정 `2.2.0`에는 여전히 이 버그가 있습니다. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Moonraker 패치만 포함합니다. Klipper의 `toolchange_guard.cfg` 변경은 제외합니다. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | `extended-afc` 썸네일 패치도 갱신합니다. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` 키와 호스트 키는 `/oem/dropbear/`에 저장합니다(`/oem/printer_data/dropbear/`에서 이전). `lava` 키는 `/oem/printer_data/dropbear/`에 그대로 둡니다. [SSH 접속](ssh_access.md)을 참고하세요. |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | `libv4l2-imposter.so`의 코드에 맞춰 리베이스했습니다. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen`(`libgui-screen-fix.so`)를 적용하며 DRM 커넥터 폴링도 비활성화합니다. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | [카메라 지원](camera_support.md)을 참고하세요. |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | [소스에서 빌드](development.md)를 참고하세요. |
| `#1010` | `Update multiACE to v2.01` | [multiACE](multiace.md)를 참고하세요. |
| `#763` | `Park safely when pausing a print-by-object job` | 순정 `2.2.0` `fluidd.cfg`에 다시 이식했습니다. `INNER_PAUSE`는 더 높은 완성 개체를 피하고 `INNER_RESUME`은 `XY`을 먼저 이동합니다. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | [직각도 보정](skew_correction.md)을 참고하세요. |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. 세 설정은 출력 중에는 변경할 수 없습니다. [출력 시작 단계](tweaks.md#print-start-steps)를 참고하세요. |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | 새 오버레이 `43-feature-switch-print-extruder`. PR의 Pushraker 고정 커밋은 제외했습니다(포크는 이미 `0.4.10`을 포함합니다). 참고: [출력 중 툴헤드 전환](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | 새 오버레이 `44-feature-backup-toolhead`. 기본적으로 비활성화되어 있습니다. 포크는 `SWITCH_PRINT_EXTRUDER`의 일시 정지를 무시하고 복원 파일을 안전하게 처리합니다. 참고: [예비 툴헤드](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`을 그라데이션 패치 `05` 위에 리베이스했습니다. |

## 업스트림 적용을 위한 수정 사항(`wave-3`) {#upstream-targeted-fixes-wave-3}

다음 브랜치는 `upstream/develop`(`7a94b56a`)을 직접 기준으로 삼아 포크의 `develop`에 통합했습니다.

| 이슈 / 브랜치 | 요약 | 통합 참고 사항 |
|---|---|---|
| `chore/helixscreen-1.1.4` | 번들 HelixScreen을 `1.1.3`에서 `1.1.4`으로 업데이트 | `69-app-helixscreen` `extended-pkg/helixscreen`에서 아카이브 SHA-256과 구조를 검증했습니다(`#1012`/`#1021` 관련). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | OctoEverywhere cgroup 한도를 `128M`으로 높이고 `fake-service --retry 5`로 감시 | 로그 로테이션을 보호하고 `S99cloud`에서 작동하지 않는 `-u lava` 일치 필터를 제거하며 `octoeverywhered`의 `$DIR`/`$STATE_DIR` 처리를 수정합니다. |
| `#1028` (`fix/usb-enable-ssh-1028`) | `S49extended-config`에서 `enable-ssh.txt` 및 `enable-ssh.txt.txt` USB 트리거 지원 | `S50dropbear` 시작 전에 `[remote_access] ssh = true`을 다시 활성화합니다. 복구 동작은 [펌웨어 설정](firmware_config.md)과 [SSH 접속](ssh_access.md)에 설명되어 있습니다. |
| `#986` (`fix/spoollink-direct-assign-986`) | `POST /server/spoollink/assign`(`server.spoollink.assign`) 및 Klipper `status: "clear"` 추가 | 필라멘트 관리자에서 G-code 대기열을 우회하며 `-32601`에서만 `SET_SPOOL_ID`으로 대체합니다. 지울 때는 `FLOW_RESET_K`을 실행하지 않습니다. |

`wave-4`에서 해결했습니다. 이제 SpoolLink는 Spoolman의 `variant` 필드에서 특수값 `-`와 `none`을 명시적으로 비어 있는 세부 유형으로 처리합니다. 양식에서 `variant`을 비워 두거나 `'""'`로 두면 Snapmaker의 기본 `Basic` 처리를 유지합니다.

## 4차 보강, 수정 사항 및 펌웨어 설정 옵션 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **펌웨어 설정**: `extended-config.py`은 형식 변동을 허용하는 파서, 파일 잠금, 원자적 쓰기를 사용합니다. 웹 백엔드에 동일 출처 CSRF 검사, 한 번에 한 작업만 실행(`409`), 출력 중 작업 제한, 선택 입력, `.tar.gz` 형식의 설정 백업 및 복구를 추가했습니다. 작업은 독립 cgroup에서 실행되어 클라이언트 연결이 끊겨도 계속됩니다. `S49extended-config`는 읽기 전용 USB 드라이브 때문에 재부팅을 반복하지 않으며, `gd32h757` 시 v1 조정 파일을 제거합니다.
- **실행 환경 및 진단**: `fake-service`은 지수 백오프로 서비스를 재시작하고 60초 동안 안정적으로 실행되면 대기 시간을 초기화합니다. VPN, 클라우드, 원격 화면, Prometheus 내보내기 서비스를 감시합니다. 민감한 정보를 가린 `extended-diag` tarball과 메모리 및 cgroup 상태 패널을 추가했습니다. `extended-pkg`은 원자적으로 처리하고 다운로드 시간 제한을 적용합니다. 심볼릭 링크로 된 SSH 키 저장소는 거부합니다.
- **Moonraker, OTA 및 카메라**: `notify_klippy_ready` / `_klippy_started` 간 경쟁 상태와 하위 폴더의 썸네일 조회(`extended-afc` 포함)를 수정했습니다. `fork-firmware-upgrade.py`(SHA-256 검증을 적용한 GitHub Releases)와 내장 카메라 스트림 모드 및 카메라 제어 링크를 추가했습니다.
- **SpoolLink 및 RFID**: 색상을 최대 5개로 제한하고 태그의 `SKU`을 전달합니다. 채널별 위치 미러링을 순차 처리하고 재연결 시 다시 적용합니다. Moonraker 시작을 차단하지 않습니다. 중복 UID 방지(`#694`), 그라데이션 및 알파 값이 있는 색상(`#818`), 스풀 ID 누락 진단(`#1003`), `variant` 특수값(`#897`), `CARD_UID` 유지(`#847`)를 추가했습니다. OpenRFID PR `#45`의 Unix 소켓 내보내기 기능을 포함합니다. 필라멘트 관리자는 G-code 인자를 정제하고 탭이 숨겨지면 폴링을 중지합니다.
- **Klipper 안전**: 개체별 출력 시 안전 일시 중지를 설정할 수 있습니다. 오류가 격리된 수명 주기 훅(`print_hooks.py`)을 추가하고 `TURN_OFF_HEATERS` 이후 `_CANCEL_PRINT_`를 실행하며 `tmc_autotune.cfg`에서 사용하지 않는 TMC 드라이버 설정을 제거했습니다.
- **CI 및 빌드**: 변경 로그의 태그 일치, 롤링 릴리스 노트, 캐시 키를 수정했습니다. 커밋 SHA를 기준으로 PR 댓글 대상을 식별하고 풀 리퀘스트에서 단위 테스트를 추가 실행합니다. `AFC-Klipper-Add-On` 버전을 고정하고 `scripts/check_patches.sh` 및 `upstream_sync_check.yaml`을 추가했습니다.

### 새 펌웨어 설정 페이지와 옵션 {#new-firmware-config-pages-and-toggles}

| 섹션 | 키 / ID | 설정 항목 | 기본값 |
|---|---|---|---|
| 웹 | `protect_active_print` | 진행 중인 출력 보호(`true` / `false`) | `true` |
| 웹 | `config_restore` | 확장 설정 복원(`true` / `false`) | `true` |
| 복구(작업) | `export-extended-config` | 확장 설정 백업 내보내기(`tarfile`) | — |
| 카메라 | `camera-internal-stream-mode` | 내장 카메라 스트림 모드(`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| 카메라(링크) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| 서비스(작업) | `restart-cameras` | 카메라 스트림 재시작 | — |
| 연동 | `fork-firmware-upgrade` | 포크 펌웨어 업데이트(GitHub)(`none` / `stable` / `rolling`) | `none` |
| 업그레이드(작업) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | GitHub 릴리스 업데이트 확인 및 설치 | — |
| 연동 | `spoolman_mirror_location` | Spoolman 위치 미러링(표시됨, `PRINTER_NAME` 선택 가능) | `disabled` |
| 연동 | `spoolman_duplicate_uid_guard` | 중복 UID 방지(`#694`) | `true` |
| 연동 | `spoolman_extended_colors` | 확장 색상 메타데이터(`#818`) | `true` |
| 연동 | `spoolman_drop_logging` | 스풀 ID 누락 진단(`#1003`) | `false` |
| Snapmaker 구성 요소 | `openrfid_transport` | OpenRFID의 Moonraker 전송 방식(`socket` / `http`) | `socket` |
| 출력 환경 설정 | `pbo_safe_pause` | 개체별 출력 시 안전 일시 중지(`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| 조정 | `klipper_hooks` | Klipper 수명 주기 훅(`enabled` / `disabled`) | `enabled` |
| 조정 | `wlan_powersave_disable` | Wi-Fi 절전 비활성화(`true` / `false`) | `true` |
| 모니터링 및 디버깅 | `service_supervisor` | 서비스 자동 재시작 감시 프로세스(`true` / `false`) | `true` |
| 모니터링 및 디버깅 | `memory_status` | 확장 메모리 상태 패널(`true` / `false`) | `true` |
| 상태 | `memory` | 메모리 및 cgroup 패널(`ext/*`, `oom_kill`, `memory.peak`) | — |
| 문제 해결(작업) | `collect-extended-diag` | 확장 진단 정보 수집(민감한 정보를 가린 tarball) | — |

## 7차 `u1control` 계약, 화면에 의존하지 않는 AI, 모듈형 API {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

요청 및 응답 스키마와 Klipper 상태 객체는 [ForgeU1 API와 계약](u1_apis.md)을 참고하세요. 7차 추가 사항은 모두 `04-modular-updates` 경로(`U1_layer_*.tar.gz`) 안에 있습니다.

- **계약**: nginx `auth_request`에서 `X-Api-Key`, JWT, 쿠키 또는 일회용 토큰을 사용합니다. Klipper를 재시작하거나 프린터를 재부팅하는 모든 설정과 작업에는 `block_while_printing: true`을 적용합니다. 공기청정기 배기 상태, SpoolLink 상태, `GET /firmware-config/api/capabilities`도 포함합니다.
- **API**: NTAG213 읽기 전용 조회를 포함한 RFID, 출력 스케줄러, 보정 요약 및 결과물, 상태 텔레메트리, 카메라 제어, 출력 전 점검을 지원합니다.
- **Klipper 객체 및 조정**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats`와 활성화가 필요한 `phase_stepping_unlocked` 및 `adaptive_pa_coil`을 포함합니다.
- **AI 결함 감지**: 두 화면(`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`)에서 모두 작동합니다.

## Snapmaker `u1-klipper`과 `u1-moonraker`에서 백포트한 수정 사항 {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| 업스트림 PR | 패치 | 요약 |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | `max(1.0, duty + 0.05)`을 `min(1.0, duty + 0.05)`로 바꿉니다. 3단계 로드 재시도에서 `1.0`–`1.20`로 갑자기 올리던 값을 `0.85`에서 `1.0`까지 점진적으로 올립니다. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | 다른 속도 필드가 거부되어도 G-code 파일에서 검증한 노즐 온도를 `FLOW_CALIBRATE`에 유지합니다. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | `self.kin`에 정의된 `max_z_velocity`과 `max_z_accel`를 `toolhead` 상태에 표시합니다. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | 건너뛴 개체를 벗어난 뒤 처음 XY 이동을 하기 전에 Z축을 올립니다(`#24` 위에 적용). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | 필라멘트 소진으로 일시 중지된 동안 같은 필라멘트를 다시 넣으면 측정한 유량 계수를 유지합니다. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | `result.get("print_stats", {})`을 `dict(...)`로 복사해 WebSocket 클라이언트가 연결되어 있지 않아도 일시 중지 및 취소 이벤트가 발생하도록 합니다. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | 누락된 `BaseSlicer` U1 파서 스텁 5개를 추가해 Cura 등 Orca 이외의 슬라이서가 `AttributeError`를 일으키지 않도록 합니다. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Moonraker CORS 응답의 `Access-Control-Allow-Headers`에 `X-Request-Id`을 추가합니다. |

Snapmaker 업스트림에서 제외한 변경은 `u1-fluidd`(`1.36.2`, ForgeU1의 `v1.39.0`보다 이전 버전), `u1-moonraker#12`(`extended-afc`와 충돌하며 `01_fix_unescaped_quotes.patch`에서 이미 따옴표를 제거), `u1-moonraker#11`(순정 `2.2.0`에 포함), `u1-klipper#19` 및 `u1-moonraker#16`(검토 전용 표시), `u1-klipper#26`(파일 198개를 바꾸는 대규모 PR), `u1-klipper#16`(검증되지 않은 XY 재홈 후 주차 재시도)입니다.

필라멘트 관리자의 정적 페이지에는 nginx `auth_request`을 적용하지 않습니다. 페이지를 로드할 때 Bearer 토큰을 보내지 않으므로 `force_logins`과 함께 `401`가 반환되기 때문입니다. 데이터는 계속 인증된 Moonraker WebSocket을 통해 전송합니다.

## 5차 애플리케이션 업데이트와 릴리스 준비 {#wave-5-application-updates-and-release-readiness}

| 구성 요소 | 이전 버전 | 업데이트 버전 | 비고 |
|---|---|---|---|
| Fluidd(`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh`에서 루트 전용 탐색의 새 `allowlist`을 허용합니다. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | 커밋 `ce7017c`의 핫픽스 프리릴리스입니다. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | `go.mod`에 `go 1.25`이 필요하므로 `GOTOOLCHAIN=auto`을 설정합니다. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | `v1.0.3` 및 `v1.0.4`과 호환됩니다. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | 문서만 변경한 PR `#992`입니다. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml)은 시맨틱 버전 태그를 푸시하거나 수동으로 실행할 때 동작합니다. `extended`, `extended-afc`, `extended-multiace`를 빌드하고 모듈 레이어와 앱 매니페스트를 첨부하며, [CHANGELOG.md](../CHANGELOG.md)를 바탕으로 체크섬을 포함한 릴리스 노트를 작성합니다.
- `extended-config.py`은 잠금 파일 이름을 점으로 시작하게 해 Fluidd에서 숨깁니다.
- `extended-diag`은 `auth` 키와 URL에 포함된 인증 정보도 가립니다.
- `S99cloud`은 OctoEverywhere cgroup이 10초 안에 종료되지 않으면 강제 종료합니다.
- `01-check-ssh-config.patch`은 심볼릭 링크로 된 `.ssh` 디렉터리를 거부합니다.

다음 문제도 해결했습니다. `#981`(펌웨어 설정의 메모리 부족: 읽기 풀, `64M` cgroup 한도 및 `fake-service`), `#883`(`02-subscription-cache-exclusions.patch`), `#835`(`#999` 세부 유형 코드), `#792`(**RFID 리더 전원(슬롯 3 및 4)** 옵션).

## 6차 업스트림 변경 반영, 수정 사항 및 펌웨어 설정 옵션 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **빌드 및 문서**: OpenSSL 3을 사용해 `rsync 3.2.7`을 소스에서 빌드합니다(`#970`, `#632`). 셔뱅, 줄바꿈, 빌드 환경 검사와 원자적 다운로드 캐싱(`#801`)을 추가했습니다. AllMyPrinters(`#1011`), 복구 파일(`#926`), Wi-Fi 호환성(`#877`)을 문서화했습니다.
- **Klipper**: 압출기별 압력 보정 잠금(`#745`), 유량 보정 및 출력 작업의 백분율 선 너비(`#824`), 공기청정기 시작 시간 제한(`#989`), 배기 팬 수동 잠금 및 최저 속도(`#851`, `#895`), Panda Breath 냉각 대기 옵션(`#708`, `#552`)과 `#842`, `#766`, `#735`, `#913`의 조정을 포함합니다. `14_resonance_tester_debug_shapers.patch`는 `TEST_RESONANCES` `TypeError`을 수정합니다. 스마트 유량 보정(`#906`, `#556`)을 개편하고 `multiACE`과 `[save_variables]`을 공유하도록 했습니다.
- **Moonraker, 인증 및 카메라**: `#824` 메타데이터와 mDNS 호스트 이름 별칭(`#975`)을 지원합니다. Desterly의 `sudo` 호환 계층(`#783`)을 통해 Fluidd에서 호스트를 재부팅하거나 종료할 수 있으며 출력 중에는 `409`로 거부합니다. OctoEverywhere는 웹 인증과 함께 작동합니다(`#752`). 카메라 스트림에 로그인을 요구할 수 있습니다(`#653`). `:8554` 및 `:8555`의 RTSP는 계속 열려 있습니다.
- **SpoolLink 및 RFID**: `extended-afc`의 `SET_SPOOL_ID` 충돌을 수정하고 소재와 제조사 이름의 공백을 정리합니다(`#617`). Spoolman에서 캐시된 카드를 갱신하고(`#902`), 태그의 세부 유형을 유지하고(`#366`), Fluidd에서 선택한 스풀을 할당할 수 있습니다(`#617`). `SPOOLMAN_CORS_ORIGIN`을 문서화했습니다(`#703`). OpenRFID는 OpenSpool 그라데이션 색상(`#818`), Bambu 서포트 소재(`#762`), 태그가 없는 스풀을 지우는 옵션(`#999`)을 지원합니다. 선택적으로 사용할 수 있는 기록기는 OpenSpool NTAG215 및 NTAG216 태그를 처리합니다(`#1030`).
- **시스템**: 장치 호스트 이름(`#979`), 최신 MCU의 플래싱 건너뛰기(`#1024`), Headscale과 같은 사용자 지정 Tailscale 제어 서버(`#517`), USB에 기록하는 SSH 진단 로그(`#1031`)를 지원합니다.
- **터치스크린 언어**: 폴란드어, 이탈리아어, 유럽 포르투갈어(`#1007`, `#917`)를 추가했습니다. 순정 `gui` 바이너리는 그대로 사용합니다.

### 6차 신규 펌웨어 설정 {#new-wave-6-firmware-config-settings}

| 섹션 | 키 / ID | 설정 항목 | 기본값 |
|---|---|---|---|
| 웹 | `host_power_actions` | Fluidd에서 호스트 재부팅 및 종료(`true` / `false`) | `true` |
| 원격 접속 | `protect_cameras` | 카메라 스트림 보호(`true` / `false`) | `false` |
| 원격 접속 | `vpn_login_server` | Tailscale 제어 서버 URL(선택 사항, `LOGIN_SERVER`) | — |
| 네트워크 | `hostname_mode` / `hostname` | 호스트 이름(`stock` / `auto` / `override`) | `stock` |
| 네트워크 | `mdns_hostname_alias` | mDNS 호스트 이름 별칭(`true` / `false`) | `true` |
| 필라멘트 감지 | `rfid_tag_writer` | RFID 태그 기록기(`true` / `false`) | `false` |
| 필라멘트 감지 | `rfid_clear_stale` | 태그가 없을 때 스풀 지우기(`true` / `false`) | `false` |
| Snapmaker 구성 요소 | `gui_language` | 터치스크린 언어(`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| 연동 | `skip_current_mcu_flash` | 최신 MCU의 플래싱 건너뛰기(`true` / `false`) | `false` |
| 연동 | `spoolman_cache_reconcile` | Spoolman 카드 캐시 정리(`true` / `false`) | `true` |
| 연동 | `spoolman_keep_tag_subtype` | 태그 세부 유형 유지(`true` / `false`) | `true` |
| 연동 | `spoolman_fluidd_assign` | Fluidd에서 선택한 스풀 할당(`true` / `false`) | `false` |
| 연동 | `panda_wait_cooldown` | Panda Breath 냉각 대기(`enabled` / `disabled`) | `enabled` |
| 출력 환경 설정 | `smart_flow_calibration` | 스마트 유량 보정(`disabled` / `enabled`) | `disabled` |
| 출력 환경 설정 | `exhaust_manual_lock` | 배기 팬 수동 잠금(`disabled` / `enabled`) | `disabled` |
| 출력 환경 설정 | `exhaust_min_speed` | 배기 팬 최저 속도(`0` / `10` / `20` / `30`) | `0` |
| 조정 | `host_temperature_sensor` | 메인보드 온도 센서(`disabled` / `enabled`) | `disabled` |
| 조정 | `z_accel` | Z축 가속도(`stock` / `300` / `200` / `100`) | `stock` |
| 조정 | `idle_timeout` | 유휴 시간 제한(`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| 조정 | `gcode_arcs` | 원호 해상도(`stock` / `fine`) | `stock` |
| 조정 | `shaper_graphs` | 입력 셰이퍼 그래프(`disabled` / `enabled`) | `disabled` |

### 6.1차 개선 및 순정 `2.2.0.262` 검증 {#wave-61-polish-and-stock-220262-verification}

- **전원 작업 제한(`08-guard-power-during-print.patch`)**: `systemUpgrade.sh` 또는 `rk_ota`이 실행 중이면 `/machine/reboot`와 `/machine/shutdown`이 `409`를 반환합니다. Klipper에 연결할 수 없거나 `protect_active_print`이 꺼져 있어도 적용됩니다.
- **mDNS 별칭(`07-mdns-hostname-alias.patch`)**: `stock` 호스트 이름 모드에서는 여러 프린터의 이름이 충돌하지 않도록 `U1.local`를 등록하지 않습니다. 다른 모드에서는 순정 `U1`가 시스템 호스트 이름으로 확인됩니다. 사용자 지정 `mdns_hostname` 값은 항상 등록합니다.
- **스마트 유량 보정(`15_flow_calibrator_end_result.patch`)**: 대상 압출기에 `current_k`가 있을 때만 보정을 건너뛰며 적용한 값을 기록합니다.
- **NDEF 파싱(`12-add-ntag-raw-tag-access.patch`)**: `[components] rfid_tag_writer`를 켰을 때만 엄격하게 검사합니다. 꺼진 상태에서는 기존 태그와 복제 태그를 계속 읽을 수 있습니다.
- **순정 `2.2.0.262` rootfs로 검증(Docker, 프린터 미사용)**: 호스트 이름 파일, `matplotlib 3.8.2`, `systemUpgrade.sh`, 카메라 경로 네 곳을 모두 보호한 `nginx -t`, 순정 로더에서의 `rsync 3.2.7` 빌드, `printer.cfg` 및 `printer_v2.cfg` 양쪽의 `41-feature-generic-purifier` 패치를 확인했습니다.

## 업스트림 동기화(`5f58921a`) 및 번들 앱 업데이트 {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop` 병합(`5f58921a`)**: `Update HelixScreen to v1.1.4 (#1035)`을 포함합니다.
- **HelixScreen `1.1.6`**(`1.1.5` 이후): U1 필라멘트 소진 처리, 홈 화면 툴 전환, 오래 걸리는 베드 메시, 재연결 재시도 관련 수정 사항을 포함합니다.
- **`prometheus-klipper-exporter` `v0.18.0`**(`61658f12`): 상단 커버 측정 지표를 위한 선택 모듈 `snapmaker_purifier`을 추가합니다.
- **Mainsail `v2.20.0`(`#1039`)**: `1f26f66b`을 체리픽했습니다.
- **DragonBreath `v1.1.22`**: 순정 NTC 온도 곡선을 복원해 약 2°C의 오차를 보정합니다. 샘플 3개의 중앙값을 사용해 단발성 PTC ADC 스파이크를 걸러냅니다.
- **RFID 태그 기록기 보고(`#1030`)**: `01f49801`을 체리픽했습니다. `FILAMENT_TAG_PEEK`은 태그가 없거나 읽기 오류가 발생하면 U1 화면에 예외를 띄우는 대신 콘솔에 기록합니다. `FILAMENT_TAG_WRITE`는 태그 확인을 최대 `30 s`까지 기다립니다.
- **NTAG213 읽기 지원(`#1033`)**: 태그가 NTAG215나 NTAG216으로 식별되지 않으면 `13-read-ntag213.patch`는 페이지 45에서 읽기를 멈춥니다. [RFID 지원](design/rfid.md)을 참고하세요.
- **태그가 없을 때 SpoolLink에서 지우기(`#1034`)**: **태그가 없을 때 스풀 지우기**(`[spoolman] clear_missing_card`, 기본값 `true`).
- **플래시 복구 문서(`#1037`)**: `37437566`를 [설치 가이드](install.md)에 체리픽했습니다.
- **SSH 호스트 키(`30-feature-ssh`)**: 심볼릭 링크로 된 Ed25519 호스트 키를 거부하고 `root:root` 및 `0600`을 적용합니다.
- **포크 전용 펌웨어 업데이트**: 빌드와 부팅 훅에서 업스트림 미러를 거부합니다. `fork_upgrade`의 기본값은 `auto`입니다. [펌웨어 업그레이드](firmware_upgrade.md)를 참고하세요.
- **분할 모듈형 펌웨어 업데이트(`04-modular-updates`)**: 정확히 일치하는 `BASE_VERSION`에 레이어를 읽기 전용으로 마운트합니다. 데이터 전용 앱 재정의, 확인 없이 2회 부팅한 경우 롤백, USB 복구 후 정리를 지원합니다. [분할 모듈형 펌웨어 업데이트](modular_updates.md)를 참고하세요.

## Snapmaker U1 Studio UI, 오프라인 도움말, Fluidd 및 Mainsail 테마 {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [펌웨어 설정](firmware_config.md)을 새로 디자인했습니다. U1 Studio 다크 및 라이트 색상, 반응형 탐색 메뉴, 명령 팔레트(`/` 또는 `Ctrl+K`/`⌘K`), 시스템·네트워크·eMMC 마모·메모리 정보 카드, 변경 항목 및 범주 필터, `T0–T3` RFID 홀더 교체 도식, 타이머와 실시간 로그를 보여 주는 실행 패널이 포함됩니다.
- 오프라인 문서를 추가했습니다. `scripts/build_docs_bundle.py`은 사용 가이드와 전체 색인을 `docs-bundle.json`에, 필요할 때 불러오는 개발 및 설계 문서를 `docs-reference.json`에 묶습니다. DOM만 사용해 XSS를 방지하는 Markdown 렌더러가 **도움말 및 문서** 화면과 상황에 맞는 도움말 패널에 문서를 표시합니다.
- Fluidd와 Mainsail에 U1 Studio 테마를 추가했습니다(`[web] theme`: `u1-dark`, `u1-light` 또는 `stock`, 기본값 `u1-dark`). 비상 정지는 대비가 높은 진홍색을 유지합니다. 사용자가 지정한 `.theme/` 및 `.fluidd-theme/` 재정의는 계속 적용되며 두 앱 모두 4개 툴헤드가 그려진 `u1.svg` 로고를 사용합니다.

## 알려진 `2.2.0` 업스트림 문제 {#known-220-upstream-issues}

- **HelixScreen 연결 끊김(`#1012`, `#1021`)**: 처리 중인 업스트림 이슈에 따르면 HelixScreen에서 연결이 끊기거나(`disconnected`), `2.2.0` 롤링 빌드에서 연결과 갱신에 실패하는 경우가 있습니다(`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). 4차 변경에서는 `12-patch-moonraker`에 `03-fix-klippy-ready-state.patch`을 추가해 준비 완료 알림 중 `startup`이 노출되던 `notify_klippy_ready` / `_klippy_started` 경쟁 상태를 수정했습니다. `gui: helixscreen`을 활성화하기 전에 실제 프린터에서 HelixScreen을 확인하세요.
- **간헐적 네트워크 끊김(`#973` 보고)**: 여러 사용자가 `2.2.0.262` 빌드에서 2~3분 간격의 Wi-Fi 또는 네트워크 끊김과 `3000 ms`를 초과하는 핑 지연을 보고했습니다. 정상 연결을 보고한 사용자도 있습니다. 장시간 출력 전에 대상 프린터에서 연결 안정성을 확인하세요.
- **TMC 조정과 모터 진동 보정(미검증)**: `32-feature-klipper-tweaks`(`tmc_autotune.cfg` 및 `tmc_current.cfg`)은 TMC가 장착된 메인보드에서 TMC2240/TMC2209 드라이버 매개변수를 재정의합니다. `gd32h757` 메인보드에서는 옵션을 숨깁니다([Klipper 조정](tweaks.md)과 [프린터 버전](design/printer_versions.md) 참고). 이 재정의와 `2.2.0` 모터 진동 보정의 상호 작용은 하드웨어에서 검증되지 않았습니다.
- **`[camera] internal: paxx12`에서 필라멘트 뭉침 감지(미검증)**: `[camera] internal`가 `paxx12`이면 `60-app-camera`가 `lmd`을 `libv4l2-imposter.so`으로 실행합니다(`/tmp/capture-mipi-raw.sock` 및 `/dev/video11`을 통한 `1920x1080` NV12). 순정 `2.2.0`의 뭉침 감지는 `paxx12` 카메라 대체 서비스에서 검증되지 않았습니다.

## 프린터 안전 검증 체크리스트 {#printer-safety-verification-checklist}

포크 빌드를 일상적으로 사용하기 전에 테스트용 프린터에서 다음 항목을 확인하세요.

### 1.2.0에서 확인할 항목 {#pending-120-checks}

- SSH 키 이전과 재부팅 후 로그인을 확인하세요. `1.1.0`은 이전 위치에서 키를 찾으므로 해당 버전으로 되돌리기 전에 다른 로그인 방법을 준비하세요.
- 내부 카메라의 프레임 속도를 측정하세요. Wi-Fi 설정을 저장한 후 `root`만 `/oem/.hook-tmp`에 접근할 수 있는지, 재부팅 후 Wi-Fi에 다시 연결되는지 확인하세요.

### 1.1.0에서 확인할 항목 {#pending-110-checks}

이 확인 작업에는 작업자의 승인과 실제 프린터가 필요합니다. 로컬 테스트와 에뮬레이션으로는 확인할 수 없습니다.

- Moonraker가 실행 중일 때와 중지된 상태에서 Fluidd 로그인, 보호된 카메라, 원격 화면, 펌웨어 설정을 확인하세요. HTTPS 복구와 클라이언트 인증을 확인하세요.
- 이전 Base 위에 모듈형 업데이트를 설치하세요. 업데이트 확인, 부팅 실패 시 롤백, USB 복구, Wi-Fi 재연결, USB 장치 권한을 확인하세요.
- 전환 실패 후 툴 교체 시간을 비교하세요. 프라이밍, 정밀 Z 홈 복귀 온도, 닦기, 퍼지, 스마트 유량 보정, 완료 및 취소 후 팬 상태 복원을 확인하세요.
- 지원되는 보드의 드라이버 냉각, 수동 카메라 노출, 노즐 뭉침 감지, 터치스크린 언어, HelixScreen 재연결을 확인하세요.
- Syncthing 전송 중 유휴 상태와 출력 중의 최대 메모리 사용량을 기록하세요. AI에 질문 기능을 켰을 때와 껐을 때 프린터 메모리를 비교하세요. 브라우저 메모리는 별도로 측정하세요.

### MCU 플래싱 {#mcu-flashing}

- 대상 프로필(`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` 및 사용하는 모든 모드 프로필)이 패치의 문맥을 완화하거나 적용을 거부하는 일 없이 빌드되는지 확인하세요.
- 복구에 쓸 수 있도록 정상 동작이 확인된 순정 또는 이전 `.bin` 이미지를 FAT32 USB 드라이브에 보관하세요.
- USB 로컬 업데이트 후 `mcu0`과 연결된 모든 툴헤드 MCU(`head0`–`head3`)가 예상 버전을 보고하고, 부팅 중 `check-restore` 오류 없이 Klipper가 `ready`에 도달하는지 확인하세요.

### 동작 {#motion}

- `G28` 홈 복귀와 툴헤드 네 개의 도킹 및 도킹 해제를 확인하세요. 주차 감지 오류가 잘못 발생하는지 살피세요(`#938`).
- 건너뛴 개체를 대상으로 일시 중지 및 재개를 테스트하세요(`#869`). 개체별 출력에서는 높이가 큰 개체를 이미 출력한 상태에서 일시 중지 및 재개 시 간섭이 없는지 확인하세요(`#763`).
- TMC 메인보드에서 `tmc_autotune.cfg` 또는 `tmc_current.cfg`를 켜는 경우 짧은 출력을 수행해 `2.2.0` 진동 보정 사용 시 스텝 누락, 레이어 밀림, 비정상적인 모터 소음이나 발열이 있는지 확인하세요. `gd32h757` 메인보드가 TMC 설정을 로드하지 않는지 확인하세요.

### 온도 및 팬 {#thermal-and-fans}

- 베드와 핫엔드의 온도가 실온과 설정 온도에서 정확히 표시되는지 확인하세요. `Heated Bed Type`(`Stock` 또는 `R3men Graphite Bed`)이 장착된 하드웨어와 일치하는지 확인하세요.
- 툴 교체 전후의 출력물 냉각 팬 속도 전환과 `M106`/`M107` 타이밍을 확인하세요(`#787`).
- Klipper 재시작 전후에 `[fan_generic exhaust_fan]` 및 `[fan_generic circulation_fan]`(`#963`)와 상단 커버 장착 감지를 확인하세요(`#989`).

### 출력 시작 조건 {#print-start-gating}

- 하위 디렉터리에 G-code 파일을 올리세요. 슬라이서 필라멘트 메타데이터에 따옴표가 들어간 파일과 UFP 썸네일이 있는 파일을 포함하세요. 썸네일과 출력 시작 매개변수가 올바르게 해석되는지 확인하세요(`#750`, `#960`, `#971`).
- 서로 다른 노즐을 혼용할 때의 검사(`#929`)와 `0.2 mm`의 PCTG 허용 여부(`#930`)가 예상 툴 매핑과 일치하는지 확인하세요.
- `afc-lite`과 전체 `afc` 모드를 동시에 켤 수 없는지 확인하세요(`#962`). [Klipper 출력 훅](klipper_hooks.md)이 `PRINT_START`, `PRINT_END`, `CANCEL_PRINT`에서 실행되는지 확인하세요.

### SSH 접속 차단 방지 {#ssh-lockout}

- `pubkey_only` 모드(`#937`)로 전환하기 전에 기존 root SSH 로그인이 작동하고 공개 키가 영구 저장되는지 확인하세요.
- 기존 root 세션을 닫기 전에 새 터미널 세션에서 키 기반 로그인을 테스트하세요.
- `Reset Extended to Defaults`이 필요할 때를 대비해 [펌웨어 설정](firmware_config.md)에 HTTP로 계속 접속할 수 있는지 확인하세요.

### 화면 {#display}

- 순정 터치스크린을 여러 번 절전 상태로 전환했다 깨워 보세요. DRM/IOMMU 오류로 화면이 검게 남지 않고 실제 LCD가 복구되는지 확인하세요(`#896`).
- 실제 백라이트가 켜져 있을 때와 꺼져 있을 때 [원격 화면 접속](remote_screen.md)(`/screen/stream`, `#827`)에서 프레임이 표시되고 갱신되는지 확인하세요.
- HelixScreen을 테스트한다면 재시작 및 유휴 상태 전후의 Moonraker 및 Klipper 연결 상태를 확인하세요(`#1012`, `#1021`). `lmd`이 시작되도록 `[camera] internal`을 `paxx12` 또는 `snapmaker`로 유지하세요.

### 필라멘트 식별 {#filament-identity}

- 부팅과 Klipper 재시작 후 피더 슬롯 네 곳에서 순정 Snapmaker 태그와 OpenRFID 태그를 감지하는지 확인하세요(`#1025`). 실제 홀더 순서와 교체 동작도 확인하세요(`#942`).
- Snapmaker 세부 유형 디코딩을 확인하세요(`#999` 코드 9–18, `Gradient` = 19, 알 수 없는 세부 유형은 `Basic`으로 처리).
- Spoolman을 사용한다면 카드 캐시가 14일 뒤 만료되는지(`#1013`), Spoolman을 재시작한 뒤 복구되는지(`#748`), 장착한 스풀의 위치가 미러링되는지(`#987`) 확인하세요.
