---
title: "Spoolman 整合"
---

# Spoolman 整合 {#spoolman-integration}

透過 [Spoolman](https://github.com/Donkie/Spoolman) 自動同步線材中繼資料及追蹤捲盤。

> 第一次設定？請參閱
> [NFC 標籤與 Spoolman 設定指南](nfc_spoolman_setup.md)。

## 提供的功能 {#what-it-provides}

- 依 ID 或 RFID 卡片 UID 查找 Spoolman 捲盤，並將其
  中繼資料（廠商、材料、變體、顏色）套用至擠出機通道。
- 自動將 RFID 卡片 UID 與捲盤關聯，因此掃描
  已知卡片時無須手動操作即可載入線材。
- 若稍後讀取同一通道時找不到標籤，便清除先前透過卡片載入的捲盤，
  避免螢幕和作用中捲盤仍保留已移除的捲盤。通道沒有卡片時使用 `SET_SPOOL_ID` 指派的捲盤會保留，標籤有回應但無法讀取的捲盤也會保留。由**標籤遺失時清除捲盤**控制（`extended2.cfg` 的 `[spoolman]` 下的 `clear_missing_card`，預設啟用）。
- 在 Moonraker 中追蹤作用中捲盤，使 Spoolman 能在列印時更新剩餘
  線材重量。
- 在 Moonraker 工作記錄的 `auxiliary_data` 中，以 `spool_usage` 依線軸 ID 記錄用量（毫米）。略過未指派線軸的通道。這筆記錄不會在 Spoolman 中重複扣除耗材。

## 螢幕截圖 {#screenshots}

**線材管理員**（`/filament/`）會比對每個通道的官方標籤資料、使用者設定的線材、作用中的 Spoolman 捲盤和原始 RFID 標籤：

![線材管理員](screenshots/filament-manager.png)

## 啟用 {#enabling}

在 [firmware-config](firmware_config.md) 網頁介面的**設定 > 整合 > Spoolman 整合**下啟用，並輸入包含通訊協定和連接埠的 Spoolman URL（例如 `http://192.168.1.100:7912`）。將同一開關設為**停用**即可關閉。

## 建立捲盤 {#creating-a-spool}

**Spoolman** 對話框的**建立**分頁會為偵測到的標籤建立新捲盤並指派。任何未指派捲盤且標籤回報 UID 的通道都可使用；若通道已有捲盤，請改為指派捲盤。標籤包含廠商、材料、顏色等資料時，表單會預先填入；空白或第三方標籤則以調色盤預設值開始，須手動填寫，之後透過 UID 連結至新捲盤。線材名稱和密度在手動編輯前會隨所選材料、子類型及顏色變動。表單使用與**使用者**相同的調色盤，直徑、密度和溫度位於**進階**下。

![建立分頁，已從偵測到的標籤填入資料](screenshots/filament-manager-spoolman-create-spool.png)

提交時會重新檢查 UID 的所屬關係：若標籤已屬於某個捲盤，系統會指派該捲盤，而非建立重複項目。使用[原生標籤](#card-uid-storage)時，標籤會在新捲盤建立後立即連結；否則儲存在 `card_uids`。

## 指派捲盤 {#assigning-a-spool}

卡片的 **Spoolman** 按鈕會開啟**指派**分頁，其中列出每個捲盤儲存的卡片 UID。已指派給該擠出機的捲盤排在第一位，其次在**建議的捲盤**下列出與偵測標籤具有相同線材的捲盤，包含相同廠商、材料、變體和顏色。可用此功能儲存捲盤的第二個標籤，或將空白標籤連結至現有捲盤。將游標停在卡片的 Spoolman 徽章上，可列出捲盤儲存的 UID。

![指派分頁，建議捲盤列於最前](screenshots/filament-manager-spoolman-suggested-spools.png)

## 卡片 UID 儲存位置 {#card-uid-storage}

SpoolLink 會在兩種儲存位置之一記錄 RFID 卡片與捲盤的對應關係，可在 firmware-config 的 **Spoolman 標籤儲存方式**下選擇。啟用 Spoolman 整合後會顯示此設定。原生標籤屬實驗性功能。

- **卡片 UID**（預設）- 捲盤額外欄位 `card_uids`。適用於所有
  Spoolman 版本及[下方](#apps)列出的所有應用程式。
- **Spoolman 原生標籤** - Spoolman 的 NFC/RFID 標籤，顯示於捲盤的
  **標籤**區段。需要 Spoolman v0.27.0 以上版本及支援原生標籤的應用程式；[不支援的應用程式](#not-supported-apps)將無法找到捲盤。

切換時會將所有既有連結移至新儲存位置，並從舊位置清除；此期間 Moonraker 會停止。若卡片列於多個捲盤，或無法移動，會保留原狀並回報；請在 Spoolman 修正，再執行 firmware-config 疑難排解下的**重試 Spoolman 標籤遷移**。遷移至原生標籤時，若卡片已標記於其他捲盤，會刪除其 `card_uids` 項目，因為該標籤是較新的連結。線材管理員使用相同儲存位置。

此設定以 `tag_store`（`card_uids` 或 `native`）儲存在 `extended2.cfg` 的 `[spoolman]` 區段。手動編輯只會切換儲存位置，不會移動任何連結。

## 卡片快取 {#card-cache}

SpoolLink 在 `/oem/printer_data/config/extended/spoollink/<UID>.json` 中保留每張已掃描卡片上次解析的捲盤。只有掃描卡片時無法連線至 Spoolman 才使用快取。

項目會到期，以免不再使用的卡片永久保留。項目連續 14 天未寫入時會移除。

**時間以 Spoolman 的時鐘計算，不是印表機的時鐘。** 印表機時鐘可能錯誤或未同步（無法連線 NTP、沒有電池供電時鐘），導致項目過早刪除或永久保留。每個 Spoolman 回應都在 `Date` 標頭中帶有時間，SpoolLink 改用該時間：

- 每次成功掃描都會覆寫該卡片項目，並將檔案
  修改時間（`mtime`）設為該次回應中的 Spoolman 時間。寫入項目不依賴此操作；若設定時間失敗，仍會寫入項目
- 每個新的一天（依 Spoolman 日曆，UTC）收到的第一個 Spoolman 回應會啟動
  過期清理，移除超過 14 天的項目。Klippy 就緒時，SpoolLink 會向 Spoolman 詢問時間（`GET /api/v1/info`），使第一次清理不必等待掃描。此後午夜之後第一次成功連線 Spoolman 的掃描會啟動下一次清理，因此連續運作多日的印表機也會清理
- 清理不會等待 Spoolman 或掃描，也不會與
  快取項目寫入交錯。無法連線至 Spoolman 時不會移除任何項目。若 Klippy 就緒時 Spoolman 未啟動，第一次清理會在首次成功連線的掃描時開始
- 更新後第一次清理只會將既有項目的 `mtime` 設為
  Spoolman 時間，因此 14 天從該時開始計算。快取目錄中的標記檔 `.spoolman-time` 會記錄此事。無法設定 `mtime` 的項目會跳過並顯示警告，不影響其他項目
- 如果回應沒有可用的 `Date` 標頭（例如經過會移除該標頭的代理伺服器），
  任何項目都不會到期，快取維持原狀

啟用 **Spoolman 卡片快取清理**（預設）時，每次 Klipper 就緒，SpoolLink 也會將快取與 Spoolman 比對。捲盤已變更的項目會重新寫入。不再屬於任何作用中捲盤的卡片項目會被移除，例如捲盤封存或標籤轉移後，以免 Spoolman 無法連線時將卡片解析至舊捲盤。屬於多個捲盤的卡片保持原狀。無法讀取 Spoolman 或回傳 1000 個以上捲盤時，不會變更任何資料。此設定是 `extended2.cfg` 的 `[spoolman]` 區段中的 `cache_reconcile`。

14 天未掃描的卡片不再存在快取中。下次掃描時若無法連線至 Spoolman，就無法離線解析。

## 線材資料 {#filament-data}

SpoolLink 將 Spoolman 線材的廠商、材料、變體及顏色套用至擠出機通道。

### 變體 {#variant}

線材額外欄位 `variant` 設定子類型。欄位為空時，Snapmaker 線材的子類型為 `Basic`，其他廠商則為空。輸入 `-` 或 `none` 也可讓 Snapmaker 線材的子類型保持空白。

啟用**保留標籤子類型**（預設）時，空白的 `variant` 會使用掃描標籤中儲存的子類型（若有）。`variant`、`-` 和 `none` 仍具有優先權。此設定是 `extended2.cfg` 的 `[spoolman]` 區段中的 `keep_tag_subtype`。

### 顏色 {#colors}

印表機最多儲存 5 種顏色。Spoolman 線材中更多的顏色會被省略。

啟用 **Spoolman 透明度與漸層**（預設）時，還會套用另外兩個值：

- **透明度。** Spoolman 將顏色儲存為 `RRGGBB` 或 `RRGGBBAA`，
  最後兩位是 alpha 值。它會以 `ALPHA` 套用。6 位數顏色為不透明（`0xFF`）。印表機每種線材只有一個 alpha 值，因此多色線材使用第一種顏色的 alpha 值。
- **多色方向。** Spoolman 的 `multi_color_direction` 設定
  `MULTI_MODE`：`coaxial` 時為 `1`（漸層），`longitudinal` 或未設定時為 `0`（分段）。

停用時，`ALPHA` 為 `0xFF`，`MULTI_MODE` 為 `0`。此設定是 `extended2.cfg` 的 `[spoolman]` 區段中的 `extended_colors`。

## 重複標籤防護 {#duplicate-tag-guard}

RFID 讀取器可能讀到相鄰槽位捲盤的標籤。啟用 **Spoolman 重複標籤防護**（預設）時，SpoolLink 會忽略已在其他工具頭上的標籤並記錄警告，避免第一個工具頭的捲盤被重複指派。移動捲盤後，清除舊工具頭即可解析其標籤。手動指派捲盤絕不會被阻擋。

此防護涵蓋 SpoolLink 指派的資料。標籤本身儲存的線材資料由 Klipper 套用，不會過濾。

停用此功能即可使用同一標籤將一個捲盤指派至多個工具頭。此設定是 `extended2.cfg` 的 `[spoolman]` 區段中的 `duplicate_uid_guard`。

## 在 Fluidd 中選擇捲盤 {#selecting-a-spool-in-fluidd}

在 Fluidd 或 Mainsail 的 Spoolman 面板選擇捲盤會設定 Moonraker 的作用中捲盤。預設情況下，SpoolLink 會將其改回作用中工具頭的捲盤。

啟用**指派在 Fluidd 選擇的捲盤**（預設關閉）時，選取的捲盤會改為指派給作用中工具頭，與使用 `SET_SPOOL_ID` 相同：套用線材資料，並將該工具頭的標籤連結至捲盤。

- 已在某個工具頭上的捲盤不會被指派至另一個工具頭
- 清除作用中捲盤不會清除工具頭。請使用
  `SET_SPOOL_ID SPOOL_ID=0` 或線材管理員
- 若無法指派捲盤，作用中捲盤會還原為
  工具頭的捲盤，錯誤記錄於 `moonraker.log`

此設定是 `extended2.cfg` 的 `[spoolman]` 區段中的 `fluidd_assign`。

## 位置鏡像 {#location-mirroring}

啟用**鏡像 Spoolman 位置**時（位於**設定 > 整合**，預設關閉），SpoolLink 會讓每個捲盤的 Spoolman 位置與載入的工具頭保持一致：

- 將捲盤載入擠出機 `T<n>` 時，會將其 Spoolman 位置設為
  `<printer> T<n>`（取代任何先前位置，包括手動設定的位置），因此 Spoolman 及任何 Spoolman 應用程式的位置欄都會顯示捲盤實際位置，即使 OrcaSlicer 已關閉且直接在印表機掃描標籤亦然。
- 卸載捲盤會清除其位置，但僅在位置仍指向
  該工具頭（`<printer> T<n>`）時才清除。手動設定的位置（例如「抽屜」、架子或另一台印表機的槽位）在卸載時會保留。
- 判斷哪個捲盤位於哪個工具頭，仍以 `print_task_config.filament_spool_id` 為準；
  此功能只寫入 Spoolman 的位置欄。所有 Spoolman 寫入都盡力而為：失敗會記錄，但絕不中斷綁定。
- 重新連線至 Spoolman 時，會再次寫入已載入捲盤的
  位置。在此期間卸載的捲盤會保留舊位置。

印表機名稱預設為印表機主機名稱。啟用設定時可輸入其他名稱，留空則恢復使用主機名稱。它以 `printer_name` 儲存在 `extended2.cfg` 的 `[spoolman]` 下。因為此功能在印表機的 Moonraker 中執行，RFID 掃描、`SET_SPOOL_ID` 和 OrcaSlicer 綁定都適用；u1control OrcaSlicer 外掛也提供相同的選用功能（[bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)），但只在 OrcaSlicer 開啟時觸發。

## 應用程式 {#apps}

與 ForgeU1 及 Spoolman 搭配的 OrcaSlicer 外掛和周邊硬體（`u1control`、`spooler`、`orca_print_calculator`、`spoolancer`），請參閱[搭配使用的外掛與工具](plugins.md)。

支援 SpoolLink 的社群應用程式可在載入線材時掃描標籤，自動解析對應捲盤。不支援 Spoolman 原生標籤的應用程式另列於[不支援](#not-supported-apps)區段。

| 應用程式 | 作者 | 平台 | 讀取 | SpoolLink 支援 | 舊版捲盤 | Spoolman 標籤 | 原始碼 | 支持作者 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android（[發行版本](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest)；或從原始碼建置） | OpenSpool；以 UID 讀取任何標籤（NTAG、Mifare Classic） | 參考實作 — 以 UID 將標籤連結至捲盤，從 OpenSpool 標籤預填資料 | ✅（見註記） | ✅（見註記） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS（[發行版本](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA — 透過 AltStore 或類似工具側載；從原始碼建置需要付費 Apple Developer 帳號才能取得 NFC 權限） | OpenSpool；以 UID 讀取任何標籤（僅 NTAG，iOS 不支援 Mifare Classic） | 參考實作 — 以 UID 將標籤連結至捲盤，從 OpenSpool 標籤預填資料 | ✅（見註記） | ✅（見註記） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool；Bambu Lab、Snapmaker、QIDI、Anycubic、Elegoo、Creality（廠商資料解碼及預填；Bambu Lab 和 Creality 各需品牌金鑰）；以 UID 配對任何標籤 | 將標籤連結至捲盤；建立並配對捲盤、多標籤綁定、廠商標籤配對 | ✅（見註記） | ✅（見註記） | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 推薦碼：`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight 測試版](https://testflight.apple.com/join/Y4BmejQk)；或從原始碼建置） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE；以 UID 讀取其他任何標籤（包括 Mifare Classic） | 將標籤 UID 連結至捲盤，包括僅以 UID 連結 Mifare Classic 和其他無法直接讀取的標籤 | – | ✅（見註記） | [GitHub](https://github.com/marko-p/SpoolKid)（AGPL-3.0，見註記） | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android（[發行版本](https://github.com/GeorgHo/SpoolStudio/releases/latest)） | OpenSpool；Bambu Lab（需使用者提供金鑰）；舊版 Spool Studio 標籤（供轉換）；以 UID 讀取任何標籤 | 透過 NFC 卡片 UID 將標籤連結至捲盤；寫入與 Paxx12 相容的 OpenSpool 標籤並顯示印表機回報的工具頭狀態 | ✅（見註記） | ✅（見註記） | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | 寫入和讀取時以 UID 將標籤連結至捲盤，儲存在 `card_uids` 中，Spoolman 0.27.0 以上也儲存為原生 Spoolman 標籤；寫入與 Paxx12 相容的 OpenSpool 標籤；每個捲盤可有多個標籤；將標籤用於其他捲盤時會轉移其 UID | ✅（見註記） | ✅ 依作者所述（見註記） | 閉源 | — |

### 不支援的應用程式 {#not-supported-apps}

這些應用程式不支援 Spoolman 原生標籤，只在 `card_uids` 中儲存連結。只有當[卡片 UID 儲存方式](#card-uid-storage)設為**卡片 UID**（預設）時才能運作，切換至 **Spoolman 原生標籤**後將無法找到捲盤。

| 應用程式 | 作者 | 平台 | 讀取 | SpoolLink 支援 | 舊版捲盤 | Spoolman 標籤 | 原始碼 | 支持作者 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows、Linux（桌面，ACR122U USB NFC 讀取器；[發行版本](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)） | OpenSpool（NTAG）；Mifare Classic 僅限 UID | 將標籤連結至捲盤（每個捲盤最多 2 個標籤） | ✅（見註記） | **不支援** — 僅 `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | 自行架設（Windows；[發行版本](https://github.com/MKloberg/3dmrp/releases/latest)）、Android 手機透過 Chrome | 以 UID 讀取任何標籤（Web NFC 掃描選取；不解析內容） | 列印農場管理員 — 將標籤連結至捲盤、NFC 掃描選取；另提供 AFC 料道控制和 U1 觸控螢幕鏡像 | –（見註記） | **不支援** — 僅 `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp)（原始碼，無授權） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### 應用程式註記 {#app-notes}

- **舊版捲盤**表示應用程式會將較舊的標籤轉換為 SpoolLink
  連結，讓 SpoolLink 出現前標記的捲盤仍能解析：
  - **SpoolLink 應用程式**（Android 和 iOS）— 掃描含有
    OpenSpool `spool_id` 的標籤時，會自動連結至該捲盤。
  - **SpoolPainter** — 掃描含有 OpenSpool `spool_id` 的標籤時，
    會解析其捲盤並提供重新配對選項。
  - **SpoolTagger** — 啟動時一次遷移整個 Spoolman
    資料庫。
  - **FilaSpool** — 讀取 OpenSpool、OpenPrintTag 和 OpenTag3D 標籤；
    若掃描標籤含有 `spool_id`，且該值屬於其
    已連結 Spoolman 的捲盤，標籤 UID 會註冊至該捲盤，因此先前
    寫入的標籤無須重寫。沒有 `spool_id` 的標籤
    （包括 OpenTag3D）會讀取其線材資料，但不會連結。
  - **3DMRP** — 自 v0.8.1 起寫入目前格式；較舊的連結
    會在下次重新掃描時更新。
  - **Spool Studio** — v3 經確認後會轉換由其自身較舊
    （SpoolLink 出現前）捲盤 ID 格式寫入的標籤；v2 穩定版仍
    可供早於 SpoolLink 的舊版韌體使用。
- **Spoolman 標籤**表示應用程式可讀寫 Spoolman 的原生 NFC/RFID
  標籤（Spoolman v0.27.0 以上），因此當[卡片 UID 儲存方式](#card-uid-storage)設為 **Spoolman 原生標籤**時仍能運作。除非另有註明，請將應用程式設為與印表機相同的儲存位置：印表機只讀取一個。
  - **SpoolLink 應用程式**（Android 和 iOS）— 自 v0.2.0 起，**設定 → 標籤
    儲存方式**可選擇**卡片 UID**（預設）或 **Spoolman 原生標籤**；
    只讀寫所選儲存位置。
  - **SpoolPainter** — 自 v2.5.0 起，**設定 → Spoolman 標籤儲存方式**可選擇
    **卡片 UID**（預設）或 **Spoolman 原生標籤**；只讀寫所選
    儲存位置。切換會將連結複製至新儲存位置，並
    保留舊連結。
  - **SpoolKid** — 自 v0.24 起，兩個儲存位置各有獨立開關；
    讀取時原生標籤優先，設定中可在兩者之間複製連結。自
    v0.37 起會啟用印表機讀取的儲存位置，並將連結複製至該位置。
  - **Spool Studio** — 自 v3.1.0 起支援。自 v3.1.3 起，每個伺服器可設定
    同時使用兩個儲存位置（預設，讀取時原生標籤優先）、只使用
    `card_uids` 或只使用原生標籤。設定中也可將 `card_uids` 連結
    複製至原生標籤。
  - **FilaSpool** — 在 Spoolman v0.27.0 以上版本中會寫入兩個儲存位置，因此
    兩種印表機設定都適用。這是作者的
    說明；應用程式閉源，因此無法驗證。
- **原始碼**：除 FilaSpool 外，每個應用程式的最新版本皆有
  公開原始碼。
  - **SpoolKid** — 直至 v0.9 以 MIT 授權開源，之後轉為私人開發。
    自 v0.34（2026 年 11 月）起再次公開原始碼，目前採用 AGPL-3.0。
  - **3DMRP** — 儲存庫公開，但沒有授權檔。
- 3DMRP 的 Android 支援是基於 Chrome 的行動 NFC 用戶端（Web NFC
  API）；列印農場伺服器本身僅在 Windows 上執行。
- 將線材資料（材料、顏色、溫度）寫入標籤的應用程式
  列於 [RFID 格式與讀取器設計](design/rfid.md#apps)。

## 外接讀取器 {#external-readers}

社群硬體讀取器會將偵測到的標籤傳送至印表機內建讀取器使用的相同 `filament_detect/set` webhook。若要透過 UID 將標籤解析至 Spoolman 捲盤，讀取器必須回報每個偵測標籤的 UID，包括無法直接讀取的標籤，與 [OpenRFID](design/rfid.md#enabling-openrfid) 無法解析標籤時退回僅回報 UID 的方式相同。沒有 `info` 的呼叫會保留槽位原有卡片。若要清除槽位，請傳送空的 `info` 和 `"clear": 1`，參閱[設定語意](design/filament_detect.md#set-semantics)。

| 專案 | 作者 | SpoolLink 支援 | 原始碼 | 支持作者 |
|---------|--------|--------------------|--------|---------------------|
| 外接 - wasikuss：[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 部分支援 — 只有內容通過 OpenSpool JSON 驗證時才回報標籤；無法讀取、空白或廠商格式的標籤絕不回報，因此無法透過 UID 解析這些捲盤 | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| 外接 - baze：[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 完整支援 — 預設回報每個偵測標籤的 UID（「僅 UID」模式）；可選擇切換至同時傳送 OpenSpool 中繼資料的完整讀取模式，但會略過無效的 OpenSpool 標籤 | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

兩種讀取器的硬體及設定詳情請參閱 [RFID 格式與讀取器設計](design/rfid.md#readers)。

## GCode 命令 {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

將 Spoolman 捲盤指派至擠出機通道。讀取通道的 RFID 卡片 UID、將其綁定至捲盤（以便日後掃描時自動解析），並將線材中繼資料套用至通道：

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| 參數 | 預設值 | 說明 |
|-----------|---------|-------------|
| `LANE` | — | 料道名稱（例如 `E0`）；啟用時透過 [AFC-Lite](afc-lite.md) 解析，否則從名稱本身解析 |
| `CHANNEL` | — | 擠出機通道索引（`0`-`3`），用來取代 `LANE` |
| `SPOOL_ID` | `0` | Spoolman 捲盤 ID；`0` 會清除指派並解除通道卡片與 Spoolman 的連結，所以下次掃描不會重新指派 |

此巨集由 Spoolman 整合本身提供，因此只要啟用 Spoolman 就能使用，無論是否啟用 AFC-Lite。安裝 AFC-Klipper-Add-On 時會省略此巨集（Klipper 的 `extras` 中有 `AFC_utils.py`），因為該外掛有自己的 `SET_SPOOL_ID`。

作為 G-code 時，它會等待仍在執行的命令，例如線材載入。[指派端點](#assign-endpoint)則不會。

## 指派端點 {#assign-endpoint}

`POST /server/spoollink/assign`（JSON-RPC `server.spoollink.assign`）不使用 G-code 即可完成與 `SET_SPOOL_ID` 相同的動作，因此擠出機載入期間也能使用。線材管理員使用此端點。

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| 參數 | 預設值 | 說明 |
|-----------|---------|-------------|
| `channel` | — | 擠出機通道索引（`0`-`3`） |
| `spool_id` | — | Spoolman 捲盤 ID；`0` 會清除指派並解除卡片連結 |
| `card_uid` | `""` | 十六進位 RFID 卡片 UID；留空時使用通道上的卡片 |

套用捲盤後會回傳使用的 `channel`、`spool_id` 和 `card_uid`，或回傳錯誤。與 `SET_SPOOL_ID SPOOL_ID=0` 不同，清除時不會重設擠出機的流量校準。

捲盤必須存在：若 Spoolman 未回傳要求的捲盤，即使卡片連結至其他捲盤，也不會套用任何資料。

## 捲盤解除記錄 {#spool-drop-log}

若要找出工具頭失去捲盤的原因，請啟用**記錄 Spoolman 捲盤解除事件**（`extended2.cfg` 的 `[spoolman]` 區段中的 `log_spool_drops`，預設關閉）。每當工具頭的捲盤 ID 變為 `0` 時，包括 Klipper 重新啟動後，都會在 `moonraker.log` 中寫入一行：

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` 是通道（`0`-`3`），`spool_id` 是原本的捲盤。其他值為解除當時的值。

## 疑難排解 {#troubleshooting}

### Fluidd 中的 Spoolman 即時更新無法運作 {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd 回報「Live updates from Spoolman aren't working」，Spoolman 記錄 `Refused a websocket handshake from an untrusted origin`。瀏覽器會直接連線至 Spoolman 取得更新，而 Spoolman 會拒絕從其他位址提供的頁面。

在 Spoolman 環境中將 `SPOOLMAN_CORS_ORIGIN` 設為開啟 Fluidd 或 Mainsail 時使用的位址，包含 `http://`，然後重新啟動 Spoolman。多個位址以逗號分隔：

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` 允許所有位址，讓您造訪的任何網站都能讀取及變更 Spoolman 資料。只在可信任網路中使用。請參閱 [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703)。

## 已知衝突 {#known-conflicts}

- **SpoolLink 出現前留下的 Spoolman 巨集。** 若切換至 SpoolLink 前曾
  手動整合 Spoolman（例如包含 `CHANGE_SPOOL` 及相關巨集的社群 `spoolman_multi_tool` 類型 Klipper 包含檔），該檔案會與整合功能衝突，可能導致 Klipper 無法啟動並出現類似錯誤：

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  在此啟用 Spoolman 前，請重新命名或移除舊包含檔（例如加入 `.bak` 後綴）。已回報案例及解決方式請參閱 [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479)。

## 限制 {#limitations}

- 印表機必須能透過 HTTP 連線至 Spoolman。
- 建立及 RFID 指派需要 Spoolman 目前的 v1 API。
- UID 所屬關係檢查使用與 SpoolLink 相同的 1000 捲盤候選上限。
- 掃描到未連結捲盤的卡片時，只會記錄在
  `moonraker.log`，不會顯示在 Klipper 主控台。

通訊格式、自訂欄位及元件流程請參閱[設計說明](design/spoolman.md)。顯示 `spool_id` 的 AFC 料道狀態請參閱 [AFC-Lite](afc-lite.md)。
