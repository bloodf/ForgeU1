---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![最新發行版](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![預先發行版](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) 是適用於 Snapmaker U1 四工具頭 3D 印表機的開源模組化自訂韌體，以原廠 `2.2.0.262` 為基礎。文件發布於 [forgeu1.vercel.app](https://forgeu1.vercel.app)。

ForgeU1 是 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) 的分支，採用 `GPL-3.0-or-later` 授權。ForgeU1 獨立運作，與 Snapmaker 無關。

![ForgeU1 韌體設定工作室](screenshots/firmware-config.png)

> **警告**：安裝自訂韌體不會自動使產品保固失效，但因安裝或使用自訂韌體造成或可歸因於此的任何損壞均不在保固範圍內。使用風險由您自行承擔。詳情請參閱 [Snapmaker 使用條款](https://www.snapmaker.com/terms-of-use)。
>
> 自訂韌體適合具備相應技術知識的使用者。繼續前請確保您了解相關影響。

## 入門 {#getting-started}

### 安裝 {#installation}

從 [ForgeU1 發行版](https://github.com/bloodf/ForgeU1/releases)下載韌體。請閱讀[版本資訊](https://github.com/bloodf/ForgeU1/releases/latest)並依照[安裝指南](install.md)操作。

在[韌體設定](firmware_config.md)中開啟**說明與文件**，即可離線閱讀英文指南。網站、韌體設定和線材管理員支援 15 種語言。

### 配套外掛 {#companion-plugins}

將 ForgeU1 與 [U1 Control (`u1control`)](https://github.com/bloodf/u1control)、[Spooler](https://github.com/bloodf/spooler)、[Orca Print Calculator](https://github.com/bloodf/orca_print_calculator)、[Embedder](https://github.com/bloodf/embedder)、[Orca Organizer](https://github.com/bloodf/orca_organizer)、[Spoolancer](https://github.com/bloodf/spoolancer) 和 [PeekForge](https://github.com/bloodf/peekforge) 搭配使用。請參閱[配套外掛與工具](plugins.md)。

### 從原始碼建置 {#building-from-source}

Docker 操作說明請參閱[建置指南](development.md)。供 Vercel 使用的 Next.js 文件網站使用 `web/`。

## 社群 {#community}

加入 [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) 並造訪 **#u1-printer** 頻道，與其他 ForgeU1 使用者交流、分享經驗並取得協助。

## 功能 {#features}

**網頁、API 與設定：**

- [韌體設定](firmware_config.md) - 透過 U1 Studio 網頁介面、離線文件或 `extended2.cfg` 自訂 ForgeU1
- [ForgeU1 API 與契約](u1_apis.md) - 功能交握、RFID／攝影機／健康狀態／AI API、列印排程、熱浸、安靜模式與事前檢查
- [分離式模組化更新](modular_updates.md) - 更新延伸層（約 8–15 MB）和獨立應用程式，無需重新刷寫基礎 `.bin`
- [Fluidd 或 Mainsail](firmware_config.md#web)（可選）- 選擇偏好的網頁介面，並使用 Snapmaker U1 Studio 主題
- [韌體升級通道](firmware_upgrade.md) - 直接從 ForgeU1 GitHub Releases 更新，並以 SHA-256 驗證
- [印表機主機名稱](hostname.md) - 根據印表機名稱或自訂值設定 DHCP 和本機 DNS 主機名稱
- [配套外掛與工具](plugins.md) - 適用於 ForgeU1 的 OrcaSlicer 外掛及配套硬體／桌面工具

**攝影機與媒體：**

- [攝影機支援](camera_support.md) - 硬體加速攝影機系統，支援內部和 USB 攝影機的 WebRTC 串流
- [遠端螢幕](remote_screen.md) - 遠端檢視及控制印表機螢幕，可選擇僅檢視模式
- [HelixScreen 觸控螢幕介面](helixscreen.md) - 以第三方 HelixScreen Klipper 介面取代原廠觸控螢幕介面
- [觸控螢幕翻譯](touchscreen_translations.md) - 選擇波蘭文、義大利文或葡萄牙文，或上傳自訂翻譯
- [HTTPS](https.md) - 設定伺服器憑證及選用的用戶端驗證
- [Syncthing](syncthing.md) - 與可信任裝置同步所選資料夾
- [詢問 AI](assistant.md) - 使用選用的瀏覽器模型檢查印表機狀態及尋找本機指南
- 縮時攝影支援 - 錄製列印縮時影片並自動清理
- [縮時影片復原工具](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - 復原無法播放的縮時影片

**Klipper 自訂：**

- [Klipper 和 Moonraker 自訂引入](klipper_includes.md) - 透過 Fluidd/Mainsail 新增自訂設定檔
- [Klipper 列印掛鉤](klipper_hooks.md) - 回應 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT`，無需修改原廠巨集
- [歪斜校正](skew_correction.md) - 使用 Klipper 的 `skew_correction` 和列印掛鉤校正不方正的 XY 框架
- [Klipper 微調](tweaks.md) - 實驗性的 [TMC 驅動器最佳化](tweaks.md#tmc-autotune)、[降低電流](tweaks.md#tmc-reduced-current)、[加熱床選擇](tweaks.md#heated-bed-type)和[自適應網格物件處理](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite 模擬層](afc-lite.md) - 適用於 Fluidd/Mainsail 的實驗性 AFC 介面相容層
- [透過 multiACE 使用 Anycubic ACE](multiace.md) - `extended-multiace` 發行設定檔中的實驗性 Anycubic ACE 支援
- [Panda Breath 腔室加熱器](panda_breath.md) - 透過 Klipper `heater_generic` 整合 BIQU Panda Breath 300 W 腔室加熱器與空氣濾清器
- [耗材送料器](filament_feeders.md) - 選擇送料器配置，包括為 [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) 延長耗材預載入長度，無需手動編輯 `filament_feed.py` 或 `printer.cfg`
- [故障工具頭旁路](faulty_toolhead.md) - 暫時旁路一個故障的工具頭熱敏電阻，以便繼續使用其他工具頭
- [列印中切換工具頭](switch_print_extruder.md) - 使用 `SWITCH_PRINT_EXTRUDER` 手動將進行中的列印轉到另一個工具頭
- [備用工具頭](backup_toolhead.md) - 料盤卡住或用完時，使用另一個工具頭繼續列印
- [RFID 耗材標籤支援](design/rfid.md) - 支援 [OpenSpool 格式](design/openspool.md)的 NTAG213/215/216
- [替代耗材偵測](design/rfid.md#enabling-openrfid) - 替代偵測實作，擴充支援 Bambu、Creality、Anycubic 等品牌的料捲／標籤
- [Spoolman 整合](spoolman.md) - 透過 Spoolman 自動同步耗材中繼資料並追蹤料捲，依 ID 或 RFID 卡片 UID 辨識料捲，並提供[社群配套應用程式](spoolman.md#apps)以標記及連結料捲
- [NFC 標籤與 Spoolman 設定指南](nfc_spoolman_setup.md) - 逐步說明如何標記料捲並在 Spoolman 中追蹤

**監控與通知：**

- [監控](monitoring.md) - 與 Prometheus、Home Assistant、DataDog 及其他監控系統整合
- [推播通知](notifications.md) - 透過 [ntfy](https://ntfy.sh)、Gotify、[Pushover](https://pushover.net)、Telegram、Discord、電子郵件或 webhook 傳送附有攝影機快照和錯誤碼的列印、進度及錯誤通知；在韌體設定中配置
- Moonraker Apprise 通知 - 將列印通知傳送至 Discord、Telegram、Slack 和 90 多項服務（[自訂通知程式](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file)）

**遠端存取：**

- [VPN 遠端存取](vpn.md) - 透過 Tailscale 安全地遠端存取
- [雲端遠端存取](cloud.md) - 適用於 3D 印表機的雲端遠端存取服務

## 支援 {#support}

在 GitHub 回報 [ForgeU1 問題](https://github.com/bloodf/ForgeU1/issues)。發行版貢獻者請參閱 [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md)。
