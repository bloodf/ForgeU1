---
title: "Spoolman 연동 설계"
---

# Spoolman 연동 설계 {#spoolman-integration-design}

# Spoolman 사용자 지정 필드 {#spoolman-custom-fields}

| 엔터티 | 키 | 용도 |
|--------|-----|---------|
| `spool` | `card_uids` | 스풀과 연결된 NFC UID의 쉼표로 구분한 대문자 16진수 목록 |
| `filament` | `variant` | 필라멘트 세부 유형 또는 변형(예: "Silk", "Matte") |

두 필드 모두 Spoolman의 이중 직렬화 문자열 규칙을 따릅니다. 내부 값을 JSON으로 인코딩한 뒤 저장하므로 UID `"AABBCCDD"` 하나를 `"\"AABBCCDD\""`로 저장합니다. `spoollink`은 읽을 때 디코딩하고 쓸 때 다시 인코딩합니다.

## `card_uids` 사용자 지정 필드 {#card_uids-custom-field}

NFC 태그 UID는 Spoolman의 스풀 엔터티에 있는 `card_uids` 사용자 지정 필드에 저장합니다.

### 필드 정의(최초 연결 테스트 때 생성) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### 전송 형식 {#wire-format}

`extra.card_uids` 값은 **JSON으로 인코딩한 문자열**입니다. 클라이언트는 전송 전에 문자열 값을 JSON 따옴표로 감쌉니다. 따라서 다른 JSON 문자열이 들어 있는 JSON 문자열로 수신됩니다.

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

디코딩한 내부 문자열은 대문자 16진수 UID를 쉼표로 구분한 목록입니다.

```
AABBCCDD,11223344
```

### 인코딩 규칙 {#encoding-rule}

쓰기 전에 UID를 쉼표로 구분한 문자열을 JSON으로 인코딩해야 합니다.

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### 디코딩 규칙 {#decoding-rule}

읽을 때 바깥의 JSON 따옴표가 있으면 제거합니다. 인코딩한 값과 원시 값 모두 처리합니다.

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### `card_uids`의 PATCH 본문 {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID 형식 {#uid-format}

NFC 태그 UID 형식은 **구분 기호 없는 대문자 16진수**입니다.

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## 동기화 로직(현재 스풀에 추가하고 다른 스풀에서 제거) {#sync-logic-add-to-current-remove-from-others}

NFC 태그를 스캔하거나 스풀에 할당하면 다음 순서로 처리합니다.

1. `GET api/v1/spool/{id}`을 통해 대상 스풀을 **가져옵니다**.
2. 태그 UID가 `extra.card_uids`에 없으면 **추가합니다**.
3. `PATCH api/v1/spool/{id}`을 통해 갱신한 UID 목록을 **씁니다**.
4. 같은 UID가 들어 있는 다른 활성 스풀을 **검색합니다**. 스풀은
   `limit`과 `offset`로 한 페이지에 1,000개씩 가져온 뒤 `card_uids`으로 필터링합니다. 1,000개 미만인 페이지에서 검색을 끝냅니다. 같은 스풀 ID가 반복되면 검색 결과를 무효로 처리합니다.
5. 다른 스풀 각각의 `card_uids`에서 UID를 **제거**하고 `PATCH`로 다시 기록합니다.

캐시를 동기화할 때도 같은 페이지 단위 스냅샷을 사용합니다. 한 페이지라도 조회에 실패하면 기존 캐시를 유지합니다. 필라멘트 관리자도 활성 스풀을 페이지 단위로 가져와 각 스풀 ID를 한 번씩만 표시합니다. 마이그레이션 도구는 보관 처리한 스풀도 포함합니다.

---

## `variant` 사용자 지정 필드(필라멘트) {#variant-custom-field-filament}

필라멘트 세부 유형(예: "Silk", "Matte")은 Spoolman의 필라멘트 엔터티에 있는 `variant` 사용자 지정 필드에 저장합니다.

### 필드 정의(최초 연결 테스트 때 생성) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

값은 `card_uids`과 동일하게 JSON으로 인코딩한 문자열 규칙을 따릅니다.

```
extra.variant = "\"Silk\""
```

### 세부 유형을 포함한 필라멘트 생성 요청 본문 {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Spoolman 기본 태그 {#spoolman-native-tags}

