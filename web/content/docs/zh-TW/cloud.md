---
title: "雲端遠端存取（實驗性）"
---

# 雲端遠端存取（實驗性） {#cloud-remote-access-experimental}


使用雲端遠端存取服務供應商，從遠端控制印表機。

> **注意**：使用者啟用雲端供應商時才會依需求下載。外部元件的管理方式請參閱[第三方整合設計](design/third_party.md)。

> **警告**：此功能為實驗性功能。雲端服務會耗用額外的 CPU 與記憶體資源，可能影響列印期間的品質或可靠性。建議密切監控系統效能。

## 支援的供應商 {#supported-providers}

- **none** - 停用雲端存取（預設）
- **octoeverywhere** - 透過 [OctoEverywhere.com](https://octoeverywhere.com) 遠端存取

## OctoEverywhere {#octoeverywhere}

- 從任何地方遠端存取印表機
- AI 列印失敗偵測與通知
- 網路攝影機串流與縮時攝影
- 不需要連接埠轉送或 VPN 設定

### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的 Remote Access 區段，在 Cloud Provider 下選擇 OctoEverywhere。系統會自動下載並安裝 OctoEverywhere 外掛，並顯示帳號連結指示。

### 手動設定（進階） {#manual-setup-advanced}

**步驟 1：** 下載 OctoEverywhere（需要網際網路連線）：
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**步驟 2：** 編輯 `extended/extended2.cfg`，設定 `cloud`：
```ini
[remote_access]
cloud: octoeverywhere
```

**步驟 3：** 啟動雲端服務：
```bash
/etc/init.d/S99cloud restart
```

**步驟 4：** 從 Mainsail 或 Fluidd 下載 `octoeverywhere.log`，找出帳號連結網址。用瀏覽器開啟該網址，將印表機連結至 OctoEverywhere.com 帳號。

**需要協助？** 請造訪 [OctoEverywhere 的 Snapmaker U1 支援頁面](https://octoeverywhere.com/s/snapmaker-u1)。
