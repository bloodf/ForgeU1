---
title: "펌웨어 설정"
---

# 펌웨어 설정 {#firmware-configuration}


> 아직 `extended.cfg`을 사용한다면 설정을 `extended2.cfg`로 옮기거나 펌웨어 설정을 사용하세요. ForgeU1 1.0.5에서 업그레이드하면 기존 `extended2.cfg`이 유지됩니다.

ForgeU1은 두 가지 방법으로 설정할 수 있습니다.

1. **펌웨어 설정 웹 인터페이스** - 설정, 펌웨어 업그레이드 및 문제 해결을 관리하는 웹 도구
2. **extended2.cfg** - 펌웨어 동작을 사용자 지정하는 설정 파일

## 펌웨어 설정 웹 인터페이스 {#firmware-config-web-interface}

`http://<printer-ip>/firmware-config/` 또는 Fluidd 및 Mainsail의 상단 표시줄에 있는 **펌웨어 설정**으로 접속하세요. 버튼은 새 탭에서 열립니다. Fluidd는 포트와 관계없이 선택한 Moonraker 연결이 이 페이지와 같은 호스트 이름을 사용할 때 버튼을 표시하고, 다른 호스트 이름을 선택하면 숨깁니다.

인터페이스에는 화면 크기에 맞춰 바뀌는 탐색 메뉴(작은 화면에서는 하단 표시줄)에 다섯 가지 화면(**개요**, **설정**, **작업**, **업데이트 및 백업**, **도움말 및 문서**)이 있습니다. 통합 명령 팔레트 검색(`/` 또는 `Ctrl+K`/`⌘K`), 범주 필터, 기본값과 다른 설정을 보여 주는 **변경됨만 표시**, 출력 중 차단되는 조작에 붙는 `Idle only` 표시, 현재 항목에 맞게 열리는 도움말 패널(행, 대화 상자, 헤더의 `?`), `Auto` / `Dark` / `Light` 테마 선택기를 제공합니다. 옵션이 두 개인 설정은 나란히 배치된 라디오 버튼을 사용하며, 세 개 이상이면 드롭다운을 사용합니다. 모든 리소스와 문서는 로컬에서 불러오며 외부 글꼴, CDN 또는 스크립트를 사용하지 않습니다.

