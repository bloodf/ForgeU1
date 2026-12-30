---
title: "외부 RFID 지원"
---

# 외부 RFID 지원 {#external-rfid-support}

이 문서는 ForgeU1의 외부 RFID 연동 계약을 정의합니다. 빌드 및 오버레이 작업 방식은 [소스에서 빌드](../development.md)를 참고하세요.

## `filament_detect` 필드 {#filament_detect-fields}

`filament_detect` 객체는 `FILAMENT_INFO_STRUCT`에 채널별 필라멘트 상태를 보관합니다. 같은 이름의 필드는 다음 위치에서 사용됩니다.

- `GET /printer/objects/query?filament_detect`이 `result.status.filament_detect.info[channel]`에서 반환
- `POST /printer/filament_detect/set`이 `info` 객체에서 허용(쓸 수 있는 필드만 허용하고 알 수 없는 키는 거부)

쓰기 가능한 필드:

| 필드 | 유형 | 허용 값 / 형식 | 비고 |
|---|---|---|---|
| `VENDOR` | `string` | 임의 문자열 | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | 다른 값도 허용하지만 RFID 프로토콜에는 매핑하지 않음 |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | 다른 값도 허용하지만 RFID 프로토콜에는 매핑하지 않음 |
| `RGB_1` | `int` | 정수 RGB 값 | |
| `RGB_2` | `int` | 정수 RGB 값 | 읽으려면 `COLOR_NUMS` >= 2 필요 |
| `RGB_3` | `int` | 정수 RGB 값 | 읽으려면 `COLOR_NUMS` >= 3 필요 |
| `RGB_4` | `int` | 정수 RGB 값 | 읽으려면 `COLOR_NUMS` >= 4 필요 |
| `RGB_5` | `int` | 정수 RGB 값 | 읽으려면 `COLOR_NUMS` >= 5 필요 |
| `MULTI_MODE` | `int` | `0` = 구간, `1` = 그라데이션 | 다색 표시 모드(Snapmaker 값), `filament_color_multi[channel].mode`로 보고 |
| `ALPHA` | `int` | 0..255의 정수 | |
| `HOTEND_MIN_TEMP` | `int` | 정수 | |
| `HOTEND_MAX_TEMP` | `int` | 정수 | |
| `BED_TEMP` | `int` | 정수 | |
| `CARD_UID` | `list[int]` | 바이트 정수 배열 | 실제 태그가 있음을 나타내며 필라멘트 데이터와는 별개 |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | 태그 하드웨어 유형이며 필라멘트 데이터와는 별개 |
| `SKU` | `int` | 정수 | |

읽기 전용 필드(쿼리가 반환하며 `set`은 받지 않음):