Spoolman v0.27.0은 하드웨어 UID를 키로 사용하는 NFC/RFID 태그를 추가했습니다([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). 각 태그는 하나의 스풀 또는 필라멘트에만 속합니다. UID는 `card_uids`과 같은 형식인 구분 기호 없는 대문자 16진수로 정규화합니다.

| 작업 | 요청 |
|-----------|---------|
| 조회 | `GET api/v1/spool?tag={uid}` |
| 연결 | `{"uid": "{uid}"}`를 포함한 `POST api/v1/spool/{id}/tag`. 다른 스풀에 연결되어 있으면 `spool_id`를 포함한 `409` |
| 연결 해제 | `DELETE api/v1/spool/{id}/tag/{uid}` |

스풀 응답에는 연결된 태그가 `tags: [{"uid": ...}]`으로 포함됩니다.

## 저장 방식 선택 {#choosing-the-store}

SpoolLink와 필라멘트 관리자는 하나의 저장 방식만 사용합니다. `extended2.cfg`의 `[spoolman]` 섹션에 있는 `tag_store`에서 설정하면 Moonraker의 `[spoollink]` 섹션에 반영됩니다.

- `card_uids`(기본값) - 모든 Spoolman 버전의 `card_uids` 사용자 지정 필드.
- `native`(실험적) - 기본 태그. SpoolLink는 시작할 때와 카드를 조회하기 전에 `GET api/v1/info`를 확인하며,
  `0.27.0` 이상으로 확인되면 반복 검사를 중단합니다. 더 오래된 서버에서는 카드 조회 시 오류를 반환하며 다른 저장 방식으로 대체하지 않습니다.

## 전환 및 마이그레이션 {#switching-and-migration}

펌웨어 설정의 **Spoolman 태그 저장 방식** 설정에서 저장 방식을 전환합니다. Moonraker를 중지하고 `spoollink_migrate.py --host {url} {store}`을 실행합니다. 마이그레이션이 성공한 경우에만 `tag_store`를 설정한 뒤 Moonraker를 다시 시작합니다. 스크립트는 페이지를 끝까지 순회해 모든 스풀(`limit=1000&offset=...&allow_archived=true`)을 나열하고 각 연결을 선택한 저장소로 옮깁니다.

`native`으로 전환할 경우 각 `card_uids` 항목을 다음과 같이 처리합니다.

- 기본 태그로 연결한 뒤 `card_uids`에서 제거합니다.
- 다른 스풀에 이미 태그가 연결되어 있다면 연결을 추가하지 않고 `card_uids`에서 제거합니다.
  이 경우 해당 태그 쪽 연결을 더 최근 것으로 간주합니다(`409`).
- 이 항목을 `card_uids`에 그대로 두고 보고하는 경우는 같은 UID가 여러 스풀에 있거나
  연결에 실패했을 때입니다.

`card_uids`으로 전환할 경우 각 스풀 태그를 `card_uids`에 추가합니다. 필드가 없으면 새로 만들고, 다른 스풀의 `card_uids`에서 같은 UID를 제거한 뒤 태그 연결을 해제합니다. Spoolman 버전이 `0.27.0`보다 낮으면 태그가 없으므로 옮기지 않습니다.

펌웨어 설정의 문제 해결 메뉴에 있는 **Spoolman 태그 마이그레이션 재시도** 작업은 현재 저장 방식으로 스크립트를 다시 실행해 아직 남아 있는 항목을 옮깁니다.

# `spoollink` 구성 요소 동작 흐름 {#spoollink-component-flow}

`spoollink`은 Moonraker 구성 요소(`moonraker/components/spoollink.py`)입니다. Moonraker 설정에 `[spoollink]` 섹션이 있으면 로드됩니다. Moonraker 이벤트 루프에서 실행되고 내장 `http_client`, `klippy_apis`, `spoolman` 구성 요소를 직접 사용하므로 자체 WebSocket 연결을 유지하지 않습니다.

1. 초기화할 때 `spoollink`이 `server.register_remote_method("spoollink_resolve_spool", ...)`를 호출합니다.
   Moonraker는 Klippy `ready`이 발생할 때마다 Klipper에 다시 등록합니다. 따라서 Klipper를 재시작해도 연결이 유지됩니다.
2. 시작 시(`component_init`) `spoollink`가 `GET api/v1/field/spool`과 다음 함수를 호출합니다.
   `GET api/v1/field/filament`은 사용자 지정 필드 `card_uids`와 `variant`이 있는지 확인하고, 없으면 `POST api/v1/field/{entity}/{key}`로 만듭니다. `card_uids`는 [카드 UID 저장소](#choosing-the-store)로 쓰는 경우에만 만듭니다. `tag_store: native`을 사용할 때는 먼저 `GET api/v1/info`에서 기본 태그 지원 여부를 확인합니다.
3. Klipper 또는 AFC가 `channel`, `spool_id`, `card_uid` 중 하나 이상을 사용해 `spoollink_resolve_spool`을 호출합니다.
   `POST /server/spoollink/assign`은 같은 단계를 G-code 없이 직접 실행합니다. `spool_id: 0`를 사용하면 `status: "clear"`와 함께 `spoollink/set`을 호출해 카드 연결을 해제합니다.
4. `spoollink`은 Spoolman에서 스풀을 조회합니다.
   - ID 기준: `GET api/v1/spool/{id}`
   - 카드 UID 기준: 기본 태그를 사용하면 `GET api/v1/spool?tag={uid}`을 호출합니다. 그 외에는
     `GET api/v1/spool?limit=1000`을 조회하고 클라이언트에서 `extra.card_uids`로 필터링합니다
     (쉼표로 구분하고 JSON으로 인코딩한 대문자 16진수 UID).
5. `spool_id`과 `card_uid`가 모두 주어지면 같은 UID가 있는 다른 스풀에서
   먼저 UID를 제거합니다. UID 하나는 한 번에 스풀 하나에만 속할 수 있습니다. 그다음 카드가 아직 스풀에 연결되어 있지 않으면 `spoollink`이 연결합니다. 기본 태그를 사용할 때는 `POST api/v1/spool/{id}/tag`를 호출합니다. 그 외에는 `PATCH api/v1/spool/{id}`을 `{"extra": {"card_uids": "\"UID1,UID2\""}}`와 함께 호출합니다(Spoolman의 사용자 지정 필드 API가 요구하는 JSON 인코딩 문자열).
6. 성공하면 `spoollink`이 조회한 필라멘트 정보를 Klipper로 보냅니다. 이때 호출하는
   `spoollink/set` 엔드포인트는 Klipper `[spoollink]` 라우터가 등록합니다. 이 엔드포인트는 필라멘트 정보를 `filament_protocol.FILAMENT_INFO_STRUCT`과 병합해 `print_task_config`에 적용합니다.
7. SpoolLink `force_generic_vendor`을 켜면 Snapmaker 이외의 필라멘트 메타데이터를
   Klipper에 보낼 때 제조사를 `Generic`으로 지정하고 세부 유형을 지웁니다. 조회한 Spoolman 객체, 스풀 ID, 카드 UID, 캐시 데이터, 활성 스풀 추적 및 사용량 보고는 그대로 유지됩니다.
8. Klipper는 메타데이터를 `print_task_config`에 저장하고 구독자에게 알립니다.
   `AFC_lane.get_status()`은 Fluidd/Mainsail에 `spool_id`을 제공합니다.
9. `clear_missing_card`이 켜져 있으면(기본값) `filament_detect`
   업데이트에 더 최근의 `CARD_EVENT_TIME`이 있고 `CARD_UID`와 `CARD_TYPE`이 없으며 `OFFICIAL`가 거짓인 경우, 읽기에서 카드를 찾지 못한 것으로 처리합니다. 채널 스풀이 카드 읽기를 통해 `spoollink`에서 적용되었고 `print_task_config`이 계속 해당 스풀 ID를 가진다면, `spoollink`이 비어 있는 정보를 `spoollink/set`로 전달해 채널을 지웁니다. 채널 잠금으로 순차 처리하며, 필라멘트가 빠질 때 순정 Klipper가 처리하는 방식과 같습니다. Spoolman의 스풀은 수정하지 않고 카드 연결도 유지하므로 카드를 다시 읽으면 스풀을 다시 로드합니다. 카드 없이 적용한 스풀(빈 채널의 `SET_SPOOL_ID`), 응답했지만 읽을 수 없는 태그(`CARD_TYPE` 설정), 다른 곳에서 채널 스풀을 바꾼 경우, `/server/spoollink/assign`로 직접 지운 경우에는 제거하지 않습니다. 스풀을 설정한 카드는 Moonraker 메모리에서만 추적하므로 Klipper 재시작 뒤 첫 번째 읽기에서도 제거하지 않습니다.


# 테스트 {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh`은 버전별로 새 `ghcr.io/donkie/spoolman` 컨테이너를 띄워 `spoolman_test.py`을 실행합니다. 기본 버전은 `0.27.0`과 `0.26.1`이며 버전을 직접 지정할 수 있습니다. 실제 `spoollink` 구성 요소를 로드하되 Moonraker 일부는 스텁으로 대체하고, 임시 `extended2.cfg`을 대상으로 `spoollink_migrate.py` 및 펌웨어 설정 명령을 실행합니다. 두 카드 UID 저장소, 양방향 마이그레이션, 이전 Spoolman에서 기본 태그를 거부하는 동작을 확인합니다. Docker와 Python 3이 필요하며 펌웨어 설정 검사에는 PyYAML이 필요합니다.

같은 디렉터리의 `spoollink_assign_test.py`은 Docker 없이 메모리상 Spoolman을 대상으로 `/server/spoollink/assign`과 `spoollink/set` 지우기 동작을 테스트합니다.
