---
title: "RFID 格式與讀取器設計"
---

# RFID 格式與讀取器設計 {#rfid-format--reader-design}

Snapmaker U1 透過讀取捲盤上的 RFID 標籤自動偵測線材屬性。線材載入送料器時讀取標籤，移除線材時清除資料。

**韌體支援：**
- **原廠：** 採用 Snapmaker 專有格式的 Mifare Classic 1K
- **擴充版：** 透過 OpenSpool、OpenRFID 或外接讀取器支援自訂標籤

OpenSpool 資料格式及欄位參考請參閱 [OpenSpool 格式設計](openspool.md)。

## 讀取器 {#readers}

各偵測系統或硬體讀取器可辨識的格式。

| 讀取器 | 作者 | 硬體 | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | 支持 |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker（內建，預設） | [Snapmaker](https://github.com/Snapmaker) | 內部 | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | 內部 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| 外接 - wasikuss：[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 外接 — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| 外接 - baze：[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 外接 — ESP32-C3 + PN532，可透過瀏覽器燒錄，[可列印外殼](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**註記：**

- **SpoolLink** 表示即使讀取器無法解析標籤內容
  （未知格式、加密或空白），仍會向印表機回報 UID，因此仍可透過 [SpoolLink](../spoolman.md#apps) UID 連結解析捲盤。
- Bambu 和 Creality 需要提供加密金鑰（見下方
  [Bambu / Creality 捲盤設定](#enabling-openrfid)）。
- 外接讀取器位於印表機外部，例如乾燥箱上，
  並透過網路將標籤傳送至 U1。若要使用，請將 RFID 偵測系統設為**外接**。授權：wasikuss MIT、baze CC BY-NC 4.0。

## 應用程式 {#apps}

建立並寫入線材標籤的社群應用程式。最快的標籤寫入方式是 PrintTag-Web：在 Android 的 Chrome 開啟，輸入線材資料，再將 NTAG215/216 標籤貼近手機。任何以 JSON 寫入 NDEF 的應用程式（MIME 類型 `application/json`）也可使用。

| 應用程式 | 作者 | 平台 | 讀取 | 寫入 | 廠商標籤 | 原始碼 | 支持 |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android（[Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)） | OpenSpool | OpenSpool，包括所有 U1 擴充欄位 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID)（原始碼） | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool | OpenSpool | Bambu、Snapmaker、QIDI、Anycubic、Elegoo、Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 推薦碼：`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight 測試版](https://testflight.apple.com/join/Y4BmejQk)；從原始碼建置） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE；Mifare Classic 和未辨識標籤僅讀取 UID | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE | ELEGOO、OpenTag3D、Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool app](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android、iOS | OpenSpool（基本欄位） | OpenSpool（基本欄位） | – | [GitHub](https://github.com/spuder/OpenSpoolMobile)（原始碼） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android（Chrome、Web NFC） | OpenSpool、OpenPrintTag | OpenSpool、OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web)（原始碼） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)）、iOS（[App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)） | OpenPrintTag、OpenTag3D、OpenSpool、任何 NDEF | OpenPrintTag、OpenTag3D、OpenSpool、任何 NDEF | – | 閉源 | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows、macOS、Linux（桌面，建議使用 ACR122U USB NFC 讀取器） | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android（[Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)）、iOS（[App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)） | TigerTag | TigerTag | – | 閉源 | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS（[App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | - | 閉源 | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS（[App Store](https://spoolflux.dingdongclick.de/)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | - | 閉源 | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | OpenSpool（包括 `spool_id` 和 `subtype`） | – | 閉源 | — |

**註記：**

- U1 只有使用 ForgeU1（或上游擴充韌體）時才能讀取自訂標籤。
- PrintTag-Web 需要 Android 上的 Chrome（Web NFC API）；無法在 iOS、
  桌面版 Chrome 或其他瀏覽器上讀寫標籤。
- 使用 **NFC Tools** 檢查現有標籤的類型和 NDEF 記錄。
- 同時可將標籤連結至 Spoolman 捲盤的應用程式列於
  [Spoolman 整合](../spoolman.md#apps)。

## 啟用 OpenRFID {#enabling-openrfid}

OpenRFID 偵測系統是 Snapmaker 內建線材標籤偵測的替代方案，基於 [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) 專案，新增對多家廠商標記捲盤的支援。

若要啟用，請前往 [firmware-config](../firmware_config.md) 網頁介面的 **Snapmaker 元件 > 線材偵測**，並選擇 **OpenRFID** 或 **OpenRFID（強制使用通用廠商）**。

- **OpenRFID** - 依品牌和類型辨識線材。Snapmaker Orca 無法辨識的捲盤會在 Snapmaker Orca 中隱藏。
- **OpenRFID（強制使用通用廠商）** - 與 OpenRFID 相同，但捲盤標示為 Generic，因此一定會在 Snapmaker Orca 中顯示。
- **外接** - 完全停用內建讀取器，適合使用[外接讀取器](#readers)。

| 系統 | 預設啟用 | 備註 |
|--------|-------------------|---------|
| Bambu | 否 | 需要額外設定（見下文） |
| Creality | 否 | 需要額外設定（見下文） |
| Anycubic | 是 | - |
| Snapmaker | 是 | - |
| Elegoo | 否 | 配備 RFID 標籤的 Elegoo 捲盤讀取不穩定 |
| [OpenSpool](https://openspool.io/) | 是 | - |
| [OpenTag3D](https://opentag3d.info/) | 是 | - |
| TigerTag | 是 | 完全離線的實作 |
| Qidi | 是 | - |
| [SpoolEase](https://spoolease.io/) | 否 | NTAG NDEF 標籤；須啟用處理器才能使用 |

**Bambu / Creality 捲盤設定**

帶標籤的 Bambu 和 Creality 捲盤需要驗證金鑰。請將金鑰加入 OpenRFID 使用者設定檔：

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

**Bambu** 捲盤：
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bambu「Support」捲盤會以標籤上所列的基材（`PETG`、`ABS`、`PA` 或 `PLA`）及子類型 `Support` 載入。沒有名稱時使用 `PLA`。

**Creality** 捲盤：
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

編輯後重新啟動印表機。

**啟用預設停用的標籤系統**

某些標籤格式預設停用，例如讀取不穩定的格式。在 `/oem/printer_data/config/extended/openrfid_user.cfg` 中移除標籤處理器的 `#` 前綴即可啟用：

```
# [elegoo_tag_processor]
```

也支援 [SpoolEase](https://spoolease.io/) 標籤（NTAG NDEF），但預設未啟用。將處理器加入同一檔案即可使用：

```ini
[spoolease_tag_processor]
```

## RFID 料架對應 {#rfid-holder-mapping}

在**線材偵測**下，四個方塊顯示從正面（觸控螢幕側）觀看的實體捲盤架及其指派的工具頭。選擇兩個捲盤架預覽新指派，再選擇**套用交換**。每個工具頭恰好指派一個捲盤架。控制項會保持停用，直到頁面再次讀取對應表。若記錄顯示設定已儲存但服務重新啟動失敗，請重新整理頁面，並在列印前重新啟動印表機。再次交換會復原原先的交換。

對應表儲存在 `extended2.cfg`，與所選偵測提供者及 multiACE 模式無關。

- **Snapmaker：** 工具頭的讀取要求會讀取其對應的實體捲盤架，
  並將結果儲存在該工具頭下。
- **OpenRFID：** 產生的讀取器槽位設定會將選定的實體
  天線路由至對應工具頭。這些設定在 `openrfid_user.cfg` 之後載入，因此韌體設定的對應優先於其中自訂的 `slot_0_reader` 至 `slot_3_reader` 區段。其他 OpenRFID 選項，例如標籤處理器金鑰，不受影響。
- **外接：** 只有選擇外接偵測時才顯示**外接讀取器通道**
  選項。外接讀取器通常在 API 的 `channel` 欄位傳送目標工具頭，因此預設保留此行為。只有外接讀取器傳送捲盤架索引時，才選擇**實體捲盤架（套用對應）**。

變更對應會儲存設定並重新啟動 Klipper；OpenRFID 啟用時也會重新啟動。請僅在沒有列印工作時套用變更。

## RFID 讀取器功率 {#rfid-reader-power}

使用哪個設定：請參閱[指引](../firmware_config.md#rfid-reader-power-slots-3-and-4)。

槽位 3 和 4 共用一顆讀取器晶片（槽位 1 和 2 亦然）。只有線圈選擇不同，因此選擇槽位 3 時，槽位 4 的線圈仍可能喚醒槽位 4 的標籤，造成它與正確標籤碰撞或由它代為回應。在 [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) 中，槽位 4 上帶標籤的捲盤影響了槽位 3，涉及 NTAG、Mifare Classic（Bambu Lab）和 Snapmaker 標籤。標籤位於捲盤輪轂側時未觀察到反向影響，但槽位 3 放置 Snapmaker 捲盤時，只降低槽位 3 的功率會使槽位 4 無法讀取，因此兩個槽位一起降低功率。僅有槽位 3 和 4 的回報。

`reduced` 將槽位 3 和 4 的原廠 `rf_power` 選項設為 `low`（約為全功率的四分之一：CWGsP 0x10、CWGsN 0x4，這些值經回報可在硬體上運作）；`stock` 不變更任何設定。此設定適用於 Snapmaker 和 OpenRFID 偵測，並儲存在 `extended2.cfg`：

```ini
[rfid_power]
slot34: reduced
```

未設定或無效的值表示 `stock`（會記錄警告）。每次 Klipper 啟動時，`extended/klipper/rfid_slot34_reduced.cfg` 會連結至儲存的低功率設定（僅 Snapmaker 偵測）或被移除。降低功率時，OpenRFID 會將功率設定套用至指派給實體捲盤架 3 和 4 的工具頭，即使跨側交換後也是如此。這些設定在 `openrfid_user.cfg` 之前載入，因此自訂功率值仍具有優先權。

自韌體 2.2.0 起，Klipper 的 `[fm175xx_reader]` 具有各通道獨立的 `rf_power` 選項（`max`、`high`、`medium`、`low`）。`reduced` 將 `soc_ch_2_rf_power`（槽位 3）和 `soc_ch_1_rf_power`（槽位 4）設為 `low`。原廠設定將所有通道設為 `max`，但 `printer_v2.cfg` 例外，會將槽位 3 設為 `medium`。因此在這些控制板上，使用 Snapmaker 偵測時，槽位 3 的 `stock` 表示 `medium`。OpenRFID 讀取器不讀取這些選項，`stock` 使用全功率。

進階：對 Snapmaker 偵測而言，您在 `extended/klipper/` 中名稱排序位於 `rfid_slot34_reduced.cfg` 之後的檔案可覆寫個別值，例如 `[fm175xx_reader]` 下的 `soc_ch_2_rf_power: medium`。對 OpenRFID，請在 `openrfid_user.cfg` 的 `[gpio_enabled_rfid_reader slot_N_reader]` 上設定 `cw_gsp` / `cw_gsn`。

## 手動命令 {#manual-commands}

- 讀取標籤：`FILAMENT_DT_UPDATE CHANNEL=<n>`
- 清除標籤資料：`FILAMENT_DT_CLEAR CHANNEL=<n>`
- 檢查目前標籤：`FILAMENT_DT_QUERY CHANNEL=<n>`
- 辨識或寫入標籤：請參閱[寫入標籤](#writing-tags)

## 清除沒有標籤的捲盤 {#clearing-a-spool-without-a-tag}

載入線材但找不到標籤時，槽位會保留先前標籤或 Spoolman 指派的捲盤。將 **Snapmaker 元件 > 線材偵測**下的**無標籤時清除捲盤**設為**啟用**，即可改為清空槽位。此設定是 `extended2.cfg` 的 `[components]` 下的 `rfid_clear_stale`，預設關閉。

- 此功能適用於 Snapmaker 偵測，並在線材載入時及每次 Klipper
  啟動時執行。因此，透過 Spoolman 指派但沒有標籤的捲盤會在每次 Klipper 啟動時移除
- 有回應但無法讀取的標籤不會使槽位清空
- 使用者設定的線材會保留

## 寫入標籤 {#writing-tags}

以下命令預設關閉。在 [firmware-config](../firmware_config.md) 的 **Snapmaker 元件 > 線材偵測**下，將 **RFID 標籤寫入器**設為**啟用**；Klipper 會重新啟動。此設定是 `extended2.cfg` 的 `[components]` 下的 `rfid_tag_writer`。

使用 Snapmaker 偵測時，印表機透過自身讀取器將 OpenSpool 標籤寫入 NTAG215 和 NTAG216。OpenRFID 或外接偵測停用 Klipper 讀取器，因此無法使用，命令會回應 `built-in RFID reader is disabled`。`CHANNEL` 範圍為 `0` 至 `3`，與 `FILAMENT_DT_UPDATE` 使用相同通道。

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` 回報標籤的 `UID`、類型、
  內容（`empty`、`OpenSpool <brand> <type> <subtype> #<colour>` 或 `other data`）及是否可寫入。讀取器會在 60 秒後停止。通道沒有標籤時回應 `channel <n>: no tag`。沒有標籤、讀取失敗及時間上限會在主控台回報，而非作為命令錯誤，因為命令錯誤會在 U1 螢幕引發機器例外。只有遭拒絕的命令，例如讀取器忙碌或列印進行中，才是命令錯誤
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` 寫入
  一筆 OpenSpool 記錄。選用項目：`BRAND`（預設 `Generic`）、`SUBTYPE`、`MIN_TEMP`、`MAX_TEMP`、`BED_MIN_TEMP`、`BED_MAX_TEMP`、`ALPHA`（0 至 255）、`WEIGHT`（g）、`DIAMETER`（mm）、`ADDITIONAL_COLORS`（最多 4 個，以逗號分隔的 `RRGGBB`）、`OVERWRITE=1`。`UID` 和顏色僅接受十六進位數字，顏色可選擇加上 `#`，`UID` 可選擇使用 `:` 分隔。標籤檢查通過且頁面寫入開始時，命令會以 `writing tag <UID> (<n> pages)` 返回，或回報拒絕原因。結束時會在主控台印出單一結果。若檢查超過 30 秒，命令會以 `checking tag <UID>` 返回，結果之後以相同方式顯示。讀取器會在 120 秒後的下一個步驟停止寫入並判定失敗；如果最後一頁已寫入，仍會以寫入完成結束。因時間上限停止的檢視或寫入會以 `state` `failed` 結束
- `FILAMENT_TAG_CANCEL` 在下一頁寫入前停止進行中的寫入。檢視
  無法取消：它會占用 G-code 佇列直到結束

讀取器完成前一項工作之前，即使逾時後也會拒絕新命令。

進度位於 `filament_tag_writer` 印表機物件中：`state`（`idle`、`peek`、`writing`、`done`、`failed`、`cancelled`）、`channel`、`uid`、`progress`、`total` 和 `message`。

寫入的標籤不會載入線材槽位。執行 `FILAMENT_DT_UPDATE CHANNEL=<n>` 將其作為一般標籤讀取。

規則：

- 除非 `print_stats` 回報 `standby`、`complete`、
  `cancelled` 或 `error`，否則命令會被拒絕。執行命令時、每次選取標籤及檢視讀取之前，以及每次寫入頁面之前，都會檢查狀態、時間上限和 `FILAMENT_TAG_CANCEL`。這是盡力而為，沒有列印開始鎖定：若列印在頁面寫入期間開始，會在下一次寫入前偵測，因此一次頁面寫入（包括最後一次寫入第 4 頁）可能與列印開始重疊
- `UID` 必須與 `FILAMENT_TAG_PEEK` 回報的相同。只有讀取器晶片計時器結束時
  沒有回應或錯誤的喚醒，才視為沒有標籤。碰撞（包括與計時器同時標示的碰撞）、主機自身時間上限結束的喚醒、標籤回應喚醒後逾時，或任何其他錯誤，都會結束工作且不重試
- 頁面寫入或回讀在收到 NAK、沒有回應或讀回錯誤
  資料時會重試。若發生碰撞或任何其他錯誤，工作會結束且不重試，標籤狀態如下所述
- 通道 `0` 和 `1` 共用一顆讀取器晶片，`2` 和 `3` 也是如此。配對中的另一個
  通道必須沒有回應或回報另一個標籤的 `UID`；若為同一標籤、發生碰撞或錯誤則會拒絕
- 僅寫入 NTAG215 和 NTAG216：`GET_VERSION` 必須為
  `0004040201001103` 或 `0004040201001303`，能力容器必須為 `E1 10 3E 00` 或 `E1 10 6D 00`。NTAG213、其他類 NTAG 標籤、MIFARE Classic、已設定鎖定位元的標籤、密碼保護從能力容器資料區內開始的標籤（NTAG215 第 128 頁以下、NTAG216 第 222 頁以下）、啟用 UID 或計數器鏡像的標籤、無法讀取的設定頁面，或以 `E1` 開頭的 `UID` 都會被拒絕
- 重試寫入時，會重新選取標籤並再次檢查另一個通道，
  而 `GET_VERSION`、第 0 至 3 頁、鎖定頁及設定頁必須與第一次檢查相符。資料區必須保有檢查時的資料以及至今已寫入的頁面，而重試的頁面必須是舊資料或新資料；其他情況皆視為另一個標籤
- 僅寫入第 4 至 127 頁，因此兩種標籤的記錄都限制為
  496 位元組。絕不寫入第 0 至 3 頁、鎖定位元組、設定頁及密碼頁
- 已有資料的標籤若未指定 `OVERWRITE=1` 會被拒絕。空白表示
  截止終止符之前的 TLV 僅包含 NULL TLV、長度為 3 的單位元組鎖定及記憶體控制 TLV，以及空的 NDEF 訊息 TLV，且標籤無法解析為 OpenSpool。檢查會讀取能力容器指定的整個資料區，NTAG215 為 496 位元組、NTAG216 為 872 位元組，雖然只寫入第 4 至 127 頁
- 第一次寫入前，會將新記錄與標籤的
  第 0 至 3 頁及其後資料一起解析。先清空第 4 頁，再寫入第 5 頁及後續頁面，最後寫入第 4 頁。對此計畫中的每次頁面寫入，都會以一般掃描讀取標籤的方式（第 0 至 134 頁）解析該頁新舊位元組的每種組合，結果必須為舊內容、空內容或新記錄。清空第 4 頁時依序嘗試 `03 00 FE 00`、`FE 00 00 00`、`FE FE FE FE`，否則保持原狀直到最後，使用第一個通過檢查的方式。如果新記錄無法解析或沒有清空方式通過檢查，工作會停止且標籤不變
- 每頁寫入後都會回讀，最後會回讀並解析整筆
  記錄。中途停止的寫入，即使某頁只寫入一半，也會使標籤讀取結果為原內容、空白或新記錄。`filament_protocol_ndef` 會讀取完整標籤映像第 3 頁的能力容器，因此會略過看似容器的 `UID` 位元組。遇到保留的 TLV 類型，或長度不為 3 的鎖定或記憶體控制 TLV 時會停止，並拒絕超出能力容器指定資料區的 NDEF 訊息。位於該資料區內但超過已讀資料的 NDEF 訊息（NTAG216 一般掃描超過 520 位元組）會提供其完整記錄
- WRITE 訊框等待標籤回應 25 毫秒，超過 NTAG EEPROM
  寫入可能需要的 10 毫秒
- 標籤存取在一般讀取之間於讀取器執行緒中執行，不會
  變更線材槽位或 `CARD_EVENT_TIME`

## 疑難排解 {#troubleshooting}

**未偵測到標籤：**
- 確認標籤為 NTAG213/215/216 或 Mifare Classic 1K — U1 硬體不支援
  ISO15693 標籤（OpenPrintTag）
- 將標籤放在距離讀取器天線 1–3 cm 的位置
- 請將標籤貼在靠近 U1 外殼的一側，具體位置取決於捲盤載入印表機的哪一側
- 若有廠商標籤，例如 Bambu Lab 線材標籤，通常會干擾自備標籤的讀取（可用鋁箔膠帶遮住廠商標籤）
- 手動讀取標籤：先執行 `FILAMENT_DT_UPDATE CHANNEL=<n>` 再執行 `FILAMENT_DT_QUERY CHANNEL=<n>`
- 遇到 OpenRFID 問題時，開啟 Fluidd **記錄**並取得 `openrfid.log`

**無法讀取 NTAG 標籤：**
- 支援 NTAG213/215/216 需要 ForgeU1；原廠韌體僅
  支援採用 Snapmaker 專有格式的 Mifare Classic 1K
- NTAG213 的資料區為 144 位元組。如果其中沒有印表機可讀取的記錄，
  標籤仍會回報其 `CARD_UID`