| 필드 | 비고 |
|---|---|
| `ARGB_COLOR` | 계산값: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `info`에 `CARD_UID` 외의 필라멘트 필드가 하나 이상 있으면 `true` |
| `CARD_EVENT_TIME` | `filament_detect/set` 또는 기본 M1/NTAG 하드웨어 읽기로 이 채널의 레코드를 마지막으로 기록했을 때의 `float`, `self.reactor.monotonic()` |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | 계산값: 제공된 `RGB_x` 필드의 수(최소 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## API 계약: `filament_detect/set` {#api-contract-filament_detectset}

엔드포인트:

- `POST /printer/filament_detect/set`

요청 형식:

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| 필드 | 필수 | 유형 | 허용 값 |
|---|---|---|---|
| `channel` | 예 | `int` | `0..3` |
| `info` | 아니요 | `object` | 아래 설정 동작 참고 |
| `clear` | 아니요 | `int` 또는 `bool` | `0`(기본값) 또는 `1`. `1`이면서 필라멘트 필드가 없으면 `print_task_config`에서도 슬롯을 비움 |

응답:

- 성공: `{"state": "success"}`
- 오류: `{"state": "error", "message": "..."}`

### 설정 동작 {#set-semantics}

엔드포인트는 `info`에 포함된 필라멘트 필드에 따라 네 가지 모드로 동작합니다. `CARD_UID`은 각 모드와 독립적입니다. 태그에 필라멘트 데이터가 없어도 실제 태그가 있음을 기록하기 위해 어느 모드에서든 사용할 수 있습니다.

| 모드 | `info` 내용 | `OFFICIAL` | 업데이트 방식 |
|---|---|---|---|
| 전체 업데이트 | 필라멘트 필드 하나 이상(`CARD_UID` 선택 사항) | `true` | `_filament_info_update` 호출, `print_task_config` 미러링 |
| 태그가 있고 데이터 없음 | `CARD_UID`만 있음 | `false` | 직접 할당, `print_task_config` 유지 |
| 필라멘트 데이터 없음 | 비어 있음(`{}`) | `false` | 직접 할당. 필라멘트 필드를 `FILAMENT_INFO_STRUCT` 기본값으로 초기화하고 `print_task_config`는 유지 |
| 태그를 읽지 못함 | 누락 | 변경 없음 또는 `false` | 슬롯에 0이 아닌 `CARD_UID`가 있으면 `state`만 유휴 상태로 바꾸고 레코드를 유지합니다. 그 외에는 빈 `info`와 같은 방식으로 처리합니다. |

`clear: 1`은 마지막 세 모드의 동작을 바꿉니다. `print_task_config`에 공식 슬롯으로 기록되어 있으면 `_filament_info_update`을 호출해 그쪽 슬롯도 비웁니다. 사용자가 설정한 필라멘트는 공식 데이터가 아니므로 제거되지 않습니다. `clear: 1`가 있고 `info`가 없으면 `CARD_UID`이 있는 레코드도 지웁니다.

리더가 슬롯을 비우려면 `clear: 1`을 보내야 합니다.

```json
{"channel": 0, "info": {}, "clear": 1}
```

태그를 찾지 못한 리더는 `info`을 생략합니다. 한 번의 읽기 실패로 이전에 읽은 카드를 제거하지 않습니다. 필라멘트가 빠지거나, `FILAMENT_DT_CLEAR`를 사용하거나, 빈 `info` 또는 `clear: 1`로 호출하면 레코드가 지워집니다.

`has_params`을 계산하기 전에 `CARD_UID`과 `CARD_TYPE`를 모두 꺼내므로 `OFFICIAL`에 포함되지 않습니다. 하드웨어에서 읽을 때 `CARD_TYPE`가 자동으로 채워집니다(`filament_protocol_ndef`을 통한 `NTAG`, `filament_protocol`을 통한 `M1`).

일반적으로 `channel`은 대상 툴헤드를 식별합니다. 외장 리더에 선택 기능인 RFID 홀더 매핑을 활성화하면 실제 홀더를 식별하는 데 사용하며, 필라멘트 상태를 갱신하기 전에 그 홀더를 설정된 툴헤드로 변환합니다. 기본 외부 모드는 기존 API 클라이언트의 동작을 유지합니다.

## OpenRFID 연동 {#openrfid-integration}

OpenRFID는 Moonraker를 통해 `filament_detect/set`을 호출합니다. `extended2.cfg`의 `[components] openrfid_transport` 또는 [펌웨어 설정](../firmware_config.md)의 **OpenRFID의 Moonraker 전송 방식**에서 호출 방식을 선택합니다.

| 값 | 내보내기 모듈 | 설정 파일 | Moonraker의 `force_logins` 사용 시 |
|---|---|---|---|
| `socket` (기본값) | `moonraker_socket_exporter`, `/oem/printer_data/comms/moonraker.sock`의 JSON-RPC `printer.filament_detect.set` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | 지원됨. 소켓에는 로그인 불필요 |
| `http` (레거시) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | 401로 거부 |

두 방식 모두 같은 데이터를 보냅니다. `openrfid_user.cfg`의 내보내기 섹션에서 위 섹션의 일부 키만 변경하려면 선택한 전송 방식의 섹션 이름(예: `[moonraker_socket_exporter success_exporter]`)을 사용해야 합니다.

내보내기 모듈:

| 내보내기 모듈 | 이벤트 | 페이로드 | 효과 |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | UID만 설정합니다. 태그 페이로드를 디코딩할 수 없어도 하드웨어 UID를 캡처합니다. |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | 태그를 읽지 못했습니다. 감지를 마치고 슬롯에 이미 있는 카드를 유지합니다. |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | 태그의 필라멘트 데이터로 전체 업데이트합니다. |

요청에 따라 읽는 모드에서는 UID가 비어 있어도 태그를 찾지 못한 경우와 마찬가지로 시도 횟수가 한 번 차감됩니다. 남은 횟수가 없으면 OpenRFID가 `TAG_NOT_PRESENT` 이벤트를 보냅니다.

프로세서가 `color_mode` `gradient`를 보고하면 `success_exporter`이 `MULTI_MODE` `1`을 보내고, 그 외에는 `0`을 보냅니다. 패치 `05-openspool-gradient-color-mode.patch`은 OpenRFID의 OpenSpool 프로세서에 `color_mode`과 `color_type` 및 `additional_color_hexes`을 읽는 기능을 추가합니다. 패치 `19-snapmaker-color-mode.patch`은 Snapmaker 프로세서에 `color_mode`를 추가합니다. Snapmaker M1 태그의 `MULTI_MODE`가 `0`이면 `segment`, 그 외의 값이면 `gradient`가 됩니다. 다른 프로세서는 `0`을 보고합니다.

## OpenSpool U1 확장 형식 입력 {#openspool-u1-extended-format-input}

이 펌웨어는 **OpenSpool U1 확장 형식**이라는 OpenSpool 변형을 사용합니다.

최소 페이로드:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

확장 페이로드:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

OpenSpool U1 확장 매핑 프로필:

| OpenSpool 필드 | `filament_detect/set.info` | `print_task_config` 대상 | 규칙 |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | 문자열을 그대로 전달 |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | 대문자 권장 |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | 문자열을 그대로 전달 |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | `RRGGBB`로 정규화하고 정수로 변환한 뒤 알파 값을 추가 |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | 정수를 그대로 전달하고 `RGB_1`와 결합해 `RRGGBBAA`로 처리 |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | `filament_detect`에만 저장 |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | `filament_detect`에만 저장 |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | 베드 온도 하나로 병합 |
| `protocol` | `N/A` | `N/A` | 파서 검증에만 사용 |
| `version` | `N/A` | `N/A` | 대응하는 엔드포인트 필드 없음 |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | `RGB_2`..`RGB_5`으로 매핑하고 총 색상 수에서 `COLOR_NUMS`을 계산 |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer 값을 Snapmaker 값으로 변환합니다. `0`(그라데이션)는 `1`, `1` 또는 생략(기본값)은 `0`이 됩니다. |
| `diameter` | `N/A` | `N/A` | 대응하는 엔드포인트 필드 없음 |
| `weight` | `N/A` | `N/A` | 대응하는 엔드포인트 필드 없음 |

### 예제 {#example}

원본 OpenSpool U1 확장 페이로드:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

호출 1(외부 브리지 또는 클라이언트에서 변환 후 기록):

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

호출 1 응답:

```json
{
  "state": "success"
}
```

호출 2(`filament_detect` 읽기):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

호출 2 응답(관련 필드만):

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

호출 3(`print_task_config` 읽기):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

호출 3 응답(관련 필드만):

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

이 예제의 변환 과정:

| 원본 | 변환된 값 | 대상 필드 |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| 계산값 | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` 규칙 | 비어 있지 않은 `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| 미러링된 식별 정보 | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## 참고 자료 {#references}

저장소 오버레이:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper 소스 코드:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
