---
title: "安裝指南"
---

# 安裝指南 {#installation-guide}

使用 USB 隨身碟在 Snapmaker U1 上安裝 ForgeU1。

> **警告**：安裝自訂韌體不會自動使產品保固失效，但因安裝或使用自訂韌體造成或可歸因於此的任何損壞均不在保固範圍內。使用風險由您自行承擔。詳情請參閱 [Snapmaker 使用條款](https://www.snapmaker.com/terms-of-use)。
>
> 自訂韌體適合具備相應技術知識的使用者。繼續前請確保您了解相關影響。

## 事前準備 {#prerequisites}

- 格式化為 FAT32 的 USB 隨身碟
- 從 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 下載的韌體 `.bin` 檔案

## 安裝步驟 {#installation-steps}

1. **下載韌體**
   - 從 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 取得符合您設定檔的最新 `.bin` 檔案：
     - `U1_extended_<version>_upgrade.bin` 適用於標準安裝
     - `U1_extended-afc_<version>_upgrade.bin` 適用於透過 CAN 使用完整 AFC 硬體（實驗性功能）
     - `U1_extended-multiace_<version>_upgrade.bin` 適用於透過 multiACE 使用 Anycubic ACE（實驗性功能）

2. **準備 USB 隨身碟**
   - 將 USB 隨身碟格式化為 FAT32
   - 將下載的 `.bin` 檔案複製到 USB 隨身碟根目錄

3. **在印表機上安裝**
   - 將 USB 隨身碟插入印表機
   - 在印表機觸控螢幕上依序前往：`Settings` > `About` > `Firmware Version` > `Local Update`
   - 選擇 USB 隨身碟上的 `.bin` 檔案
   - 確認安裝
   - 等待更新完成（印表機將重新開機）

## 安裝後 {#post-installation}

安裝完成後，印表機將自動重新開機。

**後續步驟：**
- [SSH 存取](ssh_access.md) - 透過 SSH 存取印表機
- [韌體設定](firmware_config.md) - 在 U1 Studio 或 `extended2.cfg` 中自訂 ForgeU1
- [分離式模組化更新](modular_updates.md) - 首次刷寫基礎 `.bin` 後套用較小的延伸層更新
- [攝影機支援](camera_support.md) - 設定 WebRTC 攝影機串流
- [遠端螢幕](remote_screen.md) - 啟用遠端螢幕存取和僅檢視模式
- [NFC 標籤與 Spoolman 設定指南](nfc_spoolman_setup.md) - 為料捲加上標籤並在 Spoolman 中追蹤
- [配套外掛與工具](plugins.md) - 設定 `u1control`、`spooler` 和其他配套工具

## 更新現有安裝 {#updating-existing-installations}

ForgeU1 建置版本會將 `https://github.com/bloodf/ForgeU1` 嵌入 `/etc/FIRMWARE_SOURCE_URL`，並封鎖上游 Snapmaker 和 `paxx12` OTA 更新檢查。先前使用舊版 `bloodf/SnapmakerU1-Extended-Firmware` URL 刷寫的印表機也可以下載 `bloodf/ForgeU1` 發行資產。從韌體設定更新：

1. 開啟 `http://<printer-ip>/firmware-config/`，前往**概覽**或**更新與備份**。
2. 按一下**檢查模組化更新**，取得相同基礎作業系統約 8–15 MB 的延伸層更新；或按一下**檢查韌體升級**，取得完整 `.bin` 映像（預設使用 `auto`：發行版建置為 `stable`，滾動建置為 `rolling`）。
3. 若列出符合您建置設定檔的更新，請按一下**安裝模組化延伸層**或**安裝韌體升級**。更新程式會在刷寫前驗證儲存庫前綴、檔案大小和 SHA256。

仍可使用 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 中相符的 `.bin` 執行 USB 本機更新。

## 還原原廠韌體 {#reverting-to-stock-firmware}

若需要還原原始 Snapmaker 韌體：

1. 從 [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes) 下載官方 `.bin` 檔案
2. 依照上述相同的安裝步驟操作

## 刷寫復原 {#flash-recovery}

如果上述所有復原選項均無效，且印表機因錯誤而無法運作（例如卡在印表機設定畫面，如 [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028) 所述），可依照 [U1 刷寫復原](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery)程序，直接將韌體刷寫到印表機主機板。僅在嘗試所有其他可能的解決方案，包括與 Snapmaker 客服團隊合作後，才應執行此操作。

**注意**：刷寫復原有較高的印表機損壞風險，可能是主機板實體損壞或操作過程不當造成。直接將 `.bin` 刷寫至主機板的使用者，所執行的操作不在 Snapmaker 文件化的程序和疑難排解指南範圍內。使用風險由您自行承擔。

## 疑難排解 {#troubleshooting}

- **更新失敗**：確認 USB 隨身碟已格式化為 FAT32
- **找不到檔案**：確認 `.bin` 檔案位於 USB 隨身碟根目錄
- **印表機無法啟動**：嘗試還原原廠韌體
- **Klipper 無法啟動**：在 `http://IP/firmware-config` 開啟韌體設定，前往**操作** / **復原**，選擇**將延伸設定重設為預設值**。這會重設延伸設定並重新啟動印表機。
- **無法登入網頁介面或卡在設定畫面**：在 FAT32 USB 隨身碟上放置空白觸發檔案，然後重新啟動印表機（請參閱[韌體設定](firmware_config.md)中的[復原與重設](firmware_config.md#recovery--reset)）：
  - `extended-recover.txt` — 將延伸設定重設為預設值
  - `full-recover.txt` — 在 `extended-recover.txt` 不足以解決問題時，也會清除 `/oem/.printer_data` 和 `/oem/.debug` 並重新開機
  - `enable-ssh.txt` — 開機時重新啟用 `[remote_access]` `ssh`（可與 `extended-recover.txt` 或 `full-recover.txt` 併用）
- **網頁介面或 Wi-Fi 連線問題**：在觸控螢幕的原廠印表機 Wi-Fi 設定中啟用**啟用最高相容性**，然後重新連線
- 若需要其他協助，請在 [ForgeU1 GitHub 儲存庫](https://github.com/bloodf/ForgeU1/issues)開啟問題
