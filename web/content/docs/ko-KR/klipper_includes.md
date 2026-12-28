---
title: "Klipper 및 Moonraker 사용자 지정 포함 파일"
---

# Klipper 및 Moonraker 사용자 지정 포함 파일 {#klipper-and-moonraker-custom-includes}


Fluidd/Mainsail 웹 인터페이스를 통해 사용자 지정 Klipper 및 Moonraker 설정 파일을 추가합니다.

다음 위치의 설정 파일이 자동으로 포함됩니다.
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## 사용 방법 {#usage}

1. Fluidd 또는 Mainsail을 여세요(`http://<printer-ip>`)
2. **설정** 탭으로 이동하세요
3. **extended/klipper/** 또는 **extended/moonraker/** 폴더로 이동하세요
4. 사용자 지정 설정을 담은 `.cfg` 파일을 만드세요
5. 변경한 뒤 해당 서비스를 다시 시작하세요

### 예시: 사용자 지정 Klipper 매크로 {#example-custom-klipper-macro}

`extended/klipper/custom-macros.cfg`을 만드세요.

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

카메라 설정 예시는 [카메라 지원](camera_support.md#configuration)을 참조하세요.

## 중요 참고 사항 {#important-notes}

- `extended/klipper/` 및 `extended/moonraker/`의 모든 `.cfg` 파일이 자동으로 포함됩니다
- 설정 파일은 재부팅 후에도 유지됩니다.
- 자리 표시자 파일인 `00_keep.cfg`은 수정하거나 삭제하지 마세요.
- 설정이 잘못되면 Klipper와 Moonraker가 시작되지 않습니다.
- 출력 전에 변경 사항을 신중하게 테스트하세요.

## 설정 복구 {#configuration-recovery}

잘못된 설정으로 Moonraker가 작동하지 않아 프린터가 Wi-Fi에 연결되지 않으면 [펌웨어 설정 - 복구 및 초기화](firmware_config.md#recovery--reset)를 참고하세요.

## 관련 문서 {#see-also}

- [Klipper 출력 훅](klipper_hooks.md) - 사용자 include 파일에서 `PRINT_START`, `PRINT_END`, `CANCEL_PRINT` 이벤트에 대응하는 방법
