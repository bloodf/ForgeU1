---
title: "VPN 遠端存取（實驗性）"
---

# VPN 遠端存取（實驗性） {#vpn-remote-access-experimental}

使用 VPN 供應商遠端控制印表機。

> **注意**：使用者啟用 VPN 供應商時才會依需求下載。外部元件的管理方式請參閱[第三方整合設計](design/third_party.md)。

> **警告**：此功能為實驗性功能。VPN 服務會耗用額外的 CPU 與記憶體資源，可能影響列印期間的品質或可靠性。建議列印時停用 VPN 或密切監控系統效能。

## 支援的供應商 {#supported-providers}

- **none** - 停用 VPN（預設）
- **tailscale** - 在您的 [Tailnet](https://tailscale.com) 中存取印表機

## Tailscale {#tailscale}

- 從任何地方完整存取印表機
- 不需要連接埠轉送

### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的 Remote Access 區段，在 VPN Provider 下選擇 Tailscale。系統會自動下載並安裝 Tailscale。

### 手動設定（進階） {#manual-setup-advanced}

設定 Tailscale 需要透過 [SSH](ssh_access.md) 存取印表機。

**步驟 1：** 下載 Tailscale（需要網際網路連線）：
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**步驟 2：** 編輯 `extended/extended2.cfg`，設定 `vpn`：
```ini
[remote_access]
vpn: tailscale
```

**步驟 3：** 啟動 VPN 服務：
```bash
/etc/init.d/S99vpn restart
```

**步驟 4：** 使用 [tailscale up 指令](https://tailscale.com/kb/1241/tailscale-up)登入您的 tailnet：
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

注意：您可以使用 `tailscale up --ssh` 啟用 [tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh)，不必使用密碼與金鑰。

### 選用：啟用 SSL 憑證 {#optional-enable-ssl-certificates}

Tailscale 可透過 [Tailscale Serve](https://tailscale.com/kb/1312/serve) 為印表機產生 Let's Encrypt SSL 憑證：

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

以安全連線瀏覽：`https://lava.${YOUR_TAILNET}.ts.net/`

注意：第一次載入時，產生憑證需要一分鐘。

注意：進階使用者可以啟用 [Funnel](https://tailscale.com/kb/1223/funnel)，將 Fluidd/Mainsail 公開至網際網路。只有完全了解如何維護安全性時才應這樣做。
