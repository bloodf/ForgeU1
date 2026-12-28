---
title: "필라멘트 공급기"
---

# 필라멘트 공급기 {#filament-feeders}

U1에서 사용하는 필라멘트 피더 구성을 선택합니다. 구성별로 주로 다른 값은 **사전 공급 길이**입니다. 이는 필라멘트를 넣을 때 피더가 툴헤드 쪽으로 밀어 넣는 길이입니다. 순정 값은 950 mm이며 U1 내장 피더에 맞습니다. 피더를 툴헤드에서 더 멀리 옮기면 사전 공급 길이를 늘려야 필라멘트가 툴헤드에 도달합니다.

더 긴 경로를 지원하기 위해 `klippy/extras/filament_feed.py`의 `preload_length` 상한을 1500 mm에서 2500 mm로 늘립니다. 이 상한은 항상 적용됩니다. 순정 기본값인 950 mm는 그대로이므로 더 긴 값을 설정할 때만 차이가 생깁니다.

## 설정 {#configuration}

펌웨어 설정 웹 화면에서 **Snapmaker 구성 요소 → 필라멘트 피더**를 열어 구성을 선택하세요.

| 옵션 | 사전 공급 길이 | 용도 |
|---|---|---|
| 기본값 | 950 mm(순정) | U1 내장 피더 위치 |
| BIQU PopStation mini | 2000 mm | [BIQU PopStation mini](#biqu-popstation-mini)에 설치한 피더 |

**기본값** 외의 옵션을 선택하면 `extended/klipper/`에 설정 파일을 링크해 `[filament_feed left]`과 `[filament_feed right]` 모두의 `preload_length` 값을 덮어쓴 뒤 Klipper를 다시 시작합니다. `printer.cfg`는 수정하지 않습니다. 이 기능이 없는 펌웨어로 다운그레이드하면 다음 부팅에서 링크가 자동으로 제거됩니다.

> **해당 하드웨어를 설치한 경우에만 기본값 외의 옵션을 선택하세요.**
> 순정 피더 위치에서 사전 공급 길이를 늘리면 필라멘트가
> 툴헤드 안으로 세게 밀려 들어갈 수 있습니다.

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/)는 U1 아래에 놓는 필라멘트 보관 및 공급 장치입니다. U1의 피더를 이 장치의 서랍으로 옮겨 설치합니다.

BIQU 설정 안내서는 SSH로 접속하여 `touch /oem/.debug`을 수행하고, `filament_feed.py`의 한도를 2500으로 늘리고, `printer.cfg`에 `preload_length: 2000`을 설정하도록 안내합니다. 순정 펌웨어를 업데이트하면 이러한 편집 내용이 덮어써집니다. ForgeU1에서는 이 단계를 모두 건너뛰고 **Snapmaker 구성 요소 → 필라멘트 피더 → BIQU PopStation mini**를 선택하세요.

## 사용자 지정 사전 공급 길이 {#custom-preload-length}

필라멘트 경로에 맞는 옵션이 없으면 **필라멘트 피더**를 **기본값**으로 두고 Fluidd 또는 Mainsail에서 `extended/klipper/`에 설정 파일을 만드세요. [Klipper 사용자 include 파일](klipper_includes.md)을 참고하세요.

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

600에서 2500까지의 값을 사용할 수 있습니다. 저장한 뒤 Klipper를 다시 시작하세요.

## 문제 해결 {#troubleshooting}

**필라멘트가 툴헤드에 닿기 전에 멈춥니다.** **필라멘트 피더** 설정이 하드웨어와 일치하는지 확인하세요. 사용자 지정 파일을 쓴다면 `extended/klipper/`에 있고 확장자가 `.cfg`인지 확인하세요.

**Klipper가 `preload_length` 오류를 표시하며 시작하지 못합니다.** 값이 600~2500 mm 범위를 벗어났습니다.
