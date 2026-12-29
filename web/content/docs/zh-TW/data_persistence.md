---
title: "資料持久化"
---

# 資料持久化 {#data-persistence}

預設情況下，Snapmaker 韌體會在重新開機時重設所有系統變更，以維持穩定。

## USB 裝置規則 {#usb-device-rules}

使用 USB 集線器或序列轉接器時，請保持系統持久化和觸控螢幕偵錯模式關閉。建立 `/oem/printer_data/config/extended/udev.d/`，並在其中儲存副檔名為 `.rules` 的純文字檔案。使用下列一行或兩行。將 `2148` 和 `7022` 替換為集線器的四位小寫十六進位廠商和產品 ID。

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

第一行停用符合條件的 USB 裝置自動暫停。第二行授予 `lava` 群組讀寫 USB 序列埠的權限。請保留完全相同的空格、欄位順序和引號。允許空白行和以 `#` 開頭的註解。最多使用 16 個一般檔案，每個 4096 位元組，且總共最多 16 條不同規則。連結、可執行命令及其他規則會導致整組規則被略過。

印表機閒置時，在韌體設定中啟用**設定 > 微調 > USB 裝置規則**，然後重新開機。此設定預設為停用。啟用時會檢查檔案並設定 `/oem/.persist_udev`。每次開機時會在 Klipper 啟動前再次檢查，並將規則寫入 `/run/udev/rules.d/`。變更和停用會在重新開機時生效。USB 復原及疑難排解重設操作會移除旗標。

## 啟用系統持久化 {#enable-system-persistence}

若要持久保存對 `/etc` 的系統層級變更（SSH 密碼、授權金鑰等）：

```bash
touch /oem/.debug
```

若要還原初始系統狀態：

```bash
rm /oem/.debug
reboot
```

## 印表機資料 {#printer-data}

不論 `/oem/.debug` 為何，`/home/lava/printer_data` 目錄一律持久保存。

## SSH 金鑰 {#ssh-keys}

不論 `/oem/.debug` 為何，SSH 金鑰在重新開機和韌體升級後都會保留：

- `/oem/dropbear/` 存放 `root` 的授權金鑰和 ed25519 主機金鑰。只有 `root` 可以開啟
- `/oem/printer_data/dropbear/authorized_keys_lava` 存放 `lava` 的授權金鑰

舊版本將它們全部儲存於 `/oem/printer_data/dropbear/`。更新後 SSH 首次啟動時，`root` 的金鑰和主機金鑰會移至 `/oem/dropbear/`，且只移動一次。參閱 [SSH 存取](ssh_access.md#authorized-keys)。

## 韌體升級 {#firmware-upgrades}

**韌體升級會清除系統覆蓋層並刪除 `/oem/.debug`。**

升級後，如有需要可重新啟用持久化：

```bash
touch /oem/.debug
```
