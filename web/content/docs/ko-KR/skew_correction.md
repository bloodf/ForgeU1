---
title: "직각도 보정"
---

# 직각도 보정 {#skew-correction}

U1용 Klipper에는 Klipper의 `skew_correction` 모듈([Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)의 `klippy/extras/skew_correction.py`)이 포함되어 있습니다. 확장 펌웨어에서는 `extended/klipper/`에서 모듈을 활성화하고 [출력 훅](klipper_hooks.md)을 사용해 출력 시작 시 보정값을 불러올 수 있습니다.

## 측정 {#measure}

`extended/klipper/skew_correction.cfg`을 만들어 다음 한 줄만 넣고 Klipper를 다시 시작하세요.

```cfg
[skew_correction]
```

보정을 적용하지 않은 상태로 모듈을 로드하고 직각도 보정 명령을 추가합니다. Klipper의 [직각도 보정 안내서](https://www.klipper3d.org/Skew_Correction.html)에 따라 보정용 정사각형을 출력한 뒤 캘리퍼스로 대각선 `AC`과 `BD`, 변 `AD`을 측정하세요. 그런 다음 콘솔에서 측정값을 mm 단위로 넣어 다음 명령을 실행하세요.

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

직각도 오차를 라디안과 도 단위로 표시합니다. 설정은 바뀌지 않습니다.

## 설정 {#configure}

같은 파일에 라디안 값을 `xy_skew`에 넣은 프로필과 다음 훅을 추가하세요.

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Klipper를 다시 시작하세요. 보정은 `PRINT_START`이 끝난 시점부터 `PRINT_END` 또는 `CANCEL_PRINT`이 시작될 때까지 적용됩니다. 출력 중에 `GET_CURRENT_SKEW`를 실행해 확인하세요.

## 참고 사항 {#notes}

- 훅에는 `SET_SKEW XY=...` 대신 `SKEW_PROFILE LOAD`을 사용하세요. U1 모듈에서 `SET_SKEW XY=...`은 `gcode_move` 위치를 초기화하지 않습니다. 그래서 다음 이동 명령에 `X`와 `Y`이 모두 명시되어 있지 않으면 헤드가 X축으로 밀릴 수 있습니다. `SKEW_PROFILE LOAD`와 `SET_SKEW CLEAR=1`은 위치를 초기화합니다.
- `extruder.py`에서 툴을 교체할 때는 `toolhead.manual_move`로 헤드를 움직입니다. 이 방식은 `gcode_move` 좌표 변환을 건너뛰므로 해당 이동에는 보정이 적용되지 않습니다.
- 출력 오류가 발생하면 `[virtual_sdcard]`이 `CANCEL_PRINT`(`fluidd.cfg`의 `on_error_gcode`)를 실행하므로 취소 훅이 보정을 해제합니다. 출력을 일시 중지하면 보정이 유지됩니다.
- 다시 측정하려면 `_PRINT_START_SKEW` 매크로를 삭제하고 Klipper를 다시 시작한 뒤 보정용 정사각형을 출력하세요.

## 관련 문서 {#see-also}

- [Klipper 및 Moonraker 사용자 include 파일](klipper_includes.md)
- [Klipper 출력 훅](klipper_hooks.md)
