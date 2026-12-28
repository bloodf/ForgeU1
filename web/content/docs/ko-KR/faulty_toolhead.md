---
title: "고장 난 툴헤드 우회"
---

# 고장 난 툴헤드 우회 {#faulty-toolhead-bypass}

이 펌웨어는 툴헤드가 고장 난 Snapmaker U1 프린터에 두 가지 펌웨어 설정 복구 옵션을 추가합니다.

- **서미스터 우회**: 툴헤드에서 오류 `0003-0523-0000-0002`이 발생했을 때 사용합니다.
  MCU는 살아 있어 USB로 통신하지만 서미스터가 고장 난 경우입니다. Snapmaker 공식 안내서 <https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead>을 바탕으로 합니다.
- **MCU 우회(연결 끊김)**: 툴헤드의 MCU 자체가 고장 났거나
  USB 케이블이 완전히 분리되어 Klipper가 MCU와 전혀 통신할 수 없을 때 사용합니다. 순정 Klipper는 이를 프린터 전체의 치명적 오류로 처리하므로 이 우회가 없으면 툴헤드 보드 하나의 고장으로 4개 모두를 사용할 수 없습니다. 해당 툴헤드의 `[mcu]`이 실제 보드 대신 소프트웨어 시뮬레이터를 가리키게 하여 Klipper가 부팅되도록 합니다([툴헤드 MCU 시뮬레이터](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) 참조).

## 경고 {#warning}

두 우회는 고장 난 부품을 교체하거나 다시 연결할 때까지 프린터를 부팅하고 나머지 툴헤드를 계속 사용하는 용도로만 제공됩니다.

- **서미스터 우회**: 고장 난 툴헤드를 가열하거나 출력에 사용하지 마세요.
  우회가 활성화된 동안 적용됩니다.
- **MCU 우회(연결 끊김)**: 이 우회는 툴헤드의 스테퍼 모터와 히터를
  완전히 비활성화합니다. 가열을 피해야 하는 수준을 넘어 이동, 압출, 가열 자체가 불가능합니다. **활성화하기 전에 툴헤드를 도크에 정확히 끼우거나 프린터에서 분리하세요. 이 우회를 사용하면 Klipper는 항상 툴헤드가 도크에 있다고 판단합니다.**
- 수리가 끝나면 우회를 다시 비활성화하세요.

## 설정 {#configure}

1. 프린터 화면에서 고급 모드를 활성화하세요.
2. `http://<printer-ip>/firmware-config/`을 여세요.
3. **설정 → 문제 해결**로 이동하세요.
4. 문제가 있는 각 툴헤드의 행을 사용하세요.
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` 또는 `Faulty Toolhead 4`.
5. 해당 행의 **정상**을 **서미스터 우회**(MCU 정상,
   서미스터 고장) 또는 **MCU 우회(연결 끊김)**(MCU 고장 또는 케이블 분리)로 바꾸세요.
6. 펌웨어 설정이 해당하는 경우 툴헤드 시뮬레이터를 다시 시작하며
   Klipper도 자동으로 다시 시작합니다.

고장 난 부품을 교체한 뒤 되돌리려면 해당 툴헤드 행을 모두 **정상**으로 설정하세요.

## 서미스터 우회가 바꾸는 항목 {#what-bypass-thermistor-changes}

선택한 툴헤드에 다음 재정의를 적용합니다.

- 압출기 온도 `sensor_pin`을 `PC5`로 다시 매핑합니다
- 압출기의 `max_temp`을 `999`로 높입니다
- Klipper가 `0`을 거부하므로 압출기의 `max_power`을 `0.000001`로 설정합니다
- 해당 노즐 냉각 팬의 `heater_temp`을 `999`로 설정합니다
- 해당 노즐 냉각 팬의 `fan_speed`을 `0`로 설정합니다
- 마지막 `stepped_temp_table` 항목을 `260, 0.9`에서 `260, 0`으로 바꿉니다

툴헤드 매핑:

- 툴헤드 1 → `[extruder]` 및 `[heater_fan e0_nozzle_fan]`
- 툴헤드 2 → `[extruder1]` 및 `[heater_fan e1_nozzle_fan]`
- 툴헤드 3 → `[extruder2]` 및 `[heater_fan e2_nozzle_fan]`
- 툴헤드 4 → `[extruder3]` 및 `[heater_fan e3_nozzle_fan]`

## MCU 우회(연결 끊김)가 바꾸는 항목 {#what-bypass-mcu-disconnected-changes}

선택한 툴헤드에 다음 재정의를 적용합니다.

- `[mcu eN]`의 `serial`이 더미 MCU 시뮬레이터 프로세스를 가리키도록 바꿉니다.
  연결이 끊긴 실제 USB 시리얼 장치를 대체합니다.
- `[park_detector extruderN]`의 도크 센서 `pin`가 시뮬레이터를 가리키도록 바꿉니다.
  프린터에서 툴헤드를 실제로 분리해도 도크에 있는 것으로 판단하므로 “Toolhead Swapping Anomaly ... detached” 오류를 방지합니다.
- 압출기의 `max_temp`을 `999`로 높입니다
- Klipper가 `0`을 거부하므로 압출기의 `max_power`을 `0.000001`로 설정합니다
- 해당 노즐 냉각 팬의 `heater_temp`을 `999`로 설정합니다
- 해당 노즐 냉각 팬의 `fan_speed`을 `0`로 설정합니다
- 마지막 `stepped_temp_table` 항목을 `260, 0.9`에서 `260, 0`으로 바꿉니다

툴헤드 매핑:

- 툴헤드 1 → `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- 툴헤드 2 → `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- 툴헤드 3 → `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- 툴헤드 4 → `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

시뮬레이터 자체의 작동 방식은 [툴헤드 MCU 시뮬레이터](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)를 참조하세요.

## 구현 참고 사항 {#implementation-note}

공식 안내서와 순정 U1의 `printer.cfg`에서 확인할 수 있는 내용은 다음과 같습니다.

- 공식 안내서에는 온도 센서 핀 접미사를 `PC5`으로 바꾸라고 되어 있습니다.
- 순정 U1 설정은 툴헤드별 MCU 핀 이름(`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- 따라서 이 펌웨어는 선택한 툴헤드에 따라 `e0:PC5`, `e1:PC5`,
  `e2:PC5` 또는 `e3:PC5`로 다시 매핑합니다.

활성 재정의의 설치 위치는 다음과 같습니다.

```text
/oem/printer_data/config/extended/klipper/
```

파일 이름 패턴:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

툴헤드마다 한 번에 재정의 하나만 활성화됩니다. **서미스터 우회**와 **MCU 우회(연결 끊김)** 사이를 전환하면 기존 재정의의 표시 파일이 제거됩니다. 서로 다른 툴헤드에는 서로 다른 우회를 동시에 활성화할 수 있습니다.
