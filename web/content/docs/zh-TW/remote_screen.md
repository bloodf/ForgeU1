---
title: "遠端螢幕存取"
---

# 遠端螢幕存取 {#remote-screen-access}


從任何網頁瀏覽器遠端檢視並控制印表機觸控螢幕。

## 功能 {#features}

- 完整螢幕鏡像，支援觸控控制
- 支援桌上型電腦、平板與手機瀏覽器
- 沿用 Fluidd/Mainsail 的驗證機制
- 支援漸進式網頁應用程式（PWA）

## 存取 {#access}

啟用後：`http://<printer-ip>/screen/`

## 啟用遠端螢幕 {#enabling-remote-screen}

遠端螢幕預設為停用。

### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的 Web 區段，啟用 Remote Screen Access。

### 手動設定（進階） {#manual-setup-advanced}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg`，將 remote_screen 設為 true：
```ini
[web]
remote_screen: true
```

**步驟 2：** 編輯 `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg`，將 enabled 設為 true：
```ini
[webcam gui]
enabled: true
```

**步驟 3：** 重新啟動印表機以套用變更。

**透過 Fluidd/Mainsail 編輯：**
1. 在印表機設定中啟用 **Advanced Mode**
2. 開啟 Fluidd/Mainsail 的 Configuration 分頁
3. 編輯設定檔
4. 儲存並重新啟動

**透過 SSH 編輯：**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## 疑難排解 {#troubleshooting}

**無法存取遠端螢幕：**
- 確認兩個設定檔都已啟用遠端螢幕
- 啟用後重新啟動印表機
- 確認 Fluidd/Mainsail 網頁介面正常運作

**螢幕看似凍結：**
- 重新整理瀏覽器頁面
- 確認印表機實體螢幕是否有回應
- 重新啟動服務：先執行 `ssh lava@<printer-ip>`，再執行 `sudo /etc/init.d/S99fb-http restart`

## 僅檢視模式 {#view-only-mode}

在 [firmware-config](firmware_config.md) 的 **Web** 下切換 **Remote Screen Mode**，可在 `Control (Touch Enabled)` 和 `View Only (Touch Blocked)` 之間切換。設定會保存在 `extended2.cfg` 的 `[web] remote_screen_view_only` 中，並控制 `/run/remote-screen-view-only`：

- `GET /screen/mode` 會回傳 `{"view_only":true}` 或 `{"view_only":false}`（須經驗證）。
- 在僅檢視模式下，`/screen/touch` 會回傳 `403`，而 `/screen/snapshot` 與 `/screen/stream` 仍會提供畫面。

## 技術細節 {#technical-details}

遠端螢幕使用輕量級 Python HTTP 伺服器（`fb-http.py`）擷取影格緩衝區快照並處理觸控輸入，透過 nginx 提供服務。實作詳情請參閱 [overlay README](../overlays/firmware-extended/61-app-remote-screen/README.md)。
