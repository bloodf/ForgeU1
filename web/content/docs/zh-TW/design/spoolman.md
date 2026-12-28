---
title: "Spoolman 整合設計"
---

# Spoolman 整合設計 {#spoolman-integration-design}

# Spoolman 自訂欄位 {#spoolman-custom-fields}

| 實體 | 鍵 | 用途 |
|--------|-----|---------|
| `spool` | `card_uids` | 與線軸關聯、以逗號分隔的大寫十六進位 NFC UID |
| `filament` | `variant` | 線材子類型／變體（例如「Silk」、「Matte」） |

兩個欄位都使用 Spoolman 的雙重序列化字串慣例：內層值在儲存前先經 JSON 編碼，因此單一 UID `"AABBCCDD"` 會儲存為 `"\"AABBCCDD\""`。`spoollink` 在讀取時解碼，寫入時重新編碼。

## `card_uids` 自訂欄位 {#card_uids-custom-field}

NFC 標籤 UID 儲存在 Spoolman 線軸實體中名為 `card_uids` 的自訂欄位。

### 欄位定義（首次連線測試時建立） {#field-definition-created-on-first-connection-test}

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

### 傳輸格式 {#wire-format}

`extra.card_uids` 值是 **JSON 編碼字串**：用戶端傳送前會以 JSON 引號包住字串值，因此收到的是包含另一個 JSON 字串的 JSON 字串：

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

解碼後，內層字串是以逗號分隔的大寫十六進位 UID 清單：

```
AABBCCDD,11223344
```

### 編碼規則 {#encoding-rule}

寫入前，以逗號分隔的 UID 字串必須經 JSON 編碼：

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### 解碼規則 {#decoding-rule}

讀取時，若存在外層 JSON 引號則將其移除；同時處理編碼及原始形式：

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### `card_uids` 的 PATCH 本文 {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID 格式 {#uid-format}

NFC 標籤 UID 格式為**大寫十六進位，沒有分隔符號**：

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## 同步邏輯（「加入目前線軸，從其他線軸移除」） {#sync-logic-add-to-current-remove-from-others}

掃描 NFC 標籤或將它指派給線軸時：

1. 透過 `GET api/v1/spool/{id}` **擷取**目標線軸。
2. 若標籤 UID 尚未存在，將它**附加**至 `extra.card_uids`。
3. 透過 `PATCH api/v1/spool/{id}` **寫入**更新後的 UID 清單。
4. **搜尋**包含相同 UID 的其他作用中線軸。使用
   `limit` 和 `offset` 每頁擷取 1,000 個線軸，再依 `card_uids` 篩選。少於一頁時結束搜尋。重複的線軸 ID 會使結果無效。
5. 從其他每個線軸的 `card_uids` **移除** UID，並透過 `PATCH` 寫回。

快取協調使用相同的分頁快照，若任何頁面失敗則保持快取不變。Filament Manager 也會分頁取得作用中線軸，每個線軸 ID 只顯示一次。遷移工具包含封存線軸。

---

## `variant` 自訂欄位（線材） {#variant-custom-field-filament}

線材變體（例如「Silk」、「Matte」）儲存在 Spoolman 線材實體中名為 `variant` 的自訂欄位。

### 欄位定義（首次連線測試時建立） {#field-definition-created-on-first-connection-test-1}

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

此值遵循與 `card_uids` 相同的 JSON 編碼字串慣例：

```
extra.variant = "\"Silk\""
```

### 建立含變體的線材本文 {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Spoolman 原生標籤 {#spoolman-native-tags}

Spoolman v0.27.0 新增以硬體 UID 為鍵的 NFC/RFID 標籤（[Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)）。標籤只屬於一個線軸或線材，其 UID 會正規化為不含分隔符號的大寫十六進位，與 `card_uids` 使用的形式相同。

| 操作 | 請求 |
|-----------|---------|
| 查詢 | `GET api/v1/spool?tag={uid}` |
| 連結 | `POST api/v1/spool/{id}/tag` 搭配 `{"uid": "{uid}"}`；若其他線軸持有則 `409` 搭配 `spool_id` |
| 解除連結 | `DELETE api/v1/spool/{id}/tag/{uid}` |

線軸回應會以 `tags: [{"uid": ...}]` 提供已連結標籤。

## 選擇儲存方式 {#choosing-the-store}

SpoolLink 與 Filament Manager 只使用一種儲存方式，由 `extended2.cfg` 的 `[spoolman]` 區段中 `tag_store` 設定，並呈現在 Moonraker 的 `[spoollink]` 區段：

- `card_uids`（預設）- `card_uids` 自訂欄位，適用於所有 Spoolman 版本。
- `native`（實驗性）- 原生標籤。SpoolLink 在啟動時及每次解析卡片前檢查 `GET api/v1/info`，
  直到回報 `0.27.0` 或更新版本；舊版伺服器的卡片解析會回報錯誤，不會回退。

## 切換與遷移 {#switching-and-migration}

firmware-config 的 **Spoolman Tag Storage** 設定可切換儲存方式。它會停止 Moonraker、執行 `spoollink_migrate.py --host {url} {store}`、只在遷移成功時設定 `tag_store`，然後重新啟動 Moonraker。指令碼列出所有線軸（`limit=1000&offset=...&allow_archived=true`，跨所有頁分頁），並將每個連結移至所選儲存方式。

至 `native`，對每個 `card_uids` 項目：

- 將其連結為原生標籤，再從 `card_uids` 移除；
- 若其他線軸已持有該標籤，則不連結並從 `card_uids` 移除
  （`409`），因為該標籤是較新的連結；
- 若相同 UID 存在於多個線軸，或連結失敗，則保留在 `card_uids` 並
  回報。

