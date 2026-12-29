---
title: "SSH 存取"
---

# SSH 存取 {#ssh-access}

從 v1.2.0 開始，印表機介面原生支援 SSH 存取。

依序前往 `Settings` > `Maintenance` > `Root Access` > 同意（向下捲動以接受）> `Open`。

從印表機網頁介面切換 SSH：

1. 在瀏覽器中開啟 `http://<printer-ip>/firmware-config/`。
2. 向下捲動至 SSH 存取區段，選擇其中一項：
   - `Enabled` - 密碼和公開金鑰登入
   - `Enabled (Public key only)` - 僅限公開金鑰登入，停用密碼登入
   - `Disabled`

## 透過 USB 啟用 SSH {#enabling-ssh-via-usb}

若初始設定無法完成，或無法使用觸控螢幕或網頁介面，例如使用 `extended-recover.txt` 或 `full-recover.txt` 之後（兩者均會將 `[remote_access]` `ssh` 重設為 `false`），可使用 FAT32 USB 隨身碟在開機時啟用 SSH：

1. 在 FAT32 USB 隨身碟上建立名為 `enable-ssh.txt` 的空白檔案
   （Windows 隱藏副檔名時也可辨識 `enable-ssh.txt.txt`）。
2. 將 USB 隨身碟插入印表機並重新啟動。
3. 開機期間，`S49extended-config` 會將 `[remote_access]` `ssh` 設為 `true`，所在檔案為
   `extended2.cfg` 僅在讀回 `[remote_access]` `ssh` 為 `true` 時刪除觸發檔案，將診斷日誌寫入 USB 隨身碟的 `enable-ssh-log.txt`（UTC 時間戳記、SSH 啟用結果，以及 `eth0` 和 `wlan0` 上的 IPv4 位址），然後同步隨身碟。若無法解析 `extended2.cfg` 或讀回的 `ssh` 不是 `true`，`enable-ssh.txt` 會留在 USB 隨身碟上，`enable-ssh-log.txt` 會記錄錯誤並建議使用 `extended-recover.txt`。
4. 印表機會在背景等待 Dropbear 回應和 IPv4 位址分配，最長等待 90 秒。日誌中的 `dropbear` 表示服務是否回應，`ssh_enable` 表示設定是否生效。請等滿 2 分鐘再移除 USB 隨身碟。
5. 移除 USB 隨身碟；如需確認結果，請檢查 `enable-ssh-log.txt`，或查詢
   印表機 IP 位址。

`enable-ssh.txt` 一律將 `ssh` 設為 `true`。若 `ssh` 原為 `pubkey_only`，觸發檔會覆寫此設定，密碼登入會再次運作，直到您在網頁介面中重新設為 `Enabled (Public key only)`。

您可以在同一個 USB 隨身碟上將 `enable-ssh.txt` 與 `extended-recover.txt` 一起放置，以重設設定而不失去 SSH 存取。詳情請參閱[透過 USB 重新啟用 SSH](firmware_config.md#re-enabling-ssh-via-usb)。

## 登入憑證 {#credentials}

- 使用者：`root` / 密碼：`snapmaker`
- 使用者：`lava` / 密碼：`snapmaker`

使用 `Enabled (Public key only)` 時不接受這些密碼；請改用金鑰登入。

## 設定公開金鑰登入 {#setting-up-public-key-login}

上傳公開金鑰需要密碼登入，因此請在切換至 `Enabled (Public key only)` 前完成：

1. 在網頁介面中將 SSH 設為 `Enabled`。
2. 使用上述密碼，將公開金鑰複製到印表機上各個需要的使用者帳戶：

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` 會將金鑰附加至印表機上的 `~/.ssh/authorized_keys`，該檔案會連結至持久儲存空間上的檔案（參閱[授權金鑰](#authorized-keys)）。
3. 使用金鑰登入以確認可用：

   ```bash
   ssh root@<printer-ip>
   ```

4. 在網頁介面中將 SSH 設為 `Enabled (Public key only)`。

若在上傳金鑰前切換至 `Enabled (Public key only)`，將無法再透過 SSH 登入。請使用網頁介面將 SSH 設回 `Enabled` 並上傳金鑰。

## 連線 {#connecting}

```bash
ssh root@<printer-ip>
```

將 `<printer-ip>` 替換為印表機的 IP 位址。

## 授權金鑰 {#authorized-keys}

每位使用者的公開金鑰儲存於各自獨立的目錄：

- `root`：`/oem/dropbear/authorized_keys_root`
- `lava`：`/oem/printer_data/dropbear/authorized_keys_lava`

只有 `root` 可以開啟 `/oem/dropbear/`。原廠韌體會在每次開機時將 `/oem/printer_data/` 中的所有內容交給 `lava`，因此 `root` 的金鑰存放在該目錄之外。

SSH 首次啟動時，每位使用者的 `~/.ssh/authorized_keys` 都會建立為指向上述檔案的符號連結，因此加入其中的金鑰在重新開機後仍會保留。若 `~/.ssh/authorized_keys` 已是一般檔案，則保持不變，也不會移至 `/oem`。

舊版本將 `root` 的金鑰儲存於 `/oem/printer_data/dropbear/` 下的 `authorized_keys_root`。更新後 SSH 首次啟動時，該檔案會移至 `/oem/dropbear/`，指向舊路徑的 `/root/.ssh/authorized_keys` 符號連結會換成指向新路徑的連結。此移動只執行一次。`lava` 曾可寫入舊檔案，因此請確認 `/oem/dropbear/authorized_keys_root` 只列出您認得的金鑰。

SSH 設定會略過屬於符號連結的金鑰檔案或目錄，並將路徑記錄於日誌。

## 主機金鑰 {#host-key}

ed25519 主機金鑰儲存於 `/oem/dropbear/dropbear_ed25519_host_key`，只有 `root` 可以讀取。若不存在，則使用 `dropbearkey` 產生。先前位於 `/oem/printer_data/dropbear/` 的 `dropbear_ed25519_host_key` 會在更新後 SSH 首次啟動時移至該處，且只移動一次。若沒有該金鑰，則改為移動 `/etc/dropbear/dropbear_ed25519_host_key` 的金鑰。兩種情況下印表機都保留相同的主機金鑰，SSH 用戶端不會顯示金鑰變更警告。

從舊版本升級時，遷移的主機金鑰先前儲存於 `/oem/printer_data/dropbear/`，`lava` 可以讀取。若要產生新金鑰，請刪除 `/oem/dropbear/dropbear_ed25519_host_key`，以及 `/etc/dropbear/dropbear_ed25519_host_key`（如果存在），然後重新啟動 SSH。之後 SSH 用戶端會顯示金鑰變更警告。

## 變更密碼 {#changing-passwords}

若要在重新開機後保留密碼變更，請啟用資料持久化。參閱[資料持久化](data_persistence.md)。

## 安全考量 {#security-considerations}

- SSH 提供對印表機的完整系統存取權
- 僅在受信任的網路上啟用 SSH
- 不需使用 SSH 時，請考慮將其停用
- 首次登入後變更預設憑證，或使用公開金鑰驗證
