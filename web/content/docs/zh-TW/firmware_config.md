---
title: "韌體設定"
---

# 韌體設定 {#firmware-configuration}


> 若仍使用 `extended.cfg`，請將設定遷移至 `extended2.cfg` 或使用韌體設定。從 ForgeU1 1.0.5 升級會保留現有的 `extended2.cfg`。

您可以透過兩種方式設定 ForgeU1。

1. **韌體設定網頁介面** - 管理設定、韌體升級與疑難排解的網頁工具
2. **extended2.cfg** - 用於自訂韌體行為的設定檔

## 韌體設定網頁介面 {#firmware-config-web-interface}

在 `http://<printer-ip>/firmware-config/` 存取韌體設定工具，或使用 Fluidd 和 Mainsail 頂端列中的**韌體設定**。按鈕會在新分頁中開啟。只要所選 Moonraker 連線與此頁面使用相同主機名稱，Fluidd 就會顯示此按鈕，不受連接埠影響；選擇其他主機名稱時則隱藏。

介面以自適應導覽列（小螢幕上為底部列）分為五個檢視（**概覽**、**設定**、**操作**、**更新與備份**及**說明與文件**），並提供統一命令面板搜尋（`/` 或 `Ctrl+K`/`⌘K`）、類別篩選、顯示與預設值不同的設定之**僅顯示已修改**切換開關、列印期間封鎖控制項上的 `Idle only` 標記、依情境顯示的滑出式說明抽屜（列、對話方塊和頁首上的 `?`），以及 `Auto` / `Dark` / `Light` 主題選擇器。兩個選項的設定使用分段單選切換開關；三個以上選項的設定使用下拉選單。所有資產和文件均從本機載入，不使用外部字型、CDN 或指令碼。