至 `card_uids`，對每個線軸標籤：將其附加至 `card_uids`（欄位缺少時建立），從其他所有線軸的 `card_uids` 移除該 UID，然後解除標籤連結。早於 `0.27.0` 的 Spoolman 沒有標籤，因此不會移動任何資料。

**Retry Spoolman Tag Migration** 動作（firmware-config Troubleshooting）會對目前的儲存方式再次執行指令碼，重試保留在原處的項目。

# `spoollink` 元件流程 {#spoollink-component-flow}

`spoollink` 是 Moonraker 元件（`moonraker/components/spoollink.py`），Moonraker 設定中存在 `[spoollink]` 區段時載入。它在 Moonraker 事件迴圈中執行，並直接使用內建 `http_client`、`klippy_apis` 和 `spoolman` 元件，因此不會維護自己的 WebSocket 連線。

1. 建立時，`spoollink` 呼叫 `server.register_remote_method("spoollink_resolve_spool", ...)`；
   Moonraker 在每次 Klippy `ready` 時重新向 Klipper 註冊，因此繫結可在 Klipper 重新啟動後保留。
2. 啟動時（`component_init`），`spoollink` 呼叫 `GET api/v1/field/spool` 和
   `GET api/v1/field/filament` 以驗證 `card_uids` 和 `variant` 自訂欄位是否存在，缺少時透過 `POST api/v1/field/{entity}/{key}` 建立（`card_uids` 僅在它是[卡片 UID 儲存方式](#choosing-the-store)時建立）。使用 `tag_store: native` 時會先檢查 `GET api/v1/info` 是否支援原生標籤。
3. Klipper（或 AFC）以 `channel`、`spool_id` 及／或 `card_uid` 呼叫 `spoollink_resolve_spool`。
   `POST /server/spoollink/assign` 直接執行相同步驟，不使用 G-code。使用 `spool_id: 0` 時則以 `status: "clear"` 呼叫 `spoollink/set` 並解除卡片連結。
4. `spoollink` 從 Spoolman 解析線軸：
   - 依 ID：`GET api/v1/spool/{id}`
   - 依卡片 UID：原生標籤使用 `GET api/v1/spool?tag={uid}`，否則
     在用戶端依 `extra.card_uids` 篩選 `GET api/v1/spool?limit=1000`
     （以逗號分隔、JSON 編碼的大寫十六進位 UID）。
5. 若同時提供 `spool_id` 和 `card_uid`，會先從其他持有相同
   UID 的線軸移除該 UID；UID 同一時間只能屬於一個線軸。若卡片尚未在該線軸上，`spoollink` 會連結它：原生標籤使用 `POST api/v1/spool/{id}/tag`，否則使用 `PATCH api/v1/spool/{id}` 搭配 `{"extra": {"card_uids": "\"UID1,UID2\""}}`（依 Spoolman 自訂欄位 API 要求的 JSON 編碼字串）。
6. 成功時，`spoollink` 透過呼叫
   `spoollink/set` 端點（由 Klipper `[spoollink]` 路由器註冊）將解析後的線材資訊推送至 Klipper，該端點會將資訊合併至 `filament_protocol.FILAMENT_INFO_STRUCT` 並套用至 `print_task_config`。
7. 啟用 SpoolLink `force_generic_vendor` 時，傳送至 Klipper 的非 Snapmaker 線材中繼資料
   會使用 `Generic` 作為廠商並清除變體。解析後的 Spoolman 物件、線軸 ID、卡片 UID、快取資料、作用中線軸追蹤及用量回報保持不變。
8. Klipper 將中繼資料儲存在 `print_task_config` 並通知訂閱者。
   `AFC_lane.get_status()` 將 `spool_id` 提供給 Fluidd/Mainsail。
9. 啟用 `clear_missing_card`（預設）時，`filament_detect`
   更新若帶有較新的 `CARD_EVENT_TIME`、沒有 `CARD_UID`、沒有 `CARD_TYPE` 且 `OFFICIAL` 為 false，表示讀取時未找到卡片。若通道的線軸由 `spoollink` 透過卡片讀取套用，且 `print_task_config` 仍持有該線軸 ID，`spoollink` 會透過 `spoollink/set` 使用空資訊清除通道（由通道鎖定序列化），與原廠 Klipper 移除線材時相同。Spoolman 中的線軸不受影響，卡片仍保持連結，因此下次讀取卡片會重新載入。以下情況不會清除：未使用卡片套用的線軸（空通道上的 `SET_SPOOL_ID`）、有回應但無法讀取的標籤（已設定 `CARD_TYPE`）、通道線軸已在其他位置變更、透過 `/server/spoollink/assign` 直接清除後，或 Klipper 重新啟動後的首次讀取，因為設定線軸的卡片僅追蹤於 Moonraker 記憶體中。


# 測試 {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` 針對每個版本的全新 `ghcr.io/donkie/spoolman` 容器執行 `spoolman_test.py`（預設為 `0.27.0` 和 `0.26.1`，或指定的版本）。測試載入真正的 `spoollink` 元件及 Moonraker 虛設部分，並針對暫存的 `extended2.cfg` 執行 `spoollink_migrate.py` 和 firmware-config 指令。它涵蓋兩種卡片 UID 儲存方式、雙向遷移，以及舊版 Spoolman 拒絕原生標籤的情況。此測試需要 Docker 和 Python 3，firmware-config 檢查還需要 PyYAML。

同一目錄中的 `spoollink_assign_test.py` 不使用 Docker，以記憶體中的 Spoolman 測試 `/server/spoollink/assign` 和 `spoollink/set` 清除功能。
