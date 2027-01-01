---
title: "프린터 버전"
---

# 프린터 버전 {#printer-versions}

U1에는 두 종류의 메인보드가 있습니다. `S60klipper`은 메인 MCU의 칩 모델을 읽어 Klipper 설정을 선택합니다. `S99firmware-config`은 같은 모델을 읽고 플래그 파일을 생성해 기능이 메인보드를 구분할 수 있게 합니다.

| 플래그 | 메인 MCU | Klipper 설정 | X, Y, Z 드라이버 |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240(X, Y), TMC2209(Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

칩 모델은 `/home/lava/bin/systemUpgrade.sh show-model mcu0`이 출력하는 모델입니다. 펌웨어 파일 이름과 다를 수 있습니다. `printer-v1`의 순정 파일은 `at32f403a.bin`이지만 `stm32f103xe`로 보고됩니다.

## 기타 모델 {#other-models}

다른 모델에는 플래그를 만들지 않고 모델이 포함된 경고를 기록합니다. `S60klipper`은 해당 보드에서도 `printer.cfg`로 Klipper를 시작합니다. 새 메인보드를 지원하려면 `S99firmware-config`의 `detect_printer_version`과 위 표에 모델을 추가하세요.

## 플래그가 유지되는 동안 {#when-the-flags-exist}

- `S99firmware-config`은 시작할 때마다 웹 인터페이스보다 먼저 플래그 하나를 생성합니다. 재부팅하면 플래그가 사라집니다.
- 예를 들어 Klipper가 중지되고 MCU가 꺼져 있어 모델을 읽지 못하면 약 5초 동안 재시도합니다.
  인식하지 못하는 모델은 재시도하지 않습니다.
- 메인보드를 식별하지 못하면 경고를 기록하고, 이전 실행 때 만든 플래그가 있으면 유지합니다.
- 플래그가 없으면 특정 버전 전용 기능은 표시되지 않습니다.
- Klipper는 플래그를 만들기 전에 시작하므로 `klipper.d` 훅에서 플래그를 사용하지 마세요.

## 버전별 기능 지정 {#marking-a-feature}

특정 버전에서만 설정을 표시하려면 `firmware-config` 함수에 `if`를 설정하세요.

```yaml
if: test -e /var/run/printer-v1
```

`gd32h757` 메인보드 전용 기능에는 `printer-v2`을 사용하세요. 항상 해당 플래그가 있는지 검사하세요. 반대쪽 플래그의 부재를 검사하면 안 됩니다. 다른 조건과는 목록이나 `any`/`all`로 결합하세요([Firmware Config 함수](../development.md#firmware-config-functions) 참조).

`if`는 설정을 숨기는 역할만 합니다. 설정이 이미 생성한 파일은 제거하지 않습니다.

## Klipper 설정 변경 {#changing-the-klipper-config}

`printer.cfg`용 패치는 `printer_v2.cfg`에 적용되지 않습니다. 두 파일을 각각 패치하고 각 순정 파일의 핀 정의를 사용하세요. `extended/klipper/`의 파일은 두 버전에서 로드되므로 파일을 생성하는 설정을 특정 버전으로 제한하지 않았다면 양쪽에 모두 있는 섹션만 사용해야 합니다.
