---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing 可在可信任裝置間共用 G-code 等檔案。此功能為實驗性功能，預設關閉，需要 ForgeU1 v1.1.0 Base 韌體。啟用時，ForgeU1 會下載固定版本的穩定 Linux arm64 版本。

## 設定 Syncthing {#set-up-syncthing}

1. 在 [Firmware Config](firmware_config.md) 啟用 Web Authentication，並登入 Fluidd 或 Mainsail。請使用可信任的網路。
2. 印表機閒置時，在 Firmware Config 開啟 **Integrations** 並啟用 **Syncthing**。下載需要網際網路連線。
3. 開啟 **Syncthing** 連結，或在相同印表機位址造訪 `/syncthing/`。立即在 **Actions → Settings → GUI** 設定圖形介面使用者名稱與密碼。Syncthing 啟動時沒有自己的圖形介面登入資料。Web Authentication 關閉時，Moonraker 信任的用戶端可在您設定密碼前存取圖形介面。
4. 使用裝置 ID 新增每個裝置，並選擇專用資料夾共用。請將印表機設定、登入資料及進行中列印所需的檔案保留在共用資料夾之外。只與信任的裝置配對。

圖形介面監聽 `127.0.0.1:8384`。Fluidd 和 Mainsail 代理 `/syncthing/` 並檢查 Moonraker 授權。啟用 Web Authentication 時，瀏覽器除了需要您設定的 Syncthing 圖形介面登入資料，還需要有效的 Moonraker 登入。Firmware Config 中的服務變更受 **Protect Active Prints** 控制。

## 資源使用與復原 {#resource-use-and-recovery}

Syncthing 在印表機上以 `lava` 執行，使用單一 CPU 親和性、`nice 10` 及 `192 MiB` cgroup 記憶體限制。ForgeU1 管理升級。大型掃描與傳輸仍會使用 CPU、儲存空間及網路頻寬。

狀態儲存在 `/oem/printer_data/syncthing/`，包括裝置金鑰、設定、資料庫及日誌。停用 Syncthing 會移除下載的程式，但保留狀態與共用檔案。若 Syncthing 已啟用但開機時程式不存在，ForgeU1 會嘗試在背景還原。請檢查 `/run/syncthing-download.log` 中的下載錯誤。

兩種 USB 復原觸發方式都會讓 Syncthing 恢復預設的停用狀態。`extended-recover.txt` 也會保留 Syncthing 狀態與共用檔案。使用 `full-recover.txt` 前請先備份資料。

## 版本安全性 {#release-security}

ForgeU1 目前固定使用 `2.2.0`。[Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) 追蹤的檔案系統沙箱修正尚未納入此版本。ForgeU1 使用穩定版本。在修正納入穩定版本前，請將同步限制於專用資料夾及可信任裝置。
