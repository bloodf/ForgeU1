---
title: "Klipper 세부 조정"
---

# Klipper 세부 조정 {#klipper-tweaks}

Klipper 설정 및 프린터 기능을 위한 고급 실험적 조정입니다. [펌웨어 설정](firmware_config.md) 웹 인터페이스에서 설정합니다. **가열 베드 유형**은 **설정 → Snapmaker 구성 요소**에 있습니다. **개체별 출력 시 안전 일시 중지**와 **적응형 메시용 개체 처리**는 **설정 → 출력 환경설정**에 있습니다. 이 페이지의 나머지 설정은 **설정 → 세부 조정**에 있습니다. Klipper가 다시 시작되는 설정은 출력이 진행 중일 때 차단됩니다.

> **경고**: 이 실험적 기능은 프린터의 저수준 설정을 바꿀 수 있습니다. 주의해서 사용하고 활성화한 뒤 프린터를 면밀히 지켜보세요.

## `gd32h757` 칩이 장착된 메인보드 {#mainboards-with-the-gd32h757-chip}

일부 프린터는 `gd32h757` 칩이 장착된 메인보드를 사용합니다. 이 보드는 `printer.cfg` 대신 `printer_v2.cfg`를 로드하며 TMC 드라이버 없이 X, Y, Z 모터를 구동합니다. 확인하려면 시스템 로그에서 `Main MCU model:`을 찾으세요.

**TMC 자동 튜닝**, **TMC 전류 감소**, **드라이버 냉각 팬 가속**, **최대 속도**는 TMC 메인보드용이므로 이 메인보드에서는 숨겨집니다. 전체 AFC-Klipper-Add-On도 숨겨집니다. 다른 설정과 `extended/klipper/`의 사용자 파일은 평소처럼 작동합니다.

`extended/klipper/`의 파일에서 `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` 또는 `[tmc2209 stepper_z]`를 사용하면 Klipper가 시작되지 않습니다. 이전에 남겨 둔 `tmc_autotune.cfg`, `tmc_current.cfg` 또는 `10_max_speed.cfg`이 있으면 삭제하세요.

자세한 내용은 [프린터 버전](design/printer_versions.md)을 참조하세요.

## TMC 자동 튜닝 {#tmc-autotune}

X축 및 Y축 TMC2240 스테퍼 드라이버의 SpreadCycle 초퍼 및 지연 레지스터를 조정합니다.

순정 `2.2.0` 펌웨어는 X축과 Y축의 TMC2240 드라이버를 SpreadCycle 모드로 실행하며 StealthChop 및 CoolStep 임계값은 활성화하지 않습니다. 원점 복귀 후 `SET_TMC_FIELDS`을 통해 `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2`, `SLOPE_CONTROL=2`을 적용합니다. 순정 SpreadCycle 모드에서는 StealthChop(`driver_PWM_*`)과 CoolStep(`driver_SE*`) 레지스터가 영향을 주지 않으므로 `tmc_autotune.cfg`은 이들을 제외하고 활성 SpreadCycle 매개변수(`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY`, `driver_IRUNDELAY`)만 유지합니다.

**동작:**
- `stepper_x` 및 `stepper_y`에서 `driver_HEND`을 순정 `8`에서 `9`으로 높입니다(원점 복귀 후 `SET_TMC_FIELDS` 매크로에도 반영)
- `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` 및 `driver_IRUNDELAY: 0`을 설정합니다
- 순정 `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1`, `driver_TPFD: 2`를 유지합니다

**위험:**
- 모터의 공진 특성이 바뀌거나 모터가 더 뜨거워질 수 있습니다
- 부하가 크면 토크가 줄거나 스텝이 누락될 수 있습니다
- 순정 기본값을 덮어쓰는 저수준 드라이버 매개변수를 변경합니다

**권장 사항:**
- 이 기능을 활성화하거나 비활성화한 뒤 모터 진동 보정(입력 셰이퍼 / `SHAPER_CALIBRATE`)을 다시 실행하세요
- 처음 사용할 때 모터 온도를 확인하세요
- 실제 작업 전에 간단한 출력으로 시험하세요
- 문제가 있으면 다시 비활성화하세요

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 세부 조정 → TMC 자동 튜닝**에서 설정하세요. 출력이 진행 중일 때는 차단됩니다.

