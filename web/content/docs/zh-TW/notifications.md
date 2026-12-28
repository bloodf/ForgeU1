---
title: "推播通知"
---

# 推播通知 {#push-notifications}

透過 ntfy、Pushover、Gotify、Telegram、Discord、電子郵件或 webhook 傳送列印、進度、錯誤及線材通知，並附上相機快照。每則通知的文字與圖片都可編輯，也可以新增自己的通知。

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*列印完成通知*

[pushraker](https://github.com/noon92/pushraker) 已內建於韌體，但設定前不會傳送任何通知：在 [Firmware Config](firmware_config.md)（`http://<printer>/notifications/`）頂端的 Links 清單中開啟 **Push Notifications**。

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*通知範本編輯器*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*透過電子郵件通知線材不足*

## 已知問題 {#known-issues}

1. 錯誤（截至 `pushraker` 0.4.7）：如果電子郵件是唯一啟用的通知目的地，設定介面會拒絕儲存。  
   因應方式：在 `Push` 啟用推播通知，新增虛構的 `ntfy` 伺服器，例如 `https://example.invalid`，或直接點選 `Use public server`，然後停用推播通知並點選儲存。系統不會透過 ntfy 傳送通知（已透過日誌確認）。

## pushraker 文件 {#pushraker-documentation}

- [設定](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [選擇服務](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [編輯通知](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [自訂通知](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [疑難排解](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [完整指南](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

問題與建議：Snapmaker Discord 的 [pushraker 頻道](https://discord.com/channels/1086575708903571536/1561488591228510308)。
