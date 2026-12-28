---
title: "AFC-Lite 호환 구현"
---

# AFC-Lite 호환 구현 {#afc-lite-stub-implementation}

**실험 기능:** 예고 없이 제거될 수 있습니다.

## 개요 {#overview}

[ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/)을 모방하는 간단한 호환 계층입니다. Fluidd와 Mainsail에서 AFC 패널을 사용할 수 있도록 상태만 보고하며 실제 AFC 하드웨어를 제어하지 않습니다.

## 용도 {#why-this-exists}

`Fluidd/Mainsail` 인터페이스에서 U1 익스트루더를 관리할 수 있습니다.

## 제공 기능 {#what-it-provides}

**상태 표시**

- Fluidd 및 Mainsail 화면용 AFC 호환 상태 엔드포인트
- U1의 익스트루더 4개를 AFC 채널(E0~E3)에 매핑
- `print_task_config`의 필라멘트 정보 표시
- 툴별 채널을 선택할 수 있는 Fluidd 출력 시작 대화 상자(Moonraker는
  `filament_weights` 및 `filament_colors` 메타데이터를 보고합니다. 업데이트 전에 업로드한 파일의 메타데이터는 다시 스캔하세요.)

**매크로**

- `CHANGE_TOOL` — `AUTO_FEEDING` 호출
- `LANE_UNLOAD` — `AUTO_FEEDING UNLOAD=1` 호출
- `SET_COLOR` — `SET_PRINT_FILAMENT_CONFIG` 호출
- `SET_MATERIAL` — `SET_PRINT_FILAMENT_CONFIG` 호출
- `SET_MAP` — `SET_PRINT_EXTRUDER_MAP` 호출

## 제한 사항 {#limitations}

**지원하지 않는 기능**

- Spoolman 통합(향후 릴리스에서 지원 예정)
- 필라멘트 추적 및 데이터베이스
- 필라멘트 소진 시 사용할 채널 설정
- 익스트루더 하나를 여러 논리 툴에 매핑
- AFC 하드웨어(허브, 버퍼, 실제 장치)

**기술적 제한**

- AFC.cfg의 설정은 AFC-Lite에 적용되지 않습니다.
- AFC를 통해 RFID로 불러온 필라멘트의 색상이나 소재 등을 바꾸면 오류가 발생합니다.
- 무게는 1000 g으로 고정되어 바꿀 수 없습니다.
- 필라멘트 소진 시 사용할 채널을 바꿀 수 없습니다.
- 모든 필라멘트 작업은 U1 자체 `AUTO_FEEDING`을 사용합니다.
- 상태만 보고하며 실제 AFC를 제어하지 않습니다.

## 활성화 및 비활성화 {#enablingdisabling}

> **AFC Lite와 전체 AFC-Klipper-Add-On은
> 동시에 켤 수 없습니다.** 전체 애드온을 켜면 AFC Lite가 먼저 꺼집니다.
> 전체 애드온이 켜져 있는 동안 AFC Lite 활성화 요청은 거부됩니다.
> 전체 애드온을 먼저 끄세요.

Fluidd 또는 Mainsail 설정의 **통합 > Fluidd/Mainsail에서 AFC Lite**에서 켜거나 수동으로 켜세요.

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

끄려면 다음을 실행하세요.

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## 예시 {#examples}

**Snapmaker Orca 동기화**

![AFC와 Snapmaker Orca 동기화](images/afc_snpamaker_orca.gif)

**툴 재매핑**

![AFC 툴 재매핑](images/afc_tools.gif)

## 관련 문서 {#see-also}

- [Spoolman 통합](spoolman.md) — SpoolLink 구성 요소를 사용해 자동으로 스풀을 조회하고 카드 UID를 연결하며 활성 스풀을 추적합니다.