韌體設定和線材管理員預設依照瀏覽器語言顯示。可使用語言選擇器覆寫。在同一來源的此瀏覽器中，兩個頁面共用此偏好設定（`u1-locale`）。希伯來文使用由右至左版面。缺少翻譯及離線指南時使用英文。請在 [ForgeU1 網站](https://forgeu1.vercel.app)閱讀翻譯指南。

| Fluidd | Mainsail |
| --- | --- |
| ![Fluidd 頂端列中的韌體設定](screenshots/firmware-config-topbar.png) | ![Mainsail 頂端列中的韌體設定](screenshots/firmware-config-topbar-mainsail.png) |

**注意：** 只有啟用進階模式時才能使用韌體設定介面。在印表機觸控螢幕上前往**設定 > 維護 > 進階模式**並啟用，然後重新啟動印表機。

![韌體設定概覽](screenshots/firmware-config.png)

### 狀態 {#status}

顯示系統資訊，包括：
- 基礎韌體版本
- 建置版本與設定檔
- 使用中的韌體槽（A/B）
- 裝置名稱

### 快速連結 {#quick-links}

根據目前設定動態顯示連結：
- **網頁介面** - 開啟 Fluidd/Mainsail
- **內部攝影機** - 攝影機串流（啟用硬體加速 `v4l2-mpp` 服務時）
- **USB 攝影機** - USB 攝影機串流（啟用時）
- **遠端螢幕** - 遠端螢幕存取（啟用時）
- **推播通知** - 通知設定（[推播通知](notifications.md)）

### 設定 {#settings}

儲存後，對話方塊會等待更新後的設定。若儲存成功但頁面無法重新載入設定，請關閉對話方塊並選擇**重新整理**，不要重複變更。重新整理請求會在 30 秒後逾時。各操作清單載入後，操作及其確認提示便可使用。

直接從網頁介面切換設定：

| 設定 | 選項 | 說明 |
|---------|---------|-------------|
| 前端介面 | Fluidd、Mainsail | 切換網頁介面 |
| 網頁主題 | Snapmaker U1 深色、Snapmaker U1 淺色、原廠 | 為 Fluidd 和 Mainsail 選擇 Snapmaker U1 Studio 主題（`[web] theme`，預設為 `u1-dark`）。切換後請重新載入 Fluidd 或 Mainsail；**原廠**會還原應用程式原生偏好設定 |
| 需要登入（僅限 Fluidd） | 已啟用、已停用 | 存取 Moonraker API 時要求登入 |
| USB 裝置規則 | 已停用、已啟用 | 開機時套用 [USB 序列埠權限或集線器電源設定](data_persistence.md#usb-device-rules)，無需啟用觸控螢幕偵錯模式 |
| HTTPS 憑證 | 已停用、自簽、手動、ACME | 設定 [HTTPS 和選用的用戶端憑證](https.md) |
| Syncthing | 已停用、已啟用 | 與已配對裝置[同步選定的資料夾](syncthing.md) |
| 詢問 AI | 已停用、已啟用 | 顯示[唯讀瀏覽器助理](assistant.md) |
| 內部攝影機曝光 | 自動、手動 | 選擇內部硬體加速攝影機的曝光控制 |
| 內部攝影機 | 硬體加速（v4l2-mpp）、Snapmaker、已停用 | 選擇攝影機服務（保留 `paxx12` INI 值以維持相容性） |
| 內部攝影機解析度 | 1080p30、1080p25、1080p15、1080p5 | 內部攝影機影格率（僅限 `v4l2-mpp` 服務；解析度固定為 1080p 以供 AI 偵測） |
| 攝影機 RTSP 串流 | 已啟用、已停用 | 啟用 RTSP 串流 |
| USB 攝影機 | 已啟用、已停用 | 啟用 USB 攝影機支援 |
| USB 攝影機解析度 | 1080p30、1080p25、1080p5、720p30、720p25、720p5、360p30、360p25、360p5 | USB 攝影機的解析度和影格率（僅限 `v4l2-mpp` 服務） |
| 遠端螢幕 | 已啟用、已停用 | 啟用遠端螢幕存取 |
| 保護進行中的列印 | 已啟用、已停用 | 拒絕會停止進行中列印的韌體設定變更及 Fluidd/Mainsail 主機重新啟動／關機請求（[詳情](#protect-active-prints)） |
| 延伸設定還原 | 已啟用、已停用 | 顯示備份與還原區段（[詳情](#backup-and-restore)） |
| 從 Fluidd 重新啟動及關閉主機 | 已啟用、已停用 | 允許 Fluidd 和 Mainsail 的主機重新啟動／關機按鈕透過允許清單中的 `sudo` 輔助程式運作 |
| 保護攝影機串流 | 已啟用、已停用 | 透過 `/webcam4/` 存取 `/webcam/` 時要求 Moonraker 登入（僅限 Fluidd；RTSP `:8554`/`:8555` 繞過 nginx） |
| Klipper 指標匯出器 | 已啟用、已停用 | 啟用 Prometheus 指標 |
| VPN 供應商 | 無、Tailscale | 啟用 VPN 遠端存取（實驗性功能），可選填自訂控制伺服器 URL（Headscale） |
| 雲端 | 無、OctoEverywhere | 啟用雲端遠端存取（實驗性功能）；可與網頁驗證並用 |
| 網路 | 主機名稱、mDNS 主機名稱別名 | 設定 DHCP／系統主機名稱（[主機名稱](hostname.md)）和 `<mdns_hostname>.local` 宣告 |
| Snapmaker 元件 | 耗材偵測、RFID 標籤寫入器、無標籤時清除料捲、加熱床類型、耗材送料器、觸控螢幕介面（實驗性功能）、觸控螢幕語言 | 選擇內建 Snapmaker 硬體和介面元件（[翻譯](touchscreen_translations.md)） |
| 整合 | 韌體升級、略過已更新的 MCU 刷寫、透過 Fluidd/Mainsail 使用 AFC Lite、Spoolman 整合、Spoolman 標籤儲存區、Spoolman 卡片快取清理、保留標籤子類型、指派 Fluidd 中選取的料捲、PandaBreath / DragonBreath 腔室加熱器（另有冷卻等待開關） | 選用配件和服務整合 |
| 列印偏好設定 | 強制熱床網格校準、自適應網格物件處理、強制縮時攝影、逐件列印安全暫停、智慧流量校準、排氣風扇手動鎖定、排氣風扇最低轉速 | 列印行為偏好設定（[微調](tweaks.md)） |
| 微調 | 最高速度、TMC AutoTune、TMC 降低電流、RFID 讀取器功率（插槽 3 和 4）、主機板溫度感測器、Z 軸加速度、閒置逾時、圓弧解析度、輸入整形器圖表、Klipper 生命週期掛鉤、停用 Wi-Fi 省電 | 實驗性 Klipper 微調（[微調](tweaks.md)） |
| 疑難排解 | 故障工具頭旁路 | 暫時旁路工具頭熱敏電阻，以便繼續使用其餘工具頭（[faulty_toolhead](faulty_toolhead.md)） |

![韌體設定](screenshots/firmware-config-settings.png)

變更立即套用，相關服務會重新啟動。

韌體設定一次執行一項變更。其他變更執行中啟動的變更會以 `Another operation is already in progress` 拒絕。已開始的變更即使關閉頁面也會執行至結束。

### 保護進行中的列印 {#protect-active-prints}

列印中或暫停時，韌體設定和 Moonraker 會拒絕：

- 從 URL 或檔案執行韌體升級
- 還原延伸設定備份
- **重新啟動 Klipper**及**重新啟動系統**
- Fluidd 和 Mainsail 主機重新啟動及關機請求（Moonraker 傳回 HTTP `409`）
- **將延伸設定重設為預設值**、**將延伸設定重設並切換至備份韌體**及**切換至備份韌體**
- 其他在其 YAML 檔案中標記 `block_while_printing: true` 的設定與操作

沒有該標記的設定仍會在列印期間重新啟動服務。韌體設定會向 Moonraker 查詢列印狀態。如果 Moonraker 未在 2 秒內回應，系統會允許變更，讓您仍可修復設定損壞的印表機。

若仍要在列印期間執行這些變更，請將**保護進行中的列印**設為**已停用**。

### RFID 讀取器功率（插槽 3 和 4） {#rfid-reader-power-slots-3-and-4}

如果所有標籤都能正確讀取，請保持**原廠**。插槽 3 和 4 共用一個讀取器，當插槽 4 放有帶標籤的料捲時，插槽 3 可能無法讀取或顯示插槽 4 的耗材。此時請選擇**降低**，將插槽 3 和 4 的讀取器功率降至約四分之一。兩者會一起變更，因為一位使用者只降低插槽 3 時，插槽 4 停止讀取。插槽 1 和 2 不會變更。

若某個插槽之後無法讀取自己的標籤，請切回**原廠**並檢查標籤位置。

檢查變更：

1. 在插槽 3 和插槽 4 各載入一個帶標籤的料捲。
2. 開啟耗材頁面並按幾次**讀取料捲標籤**。變更設定會重新啟動讀取器，因此必須重新讀取標籤。
3. 分別只放插槽 3 的料捲，以及只放插槽 4 的料捲，重複測試。

每個插槽每次都應顯示自己的耗材。詳情：[RFID 讀取器功率](design/rfid.md#rfid-reader-power)。

### 疑難排解 {#troubleshooting}

可用操作：
- **顯示 MCU 版本** - 顯示微控制器韌體版本
- **收集系統日誌** - 產生並下載系統日誌以供偵錯
- **匯出延伸設定備份** - 下載延伸設定（[詳情](#backup-and-restore)）
- **重新啟動 Klipper** - 重新啟動 Klipper 服務
- **重新啟動 Moonraker** - 重新啟動 Moonraker 服務
- **重新啟動系統** - 重新啟動印表機
- **還原變更** - 移除設定變更並停用資料持久化
- **復原至備份韌體** - 還原先前的韌體版本

### 鍵盤快速鍵 {#keyboard-shortcuts}

當焦點不在文字輸入欄位、選擇欄位及輸入法組字時：

| 快速鍵 | 操作 |
| --- | --- |
| `/` 或 `Ctrl+K` / `⌘K` | 開啟跨設定、操作和文件的統一搜尋 |
| `?` | 開啟目前頁面的情境說明抽屜 |
| `ArrowUp` / `ArrowDown` | 移動選取命令面板的搜尋結果 |
| `Home` / `End` | 跳至第一個或最後一個搜尋結果 |
| `Enter` | 開啟選取的搜尋結果 |
| `Escape` | 關閉最上層抽屜、對話方塊或命令面板 |

### 備份與還原 {#backup-and-restore}

**匯出**會下載 `extended-config-backup.tar.gz`，其中包含 `extended` 資料夾及 `extended2.cfg`、`klipper/` 和 `moonraker/` 中的檔案副本。這些檔案包含其中儲存的密碼與權杖，請勿公開分享。連結至韌體檔案的微調會儲存為副本。還原後，它們會維持備份中的狀態，韌體升級不再更新這些檔案。若要重新連結此類微調，請將其停用再啟用。備份不包含指向 `extended/` 或 `/usr/local/share/` 中檔案以外內容的符號連結，也不包含指向其他使用者所擁有檔案的硬連結。

還原備份：

1. 選擇 `.tar.gz` 檔案並按下**還原**
2. 目前的 `extended` 資料夾會重新命名為 `extended.backup.N`，並由備份取代
3. 重新啟動印表機

檔案最大可為 10 MB，解壓後最多 10 MB，最多 500 個項目，每個檔案最多 2 MB。包含連結、裝置檔案或資料夾外路徑的封存檔會被拒絕，目前設定維持不變。

將**延伸設定還原**設為**已停用**，即可隱藏此區段並拒絕還原檔案上傳。

### 韌體升級 {#firmware-upgrade}

使用以下兩種方法之一升級韌體：

**從 URL 下載：**
1. 輸入韌體 URL
2. 按一下「下載並升級」
3. 系統會下載並安裝韌體

**上傳檔案：**
1. 選擇或拖放韌體檔案
2. 按一下「上傳並升級」
3. 檔案會上傳並安裝

升級成功後，系統會自動重新開機。

## 設定檔（extended2.cfg） {#configuration-file-extended2cfg}

若要進行進階設定，請直接編輯設定檔。

### 檔案位置 {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### 編輯設定檔 {#editing-the-configuration-file}

`extended2.cfg` 檔案由韌體自動建立。

部分韌體設定選項，例如微調和疑難排解輔助工具，會將檔案安裝到 `extended/klipper/` 或 `extended/moonraker/`，而非寫入 `extended2.cfg`。

#### 透過 Fluidd/Mainsail {#via-fluiddmainsail}

1. 在印表機上前往**設定 > 維護 > 進階模式**並啟用
2. 在網頁瀏覽器中開啟 Fluidd 或 Mainsail（`http://<printer-ip>`）
3. 前往**設定**分頁
4. 前往 `extended` 目錄並開啟 `extended2.cfg`
5. 新增或修改設定選項（見下文）
6. 儲存檔案
7. 重新啟動印表機

#### 透過 SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

儲存後，重新啟動印表機。

### 設定選項 {#configuration-options}

#### [web] {#web}

**frontend** - 網頁介面選擇（一次僅能啟用一個）
- `fluidd`（預設）- Fluidd 網頁介面
- `mainsail` - Mainsail 網頁介面

**firmware_config** - 啟用或停用韌體設定網頁介面
- `true`（預設）- 啟用進階模式時，可在 `/firmware-config/` 使用韌體設定
- `false` - 即使啟用進階模式，韌體設定仍停用

**remote_screen** - 在 `http://<printer-ip>/screen/` 啟用遠端螢幕存取
- `true` - 在網頁瀏覽器中啟用遠端螢幕檢視和觸控控制
- `false`（預設）- 遠端螢幕存取已停用

注意：遠端螢幕需要額外的 Moonraker 設定。完整設定請參閱[遠端螢幕存取](remote_screen.md)。

**protect_active_print** - 拒絕會停止進行中列印的韌體設定變更
- `true`（預設）- 參閱[保護進行中的列印](#protect-active-prints)
- `false` - 允許這些變更

**config_restore** - 在韌體設定中還原延伸設定備份
- `true`（預設）- 參閱[備份與還原](#backup-and-restore)
- `false` - 隱藏此區段並拒絕還原檔案上傳

**host_power_actions** - 允許 Fluidd 和 Mainsail 主機重新啟動和關機操作
- `true`（預設）- 建立 `/run/host-power-actions.enabled`，讓 `/usr/bin/sudo` 允許清單中的 `reboot`、`poweroff` 和 `halt`
- `false` - 移除閘控檔案，讓輔助程式拒絕主機電源命令

**protect_cameras** - 透過 `/webcam4/` 存取 `/webcam/` 時要求 Moonraker 登入
- `true` - 對使用中的 nginx 站台內攝影機位置強制執行 `auth_request /webcam_auth_check;`（僅限 Fluidd；`:8554` 和 `:8555` 的 RTSP 繞過 nginx）
- `false`（預設）- 保持網路攝影機 HTTP 端點無須登入即可存取

#### [camera] {#camera}

**internal** - 內部攝影機服務選擇（一次僅能啟用一個）
- `paxx12`（預設）- 支援 WebRTC 和縮時攝影的硬體加速 v4l2-mpp 攝影機服務
- `snapmaker` - 原生 Snapmaker 攝影機服務
- `none` - 停用內部攝影機

**internal_resolution** - 內部攝影機影格率（僅限 `v4l2-mpp` 服務；解析度固定為 1080p 以供 AI 偵測）
- `1080p30`、`1080p25`（預設）、`1080p15`、`1080p5`

**usb** - USB 攝影機服務選擇
- `paxx12` - 在 `http://<printer-ip>/webcam2/` 啟用使用硬體加速 `v4l2-mpp` 服務的 USB 攝影機
- `none`（預設）- USB 攝影機已停用

**usb_resolution** - USB 攝影機解析度和影格率（僅限 `v4l2-mpp` 服務）
- `1080p30`、`1080p25`（預設）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`

**rtsp** - 啟用 RTSP 串流支援（僅限 `v4l2-mpp` 服務）
- `true` - 在 `rtsp://<printer-ip>:8554/stream`（內部）和 `rtsp://<printer-ip>:8555/stream`（USB）啟用 RTSP 串流
- `false`（預設）- RTSP 串流已停用

**logs** - 攝影機服務日誌目的地
- `syslog` - 啟用記錄至 `/var/log/messages`

#### [components] {#components}

**rfid** - 耗材標籤偵測系統
- `snapmaker`（預設）- Snapmaker 內建 RFID 讀取器
- `external` - 停用內建讀取器（適用於外部讀取器）
- `openrfid` - 擴充料捲／標籤支援的替代偵測
- `openrfid-generic` - 與 openrfid 相同，但將所有料捲廠商標示為通用

設定說明請參閱[替代耗材偵測](design/rfid.md#enabling-openrfid)。

**rfid_tag_writer** - 啟用 OpenSpool NTAG215/216 標籤寫入器命令（`FILAMENT_TAG_PEEK`、`FILAMENT_TAG_WRITE`、`FILAMENT_TAG_CANCEL`）
- `true` - 在 Klipper 中載入 `filament_tag_writer`
- `false`（預設）- 保持標籤寫入器停用

**rfid_clear_stale** - 載入或 Klipper 啟動時若沒有標籤回應，清除儲存的料捲資訊
- `true` - 載入／開機時將 `FM175XX_CARD_ACTIVATE_ERR` 視為清除（仍保留手動編輯）
- `false`（預設）- 保留先前儲存的料捲資訊

**skip_current_mcu_flash** - 在 `upgrade_all` 期間略過刷寫已執行目標韌體版本的 MCU
- `true` - 當 `get_mcu_version` 符合 `MCU_DESC` 時，略過主 MCU 和工具頭 MCU 刷寫（參閱[韌體升級通道](firmware_upgrade.md)）
- `false`（預設）- 與原廠韌體一樣刷寫所有 MCU

**gui_language** - 原廠觸控螢幕介面的語言
- `stock`（預設）- 原廠韌體語言
- `pl-PL`、`it-IT`、`pt-PT` - 取代英文顯示的隨附翻譯，參閱[觸控螢幕翻譯](touchscreen_translations.md)

您也可以[上傳自訂觸控螢幕語言](touchscreen_translations.md#uploading-a-language)。觸控螢幕語言與瀏覽器偏好設定無關。

#### [backup_toolhead] {#backup_toolhead}

**mode** - 料捲卡住或用完時使用的[備用工具頭](backup_toolhead.md)
- `none` - 原廠行為（預設）
- `auto` - 切換到線材相符的工具頭
- `screen` - 還可以在觸控螢幕上選擇備用工具頭

#### [rfid_power] {#rfid_power}

**slot34** - 插槽 3 和 4 的 RFID 讀取器功率
- `stock`（預設）- 原廠設定功率（部分控制板的插槽 3 為 `medium`，否則為全功率）
- `reduced` - 插槽 3 和 4 約為原廠功率的 25%

參閱 [RFID 讀取器功率](design/rfid.md#rfid-reader-power)。

#### [remote_access] {#remote_access}

**ssh** - 透過 dropbear 啟用 SSH 遠端存取
- `true` - 啟用 SSH 存取（密碼和公開金鑰登入）
- `pubkey_only` - 啟用 SSH 存取，僅限公開金鑰登入（停用密碼登入）
- `false`（預設）- SSH 已停用

授權金鑰和主機金鑰詳情請參閱 [SSH 存取](ssh_access.md)。

**vpn** - 遠端存取的 VPN 供應商（一次僅能啟用一個）
- `none`（預設）- VPN 已停用
- `tailscale` - 透過 [Tailscale](https://tailscale.com) 連接至您的 Tailnet

**vpn_login_server** - 選填的自訂 Tailscale 控制伺服器 URL（例如 Headscale），以 `--login-server` 傳遞至 `tailscale up`

設定說明請參閱 [VPN 遠端存取](vpn.md)。

**cloud**
- `none`（預設）- 未啟用雲端供應商。
- `octoeverywhere` - [OctoEverywhere.com](https://octoeverywhere.com) 遠端存取（啟用網頁驗證時，透過 `moonraker.sock` 讀取 Moonraker API 金鑰）

設定說明請參閱 [3D 列印雲端服務](cloud.md)。

#### [network] {#network}

**wlan_powersave_disable** - 關閉 Wi-Fi 省電功能
- `true`（預設）- 停用 Wi-Fi 省電
- `false` - 保持原廠 Wi-Fi 省電行為

**hostname_mode** - DHCP 和系統主機名稱模式（參閱[印表機主機名稱](hostname.md)）
- `stock`（預設）- 保留原廠主機名稱 `U1`，不執行重新命名監視程式
- `auto` - 從印表機名稱同步主機名稱
- `custom` - 使用 `[network] hostname`

**hostname** - 當 `hostname_mode` 為 `custom` 時使用的自訂 RFC 1123 主機名稱（1–63 個字元）

**mdns_hostname_alias** - 除序號 mDNS 記錄外，也將 `<mdns_hostname>.local` 宣告為 `_http._tcp` mDNS 服務
- `true`（預設）- 別名有效且不同於序號名稱時進行宣告
- `false` - 僅宣告原廠序號記錄

#### [runtime] {#runtime}

**service_supervisor** - ForgeU1 服務當機時重新啟動
- `true`（預設）- 在 `fake-service` 下執行韌體設定及其他受支援的服務
- `false` - 直接啟動這些服務

#### [monitoring] {#monitoring}

**klipper_exporter** - 啟用 Klipper 的 Prometheus 指標匯出器
- `:9101` - 在 `http://<printer-ip>:9101/metrics` 啟用指標
- 自訂格式：`[host]:port`（例如 `127.0.0.1:9101`、`:8080`）
- 未設定（預設）- Klipper 匯出器已停用

與 Grafana、Home Assistant 或 DataDog 整合的資訊請參閱[監控](monitoring.md)。

#### [spoolman] {#spoolman}

在韌體設定的**設定 → 整合**下管理。選用鍵包括 `duplicate_uid_guard`、`extended_colors`、`log_spool_drops`、`cache_reconcile`、`keep_tag_subtype` 和 `fluidd_assign`。詳情請參閱 [Spoolman 整合](spoolman.md)。

### 設定範例 {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### 識別自訂設定 {#identifying-customized-settings}

修改設定檔時，系統會自動在其旁建立包含原始預設值的 `.default` 檔案。例如，自訂 `extended2.cfg` 時，您會在相同目錄中找到 `extended2.cfg.default`。

這可讓您輕鬆：
- 查看已自訂的檔案
- 將變更與預設值比較
- 必要時還原預設值

`.default` 檔案會在每次開機時更新，以反映目前的韌體預設值。

## 重要注意事項 {#important-notes}

- 變更 `extended2.cfg` 後，請重新啟動印表機以使變更生效
- 此檔案使用 INI 格式，包含 `[camera]` 和 `[web]` 等區段
- 以 `#` 開頭的行是註解，會被忽略
- 如果 `extended2.cfg` 中有無法解析的行，服務會使用預設設定，直到修正為止
- 內部攝影機一次只能啟用一個攝影機服務
- 一次只能啟用一個網頁介面
- 許多韌體設定選項會更新 `extended2.cfg`，但部分選項也會
  管理 `extended/klipper/` 或 `extended/moonraker/` 中的檔案

## 復原與重設 {#recovery--reset}

### 重設為預設設定 {#reset-to-default-configuration}

若要還原預設延伸設定，請在 Fluidd/Mainsail 的設定分頁中移除或重新命名 `extended` 資料夾，然後重新開機。

### 密碼復原 {#password-recovery}

啟用需要登入／密碼（僅限 Fluidd）後，如果忘記 Moonraker 管理員密碼：

1. 在 USB 隨身碟上建立名為 `extended-recover.txt` 的空白檔案
2. 將 USB 隨身碟插入印表機
3. 重新啟動印表機
4. 延伸設定（包括驗證設定）將會備份並重設
5. 移除 USB 隨身碟
6. 在韌體設定中重新啟用需要登入／密碼（僅限 Fluidd），以產生新的管理員密碼

**重要：** `extended-recover.txt` 方法會重設所有延伸設定，不只是驗證設定。其他設定（攝影機、VPN 等）也會重設為預設值。

### 從設定問題復原 {#recovery-from-configuration-issues}

若無效設定導致 Moonraker 故障（印表機無法連接 WiFi）：

1. 在 USB 隨身碟上建立名為 `extended-recover.txt` 的空白檔案
2. 將 USB 隨身碟插入印表機
3. 重新啟動印表機
4. 延伸設定將備份至 `extended.backup.N` 並重設為預設值
5. 移除 USB 隨身碟（復原檔案會自動刪除）

在 Windows 上啟用「隱藏已知檔案類型的副檔名」時，檔案可能儲存為 `extended-recover.txt.txt`。兩種名稱均可辨識。

印表機必須能刪除 `extended-recover.txt` 和 `full-recover.txt`。如果 USB 隨身碟受到寫入保護，系統會略過復原，因為否則每次開機都會重複執行。

**重要：** `extended-recover.txt` 和 `full-recover.txt` 均會將 `[remote_access]` `ssh` 重設為 `false`。若初始設定無法完成，除非您也在 USB 隨身碟上放置 `enable-ssh.txt`，否則將無法透過 SSH 存取（參閱[透過 USB 重新啟用 SSH](#re-enabling-ssh-via-usb)）。

### 完整復原 {#full-recovery}

如果上述延伸設定重設不足以解決問題，例如持久化的變更或 `/oem/.debug` 旗標使故障狀態在重新開機後持續存在，請使用完整復原。除了重設延伸設定，它也會移除 `/oem/.printer_data` 和 `/oem/.debug`，然後重新開機，使覆蓋層（`S01aoverlayfs`）和印表機資料（`S48setup-lava-env`）在下次開機時從預設值重建。

1. 在 USB 隨身碟上建立名為 `full-recover.txt` 的空白檔案
   （也可辨識 `full-recover.txt.txt`）
2. 將 USB 隨身碟插入印表機
3. 重新啟動印表機
4. 印表機會移除復原檔案、清除持久化和偵錯旗標，
   將延伸設定標記為待重設，然後重新開機
5. 移除 USB 隨身碟

**重要：** 完整復原會重設所有延伸設定（包括將 `[remote_access]` `ssh` 改回 `false`），並清除持久化變更及印表機資料。僅在一般 `extended-recover.txt` 重設無法解決問題時使用。

### 透過 USB 重新啟用 SSH {#re-enabling-ssh-via-usb}

`extended-recover.txt` 和 `full-recover.txt` 都會將 `extended2.cfg` 中的 `[remote_access]` `ssh` 重設為 `false`；若初始設定無法完成，便無法透過 SSH 存取。若要在沒有觸控螢幕或網頁介面的情況下於開機時啟用 SSH：

1. 在 FAT32 USB 隨身碟上建立名為 `enable-ssh.txt` 的空白檔案
   （Windows 隱藏副檔名時也可辨識 `enable-ssh.txt.txt`）
2. 將 USB 隨身碟插入印表機
3. 重新啟動印表機
4. 開機期間，`S49extended-config` 會將 `[remote_access]` `ssh` 設為 `true`，所在檔案為
   `extended2.cfg`，將結果和目前 IPv4 位址寫入 `/mnt/udisk/enable-ssh-log.txt`，且僅在更新成功並讀回 `[remote_access]` `ssh` 為 `true` 時刪除觸發檔案；否則 `enable-ssh.txt` 會留在 USB 隨身碟上，日誌會記錄錯誤並建議使用 `extended-recover.txt`。
5. 印表機會在背景等待 Dropbear 回應和 IPv4 位址分配，最長等待 90 秒。日誌中的 `dropbear` 表示服務是否回應，`ssh_enable` 表示設定是否生效。請等滿 2 分鐘再移除 USB 隨身碟。

您可以在同一個 USB 隨身碟上將 `enable-ssh.txt` 與 `extended-recover.txt`（或 `full-recover.txt`）一起放置，以重設設定並在復原後保持 SSH 啟用。

### 透過 SSH 安裝的自訂擴充功能 {#custom-extensions-installed-via-ssh}

上述復原方法僅重設透過受支援延伸設定所做的變更。透過 SSH 安裝第三方擴充功能或修改（例如 [helixscreen](https://github.com/prestonbrown/helixscreen)）會在該機制之外寫入檔案，因此 `extended-recover.txt` 和 `full-recover.txt` 均不保證能撤銷這些變更。這類變更可能破壞系統，某些情況下還會使復原非常困難。

只有了解風險並知道如何還原印表機時，才應透過 SSH 安裝自訂擴充功能。如果發生問題，請依以下順序嘗試復原：

1. `extended-recover.txt` — 僅重設延伸設定
2. `full-recover.txt` — 也清除持久化變更、印表機資料及偵錯
   旗標，然後重新開機
3. 請重新刷寫原廠韌體或 ForgeU1（參閱[安裝指南](install.md)），
   如果兩種復原方法均無法解決問題

## 相關文件 {#related-documentation}

- [攝影機支援](camera_support.md) - 攝影機功能與 WebRTC 串流
- [Klipper 和 Moonraker 自訂引入](klipper_includes.md) - 新增自訂設定檔
- [Klipper 列印掛鉤](klipper_hooks.md) - 透過掛鉤巨集回應列印生命週期事件
- [資料持久化](data_persistence.md) - 了解持久化儲存
- [VPN 遠端存取](vpn.md) - 透過 Tailscale 安全地遠端存取
- [Panda Breath 腔室加熱器](panda_breath.md) - 將 BIQU Panda Breath 與 Klipper 整合
