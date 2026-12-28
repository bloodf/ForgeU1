---
title: "RFID 형식 및 리더 설계"
---

# RFID 형식 및 리더 설계 {#rfid-format--reader-design}

Snapmaker U1은 스풀의 RFID 태그를 읽어 필라멘트 특성을 자동으로 감지합니다. 필라멘트를 피더에 장착하면 태그를 읽고, 필라멘트를 빼면 해당 데이터를 지웁니다.

**펌웨어별 지원**
- **순정:** Snapmaker 독자 형식의 Mifare Classic 1K
- **확장:** OpenSpool, OpenRFID 또는 외부 리더를 통한 사용자 태그 지원

OpenSpool 데이터 형식과 필드별 설명은 [OpenSpool 형식 설계](openspool.md)를 참고하세요.

## 리더 {#readers}

감지 시스템 또는 하드웨어 리더별로 인식하는 태그입니다.

| 리더 | 작성자 | 하드웨어 | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | 후원 |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker(내장, 기본값) | [Snapmaker](https://github.com/Snapmaker) | 내장 | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | 내장 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| 외부 리더 — wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 외부 — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| 외부 리더 — baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 외부 — ESP32-C3 + PN532, 브라우저에서 플래시 가능, [출력용 케이스](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**참고 사항**

- **SpoolLink**는 리더가 알 수 없는 형식이거나 암호화되었거나 비어 있는 태그의 내용을 읽지 못해도
  UID를 프린터에 보고한다는 뜻입니다. [SpoolLink](../spoolman.md#apps)는 UID 연결을 통해 스풀을 찾을 수 있습니다.
- Bambu와 Creality는 암호화 키를 제공해야 합니다.
  아래의 [Bambu / Creality 스풀 설정](#enabling-openrfid)을 참고하세요.
- 외부 리더는 건조함과 같은 프린터 외부에 설치하고
  네트워크를 통해 태그를 U1에 보냅니다. 외부 리더를 사용하려면 RFID 감지 시스템을 **외부**로 설정하세요. 라이선스는 wasikuss가 MIT, baze가 CC BY-NC 4.0입니다.

## 앱 {#apps}

필라멘트 태그를 만들고 쓰는 커뮤니티 앱입니다. 태그에 가장 빠르게 쓰려면 Android의 Chrome에서 PrintTag-Web을 열고 필라멘트 정보를 입력한 뒤 NTAG215/216 태그를 휴대전화에 대세요. JSON(MIME 유형 `application/json`)을 NDEF로 기록할 수 있는 앱도 사용할 수 있습니다.

| 앱 | 작성자 | 플랫폼 | 읽기 | 쓰기 | 제조사 태그 | 소스 | 후원 |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, U1 확장 필드 전체 포함 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (소스) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![미국](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![유럽](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![글로벌](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 추천 코드: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS([TestFlight 베타](https://testflight.apple.com/join/Y4BmejQk) 또는 소스에서 빌드) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE. Mifare Classic 및 인식되지 않는 태그는 UID만 읽기 | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![후원](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool 앱](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool(기본 필드) | OpenSpool(기본 필드) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (소스) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android(Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (소스) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, 모든 NDEF | OpenPrintTag, OpenTag3D, OpenSpool, 모든 NDEF | – | 소스 비공개 | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux(데스크톱, ACR122U USB NFC 리더 권장) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | 소스 비공개 | — |
| [SpoolSense iOS 앱](https://spoolsense.org/) | SpoolSense | iOS([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | 소스 비공개 | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | 소스 비공개 | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool(`spool_id` 및 `subtype` 포함) | – | 소스 비공개 | — |

**참고 사항**

- U1은 ForgeU1 또는 업스트림 확장 펌웨어에서만 사용자 태그를 읽을 수 있습니다.
- PrintTag-Web에는 Android용 Chrome(Web NFC API)이 필요합니다.
  iOS, 데스크톱 Chrome 또는 다른 브라우저에서는 태그를 읽거나 쓸 수 없습니다.
- 기존 태그의 유형과 NDEF 레코드는 **NFC Tools**로 확인하세요.
- 태그를 Spoolman 스풀에도 연결할 수 있는 앱은
  [Spoolman 통합](../spoolman.md#apps)에 나와 있습니다.

## OpenRFID 활성화 {#enabling-openrfid}

OpenRFID 감지 시스템은 Snapmaker 내장 필라멘트 태그 감지를 대신하는 [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) 프로젝트 기반 기능입니다. 여러 제조사의 태그 부착 스풀을 지원합니다.

활성화하려면 [펌웨어 설정](../firmware_config.md) 웹 화면에서 **Snapmaker 구성 요소 > 필라멘트 감지**로 이동해 **OpenRFID** 또는 <strong>OpenRFID(일반 공급업체로 고정)</strong>을 선택하세요.

- **OpenRFID** — 브랜드와 유형으로 필라멘트를 식별합니다. Snapmaker Orca가 인식하지 못하는 스풀은 Snapmaker Orca에 표시되지 않습니다.
- **OpenRFID(일반 공급업체로 고정)** — OpenRFID와 같지만 공급업체를 Generic으로 표시하므로 Snapmaker Orca에 스풀이 항상 표시됩니다.
- **외부** — 내장 리더를 모두 끕니다. [외부 리더](#readers)를 사용할 때 적합합니다.

| 시스템 | 기본 활성화 여부 | 참고 |
|--------|-------------------|---------|
| Bambu | 아니요 | 추가 설정 필요(아래 참조) |
| Creality | 아니요 | 추가 설정 필요(아래 참조) |
| Anycubic | 예 | - |
| Snapmaker | 예 | - |
| Elegoo | 아니요 | Elegoo RFID 스풀의 읽기가 불안정함 |
| [OpenSpool](https://openspool.io/) | 예 | - |
| [OpenTag3D](https://opentag3d.info/) | 예 | - |
| TigerTag | 예 | 완전 오프라인 방식 |
| Qidi | 예 | - |
| [SpoolEase](https://spoolease.io/) | 아니요 | NTAG NDEF 태그. 사용하려면 처리기를 활성화해야 함 |

**Bambu / Creality 스풀 설정**

Bambu와 Creality 태그가 있는 스풀에는 인증 키가 필요합니다. OpenRFID 사용자 설정 파일에 키를 추가하세요.

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

**Bambu** 스풀:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bambu의 "Support" 스풀은 태그에 기재된 기본 소재(`PETG`, `ABS`, `PA` 또는 `PLA`)와 하위 유형 `Support`로 불러옵니다. 소재 이름이 없으면 `PLA`을 사용합니다.

**Creality** 스풀:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

편집한 뒤 프린터를 다시 시작하세요.

**기본적으로 꺼져 있는 태그 시스템 켜기**

기본적으로 꺼져 있는 태그 형식도 있습니다. 예를 들어 읽기가 불안정한 형식입니다. 켜려면 `/oem/printer_data/config/extended/openrfid_user.cfg`에서 태그 처리기 앞의 `#`를 삭제하세요.

```
# [elegoo_tag_processor]
```

[SpoolEase](https://spoolease.io/) 태그(NTAG NDEF)도 지원하지만 기본적으로 꺼져 있습니다. 사용하려면 같은 파일에 다음 처리기를 추가하세요.

```ini
[spoolease_tag_processor]
```

## RFID 홀더 매핑 {#rfid-holder-mapping}

**필라멘트 감지**의 네 타일에는 앞쪽(터치스크린 쪽)에서 본 실제 스풀 홀더와 각 홀더에 할당된 툴헤드가 표시됩니다. 홀더 두 개를 골라 새 할당을 미리 본 뒤 **교환 적용**을 선택하세요. 각 툴헤드는 홀더 하나에만 할당됩니다. 페이지가 매핑을 다시 읽을 때까지 조작할 수 없습니다. 로그에 설정은 저장되었으나 서비스가 다시 시작되지 않았다고 나오면 페이지를 새로 고치고 출력 전에 프린터를 다시 시작하세요. 다시 교환하면 원래 할당으로 돌아갑니다.

매핑은 `extended2.cfg`에 저장되며 선택한 감지 시스템 및 multiACE 모드와는 독립적입니다.

- **Snapmaker:** 툴헤드의 읽기 요청은 해당 툴헤드에 매핑된 실제 홀더에서 태그를 읽습니다.
  결과는 그 툴헤드에 저장됩니다.
- **OpenRFID:** 생성된 리더 슬롯 설정에 따라 해당 실제 안테나의 읽기 결과를
  매핑된 툴헤드로 보냅니다. `openrfid_user.cfg` 다음에 이 설정을 읽으므로 펌웨어 설정의 매핑이 그 파일의 사용자 지정 `slot_0_reader`~`slot_3_reader` 섹션보다 우선합니다. 태그 처리기 키 등 다른 OpenRFID 옵션에는 영향이 없습니다.
- **외부:** **외부 리더 채널** 옵션은 외부 감지를 선택했을 때만
  표시됩니다. 외부 리더는 보통 API의 `channel` 필드에 대상 툴헤드를 보내며, 기본값은 이 방식을 유지합니다. 외부 리더가 홀더 번호를 보낼 때만 <strong>실제 홀더(매핑 적용)</strong>를 선택하세요.

매핑을 바꾸면 저장 후 Klipper가 다시 시작됩니다. OpenRFID도 활성 상태라면 다시 시작됩니다. 출력 중에는 변경하지 마세요.

## RFID 리더 출력 {#rfid-reader-power}

설정을 고르는 방법은 [안내](../firmware_config.md#rfid-reader-power-slots-3-and-4)를 참고하세요.

슬롯 3과 4는 리더 칩 하나를 공유합니다. 슬롯 1과 2도 마찬가지입니다. 선택하는 코일만 달라서 슬롯 3을 선택해도 슬롯 4의 코일이 같은 슬롯의 태그를 활성화할 수 있습니다. 그러면 읽어야 할 태그와 응답이 충돌하거나 슬롯 4의 태그가 대신 응답합니다. [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792)에서는 슬롯 4에 태그가 달린 스풀을 놓았을 때 슬롯 3이 영향을 받았으며, NTAG, Mifare Classic(Bambu Lab), Snapmaker 태그에서 모두 발생했습니다. 태그가 스풀 중심부 쪽에 붙은 경우 그 반대는 관찰되지 않았습니다. 하지만 슬롯 3에 Snapmaker 스풀이 있을 때 슬롯 3의 출력만 낮추면 슬롯 4에서 읽을 수 없으므로 두 슬롯의 출력을 함께 낮춥니다. 보고된 사례는 슬롯 3과 4뿐입니다.

`reduced`은 슬롯 3과 4의 순정 `rf_power` 옵션을 `low`으로 설정합니다. 최대 구동 출력의 약 4분의 1이며, 하드웨어에서 작동이 보고된 값은 CWGsP 0x10 및 CWGsN 0x4입니다. `stock`는 값을 바꾸지 않습니다. Snapmaker 및 OpenRFID 감지에 적용되며 `extended2.cfg`에 저장됩니다.

```ini
[rfid_power]
slot34: reduced
```

값이 없거나 잘못되면 `stock`을 사용하며 경고를 기록합니다. Klipper를 시작할 때마다 `extended/klipper/rfid_slot34_reduced.cfg`를 저장된 저출력 설정에 연결하거나(Snapmaker 감지에서만) 제거합니다. 출력을 낮추면 OpenRFID는 양쪽 홀더를 서로 교환하더라도 실제 홀더 3과 4에 할당된 툴헤드에 해당 출력 설정을 적용합니다. 이 설정은 `openrfid_user.cfg`보다 먼저 읽으므로 사용자 지정 출력 값이 우선합니다.

펌웨어 2.2.0부터 Klipper의 `[fm175xx_reader]`에는 채널별 `rf_power` 옵션(`max`, `high`, `medium`, `low`)이 있습니다. `reduced`은 `soc_ch_2_rf_power`(슬롯 3)과 `soc_ch_1_rf_power`(슬롯 4)를 `low`으로 설정합니다. 순정 설정은 모든 채널을 `max`로 두지만, `printer_v2.cfg`에서는 슬롯 3을 `medium`로 설정합니다. 따라서 해당 보드에서 Snapmaker 감지를 사용할 때 `stock`는 슬롯 3에서 `medium`을 뜻합니다. OpenRFID 리더는 이 옵션을 읽지 않으며 `stock`에는 최대 구동 출력을 사용합니다.

고급 설정: Snapmaker 감지에서는 `extended/klipper/`에 이름이 `rfid_slot34_reduced.cfg` 뒤에 정렬되는 파일을 만들면 개별 값을 덮어쓸 수 있습니다. 예를 들어 `[fm175xx_reader]` 아래 `soc_ch_2_rf_power: medium`을 바꿀 수 있습니다. OpenRFID에서는 `openrfid_user.cfg`의 `[gpio_enabled_rfid_reader slot_N_reader]`에 `cw_gsp` 및 `cw_gsn`을 설정하세요.

## 수동 명령 {#manual-commands}

- 태그 읽기: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- 태그 데이터 지우기: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- 현재 태그 확인: `FILAMENT_DT_QUERY CHANNEL=<n>`
- 태그 식별 또는 쓰기: [태그 쓰기](#writing-tags) 참고

## 태그 없는 스풀 지우기 {#clearing-a-spool-without-a-tag}

필라멘트를 장착했는데 태그를 찾지 못하면 슬롯은 이전 태그나 Spoolman에서 가져온 스풀을 유지합니다. 이때 슬롯을 비우려면 **Snapmaker 구성 요소 > 필라멘트 감지**에서 **태그 없는 스풀 지우기**를 **활성화**로 설정하세요. 설정은 `extended2.cfg`의 `[components]` 아래 `rfid_clear_stale`이며 기본값은 꺼짐입니다.

- Snapmaker 감지를 사용할 때 필라멘트를 장착하거나 Klipper를 시작할 때마다 적용됩니다.
  따라서 Spoolman으로 할당한 태그 없는 스풀은 Klipper가 시작할 때마다 지워집니다.
- 태그가 응답했지만 읽을 수 없는 경우 슬롯을 비우지 않습니다.
- 사용자가 설정한 필라멘트 정보는 유지합니다.

## 태그 쓰기 {#writing-tags}

아래 명령은 기본적으로 비활성화되어 있습니다. [펌웨어 설정](../firmware_config.md)의 **Snapmaker 구성 요소 > 필라멘트 감지**에서 **RFID 태그 쓰기**를 **활성화**로 설정하면 Klipper가 다시 시작됩니다. 설정은 `extended2.cfg`의 `[components]` 아래 `rfid_tag_writer`입니다.

Snapmaker 감지에서는 프린터 내장 리더를 통해 NTAG215 또는 NTAG216에 OpenSpool 태그를 기록합니다. OpenRFID나 외부 감지에서는 Klipper 리더가 꺼져 있어 이 기능을 쓸 수 없으며 명령은 `built-in RFID reader is disabled`을 반환합니다. `CHANNEL`는 `0`부터 `3`까지이며 `FILAMENT_DT_UPDATE`와 같은 채널입니다.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>`은 태그의 `UID`, 유형,
  내용(`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` 또는 `other data`), 쓰기 가능 여부를 보고합니다. 리더는 60초 후에 작업을 멈춥니다. 채널에 태그가 없으면 `channel <n>: no tag`을 반환합니다. 태그 없음, 읽기 실패, 제한 시간 초과는 명령 오류가 아닌 콘솔 메시지로 알립니다. 명령 오류는 U1 화면에 기기 예외를 발생시키므로 리더 사용 중이나 출력 중처럼 명령 자체를 거부하는 경우에만 반환합니다.
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>`은
  OpenSpool 레코드 하나를 기록합니다. 선택 매개변수는 `BRAND`(기본값 `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA`(0–255), `WEIGHT`(g), `DIAMETER`(mm), `ADDITIONAL_COLORS`(`RRGGBB`를 쉼표로 구분해 최대 4개), `OVERWRITE=1`입니다. `UID`와 색상은 16진수만 받습니다. 색상에는 `#`를 붙일 수 있고, `UID`에는 `:` 구분자를 넣을 수 있습니다. 태그 검사를 통과해 페이지 기록을 시작하면 명령이 `writing tag <UID> (<n> pages)`을 반환합니다. 검사를 통과하지 못하면 거부 사유를 반환합니다. 작업이 끝나면 결과 한 건이 콘솔에 표시됩니다. 검사에 30초 넘게 걸리면 명령은 `checking tag <UID>`를 반환하며 최종 결과는 같은 방식으로 표시됩니다. 120초가 지나면 리더가 다음 단계에서 기록을 중단해 실패 처리합니다. 마지막 페이지를 이미 쓴 경우에는 기록 완료로 처리합니다. 제한 시간으로 중단된 조회나 기록은 `state` `failed`로 끝납니다.
- `FILAMENT_TAG_CANCEL`은 진행 중인 기록을 다음 페이지를 쓰기 전에 중지합니다. 조회는
  취소할 수 없으며 끝날 때까지 G-code 대기열을 점유합니다.

시간 초과가 발생했더라도 리더가 이전 작업을 마칠 때까지 새 명령은 거부됩니다.

진행 상황은 `filament_tag_writer` 프린터 객체의 `state`(`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total`, `message`에서 확인할 수 있습니다.

기록한 태그는 필라멘트 슬롯에 불러오지 않습니다. 일반 태그처럼 읽으려면 `FILAMENT_DT_UPDATE CHANNEL=<n>`을 실행하세요.

적용 규칙

- `print_stats`이 `standby`, `complete`,
  `cancelled` 또는 `error`을 보고하는 경우에만 명령을 받습니다. 명령 실행 시, 태그를 선택하거나 검사 중 데이터를 읽기 전, 각 페이지에 기록하기 직전에 상태와 제한 시간, `FILAMENT_TAG_CANCEL`을 확인합니다. 출력 시작을 막는 잠금은 없습니다. 페이지를 쓰는 도중 출력이 시작되면 다음 페이지를 쓰기 전에 감지합니다. 따라서 마지막에 쓰는 4번 페이지를 포함해 페이지 한 개의 기록이 출력 시작과 겹칠 수 있습니다.
- `UID`은 `FILAMENT_TAG_PEEK`가 보고한 것과 일치해야 합니다. 깨우기 요청이 응답이나 오류 없이
  리더 칩의 타이머로 끝날 때만 태그가 없는 것으로 봅니다. 충돌은 타이머와 함께 표시된 경우도 오류입니다. 호스트 자체 제한 시간에 도달한 깨우기, 태그가 깨우기에 응답한 뒤의 시간 초과, 그 밖의 오류도 재시도 없이 작업을 끝냅니다.
- 페이지를 쓰거나 다시 읽을 때 NAK가 반환되거나 응답이 없거나
  읽은 데이터가 다르면 재시도합니다. 충돌이나 그 밖의 오류가 발생하면 재시도 없이 작업을 끝냅니다. 이때 태그 상태는 아래 설명을 따릅니다.
- 채널 `0`과 `1`는 리더 칩 하나를 공유합니다. `2`과 `3`도 마찬가지입니다. 같은 칩을 사용하는 다른
  채널은 응답이 없거나 다른 태그의 `UID`을 반환해야 합니다. 같은 태그가 응답하거나 충돌 또는 오류가 나면 작업이 거부됩니다.
- NTAG215 및 NTAG216에만 기록합니다. `GET_VERSION`은
  `0004040201001103` 또는 `0004040201001303`여야 하고, 기능 컨테이너는 `E1 10 3E 00` 또는 `E1 10 6D 00`여야 합니다. NTAG213, 그 밖의 NTAG 유사 태그, MIFARE Classic, 잠금 비트가 설정된 태그, 기능 컨테이너가 지정한 데이터 영역 안에서 암호 보호가 시작되는 태그(NTAG215의 128번 페이지 미만, NTAG216의 222번 페이지 미만), UID 또는 카운터 미러가 켜진 태그, 설정 페이지를 읽을 수 없는 태그, `UID`가 `E1`으로 시작하는 태그는 거부합니다.
- 기록을 재시도하면 태그를 다시 선택하고 같은 칩의 다른 채널을
  다시 검사합니다. `GET_VERSION`, 0–3번 페이지, 잠금 및 설정 페이지는 첫 검사와 일치해야 합니다. 데이터 영역은 검사에서 읽은 내용에 지금까지 기록한 페이지를 반영한 상태여야 합니다. 재시도하는 페이지에는 이전 또는 새 데이터가 있어야 합니다. 그 밖의 내용이 있으면 다른 태그로 처리합니다.
- 4–127번 페이지만 기록하므로 두 태그 모두 레코드 크기가 496바이트로 제한됩니다.
  0–3번 페이지, 잠금 바이트, 설정 페이지, 암호 페이지에는 기록하지 않습니다.
- 이미 데이터가 있는 태그는 `OVERWRITE=1` 없이는 거부합니다. 빈 태그는
  종료 TLV 앞에 NULL TLV, 길이 필드가 1바이트이고 길이 값이 3인 잠금 및 메모리 제어 TLV, 빈 NDEF 메시지 TLV만 있으며 OpenSpool로 해석되지 않는 태그입니다. 쓰기는 4–127번 페이지로 제한되지만 검사에서는 기능 컨테이너가 지정한 전체 데이터 영역을 읽습니다. NTAG215는 496바이트, NTAG216은 872바이트입니다.
- 첫 기록 전에 새 레코드를 태그의
  0–3번 페이지 및 레코드 뒤의 데이터와 함께 해석합니다. 먼저 4번 페이지를 비우고, 5번 이후 페이지를 쓴 뒤 4번 페이지를 씁니다. 이 계획의 각 페이지 기록에서 이전 바이트와 새 바이트의 모든 조합을 일반 스캔과 같은 방식으로 해석합니다(0–134번 페이지). 결과는 이전 내용, 빈 내용, 새 레코드 중 하나여야 합니다. 이 검사를 처음 통과하는 방식으로 4번 페이지를 처리합니다. `03 00 FE 00`, `FE 00 00 00`, `FE FE FE FE` 순서로 비우기를 검사한 뒤, 마지막에는 기록이 끝날 때까지 그대로 두는 방식을 검사합니다. 새 레코드를 해석할 수 없거나 비우기 방법이 검사를 통과하지 못하면 태그를 변경하지 않고 종료합니다.
- 각 페이지는 기록한 뒤 다시 읽습니다. 마지막에는 레코드 전체를
  다시 읽고 해석합니다. 페이지 일부만 쓴 상태를 포함해 중간에 작업을 멈추면 태그는 이전 내용, 빈 내용, 새 레코드 중 하나로 읽힙니다. `filament_protocol_ndef`은 전체 태그 이미지의 3번 페이지에서 기능 컨테이너를 읽으므로 기능 컨테이너처럼 보이는 `UID` 바이트는 건너뜁니다. 예약된 TLV 유형을 만나거나 길이가 3이 아닌 잠금 또는 메모리 제어 TLV를 만나면 해석을 중단합니다. NDEF 메시지가 기능 컨테이너의 데이터 영역을 넘어가면 거부합니다. 메시지가 데이터 영역 안에 있지만 읽은 범위를 넘어가면 완전하게 읽힌 레코드를 반환합니다. NTAG216을 일반 스캔할 때는 520바이트를 넘는 메시지가 이에 해당합니다.
- WRITE 프레임은 태그의 응답을 25 ms 동안 기다립니다. NTAG의
  EEPROM 쓰기에 걸릴 수 있는 10 ms보다 깁니다.
- 태그 접근은 일반 읽기 작업 사이에 리더 스레드에서 실행됩니다.
  필라멘트 슬롯이나 `CARD_EVENT_TIME`은 변경하지 않습니다.

## 문제 해결 {#troubleshooting}

**태그가 감지되지 않음**
- 태그가 NTAG213/215/216 또는 Mifare Classic 1K인지 확인하세요. U1 하드웨어는 ISO15693 태그
  (OpenPrintTag)를 지원하지 않습니다.
- 태그를 리더 안테나에서 1–3 cm 이내에 놓으세요.
- 태그는 U1 케이스를 향하는 스풀 면에 붙이세요. 프린터 어느 쪽에 스풀을 장착하는지에 따라 붙이는 면이 달라집니다.
- Bambu Lab 필라멘트 태그 같은 제조사 태그가 있으면 대개 사용자 태그를 읽는 데 방해가 됩니다. 제조사 태그를 금속박 테이프로 가릴 수 있습니다.
- 태그를 수동으로 읽으려면 `FILAMENT_DT_UPDATE CHANNEL=<n>`을 실행한 뒤 `FILAMENT_DT_QUERY CHANNEL=<n>`을 실행하세요.
- OpenRFID 문제가 발생하면 Fluidd의 **로그**를 열어 `openrfid.log`을 받으세요.

**NTAG 태그를 읽을 수 없음**
- NTAG213/215/216을 지원하려면 ForgeU1이 필요합니다. 순정 펌웨어는
  Snapmaker 독자 형식의 Mifare Classic 1K만 지원합니다.
- NTAG213 데이터 영역은 144바이트입니다. 프린터가 읽을 수 있는 레코드가 없어도
  태그는 `CARD_UID`을 보고합니다.