## 드라이버 냉각 팬 가속 {#driver-fan-boost}

**설정 → 세부 조정 → 드라이버 냉각 팬 가속**은 기본적으로 꺼져 있습니다. TMC2240 메인보드에서는 X축과 Y축 드라이버의 온도에 따라 전원 팬 속도를 높일 수 있습니다. 더 뜨거운 드라이버를 기준으로 55 °C에서 최저 40%를 적용하고 75 °C에서 100%까지 올립니다. 52 °C 미만이거나 두 드라이버의 온도를 모두 읽을 수 없으면 최저 속도 제한을 해제합니다. 순정 노즐 규칙에 따라 이보다 높은 속도를 요청할 수 있습니다.

Klipper 콘솔에서 `DRIVER_FAN_STATUS`을 실행하면 두 온도, 가속 상태 및 전원 팬 속도를 확인할 수 있습니다. 드라이버가 뜨거울 때 팬 소음이 커질 수 있습니다.

## TMC 전류 감소 {#tmc-reduced-current}

X축과 Y축 스테퍼 모터의 구동 전류를 1.2A에서 1.0A로 낮춥니다.

**동작:**
- X축과 Y축 모터 전류를 1.0A로 줄입니다
- 모터 발열을 줄입니다
- 모터 작동 소음이 줄어듭니다

**위험:**
- 부하가 크거나 빠르게 움직일 때 스텝이 누락될 수 있습니다
- 부하가 큰 출력에서는 레이어가 밀릴 수 있습니다
- 가속도가 높으면 위치 정확도가 떨어질 수 있습니다

**권장 사항:**
- 이 기능을 활성화하거나 비활성화한 뒤 모터 진동 보정(입력 셰이퍼 / `SHAPER_CALIBRATE`)을 다시 실행하세요
- 활성화한 뒤 출력 품질을 확인하세요
- 레이어 밀림 또는 위치 문제가 있는지 확인하세요
- 이동에 문제가 생기면 비활성화하세요

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 세부 조정 → TMC 전류 감소**에서 설정하세요. 출력이 진행 중일 때는 차단됩니다.

## 최대 속도 {#max-speed}

XY 이동 한도를 높이고 툴 교체 속도를 높입니다. 이동 설정만 바꾸고 스테퍼 드라이버 레지스터는 건드리지 않으므로 센서 없는 원점 복귀에는 영향이 없습니다.

두 단계 모두 Snapmaker 출고 시 이동 한도를 초과합니다. 아래 표의 `Stock` 열은 정격 설정이고 그 오른쪽의 모든 값은 기기 사양을 벗어납니다. 이 수치는 커뮤니티에서 시험했으며 제조사 검증을 거치지 않았습니다. 속도가 빨라지는 만큼 마모도 늘어납니다.

값은 [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config)에서 가져왔습니다.

**두 단계:**

| | 순정 | 균형 | 고속 |
|---|---|---|---|
| 최대 XY 속도 | 500 mm/s | 600 mm/s | 750 mm/s |
| 최대 가속도 | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| 툴 교체 속도 | 400 mm/s | 550 mm/s | 700 mm/s |
| 저속 도크 진입 속도 | 60 mm/s | 40 mm/s | 60 mm/s |
| 도크에서 툴을 잡는 속도 | 10 mm/s | 30 mm/s | 50 mm/s |
| 툴 교체 가속도 | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**단계 선택:** `Balanced`로 시작하고 툴 교체가 안정적으로 작동할 때만 `Aggressive`로 전환하세요. `Balanced`의 도크 진입 속도는 의도적으로 순정보다 낮췄습니다. 이동 거리가 짧아 도크에 조금 느리게 접근하는 것이 정상입니다.

**요구 사항:**
- 도크 위치가 정확하게 보정되어 있어야 합니다
- 벨트 장력이 올바르게 설정되어 있어야 합니다
- 프린터의 입력 셰이퍼를 보정해야 합니다(`SHAPER_CALIBRATE` 실행)
- 순정 설정에서 툴 교체가 이미 안정적으로 작동해야 합니다

