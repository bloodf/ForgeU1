---
title: "Klipper 출력 훅"
---

# Klipper 출력 훅 {#klipper-print-hooks}

ForgeU1은 `fluidd.cfg`에 패치를 적용해 `PRINT_START`, `PRINT_END`, `CANCEL_PRINT`용 훅을 추가합니다. 기능과 사용자 매크로는 순정 매크로를 수정하지 않고도 출력 단계별 이벤트에 대응할 수 있습니다.

## 작동 방식 {#how-it-works}

`print_hooks`이 로드되어 있으면 패치된 매크로는 `PRINT_START`의 끝, `PRINT_END` 내부, `CANCEL_PRINT` 내부에서 `klippy/extras/print_hooks.py`가 제공하는 `RUN_PRINT_HOOKS`를 호출합니다. 일치하는 `gcode_macro`는 각각 독립적으로 실행됩니다. 훅이 실패하면 오류를 기록하고 콘솔에 메시지를 표시합니다. 뒤따르는 훅과 `TURN_OFF_HEATERS`, `CANCEL_PRINT_BASE`는 계속 실행됩니다.

| 이벤트 | 훅 접두사 | 호출 시점 |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | 원래 동작 **이후** |
| `PRINT_END` | `_PRINT_END_` | 원래 동작 **이전** |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | `CANCEL_PRINT_BASE`, `M400`, `TURN_OFF_HEATERS` **이후** |

`_PRINT_END_`은 정리 훅이 종료 전에 끝날 수 있도록 헤드를 대기 위치로 옮기고 히터를 끄기 전에 실행됩니다. `_CANCEL_PRINT_`는 `CANCEL_PRINT_BASE`, `M400`, `TURN_OFF_HEATERS` 이후에 실행되므로 취소 훅이 실행될 때는 히터가 이미 꺼져 있습니다.

펌웨어 설정의 **세부 설정 > Klipper 수명 주기 훅**에서 기능을 켜거나 끌 수 있습니다(`extended/klipper/01_print_hooks.cfg`의 `[print_hooks] enabled`).

## 훅 등록 {#registering-a-hook}

Klipper가 읽는 `.cfg` 파일에 해당 접두사로 시작하는 `gcode_macro`를 만드세요. `extended/klipper/`에 두는 것을 권장합니다.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

기존 매크로를 수정할 필요가 없습니다. 실행 중에 현재 설정에서 훅을 찾습니다.

## 훅 실행 순서 {#hook-ordering}

`printer.lookup_objects('gcode_macro')`을 통해 훅을 찾고 매크로 이름의 사전순으로 실행합니다. 훅 간 실행 순서가 중요하면 매크로 이름에 `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`처럼 숫자 접두사를 붙이세요.

## 매개변수 전달 {#passing-parameters}

훅은 매개변수를 받지 않습니다. 베드 온도처럼 슬라이서가 제공하는 값이 필요하면 `printer.configfile.settings`이나 공유 `gcode_macro` 변수에서 읽으세요.

## 예시: 챔버 LED {#example-cavity-led}

출력이 시작되면 챔버 LED를 켜고, 끝나거나 취소되면 끕니다.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
