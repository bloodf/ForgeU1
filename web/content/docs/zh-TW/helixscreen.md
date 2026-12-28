---
title: "HelixScreen 觸控螢幕圖形介面（實驗性）"
---

# HelixScreen 觸控螢幕圖形介面（實驗性） {#helixscreen-touchscreen-gui-experimental}

使用第三方 Klipper 觸控螢幕介面 [HelixScreen](https://github.com/prestonbrown/helixscreen) 取代原廠 Snapmaker 觸控介面。

> **注意**：使用者選擇 HelixScreen 時才會依需求下載。詳情請參閱
> [第三方整合設計](design/third_party.md)，了解
> 外部元件的管理方式。

> **警告**：此功能為實驗性功能，會完全取代原廠介面。
> 選用 HelixScreen 期間，HelixScreen 未提供的 Snapmaker 螢幕功能
> 將無法使用。只需變更一項設定即可切回原廠介面。

## 選項 {#options}

- **snapmaker** - 原廠 Snapmaker 觸控介面（預設）
- **helixscreen** - HelixScreen

## 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的 Snapmaker Components 區段，在 Touchscreen GUI 下選擇 HelixScreen。系統會下載並安裝 HelixScreen（約 46 MB，存入 `/oem/apps/helixscreen`），然後重新啟動印表機以套用設定；圖形介面只會在 `lmd` 啟動時切換。

再次選擇 Snapmaker 會移除 `/oem/apps/helixscreen` 並重新啟動，因此切回 HelixScreen 時會再次下載。

## 手動設定（進階） {#manual-setup-advanced}

需要透過 [SSH](ssh_access.md) 存取印表機。

**步驟 1：** 下載 HelixScreen（需要網際網路連線）：

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**步驟 2：** 編輯 `extended/extended2.cfg`，設定 `gui`：

```ini
[components]
gui: helixscreen
```

**步驟 3：** 重新啟動。

## 運作方式 {#how-it-works}

原廠介面是 `/usr/bin/gui`，由 `/usr/bin/lmd` 從編譯進二進位檔的路徑啟動子程序並監督，沒有可重新導向的 init 指令碼或啟動程式。因此 `/etc/hooks/lmd.d/30-helixscreen.sh` 掛鉤會在 `lmd` 啟動前，將 `helix-screen` 二進位檔繫結掛載到 `/usr/bin/gui`，讓 `lmd` 如同處理原廠介面一樣執行並監督 HelixScreen。原廠二進位檔不會啟動，也就不會取得 DRM master，顯示畫面因而能順利交接。

每次啟動 `lmd` 都會套用繫結掛載，且只存在記憶體中。因此選擇 `snapmaker`（或未設定時重新啟動）即可恢復原廠行為，無須還原磁碟上的變更。

[遠端螢幕](remote_screen.md)仍可運作：HelixScreen 透過 DRM 繪製，從不寫入 `fb-http` 擷取快照的影格緩衝區，因此會要求它將每個繪製的影格鏡像到 `/dev/fb0`。

## 設定 {#settings}

HelixScreen 會將設定、主題與線軸指派寫入 `printer_data/config/extended/helixscreen/`，因此重新啟動或升級韌體後仍會保留。預設情況下，這些資料會存放在其安裝目錄中，而每次下載新版本時該目錄都會被取代。

`extended-recover` 會將此目錄移至一旁，而 `full-recover` 會連同其他延伸設定一起移除；請參閱[資料持續保存](data_persistence.md)。

## AI 瑕疵偵測 {#ai-defect-detection}

選擇 `gui: helixscreen` 時，內建 AI 瑕疵偵測（`defect_detection.py` 與 `lmd` 相機後端）仍會運作。由於 HelixScreen 沒有提供原廠 AI 設定選單，請在 Firmware Config（**AI Defect Detection**）或透過 `/server/ai_detection/status` 與 `/server/ai_detection/config` 切換偵測總開關、義大利麵條偵測、列印板檢查與噴嘴結塊偵測（請參閱 [U1 Extended API 與合約](u1_apis.md)）。

## 已知限制 {#known-limitations}

- **相機不得設為 Disabled。** 在該情況下，`lmd` 完全不會啟動，
  而它負責啟動圖形介面；原廠介面也有此限制。