**위험:**
- 정격 한도를 초과해 프린터를 작동시키면 마모가 빨라집니다
- 도크 위치가 어긋나면 툴 도크와 충돌할 수 있습니다
- 부하가 크면 레이어가 밀리거나 스텝이 누락될 수 있습니다
- 드라이버와 모터의 온도가 더 높아집니다
- 입력 셰이퍼를 보정하지 않으면 링잉 등 출력 품질 문제가 생길 수 있습니다

**권장 사항:**
- 활성화하기 전에 프린터를 완전히 보정하세요
- `Balanced`와 작은 시험 출력으로 시작하고 처음 몇 번의 툴 교체를 지켜보세요
- 도크 정렬 문제나 레이어 밀림이 보이면 비활성화하세요

**참고:** 이 조정은 [TMC 전류 감소](#tmc-reduced-current)와 함께 사용할 수 없습니다. 높인 속도 한도에서 X/Y 모터를 1.0A로 구동하는 조합은 시험하지 않았습니다. 펌웨어 설정은 이 조합을 거부하고 먼저 비활성화할 항목을 알려 줍니다. [TMC 자동 튜닝](#tmc-autotune)은 최대 속도와 함께 사용할 수 있습니다. 두 기능이 공통으로 변경하는 설정은 더 이상 없습니다.

**설정:** 이 기능은 펌웨어 설정 웹 인터페이스에서**만** 설정할 수 있습니다. 수동 설정은 지원하지 않습니다.

## 가열 베드 유형 {#heated-bed-type}

설치된 가열 베드에 맞는 설정을 선택합니다. 기본값은 `Stock`이며, 해당 베드를 설치한 경우에만 `R3men Graphite Bed`을 선택하세요.

**동작:**
- 최대 온도 120°C를 포함해 R3men 서미스터 정의와 베드 히터 설정을 적용합니다
- Z축 엔드스톱과 최대 위치를 265 mm로 설정하고 주차 이동을 260.5 mm로 제한합니다
- 선택을 변경한 뒤 Klipper를 다시 시작합니다

**서미스터 참고 사항:** 순정과 R3men 베드 모두 표준 100K NTC 서미스터를 사용합니다. R3men 설정은 서로 다른 베타 값(`4157.62`)으로 의도적인 온도 측정 오프셋을 주므로 베드가 표시 온도보다 더 뜨겁게 작동합니다. R3men은 베드 모서리가 목표 온도에 도달하도록 이 오프셋을 추가했으며 [설치 안내](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1)에 값을 공개합니다. 순정 센서 표를 기준으로 계산한 결과는 다음과 같습니다.

| 표시 온도 | 실제 온도 |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C(한도) | 123.9°C |

R3men의 베드 정격은 최대 130°C입니다. R3men 설정은 선택 사항이며, 선택하면 R3men 서미스터 정의가 필요한 `sensor_type: R3men_bed`이 설정됩니다. R3men 옵션은 앞서 설명한 히터 및 Z축 설정도 변경합니다.

다른 R3men 설정은 유지하면서 베타 값 오프셋만 해제하려면 다음 단계를 따르세요.
1. 펌웨어 설정에서 `R3men Graphite Bed`을 선택하세요
2. Fluidd 또는 Mainsail에서 `extended/klipper/r3men_bed.cfg`을 여세요
3. `sensor_type: R3men_bed`을 `sensor_type: Generic 3950`로 바꾸세요
4. 파일을 저장하고 Klipper를 다시 시작하세요

`Generic 3950`은 Klipper 내장 서미스터 유형으로 사용자 지정 정의가 필요하지 않습니다. 펌웨어 설정에서는 서미스터를 따로 선택할 수 없습니다. `R3men Graphite Bed`을 다시 선택하면 파일을 덮어쓰고 `sensor_type: R3men_bed`을 복원하므로 필요한 경우 다시 편집하세요.

**위험:**
- 다른 베드에서 R3men 설정을 선택하면 장착된 하드웨어에 맞지 않는 히터 및 Z축 설정이 적용됩니다
- 잘못된 히터 또는 Z축 설정은 위험한 가열이나 움직임을 일으킬 수 있습니다

**권장 사항:**
- 슬라이서의 프린터 설정에서 **출력 가능 높이**를 260.5 mm로 설정하세요. R3men 베드는 더 두꺼워 Z축 이동 범위가 줄어듭니다
- 선택하기 전에 R3men 흑연 가열 베드를 설치했는지 확인하세요
- 처음 베드를 가열하거나 Z축을 움직일 때 프린터를 주의 깊게 지켜보세요
- 순정 베드를 다시 장착할 때는 가열하거나 원점 복귀하기 전에 `Stock`을 선택하세요. 그전까지는 120°C 제한, 온도 오프셋, 265 mm Z축 높이가 계속 적용됩니다

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → Snapmaker 구성 요소 → 가열 베드 유형**에서 설치한 베드를 선택하세요. 경고를 확인하세요. 선택을 적용하려면 Klipper가 다시 시작됩니다.

## 개체별 출력 시 안전 일시 중지 {#print-by-object-safe-pause}

개체별 출력을 일시 중지하거나 재개할 때 툴헤드가 키가 큰 완성 개체와 충돌하지 않도록 합니다.

**동작:**
- `PRINT_START`에서 `INNER_PAUSE.max_printed_z`을 `0.0`로 초기화합니다
- 현재 Z값이 저장된 값보다 클 때마다 `SET_PRINT_STATS_INFO`의 `max_printed_z`을 높입니다. 따라서 개체마다 `CURRENT_LAYER`을 초기화하는 슬라이서도 추적 중인 높이를 지우지 못합니다
- 일시 중지하면 순정 하강 거리인 5 mm와 `max_printed_z`을 피하는 데 필요한 거리 및 설정한 여유 공간(기본 `2.0` mm 또는 `5.0` mm)을 더한 값 중 큰 값만큼 베드를 내립니다. 상한은 `move_z_max_heigh`입니다
- 재개 시 `XY_FIRST=1`을 `RESUME_BASE`에 전달하여 베드를 올리기 전에 툴헤드가 현재 개체 위로 수평 이동하게 합니다
- `Disabled`로 설정하면 `INNER_PAUSE`의 추가 Z축 여유 공간과 `INNER_RESUME`의 `XY_FIRST=1`을 모두 건너뛰어 순정 일시 중지 및 재개 동작을 복원합니다

**옵션:**
- `Enabled — 2 mm clearance`(기본값): 가장 높은 출력물 위로 2 mm의 여유 공간을 확보합니다
- `Enabled — 5 mm clearance`: 가장 높은 출력물 위로 5 mm의 여유 공간을 확보합니다
- `Disabled`: 일시 중지 시 순정 하강 거리, 재개 시 대각선 이동을 사용합니다

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 출력 환경설정 → 개체별 출력 시 안전 일시 중지**에서 설정하세요. 출력이 진행 중일 때는 차단됩니다.

## Klipper 수명 주기 후크 {#klipper-lifecycle-hooks}

Klipper 확장 모듈 `print_hooks`(`RUN_PRINT_HOOKS`)을 통해 `_PRINT_START_`, `_PRINT_END_` 및 `_CANCEL_PRINT_` 접두사로 등록된 사용자 정의 `gcode_macro` 후크를 실행합니다. 매크로 예시는 [Klipper 출력 후크](klipper_hooks.md)를 참조하세요.

**동작:**
- 일치하는 후크를 매크로 이름 기준 알파벳순으로 실행합니다
- 후크마다 별도의 오류 처리기로 격리합니다. 후크 하나가 실패하면 오류를 로그와 콘솔에 기록하고 나머지 후크와 호출한 매크로는 계속 실행합니다
- 취소 후크가 실행되기 전에 히터가 꺼지도록 `CANCEL_PRINT`의 `TURN_OFF_HEATERS` 이후에 `_CANCEL_PRINT_` 후크를 실행합니다
- `fluidd.cfg`의 후크 호출을 `{% if 'print_hooks' in printer %}`로 보호하므로 설정이 없어도 알 수 없는 명령 오류가 발생하지 않습니다

**옵션:**
- `Enabled (Error-Isolated)`(기본값): `extended/klipper/01_print_hooks.cfg`에 `enabled: True`를 설정합니다
- `Disabled`: `extended/klipper/01_print_hooks.cfg`에 `enabled: False`를 설정하여 모든 수명 주기 후크를 건너뜁니다

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 세부 조정 → Klipper 수명 주기 후크**에서 설정하세요. 출력이 진행 중일 때는 차단됩니다.

## 적응형 메시용 개체 처리 {#object-processing-for-adaptive-mesh}

적응형 메시 기능을 지원하기 위해 Moonraker 파일 관리자의 개체 처리를 활성화합니다.

**동작:**
- G-code 파일을 처리해 개체 정보를 추출합니다
- 적응형 메시 레벨링을 위한 경계를 생성합니다
- 개체별 출력 설정과 제어를 지원합니다

**위험:**
- 100 MB를 초과하는 큰 G-code 파일은 처리에 매우 오래 걸릴 수 있습니다
- 파일 업로드가 오래 지연될 수 있습니다
- 출력을 전송할 때 Snapmaker Orca의 진행률이 100%에 오래 머물 수 있습니다
- 파일을 처리하는 동안 메모리를 많이 사용합니다
- 출력 시작이 지연될 수 있습니다

**중요:**
- 이 설정만 활성화해서는 적응형 메시를 사용할 수 없습니다
- 슬라이서의 시작 G-code도 `BED_MESH_CALIBRATE ADAPTIVE=1`을 사용하도록 바꿔야 합니다
- 이렇게 하면 Klipper가 개체를 출력할 영역에서만 메시를 측정합니다

**권장 사항:**
- **권장 방법:** 이 옵션 대신 슬라이서 설정에서 `Exclude Object`을 활성화하세요
- 슬라이서가 생성한 개체 레이블이 더 안정적이며 서버 측 처리가 필요하지 않습니다
- 슬라이서가 개체 제외를 지원하지 않을 때만 Moonraker의 개체 처리를 활성화하세요
- 큰 G-code 파일을 자주 출력한다면 비활성화하세요
- 활성화한 뒤 파일 업로드 시간을 확인하세요
- 처리가 너무 느리면 큰 모델을 더 작은 출력으로 나누는 것을 고려하세요

**설정:** 이 기능은 펌웨어 설정 웹 인터페이스에서**만** 설정할 수 있습니다. 수동 설정은 지원하지 않습니다.

## 자동 베드 레벨링 강제 적용 {#force-auto-bed-leveling}

프린터의 베드 메시 보정 환경설정을 덮어써 모든 출력이 시작되기 전에 베드 메시를 실행합니다.

- **전체 메시 강제 적용**: 출력할 때마다 먼저 전체 베드 메시를 실행합니다(`extended/klipper/bed_leveling_force.cfg`).
- **적응형 메시 강제 적용**: 출력 개체가 차지하는 영역만 측정합니다(`extended/klipper/bed_leveling_adaptive_force.cfg`). 적응형 메시에서 Klipper가 개체 경계 데이터를 받으려면 슬라이서의 **Exclude Object**를 켜야 합니다. 그렇지 않으면 전체 메시를 사용합니다.
- **비활성화됨**(기본값): 일반 Snapmaker 출력 환경설정을 따릅니다.

**설정 → 출력 환경설정 → 베드 메시 보정 강제 적용**에서 설정하세요. 출력이 진행 중일 때는 차단됩니다.

## 타임랩스 강제 적용 {#force-timelapse}

`TIMELAPSE_START`이 Snapmaker 타임랩스 환경설정을 무시하도록 허용합니다. 슬라이서가 타임랩스 매크로를 호출할 때마다 타임랩스를 기록합니다(`extended/klipper/timelapse_force.cfg`).

슬라이서가 두 방식을 모두 지원하면 일반 모드에서는 레이어가 바뀔 때마다 촬영합니다. 부드러운 모드에서는 먼저 헤드를 대기 위치로 옮깁니다. 녹화를 강제해도 방식이 선택되거나 누락된 매크로가 추가되지는 않습니다.

슬라이서의 G-code가 `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME`, `TIMELAPSE_STOP`을 호출해야 합니다.

**설정 → 출력 환경설정 → 타임랩스 강제 적용**에서 설정하세요(기본값 `disabled`). 출력이 진행 중일 때는 차단됩니다.

## 스마트 유량 보정 {#smart-flow-calibration}

마지막 유량 보정 성공 이후 로드된 필라멘트를 빼거나 제거하거나 편집하거나 다시 할당하지 않은 툴헤드는 출력 전 유량 보정을 건너뜁니다.

**동작:**
- 공급 경로 상태와 필라멘트 식별 정보를 추적합니다. `print_task_config`에 정의된 `filament_spool_id`도 포함하므로 SpoolLink에서 직접 할당하면 해당 경로의 보정이 무효화됩니다
- `_PRINT_START_SMART_FLOW`과 보정 및 예열 래퍼 내부에서 경로 검증을 실행하므로 Klipper 수명 주기 후크가 비활성화되어 있어도 작동합니다
- 유량 보정에 성공한 경우(`flow_calibrator.py`의 `SUCCESS=1`)에만 경로를 유효하다고 기록하므로 대체 기본값이 캐시에 들어가지 않습니다
- `klipper.d/20-smart-flow-vars.sh`가 관리하는 별도의 `smart_flow_save_variables.cfg` 심볼릭 링크를 사용합니다. 다른 활성 설정(예: `multiACE`)에서 이미 정의했으면 `[save_variables]`을 추가하지 않습니다
- `SMART_FLOW_RESET` 및 `SMART_FLOW_MARK_VALID` 매크로를 제공하며 둘 다 선택 사항인 `EXTRUDER=0..3` 매개변수를 받습니다

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 출력 환경설정 → 스마트 유량 보정**에서 설정하세요(기본값 `disabled`). 출력이 진행 중일 때는 차단됩니다.

## 노즐 빠른 냉각 {#fast-nozzle-cooldown}

정밀 Z축 원점 복귀 전 최종 노즐 냉각을 부품 냉각 팬으로 보조하는 실험적 기능입니다. **설정 → 출력 환경설정 → 노즐 빠른 냉각**에서 활성화하세요. 기본적으로 꺼져 있으며 출력 중에는 설정을 바꿀 수 없습니다.

슬라이서의 시작 G-code에서 `FINELY_CLEAN_NOZZLE_STAGE_2` 이후, 정밀 `G28 Z` 이전에 있는 활성 노즐의 마지막 `M109`을 찾으세요. 슬라이서의 목표 온도를 유지한 채 해당 대기만 `FAST_NOZZLE_COOLDOWN S=<temperature>`로 바꾸세요. 예를 들어 `M109 S130`을 `FAST_NOZZLE_COOLDOWN S=130`으로 바꿉니다. 노즐 청소 단계 두 개, 보조 팬 명령, 원점 복귀 및 프로빙 단계는 모두 유지하세요.

이 명령은 같은 온도에서 순정 `M109` 대기를 실행합니다. 설정이 켜져 있으면 냉각 중에 부품 냉각 팬도 작동시키며 목표 온도보다 약 5 °C 높을 때 이전 속도로 되돌립니다. `[fast_nozzle_cooldown]` 설정 옵션 `settle_margin`으로 이 온도 차이를 °C 단위로 지정합니다. 툴 교체와 유량 보정 대기를 포함한 다른 `M109` 명령은 유지하세요.

## 배기 팬 제어 {#exhaust-fan-controls}

챔버 보온 모드에서 공기 정화 장치의 배기 팬 속도를 수동으로 고정하거나 최소 풍량을 설정하는 선택 기능을 추가합니다.

**동작:**
- **수동 배기 팬 속도 유지**: 챔버 모드가 활성화된 상태에서 `exhaust_fan`에 보낸 수동 속도 명령(`0%` 포함)이나 `control/purifier`을 통한 수동 속도 명령은 모드가 유휴 상태로 돌아가거나 출력이 멈추거나 `SET_PURIFIER EXHAUST_LOCK=0`을 실행할 때까지 유지됩니다. 챔버가 임계 온도에 도달하면 팬은 여전히 최대 속도로 올라가고 임계 온도 경보가 출력을 일시 중지합니다
- **최소 배기 팬 속도**: 수동 고정이 활성화되어 있지 않을 때 예열 모드와 고온 챔버 모드에서 배기 팬을 `0%` 대신 `10%`, `20%` 또는 `30%`으로 유지합니다

**설정:** 펌웨어 설정 웹 인터페이스의 **설정 → 출력 환경설정 → 수동 배기 팬 속도 유지** 및 **최소 배기 팬 속도**에서 설정하세요(기본값 각각 `disabled`, `0%`). 출력이 진행 중일 때는 차단됩니다.

## 출력 시작 단계 {#print-start-steps}

OrcaSlicer의 U1 프로필은 출력을 시작할 때 순정 펌웨어의 명령 세 개를 호출합니다. 이 명령은 출력에 사용하는 툴헤드에 적용됩니다. 프린터가 파일에서 해당 툴헤드를 읽으므로 OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca, 터치스크린 중 어디에서 출력을 시작해도 동일하게 작동합니다.

| 명령 | 기능 |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | 각 툴헤드를 한 번씩 장착합니다. 툴헤드당 약 5초가 걸립니다 |
| `SM_PRINT_AUTO_FEED` | 피더에는 있지만 툴헤드에는 없는 필라멘트를 로드합니다 |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | 툴헤드를 처음 사용할 때 필라멘트 20 mm를 퍼지합니다. 툴헤드당 약 15초가 걸립니다 |

OrcaSlicer의 혼합 `0.4+0.6 nozzle` 프로필에는 이 명령이 없습니다. 사용하려면 0.4 mm 프로필에서 시작 G-code와 필라멘트 교체 G-code를 복사하세요.

각 명령에는 **설정 → 출력 환경설정** 아래에 설정이 있으며 기본으로 켜져 있습니다. 출력이 진행 중일 때는 차단됩니다.

| 설정 | 끈 경우 |
|---|---|
| 출력 시작 시 툴헤드 점검 | 장착할 수 없는 툴헤드는 출력 중 처음 사용할 때 드러납니다 |
| 출력 시작 시 필라멘트 로드 | 로드되지 않은 툴헤드를 처음 사용할 때 출력이 일시 중지됩니다. 필라멘트 소진 후 재개할 때는 여전히 새 스풀을 로드합니다 |
| 첫 사용 시 퍼지 | 각 툴헤드의 첫 선이 얇게 나올 수 있습니다 |

퍼지를 끄면 출력 전에 퍼지를 위해 노즐을 출력 온도까지 가열했다가 다시 식히는 과정(약 1분)도 건너뜁니다. 첫 `G28 Z` 전에 압출하는 시작 G-code는 변경되지 않습니다.

## 메인보드 온도 센서 {#mainboard-temperature-sensor}

Klipper의 `temperature_host` 센서를 사용하는 `[temperature_sensor Mainboard]` 항목을 추가해 대시보드에 주 프로세서 온도를 표시합니다.

- 범위: `0`~`100` °C(Klipper는 `100` °C를 초과하면 종료)
- **설정 → 세부 조정 → 메인보드 온도 센서**에서 설정하세요(기본값 `disabled`). 출력이 진행 중일 때는 차단됩니다.

## Z축 가속도 {#z-acceleration}

`[printer] max_z_accel`을 순정 `500` mm/s²에서 `300`, `200` 또는 `100` mm/s²로 바꿔 Z 홉 소음을 줄입니다.

- **설정 → 세부 조정 → Z축 가속도**에서 설정하세요(기본값 `stock`). 출력이 진행 중일 때는 차단됩니다.

## 유휴 시간 제한 {#idle-timeout}

`[idle_timeout] timeout`을 순정 `5`분(`300`초)에서 `10`, `20`, `30` 또는 `60`분(`600`, `1200`, `1800` 또는 `3600`초)으로 바꿉니다.

- **설정 → 세부 조정 → 유휴 시간 제한**에서 설정하세요(기본값 `stock`). 출력이 진행 중일 때는 차단됩니다.

## 원호 해상도 {#arc-resolution}

`[gcode_arcs] resolution`을 순정 `0.5` mm에서 `0.1` mm로 바꿔 원호를 더 잘게 나눕니다. 원호 이동이 빽빽할 때 호스트 CPU를 조금 더 사용합니다.

- **설정 → 세부 조정 → 원호 해상도**에서 설정하세요(기본값 `stock`). 출력이 진행 중일 때는 차단됩니다.

## 입력 셰이퍼 그래프 {#input-shaper-graphs}

`[resonance_tester] debug: 1`을 활성화하여 `SHAPER_CALIBRATE` 및 `TEST_RESONANCES`에서 셰이퍼 CSV 요약을 기록하게 합니다. Python에 `matplotlib`가 설치되어 있으면 PNG 그래프도 기록합니다.

- 옵션을 켜면 `python3`에서 `matplotlib`를 확인하고 PNG 출력이 가능한지 알려 줍니다
- `TEST_RESONANCES` 중에 `debug: 1`가 더 이상 `TypeError` 종료를 일으키지 않도록 Klipper 패치 `14_resonance_tester_debug_shapers.patch`을 포함합니다
- **설정 → 세부 조정 → 입력 셰이퍼 그래프**에서 설정하세요(기본값 `disabled`). 출력이 진행 중일 때는 차단됩니다.

## 설정 방법 {#how-to-configure}

1. 프린터의 웹 인터페이스(Fluidd 또는 Mainsail)를 여세요
2. 메뉴에서 **펌웨어 설정**으로 이동하세요
3. **설정 → 세부 조정**으로 이동하세요
4. 조정 항목마다 원하는 옵션을 선택하세요
5. 경고 대화 상자가 표시되면 확인하세요
6. 변경 사항을 적용하기 위해 Klipper가 자동으로 다시 시작됩니다

Klipper가 다시 시작되면 변경 사항이 즉시 적용됩니다. 프린터를 재부팅할 필요는 없습니다.

## 기술 세부 정보 {#technical-details}

이 조정은 `/oem/printer_data/config/extended/`에 있는 설정 파일을 추가, 갱신 또는 제거하는 방식으로 작동합니다.
- `klipper/01_print_hooks.cfg` - Klipper 수명 주기 후크 활성화 또는 비활성화 설정(`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - 개체별 출력 시 안전 일시 중지 재정의 심볼릭 링크(`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, 기본 2 mm에는 없음)
- `klipper/smart_flow_calibration.cfg` 및 `klipper/smart_flow_save_variables.cfg` - 스마트 유량 보정 매크로와 조건부 `[save_variables]` 심볼릭 링크
- `klipper/fast_nozzle_cooldown.cfg` - `FAST_NOZZLE_COOLDOWN`에 팬 보조 활성화
- `klipper/purifier_exhaust_manual_lock.cfg` 및 `klipper/purifier_exhaust_min_*.cfg` - 배기 팬 고정 및 최소 속도 재정의
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - 선택 사항인 Klipper 세부 조정
- `klipper/tmc_autotune.cfg` - TMC 자동 튜닝의 SpreadCycle 매개변수
- `klipper/tmc_current.cfg` - 전류 감소 설정
- `klipper/10_max_speed.cfg` - 최대 속도의 이동 한도 및 툴 교체 속도(두 단계 모두 같은 파일에 설치)
- `klipper/r3men_bed.cfg` - R3men 흑연 베드 히터 및 Z축 설정
- `moonraker/object_processing.cfg` - Moonraker 개체 처리 설정
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - 꺼 둔 출력 시작 단계

파일이 있으면 프린터 기본 설정에 자동으로 포함됩니다. 펌웨어 설정 인터페이스가 수동 변경 사항을 덮어쓸 수 있습니다.

R3men 서미스터 정의는 펌웨어가 별도로 제공하며 Klipper 설정에 포함됩니다.
