---
title: "Spoolman 연동"
---

# Spoolman 연동 {#spoolman-integration}

[Spoolman](https://github.com/Donkie/Spoolman)을 사용해 필라멘트 정보를 자동으로 동기화하고 스풀을 추적합니다.

> 처음 설정한다면
> [NFC 태그 및 Spoolman 설정 안내서](nfc_spoolman_setup.md)를 참고하세요.

## 제공 기능 {#what-it-provides}

- ID 또는 RFID 카드 UID로 Spoolman 스풀을 찾아
  공급업체, 소재, 하위 유형, 색상 정보를 익스트루더 채널에 적용합니다.
- RFID 카드 UID와 스풀을 자동으로 연결합니다. 등록된 카드를 스캔하면
  별도 조작 없이 해당 필라멘트 정보를 불러옵니다.
- 카드로 불러온 스풀은 해당 채널을 다시 읽었을 때
  태그가 감지되지 않으면 연결을 해제합니다. 따라서 제거된 스풀이 화면이나 활성 스풀 상태에 남지 않습니다. 채널에 카드가 없을 때 `SET_SPOOL_ID`로 할당한 스풀은 유지됩니다. 태그가 응답했지만 읽을 수 없었던 스풀도 유지됩니다. **태그가 없으면 스풀 지우기**로 제어합니다(`extended2.cfg`의 `[spoolman]` 아래 `clear_missing_card`, 기본값은 켜짐).
- Moonraker에서 활성 스풀을 추적해 Spoolman이 출력 중
  남은 필라멘트 무게를 갱신할 수 있게 합니다.
- Moonraker 작업 기록의 `auxiliary_data`에 있는 `spool_usage`에 스풀 ID별 사용량을 밀리미터 단위로 기록합니다. 스풀이 할당되지 않은 채널은 제외합니다. 이 기록으로 인해 Spoolman에서 필라멘트가 이중으로 차감되지는 않습니다.

## 화면 예시 {#screenshots}

**필라멘트 관리자**(`/filament/`)는 채널별로 공식 태그 데이터, 사용자가 설정한 필라멘트, 활성 Spoolman 스풀, RFID 태그 원본 데이터를 대조합니다.

![필라멘트 관리자](screenshots/filament-manager.png)

## 활성화 {#enabling}

[펌웨어 설정](firmware_config.md) 웹 화면에서 **설정 > 통합 > Spoolman 통합**을 켜고 스킴과 포트를 포함한 Spoolman URL(예: `http://192.168.1.100:7912`)을 입력하세요. 끄려면 같은 설정에서 **비활성화**를 선택하세요.

## 스풀 만들기 {#creating-a-spool}

**Spoolman** 대화 상자의 **만들기** 탭은 감지된 태그의 새 스풀을 만들어 채널에 할당합니다. 할당된 스풀이 없고 태그가 UID를 보고하는 채널에서 사용할 수 있습니다. 스풀이 이미 있는 채널에는 기존 스풀을 할당하세요. 태그에 공급업체, 소재, 색상 등의 정보가 있으면 양식에 미리 채워집니다. 빈 태그나 타사 태그는 팔레트 기본값에서 시작하므로 직접 입력한 뒤 UID로 새 스풀에 연결하세요. 필라멘트 이름과 밀도는 직접 수정하기 전까지 선택한 소재, 하위 유형, 색상에 맞춰 바뀝니다. 양식은 **사용자**와 같은 팔레트를 사용하며, 지름, 밀도, 온도는 **고급**에 있습니다.

![감지된 태그로 미리 채운 만들기 탭](screenshots/filament-manager-spoolman-create-spool.png)

제출할 때 UID가 이미 할당되었는지 다시 확인합니다. 태그가 이미 스풀에 속해 있으면 중복 생성 없이 해당 스풀을 할당합니다. [기본 지원 태그](#card-uid-storage)는 새 스풀을 만든 직후 태그를 스풀에 연결합니다. 그 외의 경우 UID는 `card_uids`에 저장됩니다.

## 스풀 할당 {#assigning-a-spool}

카드의 **Spoolman** 버튼으로 열리는 **할당** 탭에는 각 스풀에 저장된 카드 UID가 표시됩니다. 해당 익스트루더에 이미 할당된 스풀이 맨 위에 표시됩니다. 그 아래 **추천 스풀**에는 감지된 태그와 공급업체, 소재, 하위 유형, 색상이 같은 스풀이 표시됩니다. 이 탭에서 스풀의 두 번째 태그를 저장하거나 빈 태그를 기존 스풀에 연결하세요. 카드의 Spoolman 배지에 마우스를 올리면 저장된 UID를 볼 수 있습니다.

![추천 스풀이 맨 위에 표시된 할당 탭](screenshots/filament-manager-spoolman-suggested-spools.png)

## 카드 UID 저장 방식 {#card-uid-storage}

SpoolLink는 RFID 카드와 스풀의 연결을 두 저장 방식 중 하나로 기록합니다. 펌웨어 설정의 **Spoolman 태그 저장 방식**에서 선택하세요. Spoolman 통합을 켜면 이 설정이 표시됩니다. 기본 지원 태그 방식은 실험 기능입니다.

- **카드 UID**(기본값) — 스풀의 추가 필드 `card_uids`을 사용합니다. 모든 Spoolman 버전과
  [아래](#apps)에 나열된 모든 앱에서 작동합니다.
- **Spoolman 기본 지원 태그** — 스풀의
  **Tags** 섹션에 표시되는 Spoolman NFC/RFID 태그를 사용합니다. Spoolman v0.27.0 이상과 기본 지원 태그를 처리하는 앱이 필요합니다. [미지원 앱](#not-supported-apps)은 스풀을 찾을 수 없게 됩니다.

저장 방식을 전환하면 Moonraker를 일시 중지하고 기존 연결을 모두 새 저장소로 옮긴 뒤 이전 저장소에서 삭제합니다. 여러 스풀에 등록되었거나 옮기지 못한 카드는 기존 위치에 그대로 두고 보고합니다. Spoolman에서 문제를 해결한 뒤 펌웨어 설정의 문제 해결 메뉴에서 **Spoolman 태그 마이그레이션 다시 시도**를 실행하세요. 기본 지원 태그로 전환할 때 이미 다른 스풀에 태그로 등록된 카드의 `card_uids` 항목은 삭제합니다. 태그 쪽이 더 최근의 연결이기 때문입니다. 필라멘트 관리자도 동일한 저장 방식을 사용합니다.

이 설정은 `extended2.cfg`의 `[spoolman]` 섹션에 `tag_store`(`card_uids` 또는 `native`)로 저장됩니다. 직접 편집하면 저장 방식만 바뀌고 연결은 옮겨지지 않습니다.

## 카드 캐시 {#card-cache}

SpoolLink는 스캔한 각 카드에서 마지막으로 찾은 스풀을 `/oem/printer_data/config/extended/spoollink/<UID>.json`에 보관합니다. 카드를 스캔할 때 Spoolman에 연결할 수 없는 경우에만 캐시를 사용합니다.

사용하지 않는 카드가 계속 남지 않도록 항목에 만료 기간이 있습니다. 14일 동안 기록되지 않은 항목은 삭제합니다.

**보관 기간은 Spoolman의 시계를 기준으로 계산합니다.** NTP에 연결할 수 없거나 배터리로 유지되는 시계가 없어 프린터 시각이 틀리거나 동기화되지 않으면 항목을 너무 일찍 지우거나 계속 보관할 수 있습니다. Spoolman은 모든 응답의 `Date` 헤더에 시각을 넣으므로 SpoolLink는 그 값을 사용합니다.

- 스캔에 성공할 때마다 해당 카드의 항목을 덮어쓰고, 파일의
  수정 시각(`mtime`)을 응답에 담긴 Spoolman 시각으로 설정합니다. 시각 설정에 실패해도 항목 자체는 기록합니다.
- 날짜가 바뀐 뒤 첫 Spoolman 응답을 받으면(Spoolman의 UTC 날짜 기준)
  14일을 넘긴 항목을 삭제합니다. Klippy가 준비되면 SpoolLink가 Spoolman에 시각(`GET /api/v1/info`)을 요청하므로 첫 정리에 스캔을 기다릴 필요가 없습니다. 이후에는 자정 이후 처음으로 Spoolman에 도달한 스캔에서 다음 정리가 시작됩니다. 프린터를 며칠 동안 켜 두어도 정리됩니다.
- 정리 작업은 Spoolman 응답이나 스캔을 기다리지 않으며
  캐시 항목을 쓰는 도중에는 실행되지 않습니다. Spoolman에 연결할 수 없으면 아무것도 지우지 않습니다. Klippy가 준비될 때 Spoolman이 꺼져 있으면 처음으로 연결에 성공한 스캔에서 정리가 시작됩니다.
- 업데이트 이후 첫 정리에서는 기존 항목의 `mtime`만
  Spoolman 시각으로 바꿉니다. 14일은 이 시점부터 계산합니다. 캐시 디렉터리의 표시 파일 `.spoolman-time`에 이 작업을 기록합니다. `mtime`를 설정하지 못한 항목은 경고를 남기고 건너뛰며 그 밖의 항목은 계속 처리합니다.
- 프록시가 헤더를 제거하는 등 응답에 사용할 수 있는 `Date` 헤더가 없으면
  항목이 만료되지 않고 캐시가 그대로 유지됩니다.

**Spoolman 카드 캐시 정리**를 켜면(기본값) Klipper가 준비될 때마다 SpoolLink가 캐시를 Spoolman과 대조합니다. 스풀이 바뀐 항목은 다시 기록합니다. 스풀이 보관 처리되었거나 태그가 다른 스풀로 옮겨지는 등 활성 스풀에 등록되지 않은 카드는 캐시에서 제거합니다. 따라서 Spoolman에 연결할 수 없어도 이전 스풀을 찾지 않습니다. 여러 스풀에 연결된 카드는 그대로 둡니다. Spoolman을 읽을 수 없거나 스풀 1000개 이상을 반환하면 아무것도 변경하지 않습니다. 설정은 `extended2.cfg`의 `[spoolman]` 섹션에 있는 `cache_reconcile`입니다.

14일 동안 스캔하지 않은 카드는 캐시에 남지 않습니다. 다음 스캔에서 Spoolman에 연결할 수 없으면 오프라인으로 해당 카드를 식별할 수 없습니다.

## 필라멘트 데이터 {#filament-data}

SpoolLink는 Spoolman 필라멘트의 공급업체, 소재, 하위 유형, 색상을 익스트루더 채널에 적용합니다.

### 하위 유형 {#variant}

필라멘트 추가 필드 `variant`에서 하위 유형을 설정합니다. 필드가 비어 있으면 Snapmaker 필라멘트에는 `Basic`를 사용하고 다른 공급업체의 필라멘트는 비워 둡니다. Snapmaker 필라멘트의 하위 유형도 비우려면 `-` 또는 `none`를 입력하세요.

**태그의 하위 유형 유지**를 켜면(기본값) `variant`이 비어 있을 때 스캔한 태그에 하위 유형이 있는 경우 그 값을 사용합니다. `variant`, `-`, `none`는 여전히 우선합니다. 설정은 `extended2.cfg`의 `[spoolman]` 섹션에 있는 `keep_tag_subtype`입니다.

### 색상 목록 {#colors}

프린터는 최대 5가지 색상을 저장합니다. Spoolman 필라멘트에 색상이 더 있으면 여섯 번째부터는 생략합니다.

**Spoolman 투명도 및 그라데이션**을 켜면(기본값) 두 가지 값을 더 적용합니다.

- **투명도.** Spoolman은 색상을 `RRGGBB` 또는 `RRGGBBAA`로 저장하며,
  끝 두 자리가 알파 값입니다. `ALPHA`로 적용합니다. 6자리 색상은 불투명(`0xFF`)으로 처리합니다. 프린터는 필라멘트마다 알파 값을 하나만 저장하므로 여러 색상으로 된 필라멘트는 첫 번째 색상의 알파 값을 사용합니다.
- **다색 배열 방향.** Spoolman의 `multi_color_direction` 값으로
  `MULTI_MODE`을 설정합니다. `coaxial`이면 `1`(그라데이션), `longitudinal`이거나 설정이 없으면 `0`(구간)입니다.

이 기능을 끄면 `ALPHA`은 `0xFF`, `MULTI_MODE`은 `0`가 됩니다. 설정은 `extended2.cfg`의 `[spoolman]` 섹션에 있는 `extended_colors`입니다.

## 중복 태그 방지 {#duplicate-tag-guard}

RFID 리더가 옆 슬롯의 스풀 태그를 읽을 수 있습니다. **Spoolman 중복 태그 방지**를 켜면(기본값) SpoolLink가 다른 툴헤드에 이미 있는 태그를 무시하고 경고를 기록합니다. 먼저 읽은 스풀이 중복 할당되는 것을 막습니다. 스풀을 옮긴 뒤에는 이전 툴헤드의 할당을 지우면 태그를 인식합니다. 스풀의 수동 할당은 언제든지 가능합니다.

이 기능은 SpoolLink가 할당하는 스풀에 적용됩니다. 태그 자체에 저장된 필라멘트 정보는 Klipper가 적용하며 필터링되지 않습니다.

태그 하나로 스풀 하나를 여러 툴헤드에 할당하려면 이 기능을 끄세요. 설정은 `extended2.cfg`의 `[spoolman]` 섹션에 있는 `duplicate_uid_guard`입니다.

## Fluidd에서 스풀 선택하기 {#selecting-a-spool-in-fluidd}

Fluidd 또는 Mainsail의 Spoolman 패널에서 스풀을 선택하면 Moonraker의 활성 스풀이 설정됩니다. 기본적으로 SpoolLink는 활성 툴헤드의 스풀로 되돌립니다.

**Fluidd에서 선택한 스풀 할당**을 켜면(기본값은 꺼짐) 선택한 스풀을 활성 툴헤드에 할당합니다. `SET_SPOOL_ID`과 마찬가지로 필라멘트 정보가 적용되고 해당 툴헤드의 태그가 스풀에 연결됩니다.

- 툴헤드에 이미 할당된 스풀은 다른 툴헤드에 할당되지 않습니다.
- 활성 스풀을 지워도 툴헤드의 할당은 해제되지 않습니다.
  `SET_SPOOL_ID SPOOL_ID=0` 또는 필라멘트 관리자를 사용하세요.
- 스풀을 할당할 수 없으면 활성 스풀은
  해당 툴헤드의 스풀로 돌아가고 오류는 `moonraker.log`에 기록됩니다.

설정은 `extended2.cfg`의 `[spoolman]` 섹션에 있는 `fluidd_assign`입니다.

## 위치 동기화 {#location-mirroring}

**Spoolman 위치 동기화**를 켜면(**설정 > 통합**, 기본값은 꺼짐) SpoolLink가 각 스풀의 Spoolman 위치를 스풀이 장착된 툴헤드에 맞춥니다.

- 익스트루더 `T<n>`에 스풀을 장착하면 Spoolman 위치가
  `<printer> T<n>`로 바뀝니다. 수동으로 설정한 위치도 덮어씁니다. OrcaSlicer를 닫은 상태에서 프린터로 직접 태그를 스캔해도 Spoolman과 모든 Spoolman 앱의 위치 열에 스풀의 실제 위치가 표시됩니다.
- 스풀을 빼면 위치를 지웁니다. 위치가 여전히
  해당 툴헤드(`<printer> T<n>`)를 가리킬 때만 지웁니다. "서랍", 선반, 다른 프린터의 슬롯처럼 수동 설정한 위치는 스풀을 빼도 유지됩니다.
- 어느 툴헤드에 어떤 스풀이 있는지는 계속 `print_task_config.filament_spool_id`에서
  확인합니다. 이 기능은 Spoolman의 위치 열만 갱신합니다. Spoolman에 쓰기를 시도하다 실패하면 로그에 기록하고 연결 작업은 계속 진행합니다.
- Spoolman 연결이 복구되면 현재 장착된 스풀의 위치를
  다시 기록합니다. 연결이 끊긴 동안 제거된 스풀은 이전 위치를 유지합니다.

프린터 이름의 기본값은 호스트 이름입니다. 설정을 켤 때 다른 이름을 입력할 수 있으며, 비워 두면 호스트 이름으로 돌아갑니다. `extended2.cfg`의 `[spoolman]` 아래에 `printer_name`로 저장됩니다. 프린터의 Moonraker 안에서 작동하므로 RFID 스캔, `SET_SPOOL_ID`, OrcaSlicer 연결에 모두 적용됩니다. OrcaSlicer의 u1control 플러그인도 같은 선택 기능을 제공하지만([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), OrcaSlicer가 열려 있을 때만 작동합니다.

## 앱 {#apps}

ForgeU1과 Spoolman에 연동되는 OrcaSlicer 플러그인 및 주변 장치(`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`)는 [연동 플러그인과 도구](plugins.md)를 참고하세요.

SpoolLink를 지원하는 커뮤니티 앱입니다. 필라멘트를 장착할 때 태그를 스캔하면 해당 스풀이 자동으로 확인됩니다. Spoolman 기본 지원 태그와 호환되지 않는 앱은 [미지원 앱](#not-supported-apps)에 따로 나와 있습니다.

| 앱 | 작성자 | 플랫폼 | 읽기 지원 | SpoolLink 지원 | 기존 스풀 | Spoolman 태그 | 소스 | 작성자 후원 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android([릴리스](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) 또는 소스에서 빌드) | OpenSpool, UID로 모든 태그(NTAG, Mifare Classic) | 참조 구현. UID로 태그와 스풀 연결, OpenSpool 태그 정보 자동 입력 | ✅ (참고 사항 참조) | ✅ (참고 사항 참조) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS([릴리스](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA를 AltStore 등으로 사이드로드. 소스에서 빌드하려면 NFC 권한을 위한 유료 Apple Developer 계정 필요) | OpenSpool, UID로 태그 읽기(iOS에서는 NTAG만 가능, Mifare Classic 미지원) | 참조 구현. UID로 태그와 스풀 연결, OpenSpool 태그 정보 자동 입력 | ✅ (참고 사항 참조) | ✅ (참고 사항 참조) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool, Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality(제조사 태그 해석과 자동 입력, Bambu Lab 및 Creality는 제조사별 키 필요), 연결 시 모든 태그의 UID 사용 | 태그와 스풀 연결, 스풀 생성과 연결을 한 번에 수행, 여러 태그 연결, 제조사 태그 연결 | ✅ (참고 사항 참조) | ✅ (참고 사항 참조) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![미국](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![유럽](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![글로벌](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 추천 코드: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS([TestFlight 베타](https://testflight.apple.com/join/Y4BmejQk) 또는 소스에서 빌드) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE, 기타 태그는 UID로 읽기(Mifare Classic 포함) | UID로 태그와 스풀 연결. Mifare Classic 등 세부 정보를 읽지 못하는 태그도 UID만으로 연결 | – | ✅ (참고 사항 참조) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, 참고 사항 참조) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android([릴리스](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool, Bambu Lab(사용자가 키 제공), 이전 Spool Studio 태그(변환용), UID로 모든 태그 | NFC 카드 UID로 태그와 스풀 연결, Paxx12 호환 OpenSpool 태그 쓰기, 프린터가 보고하는 툴헤드 상태 표시 | ✅ (참고 사항 참조) | ✅ (참고 사항 참조) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | 읽기 및 쓰기 시 UID로 태그와 스풀 연결. `card_uids`에 저장하며 Spoolman 0.27.0 이상에서는 기본 지원 태그로도 저장. Paxx12 호환 OpenSpool 태그 쓰기, 스풀당 태그 여러 개 지원, 태그를 다른 스풀에 재사용하면 UID 연결 이동 | ✅ (참고 사항 참조) | ✅ 작성자 보고(참고 사항 참조) | 소스 비공개 | — |

### 미지원 앱 {#not-supported-apps}

이 앱은 Spoolman 기본 지원 태그를 지원하지 않아 태그 연결을 `card_uids`에만 저장합니다. [카드 UID 저장 방식](#card-uid-storage)이 **카드 UID**(기본값)일 때만 작동합니다. **Spoolman 기본 지원 태그**로 바꾸면 스풀을 찾을 수 없습니다.

| 앱 | 작성자 | 플랫폼 | 읽기 지원 | SpoolLink 지원 | 기존 스풀 | Spoolman 태그 | 소스 | 작성자 후원 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux(데스크톱, ACR122U USB NFC 리더, [릴리스](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool(NTAG), Mifare Classic은 UID만 읽기 | 태그와 스풀 연결(스풀당 최대 2개) | ✅ (참고 사항 참조) | **미지원** — `card_uids`만 사용 | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | 자체 호스팅(Windows, [릴리스](https://github.com/MKloberg/3dmrp/releases/latest)), Android의 Chrome으로 휴대전화에서 사용 | UID로 모든 태그(Web NFC로 스캔해 선택, 내용 분석은 지원하지 않음) | 프린트 팜 관리. 태그와 스풀 연결, NFC 스캔으로 선택, AFC 채널 제어, U1 터치스크린 미러링 | – (참고 사항 참조) | **미지원** — `card_uids`만 사용 | [GitHub](https://github.com/MKloberg/3dmrp) (소스 공개, 라이선스 없음) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### 앱 참고 사항 {#app-notes}

- **기존 스풀**은 이전 태그를 SpoolLink 연결로 변환하는 기능입니다.
  SpoolLink를 사용하기 전에 태그를 붙인 스풀도 계속 인식됩니다.
  - **SpoolLink 앱**(Android 및 iOS) — 스캔한 태그에 OpenSpool
    `spool_id`이 있으면 자동으로 해당 스풀에 연결합니다.
  - **SpoolPainter** — 스캔한 태그에 OpenSpool `spool_id`이 있으면
    해당 스풀을 찾아 다시 연결할지 묻습니다.
  - **SpoolTagger** — 앱을 시작하면 Spoolman 라이브러리 전체를
    한 번에 마이그레이션합니다.
  - **FilaSpool** — OpenSpool, OpenPrintTag, OpenTag3D 태그를 읽습니다.
    스캔한 태그의 `spool_id`가 앱에서 Spoolman에 연결한 스풀의 것이면
    태그의 UID를 해당 스풀에 등록합니다. 따라서
    이전에 쓴 태그를 다시 쓸 필요가 없습니다. `spool_id`가 없는 태그는
    OpenTag3D를 포함해 필라멘트 정보만 읽고 스풀에 연결하지 않습니다.
  - **3DMRP** — v0.8.1부터 현재 방식으로 기록합니다. 이전에 연결한 태그는
    다시 스캔할 때 갱신합니다.
  - **Spool Studio** — v3에서는 앱 자체의 이전 스풀 ID 형식(SpoolLink 도입 전)으로
    쓴 태그를 확인받은 뒤 변환합니다. SpoolLink 도입 전 펌웨어용으로
    v2 안정 버전도 제공됩니다.
- **Spoolman 태그**는 앱이 Spoolman의 NFC/RFID 기본 지원 태그를 읽고 쓸 수 있음을 뜻합니다.
  Spoolman v0.27.0 이상에서 [카드 UID 저장 방식](#card-uid-storage)을 **Spoolman 기본 지원 태그**로 설정해도 계속 작동합니다. 별도 안내가 없으면 앱과 프린터의 저장 방식을 일치시키세요. 프린터는 한 곳만 읽습니다.
  - **SpoolLink 앱**(Android 및 iOS) — v0.2.0부터 **Settings → Tag
    Storage**에서 **Card UIDs**(기본값) 또는 **Spoolman native tags**를 선택합니다.
    선택한 저장소만 읽고 씁니다.
  - **SpoolPainter** — v2.5.0부터 **Settings → Spoolman tag storage**에서
    **Card UIDs**(기본값) 또는 **Spoolman native tags**를 선택합니다. 선택한
    저장소만 읽고 씁니다. 전환하면 연결을 새 저장소에 복사하고
    이전 저장소의 연결은 그대로 둡니다.
  - **SpoolKid** — v0.24부터 두 저장 방식에 별도 스위치가 있습니다.
    읽을 때는 기본 지원 태그가 우선하며 설정에서 저장소 간에 연결을 복사할 수 있습니다.
    v0.37부터는 프린터가 읽는 저장소를 켜고 그곳에 연결을 복사합니다.
  - **Spool Studio** — v3.1.0부터 지원합니다. v3.1.3부터는 서버마다
    두 저장소 모두(기본값, 읽을 때 기본 지원 태그 우선),
    `card_uids`만, 또는 기본 지원 태그만 선택할 수 있습니다. 설정에서 `card_uids` 연결을
    기본 지원 태그에 복사할 수도 있습니다.
  - **FilaSpool** — Spoolman v0.27.0 이상에서는 두 저장소에 모두 쓰므로
    프린터의 어느 설정에서든 작동합니다. 작성자가 제공한 정보입니다.
    앱의 소스가 비공개이므로 확인할 수 없었습니다.
- **소스** — FilaSpool을 제외한 모든 앱의 최신 버전은
  소스가 공개되어 있습니다.
  - **SpoolKid** — v0.9까지는 MIT 라이선스로 공개되었고 이후 비공개로 개발했습니다.
    v0.34(2026년 11월)부터는 AGPL-3.0으로 소스가 다시 공개되었습니다.
  - **3DMRP** — 저장소는 공개되어 있지만 라이선스 파일은 없습니다.
- Android에서는 Chrome 기반 모바일 NFC 클라이언트(Web NFC
  API)를 사용할 수 있습니다. 프린트 팜 서버 자체는 Windows에서만 실행됩니다.
- 필라멘트 정보(소재, 색상, 온도)를 태그에 쓰는 앱은
  [RFID 형식 및 리더 설계](design/rfid.md#apps)에 나와 있습니다.

## 외부 리더 {#external-readers}

커뮤니티에서 제작한 외부 리더는 프린터 내장 리더와 같은 `filament_detect/set` 웹훅에 감지된 태그를 보냅니다. UID로 Spoolman 스풀을 찾으려면 외부 리더가 감지한 모든 태그의 UID를 보고해야 합니다. [OpenRFID](design/rfid.md#enabling-openrfid)가 해석할 수 없는 태그는 UID만 보고하듯이, 외부 리더도 내용을 읽을 수 없는 태그의 UID를 보내야 합니다. `info` 없이 호출하면 슬롯에 있는 카드가 유지됩니다. 슬롯을 지우려면 빈 `info`와 `"clear": 1`를 보내세요. [설정 동작](design/filament_detect.md#set-semantics)을 참고하세요.

| 프로젝트 | 작성자 | SpoolLink 지원 | 소스 | 작성자 후원 |
|---------|--------|--------------------|--------|---------------------|
| 외부 리더 — wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 일부 지원. 태그 내용이 유효한 OpenSpool JSON일 때만 보고합니다. 읽을 수 없거나 비어 있거나 제조사 형식인 태그는 보고하지 않으므로 해당 스풀을 UID로 찾을 수 없습니다. | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| 외부 리더 — baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 완전 지원. 기본값인 "UID 전용" 모드에서는 감지된 모든 태그의 UID를 보고합니다. OpenSpool 정보도 보내는 전체 읽기 모드로 전환할 수 있지만 이 경우 유효한 OpenSpool 태그만 보고합니다. | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

두 리더의 하드웨어 및 설정은 [RFID 형식 및 리더 설계](design/rfid.md#readers)를 참고하세요.

## G-code 명령 {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Spoolman 스풀을 익스트루더 채널에 할당합니다. 채널의 RFID 카드 UID를 읽어 스풀에 연결하므로 다음 스캔에서 스풀을 자동으로 찾습니다. 필라멘트 정보도 채널에 적용합니다.

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| 매개변수 | 기본값 | 설명 |
|-----------|---------|-------------|
| `LANE` | — | 채널 이름(예: `E0`). [AFC-Lite](afc-lite.md)가 켜져 있으면 AFC-Lite에서 조회하며, 꺼져 있으면 이름 자체를 사용합니다. |
| `CHANNEL` | — | 익스트루더 채널 번호(`0`~`3`). `LANE` 대신 사용합니다. |
| `SPOOL_ID` | `0` | Spoolman 스풀 ID. `0`은 할당을 해제하고 Spoolman에서 채널의 카드 연결도 해제합니다. 다음 스캔에서 다시 할당되지 않습니다. |

Spoolman 통합 자체에서 매크로를 제공하므로 Spoolman을 켜면 AFC-Lite 사용 여부와 관계없이 실행할 수 있습니다. AFC-Klipper-Add-On(Klipper의 `extras`에 있는 `AFC_utils.py`)을 설치하면 해당 애드온이 자체 `SET_SPOOL_ID`을 제공하므로 이 매크로는 포함되지 않습니다.

G-code 명령은 필라멘트 장착처럼 이미 실행 중인 명령이 끝날 때까지 기다립니다. [할당 엔드포인트](#assign-endpoint)는 기다리지 않습니다.

## 할당 엔드포인트 {#assign-endpoint}

`POST /server/spoollink/assign`(JSON-RPC `server.spoollink.assign`)는 G-code 없이 `SET_SPOOL_ID`과 같은 작업을 수행하므로 익스트루더가 필라멘트를 장착하는 중에도 작동합니다. 필라멘트 관리자가 이 엔드포인트를 사용합니다.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| 매개변수 | 기본값 | 설명 |
|-----------|---------|-------------|
| `channel` | — | 익스트루더 채널 번호(`0`~`3`) |
| `spool_id` | — | Spoolman 스풀 ID. `0`는 할당과 카드 연결을 해제합니다. |
| `card_uid` | `""` | 16진수 RFID 카드 UID. 비어 있으면 채널의 카드를 사용합니다. |

스풀을 적용하면 `channel`, `spool_id`, 사용된 `card_uid`을 반환합니다. 실패 시 오류를 반환합니다. `SET_SPOOL_ID SPOOL_ID=0`와 달리 할당을 해제해도 익스트루더의 유량 보정은 초기화하지 않습니다.

스풀은 실제로 존재해야 합니다. Spoolman이 요청한 스풀을 반환하지 않으면 카드가 다른 스풀에 연결되어 있어도 아무것도 적용하지 않습니다.

## 스풀 할당 해제 로그 {#spool-drop-log}

툴헤드에서 스풀 할당이 해제된 이유를 확인하려면 **Spoolman 스풀 할당 해제 기록**을 켜세요(`extended2.cfg`의 `[spoolman]` 섹션에 있는 `log_spool_drops`, 기본값은 꺼짐). 툴헤드의 스풀 ID가 `0`로 바뀔 때마다 `moonraker.log`에 한 줄씩 기록합니다. Klipper를 다시 시작할 때 발생한 변경도 포함됩니다.

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch`은 채널(`0`~`3`)이고 `spool_id`는 기존에 할당된 스풀입니다. 나머지 값은 할당이 해제된 시점의 값입니다.

## 문제 해결 {#troubleshooting}

### Fluidd에서 Spoolman 실시간 업데이트가 작동하지 않음 {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd에 "Live updates from Spoolman aren't working"이 표시되고 Spoolman에는 `Refused a websocket handshake from an untrusted origin`이 기록됩니다. 브라우저는 실시간 업데이트를 받기 위해 Spoolman에 직접 연결합니다. Spoolman은 다른 주소에서 제공하는 페이지의 연결을 거부합니다.

Spoolman 환경에서 `SPOOLMAN_CORS_ORIGIN`에 `http://`를 포함한 Fluidd 또는 Mainsail 접속 주소를 설정한 뒤 Spoolman을 다시 시작하세요. 주소가 여러 개면 쉼표로 구분하세요.

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*`는 모든 주소를 허용합니다. 방문하는 모든 웹사이트가 Spoolman 데이터를 읽고 바꿀 수 있으므로 신뢰할 수 있는 네트워크에서만 사용하세요. [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703)을 참고하세요.

## 알려진 충돌 {#known-conflicts}

- **SpoolLink를 쓰기 전에 설치한 Spoolman 매크로가 남아 있는 경우.**
  SpoolLink로 전환하기 전에 Spoolman을 수동으로 연결했다면(예: `CHANGE_SPOOL` 및 관련 매크로가 포함된 커뮤니티 `spoolman_multi_tool` 방식의 Klipper include 파일) 기존 파일이 통합과 충돌할 수 있습니다. 이 경우 Klipper가 다음과 같은 오류를 표시하며 시작하지 못할 수 있습니다.

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  여기에서 Spoolman을 켜기 전에 이전 include 파일의 이름을 바꾸거나 삭제하세요. 예를 들어 이름 끝에 `.bak`를 붙이세요. 보고된 사례와 해결 방법은 [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479)을 참고하세요.

## 제한 사항 {#limitations}

- 프린터에서 HTTP로 Spoolman에 연결할 수 있어야 합니다.
- 스풀 생성과 RFID 할당에는 현재 Spoolman v1 API가 필요합니다.
- UID가 이미 할당되었는지 확인할 때 SpoolLink와 같은 1000개 스풀 조회 한도를 적용합니다.
- 스캔한 카드가 스풀에 연결되어 있지 않으면
  `moonraker.log`에만 기록합니다. Klipper 콘솔에는 표시하지 않습니다.

전송 형식, 사용자 필드 및 구성 요소 간 흐름은 [설계 참고 사항](design/spoolman.md)을 참고하세요. `spool_id`를 표시하는 AFC 채널 상태는 [AFC-Lite](afc-lite.md)를 참고하세요.
