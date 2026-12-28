---
title: "透過 multiACE 使用 Anycubic ACE"
---

# 透過 multiACE 使用 Anycubic ACE {#anycubic-ace-via-multiace}

此實驗性整合包含在 `extended-multiace` ForgeU1 設定檔中（ForgeU1 發行版本和 `rolling` 組建皆包含）。multiACE 提供者套件僅在韌體設定中選取時下載，並未隨附於韌體映像。

此整合封裝由 [Decay (@decay71)](https://github.com/decay71) 建立並與貢獻者共同開發的上游 Anycubic ACE 實作 [multiACE](https://github.com/decay71/multiACE)。最初的 U1 封裝由 `@paxx12` 建立；上游 ACE 實作則是 multiACE 作者的成果。

此整合固定使用已發布的 multiACE 版本，以在 `extended-multiace` 映像上驗證硬體。初步印表機測試確認，修正序列裝置權限問題後，ACE 2 Pro 可進入就緒狀態；線材操作及重新連線行為仍在測試中。雖然提供者版本是正式發行版本，此整合仍屬實驗性功能。

multiACE 遵循 ForgeU1 其他選用第三方應用程式的通用模式：提供者版本固定於韌體原始碼中、依需求下載，並使用 SHA256 校驗和驗證。

## 啟用 {#enable-it}

1. 從 [ForgeU1 發行版本](https://github.com/bloodf/ForgeU1/releases)安裝 `extended-multiace` 映像。
2. 開啟**韌體設定**，然後開啟**整合**。
3. 將 **multiACE 整合**設為**啟用**。
4. 確認操作並允許印表機重新開機。

`stable` 和 `rolling` ForgeU1 通道都包含相應的 `extended-multiace` 映像。

啟用此選項前，請移除任何另外安裝或手動啟動的 multiACE 副本。不可同時啟用兩個副本：它們可能同時嘗試提供相同的 Klipper 模組或網頁連接埠。

對於與 ACE 2 Pro 測試過的轉接器（USB ID `1a86:7523`），請在 `/home/lava/printer_data/config/extended/ace.cfg` 中既有的 `[ace]` 區段下加入 `v2_extra_usb_ids: 1a86:7523`。預設刻意不將所有通用序列轉接器視為 ACE。ForgeU1 為此確切 USB ID 安裝持久化 udev 規則，讓 `lava` 帳號在開機及 USB 重新連線後能開啟序列裝置。同一規則也涵蓋串接使用的四埠 CH9104 轉接器（USB ID `1a86:55d5`）。燒錄此變更後請驗證此行為；測試印表機先前需要一次手動修正權限，ACE 才能進入就緒狀態。

啟用 multiACE 時，ForgeU1 會檢查已安裝套件是否與韌體經審查的固定版本不同，並在需要時升級。若 multiACE 已啟用，**升級固定版本的 multiACE 套件**快速操作會執行相同升級，然後重新開機。

第一次安裝也會將提供者受限制版本的網頁相依套件安裝至帶版本號的 MultiACE 套件中。這可能比後續啟動耗時，且印表機必須能下載套件及相依項目。因此，相依項目重新開機後仍會保留，無須啟用韌體的除錯持久化模式。

## ForgeU1 管理的項目 {#what-forgeu1-manages}

韌體負責整合邊界，提供者負責 ACE 行為：

- 提供者發行版本的確切 URL 和 SHA256 校驗和固定在
  韌體套件定義中。
- 發行版本安裝於 `/oem/apps/multiace/`，並使用 `latest` 連結。
- 提供者的 Klipper 模組僅會以唯讀方式掛載至原廠路徑上，
  且只有選擇 `components ace: multiace` 時才會掛載。
- 原廠檔案不會被覆寫。停用元件會移除
  掛載，並在下次 Klipper 啟動時還原原廠路徑。
- 持久化設定保留於
  `/home/lava/printer_data/config/extended/multiace/`.
- 僅在啟用受管理整合期間，提供者設定才會連結至一般的擴充 Klipper
  包含目錄。
- 網頁介面透過已驗證的 Fluidd 或 Mainsail 來源提供，位址為
  `/multiace/`；其後端僅監聽 localhost。
- 受管理的提供者套件停用獨立安裝、解除安裝、
  自動更新及透過複製檔案切換模式。multiACE 至工具頭的執行時模式變更仍可使用。ForgeU1 透過經審查的固定版本和校驗和管理套件升級。
- ForgeU1 保留冪等清理機制，清除舊測試封存檔建立的持久化設定中
  過時的更新包裝巨集；它不傳遞舊版停用更新的環境旗標。受管理的提供者套件未包含這些包裝巨集，並自行強制受管理模式。

此整合在持久化狀態目錄使用平台無關的 `.multiace-managed` 標記。Decay 的受管理套件 PR 定義以下提供者約定：

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR`（包含 `printer.cfg` 的目錄，
  在 U1 上為 `/home/lava/printer_data/config`）
- `MULTIACE_PRINTER_DATA`

標記和路徑讓 multiACE 能區分平台管理安裝與獨立安裝，而不使提供者程式碼依賴特定韌體路徑或名稱。ForgeU1 將五變數約定傳遞給受管理的網頁服務，並保留提供者預設的 U1 Klipper 路徑。

## 停用或移除 {#disable-or-remove-it}

在韌體設定中將 **multiACE 整合**設為**停用**並確認重新開機。ForgeU1 服務會停止網頁介面、移除提供者掛載及下載的套件。持久化 ACE 設定刻意保留，以便檢查或在再次啟用整合時重用。

若套件存在但無法啟用，啟用掛鉤會以封閉方式失敗：卸載任何部分完成的提供者掛載，並保留原廠 Klipper 路徑可用。衝突檔案或已被占用的提供者網頁連接埠會視為錯誤，不會默默取代其他安裝。

## 目前固定版本與範圍 {#current-pin-and-scope}

ForgeU1 固定使用來自 [`v2.01.1` 預發行版本](https://github.com/decay71/multiACE/releases/tag/v2.01.1)的 multiACE `2.01.1` 版（`release1.99` 的緊急修正），由原始碼提交 [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5) 建置。受管理封存檔的確切 URL 和 SHA256 固定於套件定義中；安裝程式不會追隨變動的 `latest` 發行版本或未驗證的分支。此版本包含 Gen 1 通道、網頁預檢輔助程式及拆分的 Klipper 模組（`ace_drivers.py`、`ace_unit.py`、`ace_swap.py` 等），作為受管理套件必要檔案。ForgeU1 會將各檔案繫結掛載至 Klipper `extras` 樹狀目錄。

multiACE 啟用期間，`filament_feed_ace.py` 和 `extruder_ace.py` 會取代 `filament_feed.py` 和 `extruder.py`，因此以下 ForgeU1 修補不生效：

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync`（僅 `extruder.py` 區塊）
- `18_filament_feed_phase3_duty_ramp`
- 來自 `39-feature-filament-feeders` 的較高 `preload_length` 上限

`v2.01.1` 受管理封存檔包含 `tools/merge_ace_cfg.py`，因此 ForgeU1 在重新整理套件時會呼叫提供者輔助程式，將新的範本選項合併至現有使用者 `ace.cfg`。

此整合仍是供硬體測試的草稿。已檢查套件結構、校驗和驗證、shell 語法及提供者端受管理邊界測試；ACE 載入、卸載、工具切換、復原及長時間列印行為仍需在連接的印表機上測試。

ACE 協定、裝置偵測及 multiACE 介面行為問題請回報至 multiACE 問題追蹤系統 https://github.com/decay71/multiACE/issues. 韌體封裝、元件選擇、裝置權限及啟用問題請回報至 ForgeU1 問題追蹤系統 https://github.com/bloodf/ForgeU1/issues.

`extended-multiace` 映像與 AFC 設定檔分開；沒有映像同時包含兩者。
