---
title: "multiACE로 Anycubic ACE 사용"
---

# multiACE로 Anycubic ACE 사용 {#anycubic-ace-via-multiace}

이 실험 통합은 ForgeU1 `extended-multiace` 프로필에 포함됩니다(ForgeU1 릴리스 및 `rolling` 빌드 모두 해당). multiACE 제공 패키지는 펌웨어 설정에서 선택할 때만 다운로드하며 펌웨어 이미지에는 포함하지 않습니다.

이 통합은 [Decay (@decay71)](https://github.com/decay71)가 시작하고 기여자들과 개발한 업스트림 Anycubic ACE 구현인 [multiACE](https://github.com/decay71/multiACE)를 패키징합니다. 최초 U1 패키징은 `@paxx12`이 만들었으며, 업스트림 ACE 구현은 multiACE 작성자들의 작업입니다.

이 통합은 `extended-multiace` 이미지에서 하드웨어를 검증할 수 있도록 공개된 multiACE 릴리스를 지정합니다. 초기 프린터 테스트에서는 직렬 장치 권한 문제를 수정한 뒤 ACE 2 Pro가 준비 상태에 도달하는 것을 확인했습니다. 필라멘트 작업 및 재연결 동작은 아직 테스트 중입니다. 제공 패키지 버전은 정식 릴리스이지만 이 통합은 여전히 실험 기능입니다.

multiACE는 ForgeU1의 다른 선택적 타사 앱과 비슷하게 작동합니다. 제공 패키지 릴리스 버전을 펌웨어 소스에 고정하고 필요할 때 다운로드하여 SHA256 체크섬으로 확인합니다.

## 활성화 {#enable-it}

1. [ForgeU1 릴리스](https://github.com/bloodf/ForgeU1/releases)에서 `extended-multiace` 이미지를 설치하세요.
2. **펌웨어 설정**에서 **통합**을 여세요.
3. **multiACE 통합**을 **활성화**로 설정하세요.
4. 작업을 확인하고 프린터가 재부팅될 때까지 기다리세요.

ForgeU1의 `stable` 및 `rolling` 채널에는 각각 대응하는 `extended-multiace` 이미지가 있습니다.

이 옵션을 켜기 전에 별도로 설치하거나 수동으로 실행한 multiACE를 제거하세요. 두 인스턴스가 동시에 작동하면 같은 Klipper 모듈 또는 웹 포트를 사용하려 할 수 있습니다.

ACE 2 Pro에서 테스트한 어댑터(USB ID `1a86:7523`)의 경우 `/home/lava/printer_data/config/extended/ace.cfg`에 있는 기존 `[ace]` 섹션에 `v2_extra_usb_ids: 1a86:7523`를 추가하세요. 기본 설정은 모든 범용 직렬 어댑터를 ACE로 인식하지 않도록 되어 있습니다. ForgeU1은 이 USB ID에 대해 영구 udev 규칙을 설치하므로 부팅 후나 USB를 다시 연결한 뒤 `lava` 계정이 직렬 장치를 열 수 있습니다. 같은 규칙이 데이지 체인용 4포트 CH9104 어댑터(USB ID `1a86:55d5`)에도 적용됩니다. 이 변경 사항을 플래시한 후 동작을 확인하세요. 테스트 프린터에서는 이전에 ACE가 준비 상태가 되려면 권한을 한 번 수동으로 바로잡아야 했습니다.

multiACE를 켤 때 ForgeU1은 설치된 패키지가 펌웨어에서 검토한 고정 버전과 다른지 확인하고 필요하면 업그레이드합니다. multiACE가 이미 켜져 있다면 **지정된 multiACE 패키지 업그레이드** 빠른 작업을 실행하세요. 같은 업그레이드를 진행한 뒤 재부팅합니다.

처음 설치할 때는 제공 패키지의 버전 제약이 있는 웹 의존성도 버전이 지정된 MultiACE 패키지에 설치합니다. 이후 시작보다 오래 걸릴 수 있으며 프린터에서 패키지와 의존성을 다운로드할 수 있어야 합니다. 웹 의존성은 펌웨어의 디버그 변경 사항 유지 모드를 켜지 않아도 재부팅 후에 유지됩니다.

## ForgeU1이 관리하는 부분 {#what-forgeu1-manages}

펌웨어가 통합 부분을 관리하고, 제공 패키지가 ACE 동작을 관리합니다.

- 제공 패키지의 정확한 릴리스 URL 및 SHA256 체크섬은
  펌웨어 패키지 정의에 고정됩니다.
- 릴리스는 `/oem/apps/multiace/` 아래에 설치되며 `latest` 링크가 생성됩니다.
- 제공 패키지의 Klipper 모듈은
  `components ace: multiace`을 선택했을 때만 순정 경로 위에 읽기 전용으로 마운트됩니다.
- 순정 파일은 덮어쓰지 않습니다. 구성 요소를 끄면 마운트를
  제거하고 다음 Klipper 시작 시 순정 경로를 복원합니다.
- 영구 설정은 다음 경로에 보관됩니다.
  `/home/lava/printer_data/config/extended/multiace/`.
- 관리형 통합을 켰을 때만 제공 패키지 설정이 확장 Klipper의
  일반 include 디렉터리에 연결됩니다.
- 웹 화면은 인증된 Fluidd 또는 Mainsail 출처에서
  `/multiace/` 경로로 제공하며, 백엔드는 로컬 호스트에서만 연결을 받습니다.
- 관리형 제공 패키지에서는 독립 설치, 제거,
  자체 업데이트, 파일 복사를 통한 모드 전환이 비활성화됩니다. multiACE의 헤드별 런타임 모드는 계속 바꿀 수 있습니다. ForgeU1이 검토된 고정 버전과 체크섬을 기준으로 패키지 업그레이드를 관리합니다.
- ForgeU1은 이전 테스트 아카이브가 영구 설정에 남긴 오래된 업데이트 래퍼 매크로를
  반복 실행해도 안전하게 정리합니다. 예전 업데이트 비활성화 환경 플래그는 전달하지 않습니다. 관리형 제공 패키지는 이러한 래퍼 없이 배포되며 자체적으로 관리형 모드를 강제합니다.

통합은 영구 상태 디렉터리에서 플랫폼에 관계없이 사용할 수 있는 `.multiace-managed` 표시 파일을 사용합니다. Decay의 관리형 패키지 PR에서 다음 제공 패키지 규약을 정의합니다.

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR`(`printer.cfg`가 들어 있는 디렉터리이며,
  U1에서는 `/home/lava/printer_data/config`)
- `MULTIACE_PRINTER_DATA`

이 표시 파일과 경로를 사용하면 제공 패키지 코드를 펌웨어 전용 경로나 이름에 묶지 않고도 multiACE가 플랫폼에서 관리하는 설치와 독립 설치를 구분할 수 있습니다. ForgeU1은 관리형 웹 서비스에 규약의 변수 다섯 개를 전달하며 Klipper에는 제공 패키지의 기본 U1 경로를 유지합니다.

## 비활성화 또는 제거 {#disable-or-remove-it}

펌웨어 설정에서 **multiACE 통합**을 **비활성화**로 설정하고 재부팅을 확인하세요. ForgeU1 서비스가 웹 화면을 중지하고 제공 패키지의 마운트와 다운로드한 패키지를 제거합니다. 다시 활성화할 때 확인하거나 재사용할 수 있도록 영구 ACE 설정은 유지합니다.

패키지가 있지만 활성화할 수 없으면 활성화 훅은 안전하게 실패 처리합니다. 일부 마운트가 적용되었다면 해제하고 기존 순정 Klipper 경로를 사용할 수 있도록 합니다. 충돌하는 파일이나 이미 사용 중인 웹 포트가 있으면 다른 설치를 덮어쓰지 않고 오류를 반환합니다.

## 현재 고정 버전 및 범위 {#current-pin-and-scope}

ForgeU1은 [`v2.01.1` 사전 릴리스](https://github.com/decay71/multiACE/releases/tag/v2.01.1)(`release1.99`의 긴급 수정)의 multiACE 버전 `2.01.1`을 사용합니다. 이 버전은 소스 커밋 [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5)에서 빌드했습니다. 관리형 아카이브의 정확한 URL과 SHA256은 패키지 정의에 고정되어 있습니다. 설치 프로그램은 바뀔 수 있는 `latest` 릴리스나 검증되지 않은 브랜치를 따라가지 않습니다. 이 릴리스에는 1세대 터널, 웹 사전 검사 도구 및 분리된 Klipper 모듈(`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` 등)이 필수 관리형 패키지 파일로 포함됩니다. ForgeU1은 각각을 Klipper의 `extras` 트리에 바인드 마운트합니다.

multiACE를 켜면 `filament_feed_ace.py`과 `extruder_ace.py`가 `filament_feed.py` 및 `extruder.py`를 대체하므로 다음 ForgeU1 패치는 적용되지 않습니다.

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync`(`extruder.py` 변경 구간만)
- `18_filament_feed_phase3_duty_ramp`
- `39-feature-filament-feeders`의 더 높은 `preload_length` 상한

관리형 아카이브 `v2.01.1`에는 `tools/merge_ace_cfg.py`가 포함되어 있습니다. 패키지를 갱신할 때 ForgeU1은 제공 패키지 도구를 호출해 새 템플릿 옵션을 기존 사용자 `ace.cfg`에 병합합니다.

하드웨어 테스트용 초안 통합입니다. 패키지 구조, 체크섬 검증, 셸 구문, 제공 패키지의 관리 경계 테스트를 확인했습니다. ACE 장착, 빼기, 툴 교체, 복구, 장시간 출력 동작은 연결된 프린터에서 추가로 테스트해야 합니다.

ACE 프로토콜, 장치 감지, multiACE 화면 동작은 multiACE 이슈 트래커 <https://github.com/decay71/multiACE/issues>에 보고하세요. 펌웨어 패키징, 구성 요소 선택, 장치 권한, 활성화 문제는 ForgeU1 이슈 트래커 <https://github.com/bloodf/ForgeU1/issues>에 보고하세요.

`extended-multiace` 이미지는 AFC 프로필과 별개입니다. 두 기능을 함께 포함한 이미지는 없습니다.
