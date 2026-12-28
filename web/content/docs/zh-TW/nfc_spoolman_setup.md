---
title: "NFC 標籤與 Spoolman 設定指南"
---

# NFC 標籤與 Spoolman 設定指南 {#nfc-tags--spoolman-setup-guide}

<sub>作者：[ni4223](https://github.com/ni4223)</sub>

在線材捲盤上貼上 NFC 標籤，印表機載入時便會辨識並自動填入品牌、材料和顏色，同時 [Spoolman](https://github.com/Donkie/Spoolman) 會追蹤剩餘線材。

**只想讓印表機辨識線材捲盤？** 您不需要 Spoolman。完成第 1 節，接著在第 3 節將線材偵測設為 OpenRFID，並保持 Spoolman 整合停用。然後直接前往[第 5 節](#5-writing-tags-without-spoolman)。

## 目錄 {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. 啟用 Spoolman 和線材偵測](#3-enable-spoolman-and-filament-detection)
- [4. 使用應用程式寫入標籤](#4-writing-tags-with-the-app)
- [5. 不使用 Spoolman 寫入標籤](#5-writing-tags-without-spoolman)
- [6. 線材管理員](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

從 [ForgeU1 發行版本頁面](https://github.com/bloodf/ForgeU1/releases)取得韌體。開啟 **Assets**，下載以 `_upgrade.bin` 結尾、大小約 260 MB 的檔案。忽略原始碼檔案。

OrcaSlicer 與 RFID 設定檔及 Spoolman 的整合資訊，請參閱[搭配使用的外掛與工具](plugins.md)（`u1control`、`spooler`、`spoolancer`）。

***本指南需要 ForgeU1（或上游 v1.6.0 以上版本）。***

![GitHub 發行版本資產](screenshots/github-releases.png)

### 安裝韌體 {#installing-the-firmware}

請參閱[安裝指南](install.md)。

在印表機旁時，請啟用進階模式。此模式預設停用，稍後需要用它開啟設定頁面。在觸控螢幕上前往**設定**並開啟**維護**：

![設定畫面，標示維護選項](screenshots/advanced-mode-1-maintenance.png)

接著開啟**進階模式**，並重新啟動印表機：

![維護畫面，標示進階模式](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

如果只想讓印表機辨識捲盤，可略過此節；請參閱頂端說明。

Spoolman 是您的線材資料庫。它不是韌體的一部分，您需要自行執行。筆者使用 Raspberry Pi，但 NAS、舊筆電、迷你電腦或桌上型電腦都可以。唯一實際要求是列印時必須開機，否則印表機無法查詢。

繼續之前，請先依照 [Spoolman 安裝指南](https://github.com/Donkie/Spoolman/wiki/Installation)完成設定。完成後會有位於 `http://<server-ip>:7912` 的網頁。完成後再回到本指南。

印表機透過網路與它通訊，因此印表機必須能連線，而不只是筆電可以連線。也請為該機器設定固定 IP，或在路由器上保留位址；否則位址變更後，印表機會在沒有提示的情況下找不到捲盤。

## 3. 啟用 Spoolman 和線材偵測 {#3-enable-spoolman-and-filament-detection}

在瀏覽器中開啟 `http://<printer-ip>/firmware-config/`。印表機 IP 可在觸控螢幕的網路設定中找到，格式類似 `192.168.1.50`。如果頁面無法載入，表示尚未啟用進階模式，請返回第 1 節。

![尋找印表機 IP 位址](screenshots/printer-ip.png)

在 Firmware-config 中前往**設定** > **整合**。

![韌體設定](screenshots/snapmaker-components.png)

**線材偵測。** 設為 **OpenRFID**。它支援比原廠讀取器多得多的標籤格式，包括 Bambu、Elegoo、Creality 等廠商的原廠標籤。詳情請參閱 [RFID 格式與讀取器設計](design/rfid.md)。

**透過 Fluidd/Mainsail 使用 AFC Lite。** 設為**啟用**。這會在 Fluidd 或 Mainsail 中顯示四個料道，指出各處載入的捲盤。請參閱 [AFC-Lite](afc-lite.md)。

**Spoolman 整合。** 設為**啟用**，並輸入第 2 節的 Spoolman 位址，包括 `http://` 和連接埠：

```
http://192.168.1.100:7912
```

印表機儲存前會檢查是否能連線至 Spoolman，因此若出現錯誤，表示位址錯誤或 Spoolman 未執行。成功後，Klipper 和 Moonraker 會自行重新啟動，數秒後恢復。無須重新開機。

## 4. 使用應用程式寫入標籤 {#4-writing-tags-with-the-app}

購買 **NTAG215** 或 **NTAG216** 標籤。

***U1 隨附的 SnapSpeed 捲盤已有 Snapmaker 標籤，因此可在購買的標籤送達前測試讀取與對應流程。***

以下步驟使用筆者的應用程式 [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app)。

其他社群應用程式也有類似功能，列於[社群應用程式頁面](spoolman.md#apps)。

### 將應用程式連接至 Spoolman {#point-the-app-at-spoolman}

開啟**設定**，貼上 Spoolman 位址，然後按**儲存**。

### 為新捲盤寫入標籤 {#tag-a-new-spool}

1. 填寫**品牌**、**材料**和**顏色**。
2. 將空白標籤貼近手機。

系統會一次完成 Spoolman 捲盤建立及標籤寫入。

### 為 Spoolman 中既有捲盤寫入標籤 {#tag-a-spool-thats-already-in-spoolman}

1. 開啟捲盤選擇器並在搜尋框輸入。材料、品牌和顏色
   都可以搜尋。
2. 選擇捲盤，然後將標籤貼近手機。

| 設定 | 新捲盤 | 搜尋 |
|---|---|---|
| ![SpoolPainter 設定，Spoolman URL](screenshots/spoolpainter-settings.png) | ![SpoolPainter 主畫面](screenshots/spoolpainter-main.png) | ![搜尋捲盤選擇器](screenshots/spoolpainter-search.png) |

### 在兩側各貼一個標籤 {#put-a-tag-on-each-side}

讀取器位於印表機外殼內，標籤必須朝向讀取器才能讀取。第一次寫入後，應用程式會提供配對另一個標籤的選項。

*標籤可以重複使用，無須事先解除對應。如果標籤已屬於其他捲盤，應用程式會在寫入時詢問，並為您轉移。*

### 廠商標籤 {#vendor-tags}

系統會讀取 Bambu、Snapmaker、QIDI、Anycubic、Elegoo 和 Creality 標籤並自動填寫表單。這些標籤透過 UID 配對，不會寫入晶片。

Bambu 和 Creality 各需先在**設定**中執行一次設定。

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. 不使用 Spoolman 寫入標籤 {#5-writing-tags-without-spoolman}

不需要 Spoolman 也能辨識捲盤。在**設定**中將 Spoolman 位址留空，捲盤和線材選擇器就會消失，只留下線材欄位。

填寫欄位，按**寫入 NFC**，再將標籤貼近手機。印表機會直接從標籤讀取線材資訊。這樣無法使用 Spoolman 的庫存與剩餘重量追蹤功能。

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. 耗材管理員 {#6-filament-manager}

開啟 `http://<printer-ip>/filament/` 查看印表機認定的已載入線材。每個擠出機都有一張卡片，顯示讀取到的品牌、材料和顏色，以及標示資料來源的徽章：標籤本身、Spoolman 或手動輸入。

![線材管理員](screenshots/filament-manager.png)

**讀取捲盤標籤**會重新讀取全部四個通道，適合更換捲盤後檢查標籤是否生效。若已連接 Spoolman，每張卡片還會有 **⊕ 捲盤**按鈕，可手動選擇。
