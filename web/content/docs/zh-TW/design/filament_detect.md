---
title: "外接 RFID 支援"
---

# 外接 RFID 支援 {#external-rfid-support}

本文件定義 ForgeU1 的外接 RFID 整合合約。建置與 overlay 工作流程背景請參閱[從原始碼建置](../development.md)。

## `filament_detect` 欄位 {#filament_detect-fields}

`filament_detect` 物件在 `FILAMENT_INFO_STRUCT` 保存各通道的線材狀態。相同欄位名稱：

- 由 `GET /printer/objects/query?filament_detect` 在 `result.status.filament_detect.info[channel]` 回傳
- 由 `POST /printer/filament_detect/set` 的 `info` 物件接受（可寫入的子集；拒絕未知鍵）

可寫入欄位：

| 欄位 | 類型 | 接受的值 / 格式 | 備註 |
|---|---|---|---|
| `VENDOR` | `string` | 任何字串 | |
| `MAIN_TYPE` | `string` | `PLA`、`PETG`、`ABS`、`TPU`、`PVA`、`ASA`、`PA`、`PA-CF`、`PA-GF`、`PC`、`PETG-CF`、`PLA-CF`、`PEBA`、`TPE`、`PAHT-CF`、`PA6-CF`、`PA6-GF`、`ASA-CF` | 接受其他值，但不對應 RFID 協定 |
| `SUB_TYPE` | `string` | `Basic`、`Matte`、`SnapSpeed`、`Silk`、`Support`、`HF`、`95A`、`95A HF` | 接受其他值，但不對應 RFID 協定 |
| `RGB_1` | `int` | 整數 RGB 值 | |
| `RGB_2` | `int` | 整數 RGB 值 | 讀取時需要 `COLOR_NUMS` >= 2 |
| `RGB_3` | `int` | 整數 RGB 值 | 讀取時需要 `COLOR_NUMS` >= 3 |
| `RGB_4` | `int` | 整數 RGB 值 | 讀取時需要 `COLOR_NUMS` >= 4 |
| `RGB_5` | `int` | 整數 RGB 值 | 讀取時需要 `COLOR_NUMS` >= 5 |
| `MULTI_MODE` | `int` | `0` = 色段，`1` = 漸層 | 多色顯示模式（Snapmaker 值）；回報為 `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | 整數 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | 整數 | |
| `HOTEND_MAX_TEMP` | `int` | 整數 | |
| `BED_TEMP` | `int` | 整數 | |
| `CARD_UID` | `list[int]` | 位元組整數陣列 | 表示實體標籤存在；與線材資料無關 |
| `CARD_TYPE` | `string` | `NTAG`、`M1` | 標籤硬體類型；與線材資料無關 |
| `SKU` | `int` | 整數 | |

唯讀欄位（由查詢回傳，`set` 不接受）：

| 欄位 | 備註 |
|---|---|
| `ARGB_COLOR` | 衍生值：`(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | 當 `info` 包含至少一個 `CARD_UID` 以外的線材欄位時為 `true` |
| `CARD_EVENT_TIME` | 此通道紀錄上次由 `filament_detect/set` 或原生 M1/NTAG 硬體讀取寫入時的 `float`、`self.reactor.monotonic()` |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | 衍生值：提供的 `RGB_x` 欄位數量（至少 1） |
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

## API 合約：`filament_detect/set` {#api-contract-filament_detectset}

端點：

- `POST /printer/filament_detect/set`

請求格式：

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

| 欄位 | 必要 | 類型 | 接受的值 |
|---|---|---|---|
| `channel` | 是 | `int` | `0..3` |
| `info` | 否 | `object` | 請參閱下方設定語意 |
| `clear` | 否 | `int` 或 `bool` | `0`（預設）或 `1`。使用 `1` 且沒有線材欄位時，也會清空 `print_task_config` 中的槽位 |

回應：

- 成功：`{"state": "success"}`
- 錯誤：`{"state": "error", "message": "..."}`

### 設定語意 {#set-semantics}

端點有四種模式，由 `info` 中存在的線材欄位決定。`CARD_UID` 是獨立設定，可在任何模式下出現，以記錄實體標籤存在，即使標籤不含線材資料亦然：

| 模式 | `info` 內容 | `OFFICIAL` | 更新路徑 |
|---|---|---|---|
| 完整更新 | 一個或多個線材欄位（± `CARD_UID`） | `true` | 呼叫 `_filament_info_update`；鏡像 `print_task_config` |
| 標籤存在但無資料 | 僅 `CARD_UID` | `false` | 直接指派；`print_task_config` 不變 |
| 無線材資料 | 空（`{}`） | `false` | 直接指派；線材欄位重設為 `FILAMENT_INFO_STRUCT` 預設值；`print_task_config` 不變 |
| 未讀取到標籤 | 缺少 | 不變，或 `false` | 槽位持有非零 `CARD_UID` 時，只將 `state` 設為閒置並保留紀錄。否則與空的 `info` 相同 |

`clear: 1` 會變更後三種模式：如果槽位在 `print_task_config` 中為官方槽位，也會呼叫 `_filament_info_update` 將其清空。使用者設定的線材不是官方線材，絕不會移除。使用 `clear: 1` 且沒有 `info` 時，即使紀錄持有 `CARD_UID` 也會清除。

要清空槽位的讀取器必須傳送 `clear: 1`：

```json
{"channel": 0, "info": {}, "clear": 1}
```

找不到標籤的讀取器不傳送 `info`：一次讀取失敗不會移除先前讀取的卡片。移除線材時、使用 `FILAMENT_DT_CLEAR` 時，或以空的 `info` 或 `clear: 1` 呼叫時，紀錄會清除。

`CARD_UID` 和 `CARD_TYPE` 都會在計算 `has_params` 前取出，因此不會計入 `OFFICIAL`。硬體讀取時會自動填入 `CARD_TYPE`（`NTAG` 透過 `filament_protocol_ndef`，`M1` 透過 `filament_protocol`）。

`channel` 通常識別目標工具頭。為外接讀取器啟用選用的 RFID 支架對應時，它改為識別實體支架，並在更新線材狀態前轉換為設定的工具頭。預設外接模式不會變更現有 API 用戶端。

## openrfid 整合 {#openrfid-integration}

OpenRFID 透過 Moonraker 呼叫 `filament_detect/set`。`extended2.cfg` 中的 `[components] openrfid_transport` 或 [firmware-config](../firmware_config.md) 的 **OpenRFID Moonraker Transport** 可選擇方式：

| 值 | 匯出器 | 設定檔 | 搭配 Moonraker 的 `force_logins` |
|---|---|---|---|
| `socket`（預設） | `moonraker_socket_exporter`，`/oem/printer_data/comms/moonraker.sock` 上的 JSON-RPC `printer.filament_detect.set` | `openrfid_u1_socket.cfg`、`openrfid_u1_{vendor,generic}_socket.cfg` | 可運作，socket 不需要登入 |
| `http`（舊版） | `webhook_exporter`、`POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`、`openrfid_u1_{vendor,generic}_http.cfg` | 以 401 拒絕 |

兩者傳送相同資料。`openrfid_user.cfg` 中只變更上述區段部分鍵的匯出器區段，需要使用所選傳輸方式的區段名稱，例如 `[moonraker_socket_exporter success_exporter]`。

匯出器：

| 匯出器 | 事件 | 負載 | 效果 |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | 僅設定 UID；即使無法解碼標籤負載，也會擷取硬體 UID |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | 未讀取到標籤；結束偵測並保留槽位原有卡片 |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | 以標籤線材資料完整更新 |

在依請求讀取的模式下，UID 為空與未偵測到標籤一樣，都會消耗一次讀取機會。次數用盡時，OpenRFID 會發出 `TAG_NOT_PRESENT` 事件。

處理器回報 `color_mode` `gradient` 時，`success_exporter` 傳送 `MULTI_MODE` `1`，否則傳送 `0`。補丁 `05-openspool-gradient-color-mode.patch` 為 OpenRFID 的 OpenSpool 處理器新增 `color_mode` 及讀取 `color_type` 和 `additional_color_hexes`。補丁 `19-snapmaker-color-mode.patch` 為 Snapmaker 處理器新增 `color_mode`：Snapmaker M1 標籤的 `MULTI_MODE` 為 `0` 時得到 `segment`，為其他任何值時得到 `gradient`。其他處理器回報 `0`。

## OpenSpool U1 Extended Format 輸入 {#openspool-u1-extended-format-input}

此韌體使用名為 **OpenSpool U1 Extended Format** 的 OpenSpool 變體。

最小負載：

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

延伸負載：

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

OpenSpool U1 Extended 對應設定檔：

| OpenSpool 欄位 | `filament_detect/set.info` | `print_task_config` 目標 | 規則 |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | 原樣傳遞字串 |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | 建議使用大寫 |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | 原樣傳遞字串 |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | 正規化為 `RRGGBB`，轉換為整數；稍後附加 alpha |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | 原樣傳遞整數；與 `RGB_1` 組合為 `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | 僅儲存在 `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | 僅儲存在 `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | 合併為單一熱床溫度 |
| `protocol` | `N/A` | `N/A` | 僅用於剖析器驗證 |
| `version` | `N/A` | `N/A` | 無端點欄位 |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | 對應至 `RGB_2`..`RGB_5`；`COLOR_NUMS` 由顏色總數衍生 |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer 值轉換為 Snapmaker 值：`0`（漸層）變為 `1`；`1` 或缺少時（預設）變為 `0` |
| `diameter` | `N/A` | `N/A` | 無端點欄位 |
| `weight` | `N/A` | `N/A` | 無端點欄位 |

### 範例 {#example}

來源 OpenSpool U1 Extended 負載：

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

呼叫 1（外部橋接程式／用戶端轉換及寫入）：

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

呼叫 1 回應：

```json
{
  "state": "success"
}
```

呼叫 2（讀取 `filament_detect`）：

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

呼叫 2 回應（相關子集）：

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

呼叫 3（讀取 `print_task_config`）：

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

呼叫 3 回應（相關子集）：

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

此範例的轉換追蹤：

| 來源 | 轉換後的值 | 目標欄位 |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| 衍生 | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` 規則 | 非空的 `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| 鏡像識別 | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## 參考資料 {#references}

儲存庫 overlay：

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper 原始碼：

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