펌웨어 설정과 필라멘트 관리자는 기본적으로 브라우저 언어를 따릅니다. 다른 언어를 사용하려면 언어 선택 메뉴에서 고르세요. 두 페이지는 같은 브라우저와 동일 출처에서 언어 설정(`u1-locale`)을 공유합니다. 히브리어 화면은 오른쪽에서 왼쪽으로 표시됩니다. 번역이 없는 문구와 오프라인 안내서는 영어로 표시됩니다. 번역된 안내서는 [ForgeU1 웹사이트](https://forgeu1.vercel.app)에서 볼 수 있습니다.

| Fluidd | Mainsail |
| --- | --- |
| ![Fluidd 상단 표시줄의 펌웨어 설정](screenshots/firmware-config-topbar.png) | ![Mainsail 상단 표시줄의 펌웨어 설정](screenshots/firmware-config-topbar-mainsail.png) |

**참고:** 펌웨어 설정 인터페이스는 고급 모드를 활성화한 경우에만 사용할 수 있습니다. 프린터 터치스크린에서 **설정 > 유지 관리 > 고급 모드**로 이동하여 활성화한 뒤 프린터를 다시 시작하세요.

![펌웨어 설정 개요](screenshots/firmware-config.png)

### 상태 {#status}

다음과 같은 시스템 정보를 표시합니다.
- 기본 펌웨어 버전
- 빌드 버전 및 프로필
- 활성 펌웨어 슬롯(A/B)
- 기기 이름

### 빠른 링크 {#quick-links}

현재 설정에 따라 표시되는 링크입니다.
- **웹 인터페이스** - Fluidd/Mainsail을 엽니다
- **내장 카메라** - 카메라 스트림을 엽니다(하드웨어 가속 `v4l2-mpp` 서비스가 활성화된 경우)
- **USB 카메라** - USB 카메라 스트림을 엽니다(활성화된 경우)
- **원격 화면** - 원격 화면에 접속합니다(활성화된 경우)
- **푸시 알림** - 알림 설정([푸시 알림](notifications.md))

### 설정 {#settings}

저장 후 대화 상자는 갱신된 설정을 기다립니다. 저장에 성공했지만 페이지가 설정을 다시 불러오지 못하면 변경을 반복하지 말고 대화 상자를 닫고 **새로 고침**을 선택하세요. 새로 고침 요청은 30초 후 시간 초과됩니다. 각 작업 목록과 확인 메시지를 불러오면 해당 작업을 실행할 수 있습니다.

웹 인터페이스에서 직접 설정을 변경하세요.

| 설정 | 옵션 | 설명 |
|---------|---------|-------------|
| 프런트엔드 | Fluidd, Mainsail | 웹 인터페이스를 전환합니다 |
| 웹 테마 | Snapmaker U1 어두운 테마, Snapmaker U1 밝은 테마, 순정 | Fluidd와 Mainsail에서 사용할 Snapmaker U1 Studio 테마를 선택합니다(`[web] theme`, 기본값 `u1-dark`). 전환한 뒤 Fluidd 또는 Mainsail을 새로 고치세요. **순정**은 앱의 기본 환경설정을 복원합니다 |
| 로그인 요구(Fluidd만 해당) | 활성화됨, 비활성화됨 | Moonraker API에 접근하려면 로그인해야 합니다 |
| USB 장치 규칙 | 비활성화, 활성화 | 터치스크린 디버그 모드를 켜지 않고 부팅 시 [USB 직렬 포트 권한 또는 허브 전원 설정](data_persistence.md#usb-device-rules) 적용 |
| HTTPS 인증서 | 비활성화, 자체 서명, 수동, ACME | [HTTPS 및 선택적 클라이언트 인증서](https.md) 설정 |
| Syncthing | 비활성화, 활성화 | 페어링된 장치와 [선택한 폴더 동기화](syncthing.md) |
| AI에 질문 | 비활성화, 활성화 | [읽기 전용 브라우저 도우미](assistant.md) 표시 |
| 내부 카메라 노출 | 자동, 수동 | 하드웨어 가속을 사용하는 내부 카메라의 노출 제어 방식 선택 |
| 내장 카메라 | 하드웨어 가속(v4l2-mpp), Snapmaker, 비활성화됨 | 카메라 서비스를 선택합니다(호환성을 위해 `paxx12` INI 값 유지) |
| 내장 카메라 해상도 | 1080p30, 1080p25, 1080p15, 1080p5 | 내장 카메라의 프레임률입니다(`v4l2-mpp` 서비스만 해당. AI 감지를 위해 해상도는 1080p로 고정) |
| 카메라 RTSP 스트림 | 활성화됨, 비활성화됨 | RTSP 스트리밍을 활성화합니다 |
| USB 카메라 | 활성화됨, 비활성화됨 | USB 카메라 지원을 활성화합니다 |
| USB 카메라 해상도 | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | USB 카메라의 해상도와 프레임률입니다(`v4l2-mpp` 서비스만 해당) |
| 원격 화면 | 활성화됨, 비활성화됨 | 원격 화면 접속을 활성화합니다 |
| 진행 중인 출력 보호 | 활성화됨, 비활성화됨 | 진행 중인 출력을 중단할 수 있는 펌웨어 설정 변경과 Fluidd/Mainsail의 호스트 재부팅 또는 종료 요청을 거부합니다([자세히](#protect-active-prints)) |
| 확장 설정 복원 | 활성화됨, 비활성화됨 | 백업 및 복원 섹션을 표시합니다([자세히](#backup-and-restore)) |
| Fluidd에서 호스트 재부팅 및 종료 | 활성화됨, 비활성화됨 | 허용 목록에 있는 `sudo` 도우미를 통해 Fluidd 및 Mainsail의 호스트 재부팅 및 종료 버튼을 사용할 수 있게 합니다 |
| 카메라 스트림 보호 | 활성화됨, 비활성화됨 | `/webcam/`부터 `/webcam4/`까지 Moonraker 로그인을 요구합니다(Fluidd만 해당. RTSP `:8554`/`:8555`는 nginx를 거치지 않음) |
| Klipper 지표 내보내기 | 활성화됨, 비활성화됨 | Prometheus 지표를 활성화합니다 |
| VPN 제공자 | 없음, Tailscale | VPN 원격 접속을 활성화합니다(실험적). 사용자 지정 제어 서버 URL을 선택적으로 설정할 수 있습니다(Headscale) |
| 클라우드 | 없음, OctoEverywhere | 클라우드 기반 원격 접속을 활성화합니다(실험적). 웹 인증과 함께 사용할 수 있습니다 |
| 네트워크 | 호스트 이름, mDNS 호스트 이름 별칭 | DHCP/시스템 호스트 이름([호스트 이름](hostname.md)) 및 `<mdns_hostname>.local` 알림을 설정합니다 |
| Snapmaker 구성 요소 | 필라멘트 감지, RFID 태그 쓰기, 태그 없는 스풀 지우기, 가열 베드 유형, 필라멘트 공급기, 터치스크린 GUI(실험적), 터치스크린 언어 | Snapmaker 내장 하드웨어와 UI 구성 요소를 선택합니다([번역](touchscreen_translations.md)) |
| 연동 | 펌웨어 업그레이드, 최신 MCU 플래시 건너뛰기, Fluidd/Mainsail의 AFC Lite, Spoolman 연동, Spoolman 태그 저장소, Spoolman 카드 캐시 정리, 태그 하위 유형 유지, Fluidd에서 선택한 스풀 할당, PandaBreath / DragonBreath 챔버 히터(냉각 대기 설정 포함) | 선택 사항인 액세서리 및 서비스 연동 |
| 출력 환경설정 | 베드 메시 보정 강제 적용, 적응형 메시용 개체 처리, 타임랩스 강제 적용, 개체별 출력 시 안전 일시 중지, 스마트 유량 보정, 수동 배기 팬 속도 유지, 최소 배기 팬 속도 | 출력 동작 환경설정([세부 조정](tweaks.md)) |
| 세부 조정 | 최대 속도, TMC 자동 튜닝, TMC 전류 감소, RFID 리더 출력(슬롯 3 및 4), 메인보드 온도 센서, Z축 가속도, 유휴 시간 제한, 원호 해상도, 입력 셰이퍼 그래프, Klipper 수명 주기 후크, Wi-Fi 절전 끄기 | 실험적 Klipper 세부 조정([세부 조정](tweaks.md)) |
| 문제 해결 | 고장 난 툴헤드 우회 | 나머지 툴헤드를 계속 사용할 수 있도록 툴헤드 서미스터를 임시로 우회합니다([고장 난 툴헤드](faulty_toolhead.md)) |

![펌웨어 설정 화면](screenshots/firmware-config-settings.png)

변경 사항이 즉시 적용되며 관련 서비스가 다시 시작됩니다.

펌웨어 설정은 한 번에 하나씩 변경합니다. 다른 변경이 진행 중일 때 새 변경을 시작하면 `Another operation is already in progress`을 반환하고 거부합니다. 이미 시작된 변경은 페이지를 닫아도 끝까지 실행됩니다.

### 진행 중인 출력 보호 {#protect-active-prints}

출력 중이거나 일시 중지된 작업이 있으면 펌웨어 설정 및 Moonraker에서 다음 요청을 거부합니다.

- URL 또는 파일을 통한 펌웨어 업그레이드
- 확장 설정 백업 복원
- **Klipper 다시 시작** 및 **시스템 재부팅**
- Fluidd 및 Mainsail의 호스트 재부팅 및 종료 요청(Moonraker가 HTTP `409`을 반환)
- **확장 설정 기본값으로 초기화**, **확장 설정 초기화 및 백업 펌웨어 전환**, **백업 펌웨어로 전환**
- YAML 파일에 `block_while_printing: true` 표시가 있는 다른 설정 및 작업

이 표시가 없는 설정은 출력 중에도 서비스를 다시 시작합니다. 펌웨어 설정은 Moonraker에 출력 상태를 조회합니다. Moonraker가 2초 이내에 응답하지 않으면 변경이 허용되므로, 설정이 손상된 프린터도 복구할 수 있습니다.

출력 중에도 이 변경을 적용하려면 **진행 중인 출력 보호**를 **비활성화됨**으로 설정하세요.

### RFID 리더 출력(슬롯 3 및 4) {#rfid-reader-power-slots-3-and-4}

태그를 모두 정상적으로 읽으면 **순정**으로 두세요. 슬롯 3과 4는 리더 하나를 공유하므로 슬롯 4에 태그가 붙은 스풀이 있으면 슬롯 3을 읽지 못하거나 슬롯 3에 슬롯 4의 필라멘트가 표시될 수 있습니다. 이 경우 **낮춤**을 선택하면 슬롯 3과 4의 리더 출력이 약 4분의 1로 줄어듭니다. 슬롯 3만 낮췄을 때 슬롯 4를 읽지 못하게 된 사례가 있어 두 슬롯을 함께 변경합니다. 슬롯 1과 2는 바뀌지 않습니다.

슬롯에서 자기 태그를 읽지 못하게 되면 **순정**으로 되돌리고 태그 위치를 확인하세요.

변경 사항을 확인하는 방법은 다음과 같습니다.

1. 슬롯 3과 슬롯 4에 태그가 붙은 스풀을 각각 장착하세요.
2. 필라멘트 페이지를 열고 **스풀 태그 읽기**를 몇 번 누르세요. 설정을 변경하면 리더가 다시 시작되므로 태그를 다시 읽어야 합니다.
3. 슬롯 3의 스풀만 장착한 상태에서 반복한 뒤, 슬롯 4의 스풀만 장착한 상태에서도 반복하세요.

각 슬롯에 매번 해당 슬롯의 필라멘트가 표시되어야 합니다. 자세한 내용은 [RFID 리더 출력](design/rfid.md#rfid-reader-power)을 참조하세요.

### 문제 해결 {#troubleshooting}

다음 작업을 실행할 수 있습니다.
- **MCU 버전 표시** - 마이크로컨트롤러 펌웨어 버전을 표시합니다
- **시스템 로그 수집** - 디버깅을 위한 시스템 로그를 생성하고 다운로드합니다
- **확장 설정 백업 내보내기** - 확장 설정을 다운로드합니다([자세히](#backup-and-restore))
- **Klipper 다시 시작** - Klipper 서비스를 다시 시작합니다
- **Moonraker 다시 시작** - Moonraker 서비스를 다시 시작합니다
- **시스템 재부팅** - 프린터를 재부팅합니다
- **변경 사항 되돌리기** - 설정 변경을 제거하고 영구 저장을 비활성화합니다
- **백업 펌웨어로 복구** - 이전 펌웨어 버전을 복원합니다

### 키보드 단축키 {#keyboard-shortcuts}

텍스트 입력, 선택 목록에 초점이 없고 입력기(IME)로 문자를 조합 중이지 않을 때 사용할 수 있습니다.

| 단축키 | 동작 |
| --- | --- |
| `/` 또는 `Ctrl+K` / `⌘K` | 설정, 작업 및 문서 통합 검색 열기 |
| `?` | 현재 페이지에 맞는 도움말 패널 열기 |
| `ArrowUp` / `ArrowDown` | 명령 팔레트 검색 결과 사이에서 이동 |
| `Home` / `End` | 처음 또는 마지막 검색 결과로 이동 |
| `Enter` | 선택한 검색 결과 열기 |
| `Escape` | 맨 위의 패널, 대화 상자 또는 명령 팔레트 닫기 |

### 백업 및 복원 {#backup-and-restore}

**내보내기**는 `extended` 폴더의 사본인 `extended-config-backup.tar.gz`을 다운로드합니다. `extended2.cfg`와 `klipper/` 및 `moonraker/`의 파일이 포함됩니다. 이 파일에 저장된 비밀번호와 토큰이 들어 있으므로 공개적으로 공유하지 마세요. 펌웨어에 있는 파일에 연결된 세부 조정 항목은 사본으로 저장됩니다. 복원 후에는 백업 당시 상태로 유지되며 펌웨어를 업그레이드해도 더 이상 업데이트되지 않습니다. 다시 연결하려면 해당 세부 조정을 비활성화한 뒤 활성화하세요. 백업에는 `extended/` 또는 `/usr/local/share/`의 파일이 아닌 대상을 가리키는 심볼릭 링크와 다른 사용자가 소유한 파일에 대한 하드 링크가 포함되지 않습니다.

백업을 복원하려면 다음 단계를 따르세요.

1. `.tar.gz` 파일을 선택하고 **복원**을 누르세요
2. 현재 `extended` 폴더는 `extended.backup.N`로 이름이 바뀌며 백업이 그 자리에 복원됩니다
3. 프린터를 재부팅하세요

파일 크기는 압축 전송 시와 압축 해제 후 모두 최대 10 MB입니다. 항목은 최대 500개, 개별 파일은 최대 2 MB입니다. 링크, 장치 파일 또는 폴더 밖을 가리키는 경로가 포함된 아카이브는 거부하며 현재 설정을 유지합니다.

섹션을 숨기고 복원용 업로드를 거부하려면 **확장 설정 복원**을 **비활성화됨**으로 설정하세요.

### 펌웨어 업그레이드 {#firmware-upgrade}

다음 두 방법 중 하나로 펌웨어를 업그레이드하세요.

**URL에서 다운로드:**
1. 펌웨어 URL을 입력하세요
2. “다운로드 및 업그레이드”를 클릭하세요
3. 시스템이 펌웨어를 다운로드하여 설치합니다

**파일 업로드:**
1. 펌웨어 파일을 선택하거나 끌어다 놓으세요
2. “업로드 및 업그레이드”를 클릭하세요
3. 파일을 업로드하고 설치합니다

업그레이드에 성공하면 시스템이 자동으로 재부팅됩니다.

## 설정 파일(extended2.cfg) {#configuration-file-extended2cfg}

고급 설정을 변경하려면 설정 파일을 직접 편집하세요.

### 파일 위치 {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### 설정 파일 편집 {#editing-the-configuration-file}

펌웨어가 `extended2.cfg` 파일을 자동으로 만듭니다.

세부 조정이나 문제 해결 도구 등 펌웨어 설정의 일부 옵션은 `extended2.cfg`에 기록하는 대신 `extended/klipper/` 또는 `extended/moonraker/`에 파일을 설치합니다.

#### Fluidd/Mainsail 사용 {#via-fluiddmainsail}

1. 프린터에서 **설정 > 유지 관리 > 고급 모드**로 이동하여 활성화하세요
2. 웹 브라우저에서 Fluidd 또는 Mainsail을 여세요(`http://<printer-ip>`)
3. **설정** 탭으로 이동하세요
4. `extended` 디렉터리로 이동해 `extended2.cfg`를 여세요
5. 설정 옵션을 추가하거나 수정하세요(아래 참조)
6. 파일을 저장하세요
7. 프린터를 재부팅하세요

#### SSH 사용 {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

저장한 뒤 프린터를 재부팅하세요.

### 설정 옵션 {#configuration-options}

#### [web] {#web}

**frontend** - 웹 인터페이스 선택(한 번에 하나만 활성화 가능)
- `fluidd`(기본값) - Fluidd 웹 인터페이스
- `mainsail` - Mainsail 웹 인터페이스

**firmware_config** - 펌웨어 설정 웹 인터페이스 활성화 또는 비활성화
- `true`(기본값) - 고급 모드가 활성화되면 `/firmware-config/`에서 펌웨어 설정을 사용할 수 있습니다
- `false` - 고급 모드가 활성화되어 있어도 펌웨어 설정을 사용할 수 없습니다

**remote_screen** - `http://<printer-ip>/screen/`에서 원격 화면 접속 활성화
- `true` - 웹 브라우저에서 원격 화면 보기 및 터치 제어 활성화
- `false`(기본값) - 원격 화면 접속 비활성화

참고: 원격 화면에는 추가 Moonraker 설정이 필요합니다. 전체 설정은 [원격 화면 접속](remote_screen.md)을 참조하세요.

**protect_active_print** - 진행 중인 출력을 중단할 수 있는 펌웨어 설정 변경 거부
- `true`(기본값) - [진행 중인 출력 보호](#protect-active-prints) 참조
- `false` - 해당 변경 허용

**config_restore** - 펌웨어 설정에서 확장 설정 백업 복원
- `true`(기본값) - [백업 및 복원](#backup-and-restore) 참조
- `false` - 섹션을 숨기고 복원용 업로드 거부

**host_power_actions** - Fluidd 및 Mainsail의 호스트 재부팅과 종료 작업 허용
- `true`(기본값) - `/usr/bin/sudo`이 허용 목록의 `reboot`, `poweroff`, `halt`을 허용하도록 `/run/host-power-actions.enabled`를 만듭니다
- `false` - 제어 파일을 삭제하여 도우미가 호스트 전원 명령을 거부하도록 합니다

**protect_cameras** - `/webcam/`부터 `/webcam4/`까지 Moonraker 로그인 요구
- `true` - 활성 nginx 사이트의 웹캠 경로에서 `auth_request /webcam_auth_check;` 적용(Fluidd만 해당. `:8554` 및 `:8555`의 RTSP는 nginx를 거치지 않음)
- `false`(기본값) - 로그인 없이 웹캠 HTTP 엔드포인트에 접근할 수 있도록 유지

#### [camera] {#camera}

**internal** - 내장 카메라 서비스 선택(한 번에 하나만 활성화 가능)
- `paxx12`(기본값) - WebRTC와 타임랩스를 지원하는 하드웨어 가속 v4l2-mpp 카메라 서비스
- `snapmaker` - Snapmaker 기본 카메라 서비스
- `none` - 내장 카메라 비활성화

**internal_resolution** - 내장 카메라 프레임률(`v4l2-mpp` 서비스만 해당. AI 감지를 위해 해상도는 1080p로 고정)
- `1080p30`, `1080p25`(기본값), `1080p15`, `1080p5`

**usb** - USB 카메라 서비스 선택
- `paxx12` - `http://<printer-ip>/webcam2/`에서 하드웨어 가속 `v4l2-mpp` 서비스를 사용하는 USB 카메라 활성화
- `none`(기본값) - USB 카메라 비활성화

**usb_resolution** - USB 카메라 해상도와 프레임률(`v4l2-mpp` 서비스만 해당)
- `1080p30`, `1080p25`(기본값), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - RTSP 스트리밍 지원 활성화(`v4l2-mpp` 서비스만 해당)
- `true` - `rtsp://<printer-ip>:8554/stream`(내장) 및 `rtsp://<printer-ip>:8555/stream`(USB)에서 RTSP 스트리밍 활성화
- `false`(기본값) - RTSP 스트리밍 비활성화

**logs** - 카메라 서비스 로그 저장 위치
- `syslog` - `/var/log/messages`에 로그 기록

#### [components] {#components}

**rfid** - 필라멘트 태그 감지 시스템
- `snapmaker`(기본값) - Snapmaker 내장 RFID 리더
- `external` - 내장 리더 비활성화(외부 리더를 사용할 때 유용)
- `openrfid` - 더 많은 스풀과 태그를 지원하는 대체 감지 방식
- `openrfid-generic` - openrfid와 동일하나 모든 스풀 제조사를 범용으로 표시합니다

설정 방법은 [대체 필라멘트 감지](design/rfid.md#enabling-openrfid)를 참조하세요.

**rfid_tag_writer** - OpenSpool NTAG215/216 태그 쓰기 명령 활성화(`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Klipper에서 `filament_tag_writer` 로드
- `false`(기본값) - 태그 쓰기를 비활성화 상태로 유지

**rfid_clear_stale** - 로드하거나 Klipper가 시작될 때 응답하는 태그가 없으면 저장된 스풀 정보 지우기
- `true` - 로드 또는 부팅 시 `FM175XX_CARD_ACTIVATE_ERR`를 지우기 신호로 처리합니다(수동 편집 내용은 유지)
- `false`(기본값) - 이전에 저장한 스풀 정보 유지

**skip_current_mcu_flash** - `upgrade_all` 중 이미 대상 펌웨어 버전을 실행 중인 MCU의 플래시를 건너뜁니다
- `true` - `get_mcu_version`가 `MCU_DESC`과 일치하면 메인 및 툴헤드 MCU 플래시를 건너뜁니다([펌웨어 업그레이드 채널](firmware_upgrade.md) 참조)
- `false`(기본값) - 순정 펌웨어처럼 모든 MCU를 플래시합니다

**gui_language** - 순정 터치스크린 UI 언어
- `stock`(기본값) - 순정 펌웨어의 언어
- `pl-PL`, `it-IT`, `pt-PT` - 영어 대신 내장 번역을 표시합니다. [터치스크린 번역](touchscreen_translations.md)을 참조하세요

[사용자 지정 터치스크린 언어를 업로드](touchscreen_translations.md#uploading-a-language)할 수도 있습니다. 터치스크린 언어는 브라우저 언어 설정과 별개입니다.

#### [backup_toolhead] {#backup_toolhead}

**mode** - 스풀이 걸리거나 소진될 때 사용하는 [예비 툴헤드](backup_toolhead.md)
- `none` - 순정 동작(기본값)
- `auto` - 필라멘트가 일치하는 툴헤드로 전환합니다
- `screen` - 추가로 터치스크린에서 예비 툴헤드를 선택할 수 있습니다

#### [rfid_power] {#rfid_power}

**slot34** - 슬롯 3과 4의 RFID 리더 출력
- `stock`(기본값) - 순정 설정의 출력(일부 보드에서 슬롯 3은 `medium`, 그 외에는 최대 출력)
- `reduced` - 슬롯 3과 4의 출력을 순정의 약 25%로 설정

[RFID 리더 출력](design/rfid.md#rfid-reader-power)을 참조하세요.

#### [remote_access] {#remote_access}

**ssh** - dropbear를 통한 SSH 원격 접속 활성화
- `true` - SSH 접속 활성화(비밀번호 및 공개 키 로그인)
- `pubkey_only` - SSH 접속 활성화, 공개 키 로그인만 허용(비밀번호 로그인 비활성화)
- `false`(기본값) - SSH 비활성화

인증된 키와 호스트 키는 [SSH 접속](ssh_access.md)을 참조하세요.

**vpn** - 원격 접속용 VPN 제공자(한 번에 하나만 활성화 가능)
- `none`(기본값) - VPN 비활성화
- `tailscale` - [Tailscale](https://tailscale.com)을 통해 Tailnet에 연결

**vpn_login_server** - 선택 사항인 사용자 지정 Tailscale 제어 서버 URL(예: Headscale). `--login-server` 인수로 `tailscale up`에 전달합니다

설정 방법은 [VPN 원격 접속](vpn.md)을 참조하세요.

**cloud**
- `none`(기본값) - 활성화된 클라우드 제공자 없음.
- `octoeverywhere` - [OctoEverywhere.com](https://octoeverywhere.com) 원격 접속(웹 인증이 활성화된 경우 `moonraker.sock`를 통해 Moonraker API 키를 읽음)

설정 방법은 [3D 출력 클라우드](cloud.md)를 참조하세요.

#### [network] {#network}

**wlan_powersave_disable** - Wi-Fi 절전 끄기
- `true`(기본값) - Wi-Fi 절전 비활성화
- `false` - 순정 Wi-Fi 절전 동작 유지

**hostname_mode** - DHCP 및 시스템 호스트 이름 모드([프린터 호스트 이름](hostname.md) 참조)
- `stock`(기본값) - 순정 호스트 이름 `U1`을 유지하고 이름 변경 감시를 실행하지 않음
- `auto` - 프린터 이름과 호스트 이름을 동기화
- `custom` - `[network] hostname` 사용

**hostname** - `hostname_mode` 값이 `custom`일 때 사용할 사용자 지정 RFC 1123 호스트 이름(1–63자)

**mdns_hostname_alias** - 일련번호 mDNS 레코드와 함께 `<mdns_hostname>.local`도 `_http._tcp` mDNS 서비스로 알림
- `true`(기본값) - 별칭이 유효하고 일련번호 이름과 다르면 알림
- `false` - 순정 일련번호 레코드만 알림

#### [runtime] {#runtime}

**service_supervisor** - ForgeU1 서비스가 비정상 종료되면 다시 시작
- `true`(기본값) - 펌웨어 설정 및 기타 지원 서비스를 `fake-service`에서 실행
- `false` - 서비스를 직접 시작

#### [monitoring] {#monitoring}

**klipper_exporter** - Klipper용 Prometheus 지표 내보내기 활성화
- `:9101` - `http://<printer-ip>:9101/metrics`에서 지표 활성화
- 사용자 지정 형식: `[host]:port`(예: `127.0.0.1:9101`, `:8080`)
- 미설정(기본값) - Klipper 지표 내보내기 비활성화

Grafana, Home Assistant 또는 DataDog 연동은 [모니터링](monitoring.md)을 참조하세요.

#### [spoolman] {#spoolman}

펌웨어 설정의 **설정 → 연동**에서 관리합니다. 선택 키에는 `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype`, `fluidd_assign`이 있습니다. 자세한 내용은 [Spoolman 연동](spoolman.md)을 참조하세요.

### 설정 예시 {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### 사용자 지정 설정 확인 {#identifying-customized-settings}

설정 파일을 수정하면 시스템은 원래 기본값이 들어 있는 `.default` 파일을 그 옆에 자동으로 만듭니다. 예를 들어 `extended2.cfg`을 사용자 지정하면 같은 디렉터리에 `extended2.cfg.default`이 생깁니다.

이 파일로 다음 작업을 쉽게 할 수 있습니다.
- 사용자 지정한 파일 확인
- 변경 사항을 기본값과 비교
- 필요한 경우 기본값 복원

`.default` 파일은 현재 펌웨어의 기본값을 반영하도록 부팅할 때마다 갱신됩니다.

## 중요 참고 사항 {#important-notes}

- `extended2.cfg`을 변경한 뒤 프린터를 재부팅해야 적용됩니다
- 파일은 `[camera]` 및 `[web]` 같은 섹션을 포함하는 INI 형식을 사용합니다
- `#`으로 시작하는 줄은 주석이며 무시됩니다
- `extended2.cfg`에 해석할 수 없는 줄이 있으면 수정할 때까지 서비스가 기본 설정을 사용합니다
- 내장 카메라는 한 번에 카메라 서비스 하나만 활성화할 수 있습니다
- 웹 인터페이스는 한 번에 하나만 활성화할 수 있습니다
- 펌웨어 설정의 여러 옵션은 `extended2.cfg`을 갱신하지만 일부 옵션은
  `extended/klipper/` 또는 `extended/moonraker/`의 파일도 관리합니다

## 복구 및 초기화 {#recovery--reset}

### 기본 설정으로 초기화 {#reset-to-default-configuration}

확장 설정의 기본값을 복원하려면 Fluidd/Mainsail의 설정 탭에서 `extended` 폴더를 삭제하거나 이름을 바꾼 뒤 재부팅하세요.

### 비밀번호 복구 {#password-recovery}

로그인/비밀번호 요구(Fluidd만 해당)가 활성화된 상태에서 Moonraker 관리자 비밀번호를 잊은 경우 다음 단계를 따르세요.

1. USB 드라이브에 `extended-recover.txt`이라는 빈 파일을 만드세요
2. USB 드라이브를 프린터에 꽂으세요
3. 프린터를 다시 시작하세요
4. 인증 설정을 포함한 확장 설정이 백업되고 초기화됩니다
5. USB 드라이브를 제거하세요
6. 펌웨어 설정에서 로그인/비밀번호 요구(Fluidd만 해당)를 다시 활성화해 새 관리자 비밀번호를 생성하세요

**중요:** `extended-recover.txt` 방법은 인증을 포함한 모든 확장 설정을 초기화합니다. 카메라, VPN 등 다른 설정도 기본값으로 돌아갑니다.

### 설정 문제 복구 {#recovery-from-configuration-issues}

잘못된 설정 때문에 Moonraker가 작동하지 않는 경우(프린터가 Wi-Fi에 연결되지 않음) 다음 단계를 따르세요.

1. USB 드라이브에 `extended-recover.txt`이라는 빈 파일을 만드세요
2. USB 드라이브를 프린터에 꽂으세요
3. 프린터를 다시 시작하세요
4. 확장 설정을 `extended.backup.N`에 백업하고 기본값으로 초기화합니다
5. USB 드라이브를 제거하세요(복구 파일은 자동으로 삭제됩니다)

Windows에서 “알려진 파일 형식의 파일 확장명 숨기기”를 켜 두면 파일이 `extended-recover.txt.txt`으로 저장될 수 있습니다. 두 이름 모두 인식됩니다.

프린터가 `extended-recover.txt` 및 `full-recover.txt`를 삭제할 수 있어야 합니다. USB 드라이브가 쓰기 금지되어 있으면 부팅할 때마다 복구가 반복되므로 건너뜁니다.

**중요:** `extended-recover.txt` 및 `full-recover.txt`는 모두 `[remote_access]` `ssh`를 `false`으로 초기화합니다. 초기 설정을 완료할 수 없다면 USB 드라이브에 `enable-ssh.txt`도 넣어야 SSH에 접속할 수 있습니다([USB로 SSH 다시 활성화](#re-enabling-ssh-via-usb) 참조).

### 전체 복구 {#full-recovery}

위의 확장 설정 초기화만으로 부족하면 전체 복구를 사용하세요. 예를 들어 영구 저장된 변경 사항이나 `/oem/.debug` 플래그 때문에 재부팅 후에도 문제가 남는 경우에 해당합니다. 확장 설정을 초기화하고 `/oem/.printer_data`와 `/oem/.debug`을 삭제한 뒤 재부팅하여 다음 부팅에서 오버레이(`S01aoverlayfs`)와 프린터 데이터(`S48setup-lava-env`)를 기본값으로 다시 만듭니다.

1. USB 드라이브에 `full-recover.txt`이라는 빈 파일을 만드세요
   (`full-recover.txt.txt`도 인식됩니다)
2. USB 드라이브를 프린터에 꽂으세요
3. 프린터를 다시 시작하세요
4. 프린터가 복구 파일을 삭제하고 영구 저장 및 디버그 플래그를 지운 뒤,
   확장 설정을 초기화하도록 표시하고 재부팅합니다
5. USB 드라이브를 제거하세요

**중요:** 전체 복구는 모든 확장 설정을 초기화합니다(`[remote_access]` `ssh`를 `false`으로 되돌리는 작업 포함). 영구 저장된 변경 내용과 프린터 데이터도 지웁니다. 일반 `extended-recover.txt` 초기화로 문제가 해결되지 않을 때만 사용하세요.

### USB로 SSH 다시 활성화 {#re-enabling-ssh-via-usb}

`extended-recover.txt`과 `full-recover.txt` 모두 `extended2.cfg`의 `[remote_access]` `ssh`를 `false`으로 초기화합니다. 초기 설정을 완료하지 못하면 SSH에 접속할 수 없게 됩니다. 터치스크린이나 웹 인터페이스 없이 부팅 시 SSH를 활성화하려면 다음 단계를 따르세요.

1. FAT32 USB 드라이브에 `enable-ssh.txt`이라는 빈 파일을 만드세요
   (Windows에서 파일 확장명이 숨겨져 있으면 `enable-ssh.txt.txt`도 인식됩니다)
2. USB 드라이브를 프린터에 꽂으세요
3. 프린터를 다시 시작하세요
4. 부팅 중에 `S49extended-config`은 `[remote_access]` `ssh` 값을 `true`으로 설정합니다. 해당 설정은
   `extended2.cfg`에 있습니다. 실행 결과와 현재 IPv4 주소를 `/mnt/udisk/enable-ssh-log.txt`에 기록합니다. 업데이트가 성공하고 `[remote_access]` `ssh`를 다시 읽었을 때 `true`이면 트리거 파일을 삭제합니다. 실패하면 `enable-ssh.txt`은 USB 드라이브에 남고 로그에 오류와 `extended-recover.txt`을 사용하라는 안내를 기록합니다.
5. 프린터는 백그라운드에서 Dropbear의 응답과 IPv4 주소 할당을 최대 90초 동안 기다립니다. 로그에서 `dropbear`는 서비스 응답 여부를, `ssh_enable`은 설정 적용 여부를 나타냅니다. USB 드라이브를 제거하기 전에 2분이 지날 때까지 기다리세요.

같은 USB 드라이브에 `extended-recover.txt`(또는 `full-recover.txt`)와 함께 `enable-ssh.txt`을 넣으면 설정을 초기화하고 복구 후에도 SSH를 활성화 상태로 유지할 수 있습니다.

### SSH로 설치한 사용자 지정 확장 {#custom-extensions-installed-via-ssh}

위의 복구 방법은 지원되는 확장 설정을 통해 적용한 변경만 초기화합니다. SSH로 타사 확장이나 수정 사항(예: [helixscreen](https://github.com/prestonbrown/helixscreen))을 설치하면 그 범위 밖에 파일을 쓰므로 `extended-recover.txt` 또는 `full-recover.txt`으로도 되돌릴 수 있다고 보장할 수 없습니다. 이러한 변경으로 시스템이 손상될 수 있으며 경우에 따라 복구가 매우 어려울 수 있습니다.

위험을 이해하고 프린터를 복원하는 방법을 아는 경우에만 SSH로 사용자 지정 확장을 설치하세요. 문제가 생기면 다음 순서대로 복구를 시도하세요.

1. `extended-recover.txt` — 확장 설정만 초기화합니다
2. `full-recover.txt` — 영구 저장된 변경 사항, 프린터 데이터, 디버그 플래그도
   지우고 재부팅합니다
3. 순정 펌웨어 또는 ForgeU1을 다시 플래시하세요([설치 안내서](install.md) 참조).
   두 복구 방법으로도 문제가 해결되지 않을 때만 진행하세요.

## 관련 문서 {#related-documentation}

- [카메라 지원](camera_support.md) - 카메라 기능 및 WebRTC 스트리밍
- [Klipper 및 Moonraker 사용자 지정 포함 파일](klipper_includes.md) - 사용자 지정 설정 파일 추가
- [Klipper 출력 후크](klipper_hooks.md) - 후크 매크로로 출력 수명 주기 이벤트에 반응
- [데이터 영구 저장](data_persistence.md) - 영구 저장소의 동작
- [VPN 원격 접속](vpn.md) - Tailscale을 통해 안전하게 원격으로 접속합니다
- [Panda Breath 챔버 히터](panda_breath.md) - Klipper와 BIQU Panda Breath 연동
