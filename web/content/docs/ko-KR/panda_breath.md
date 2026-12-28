---
title: "DragonBreath 및 Panda Breath 챔버 히터"
---

# 챔버 히터 {#chamber-heater}

Snapmaker U1은 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) 보드와 다음 두 펌웨어 중 하나를 사용해 Klipper로 외부 챔버 히터를 제어할 수 있습니다.

- **[DragonBreath](#dragonbreath) — 권장.** Panda Breath 보드에 설치하는
  커뮤니티 오픈 소스 펌웨어입니다. 꾸준히 유지보수되고 장치 자체 안전 기능을 갖추고 있으며, ForgeU1에서 기본으로 권장하는 방식입니다.
- **[Panda Breath](#panda-breath).** BIQU 순정 펌웨어입니다.
  WebSocket API로 제어합니다.

두 펌웨어 모두 HEPA 및 활성탄 공기 필터가 달린 300 W PTC 챔버 히터를 제어합니다. Klipper에서는 표준 `heater_generic`로 표시되므로 슬라이서의 챔버 온도 명령(`M141`/`M191`)을 바로 사용할 수 있습니다. **한 번에 하나만 활성화할 수 있습니다.**

Panda Breath가 이미 있다면 USB 없이 Wi-Fi를 통해 DragonBreath로 [전환](#migrating-from-panda-breath-no-usb)할 수 있습니다.

## 위험 및 보증 {#risks-and-warranty}

> 아래 사항은 U1의 챔버를 장시간 가열할 때 생기는 위험이므로
> **두 히터 모두**에 해당합니다.

### 보증 {#warranty}

챔버 히터를 설치해 작동하면 인클로저 내부의 지속 작동 온도가 크게 상승합니다. 정격 조건을 벗어나면 전자 부품과 모터 등의 마모가 빨라집니다. 높은 온도로 인한 손상은 보증을 받기 어렵습니다. **사용에 따른 책임은 사용자에게 있습니다.**

### 메인보드 과열 {#motherboard-overheating}

U1 메인보드는 챔버 온도를 높인 채 오래 작동할 때 열을 충분히 방출할 여유가 없습니다. 메인보드 과열로 출력 도중 실패한 사례가 보고되었습니다. RK3562 프로세서는 85 °C에서 열로 인한 성능 제한을 시작합니다. 이로 인해 Klipper의 실시간 처리 성능이 저하돼 동작이나 통신 오류가 발생할 수 있습니다.

**챔버 히터를 사용하기 전에 메인보드에 별도의 능동 냉각 장치를 설치해야 합니다.**

MakerWorld에서 출력용 냉각 장치 모델을 받을 수 있습니다.

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — RK3562 프로세서를 포함한 메인보드 전체를 냉각합니다(**권장**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — 스테퍼 드라이버만 냉각합니다. RK3562 프로세서는 냉각하지 **않으므로** 단독으로 사용하기에는 불충분합니다.

[Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/)에서 추가 팬 개조 방법에 대한 커뮤니티 논의를 볼 수 있습니다. 해당 방법은 아직 평가되지 않았습니다.

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath)는 Panda Breath 보드용 커뮤니티 오픈 소스 펌웨어입니다. 같은 PTC 히터와 필터 송풍기를 제어하면서 센서 검사, 목표 온도 제한, 발열체 출력 감소, 과열 차단, 냉각 송풍, 통신 워치독을 장치 자체에서 처리합니다. Klipper에는 `heater_generic`로 연결됩니다.

> ⚠️ **안전.** DragonBreath는 **상용 전원**에 연결된 히터를 제어하며,
> **보증이 제공되지 않습니다**. 고장 시 과열, 화재, 손상이 발생할 수 있습니다. 사용에 따른 책임은 사용자에게 있으며,
> **자리를 비운 채 가동하지 마세요.** 별도의 메인보드 냉각 장치가 필요합니다.
> [위험 및 보증](#risks-and-warranty)을 참고하세요.

## 필요한 준비 {#prerequisites}

1. **메인보드 냉각 장치를 설치하세요.** [위험 및 보증](#risks-and-warranty)을 참고하세요.
2. Panda Breath 보드에 **DragonBreath 펌웨어를 설치하고 네트워크에 연결**해야 합니다.
   [장치 설정](#device-setup) 또는 기존 Panda Breath [전환](#migrating-from-panda-breath-no-usb) 절차를 참고하세요.
3. DragonBreath 장치에 **고정 DHCP 임대**를 설정하세요. Klipper는 출력할 때마다
   IP 주소로 접속하므로 주소가 바뀌면 안 됩니다.

## 활성화 {#enabling}

`http://<printer-ip>/firmware-config/`의 펌웨어 설정 웹 화면에서 **통합 → PandaBreath / DragonBreath 챔버 히터**를 열고 <strong>DragonBreath (권장)</strong>을 선택하세요.

다음 두 단계를 완료하세요.

- 경고를 읽고 <strong>`I UNDERSTAND`</strong>을 입력해 동의하세요.
- DragonBreath 장치의 **IP 주소**를 입력하세요.

활성화하면 Klipper 설정을 기록하고 Klipper를 다시 시작합니다. 장치 자체의 설정은 변경하지 **않습니다**. DragonBreath는 장치에서 프린터에 직접 연결하므로([사용법](#usage) 참고) 펌웨어 설치와 네트워크 설정을 미리 완료해야 합니다.

> Panda Breath가 켜져 있으면 두 펌웨어를 동시에 사용할 수 없으므로
> 먼저 **비활성화**를 선택하거나
> [DragonBreath로 전환](#migrating-from-panda-breath-no-usb)을 사용하세요.

![DragonBreath 챔버 히터 설정](screenshots/dragonbreath-setting.png)

## Panda Breath에서 전환하기(USB 불필요) {#migrating-from-panda-breath-no-usb}

Panda Breath가 이미 설정되어 있으면 펌웨어 설정의 **DragonBreath로 전환** 작업을 사용할 수 있습니다. USB나 수동 플래시 작업 없이 Wi-Fi로 전환합니다.

1. 함께 제공되는 DragonBreath 펌웨어를 보드의 **비활성** OTA 슬롯에 기록하고
   해당 슬롯으로 재부팅합니다. 순정 펌웨어는 다른 슬롯에 보존되므로 **되돌릴 수 있습니다**.
2. 첫 부팅에서 순정 설정의 Wi-Fi 및 Moonraker 설정을 **그대로 가져옵니다**.
   별도로 설정하지 않아도 장치가 네트워크에 다시 연결됩니다.
3. Panda 연결 설정을 삭제하고
   그 자리에 DragonBreath용 Klipper 설정을 기록합니다.

![DragonBreath로 전환](screenshots/dragonbreath-migrate.png)

순정 펌웨어로 돌아가려면 장치의 **Settings → Maintenance → Boot inactive slot**을 선택하세요. 다음 DragonBreath 펌웨어 업데이트가 해당 슬롯을 덮어쓰기 전까지 사용할 수 있습니다.

## 장치 설정 {#device-setup}

기존 설정에서 전환하지 않는 경우 장치를 직접 설정하세요.

1. **DragonBreath를 설치하세요.** **순정** Panda Breath 웹 화면에서 **Firmware
   Update**를 열고 [DragonBreath 릴리스](https://github.com/plastikman/DragonBreath/releases)의 `dragonbreath-<version>.bin`을 업로드하세요. 순정 펌웨어가 파일을 비활성 슬롯에 기록한 뒤 해당 슬롯으로 재부팅합니다.
2. **Wi-Fi.** DragonBreath는 첫 부팅 시 순정 설정의 Wi-Fi 자격 증명을
   가져옵니다. 네트워크가 바뀌는 등의 이유로 연결할 수 없으면 액세스 포인트 **`DragonBreath_XXXX`**(암호 **`987654321`**)를 시작합니다. 연결하면 설정 페이지가 자동으로 열립니다. 또는 `http://192.168.4.1`에 접속하세요.
3. **제어 소스.** 장치의 **`/setup`** 페이지(AP 포털에서도 열 수 있음)에서
   **Control source**를 기본값인 **Klipper / Moonraker**로 설정하고 프린터의 Moonraker 호스트를 입력하세요. 제어 소스는 하나만 선택할 수 있습니다. Bambu, Home Assistant, Klipper-MQTT와 동시에 사용할 수 없습니다.
4. **고정 DHCP.** 장치의 IP 주소를 예약하세요. Klipper는 출력을 시작할 때마다
   이 IP 주소로 장치에 연결합니다.

장치에 대한 전체 문서는 [DragonBreath 저장소](https://github.com/plastikman/DragonBreath)에서 볼 수 있습니다.

## 설정 파일 {#configuration-file}

활성화하면 사용자가 편집할 수 있는 연결 설정 파일을 작성합니다.

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Fluidd, Mainsail 또는 SSH로 파일을 열고 IP 주소나 포트를 바꾼 뒤 Klipper를 다시 시작하세요.

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token`은 장치에 **제어 토큰**을 설정한 경우에만 필요합니다. 토큰은
  장치의 NVS에 저장되며 Klipper는 이를 `X-DragonBreath-Auth` 헤더로 전송합니다. 토큰을 설정하지 않았다면 해당 줄을 주석 상태로 두세요.
- 히터 자체는 **펌웨어가 관리하는** 파일
  (`dragonbreath_heater.cfg`)에 정의되어 자동으로 포함됩니다. 펌웨어 업그레이드 시 덮어쓰므로 **수정하지 마세요**. 설정할 수 있는 최고 챔버 온도는 **70 °C**이며, DragonBreath 펌웨어가 이 한계를 강제합니다.

## 사용 방법 {#usage}

Fluidd와 Mainsail에는 DragonBreath가 챔버 히터(`heater_generic dragonbreath`)와 필터 켜기/끄기 스위치로 표시됩니다. 표준 G-code를 사용하세요.

| 명령 | 동작 |
|---------|--------|
| `M141 S45` | 챔버 목표 온도를 45 °C로 설정 |
| `M191 S45` | 챔버 목표 온도를 45 °C로 설정하고 도달할 때까지 대기 |
| `M141 S0` | 챔버 가열 끄기 |

슬라이서에서 평소처럼 필라멘트 프로필의 챔버 온도를 설정하세요. 시작 G-code의 `M141`/`M191` 명령이 자동으로 처리됩니다. 시작 매크로 예제, 베드와 챔버의 가열 순서, OrcaSlicer 명령 순서에서 주의할 점은 [챔버 히터 사용법](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md)을 참고하세요.

**필터 송풍기.** 송풍기는 켜기와 끄기만 지원하는 출력(`output_pin dragonbreath_filter`)입니다. `SET_PIN PIN=dragonbreath_filter VALUE=1`(켜기)와 `VALUE=0`(끄기)로 제어하세요. 안전을 위해 가열 또는 냉각 중에는 장치에서 송풍기를 **켜는** 요청을 거부합니다. **끄기**는 언제든 허용됩니다.

**제어 방식.** 자동 모드와 수동 모드가 따로 없습니다. Klipper가 목표 온도를 보내고 주기적인 신호로 장치의 제어 권한을 갱신합니다. DragonBreath는 자체 컨트롤러로 목표 온도를 유지하며, **Klipper가 중지되거나 비정상 종료되면** 통신 워치독이 **히터를 차단하고 차단 상태를 유지합니다**. 챔버는 슬라이서 또는 매크로의 명령을 따르며, 통신이 끊기면 장치 자체의 보호 기능이 작동합니다.

### 전용 명령 {#native-command}

| 명령 | 설명 |
|---------|-------------|
| `DRAGONBREATH_RESET` | DragonBreath 장치에 유지된 오류 상태 해제 |

## 비활성화 {#disabling}

**통합 → PandaBreath / DragonBreath 챔버 히터 → 비활성화**를 선택하세요. Klipper 설정이 삭제되고 Klipper가 다시 시작됩니다. 장치 펌웨어를 순정으로 되돌리려면 [Panda Breath에서 전환하기](#migrating-from-panda-breath-no-usb)의 복구 절차를 참고하세요.

## 문제 해결 {#troubleshooting}

**Klipper에 히터 오류 또는 `verify_heater` 실패가 표시됩니다.** DragonBreath는 가열 속도가 느리고 온도를 1 °C 단위로 보고합니다. 펌웨어가 관리하는 설정에는 이미 `verify_heater`에 여유 범위가 적용되어 있습니다. 그래도 오류가 발생하면 프린터와 장치 사이의 Wi-Fi 연결을 확인하세요.

**장치에 연결할 수 없습니다.** 고정 DHCP 임대를 설정하고 `dragonbreath.cfg`에 IP 주소를 사용하세요. mDNS로 연결하면 불안정할 수 있습니다.

**출력 중 히터가 차단된 상태로 유지됩니다.** Klipper 연결에서 신호가 끊기면 장치의 통신 워치독이 히터를 차단합니다. Wi-Fi 연결이 안정적인지 확인한 뒤 `DRAGONBREATH_RESET`로 유지된 오류 상태를 해제하세요.

**장치에 접속할 수 없거나 네트워크가 끊겼습니다.** 장치의 **Power + Auto 버튼을 5초간** 눌러 네트워크 및 장치 설정을 초기화하고 설정용 액세스 포인트로 돌아가세요. 펌웨어는 유지되고 히터는 차단됩니다.

**고온에서 장시간 출력하면 출력이 실패하거나 프린터가 재부팅됩니다.** 메인보드 과열 증상입니다. [메인보드 과열](#motherboard-overheating)을 참고하세요.

---

# Panda Breath {#panda-breath}

**순정** 펌웨어를 실행하는 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation)를 통합합니다. 이 통합은 Panda Breath의 WebSocket API를 역공학해 장치를 표준 Klipper `heater_generic`로 노출합니다. 슬라이서의 챔버 온도 명령(`M141`/`M191`)을 바로 사용할 수 있습니다.

> 새 장치를 설정하거나 유지보수가 계속되는 펌웨어를 쓰려면
> [DragonBreath](#dragonbreath)를 사용하세요.

## 필요한 준비 {#prerequisites-1}

1. **메인보드 냉각 장치를 설치하세요.** [위험 및 보증](#risks-and-warranty)을 참고하세요.
2. 펌웨어 **v1.0.3 또는 v1.0.4**를 실행하는 Panda Breath 장치가 필요합니다. v1.0.4는
   선택 사항인 Home Assistant MQTT 인터페이스만 추가합니다. 이 통합이 사용하는 WebSocket 제어 방식은 바뀌지 않아 두 버전이 동일하게 작동합니다.
3. 공유기에서 프린터와 Panda Breath 장치에 각각 **고정 DHCP 임대**를 설정하세요.
   설정할 때 프린터 IP가 Panda Breath 장치에 저장되므로 재부팅해도 주소가 바뀌면 안 됩니다. Klipper는 출력할 때마다 IP 주소로 Panda Breath에 연결합니다.
4. Panda Breath 전원을 껐다 켜고 5초 이상 기다린 뒤 활성화하세요.

## 활성화 {#enabling-1}

펌웨어 설정 웹 화면에서 **통합 → PandaBreath / DragonBreath 챔버 히터 → Panda Breath**를 선택해 활성화하세요.

설정 중에 웹 화면에서 Panda Breath IP 주소를 입력하라는 메시지가 표시됩니다. 장치는 자동으로 프린터에 연결됩니다.

Panda 자동 모드는 Klipper로 챔버를 목표 온도까지 가열한 뒤 Panda의 기본 자동 모드로 온도 유지와 냉각을 맡깁니다(장치 펌웨어 v1.0.3 또는 v1.0.4 필요). `heater_generic`만 사용하는 이전 **수동 모드**도 있지만 숨겨져 있습니다. 출력 도중 장치나 네트워크 연결이 끊기면 안전성이 떨어지므로 권장하지 않습니다.

## 설정 파일 {#configuration-file-1}

활성화하면 다음 위치에 설정 파일이 생성됩니다.

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

IP 주소나 포트를 바꾸려면 Fluidd, Mainsail 또는 SSH에서 이 파일을 직접 편집하세요.

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

저장한 뒤 Klipper를 다시 시작하세요.

## 사용 방법 {#usage-1}

활성화하면 Panda Breath가 Fluidd와 Mainsail에 챔버 히터로 표시됩니다. 표준 G-code 명령으로 제어하세요.

| 명령 | 동작 |
|---------|--------|
| `M141 S45` | 챔버 목표 온도를 45 °C로 설정 |
| `M191 S45` | 챔버 목표 온도를 45 °C로 설정하고 도달할 때까지 대기 |
| `M141 S0` | 챔버 가열 끄기 |

슬라이서에서 평소처럼 필라멘트 프로필의 챔버 온도를 설정하세요. 시작 G-code의 `M141`/`M191` 명령이 자동으로 처리됩니다.

### 베드와 챔버를 동시에 가열하기 {#heating-the-bed-and-chamber-together}

챔버가 가열되는 동안 베드도 가열하려면 기기 시작 G-code에서 먼저 베드 가열을 시작한 뒤, 대기하지 않는 `M141`로 챔버 목표 온도를 설정하세요.

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature`는 OrcaSlicer에서 챔버 온도를 나타내는 자리 표시자입니다. `M191`는 대기하는 명령이므로 챔버가 목표 온도에 도달하기 전까지 뒤따르는 명령이 실행되지 않습니다. 이 줄들 앞에 `M191`가 있다면 슬라이서가 추가한 명령입니다. 필라멘트 프로필의 챔버 온도 제어 옵션을 끄세요. 켜 두면 챔버가 목표 온도에 도달할 때까지 베드가 가열되지 않습니다.

### 냉각 대기 {#waiting-for-cool-down}

출력 시작 시 챔버 온도가 목표보다 높으면 `M191`는 온도가 내려갈 때까지 기다립니다. 바로 시작하려면 펌웨어 설정에서 **통합 → Panda Breath 냉각 대기**를 **비활성화**로 설정하세요. Panda Breath가 활성화되어 있을 때 표시됩니다. 챔버 가열 대기는 그대로 적용됩니다.

PLA 같은 소재는 뜨거운 챔버에서 물러져 막힘을 일으킬 수 있습니다. 챔버를 가열한 출력 직후 이런 소재로 출력할 때는 대기 기능을 켜 두세요.

### 전용 명령 {#native-commands}

장치를 직접 제어하는 추가 명령을 사용할 수 있습니다.

| 명령 | 매개변수 | 설명 |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Panda 내장 자동 모드 켜기 또는 끄기 |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | 내장 필라멘트 건조 주기 시작 |
| `PANDA_BREATH_DRY_STOP` | — | 진행 중인 건조 주기 중지 |

## 비활성화 {#disabling-1}

**통합 → PandaBreath / DragonBreath 챔버 히터 → 비활성화**를 선택하세요. 프린터와 장치의 연결이 자동으로 해제되고 설정 파일이 삭제됩니다.

## 문제 해결 {#troubleshooting-1}

**Klipper에 히터 오류 또는 verify_heater 실패가 표시됩니다**

Panda Breath는 가열이 느리고 온도를 1 °C 단위로 보고하는 외장 히터입니다. 기본 `verify_heater` 설정은 오탐을 줄이기 위해 온도 상승 확인 시간과 오류 허용 시간을 늘립니다. 그래도 오류가 발생하면 프린터와 Panda Breath 간 Wi-Fi 연결을 확인하세요.

**`PandaBreath.local`에서 장치에 연결할 수 없습니다**

mDNS 이름 확인은 불안정할 수 있습니다. 고정 DHCP 임대를 설정하고 `panda_breath.cfg`에 IP 주소를 직접 사용하세요.

**고온에서 장시간 출력하면 출력이 실패하거나 프린터가 재부팅됩니다**

메인보드 과열 증상입니다. 냉각 방법은 [메인보드 과열](#motherboard-overheating)을 참고하세요.

---

## 관련 문서 {#related-documentation}

- [펌웨어 설정](firmware_config.md) — 웹 화면의 통합 메뉴에서 챔버 히터 활성화
- [Klipper 및 Moonraker 사용자 include 파일](klipper_includes.md) — 생성된 `dragonbreath.cfg` / `panda_breath.cfg` 추가 설정
- [DragonBreath](https://github.com/plastikman/DragonBreath) — 장치 펌웨어, 안전 기능 및 설정
- [챔버 히터 사용법](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — 제어 절차와 슬라이서 시작 G-code 안내
