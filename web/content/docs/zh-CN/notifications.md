---
title: "推送通知"
---

# 推送通知 {#push-notifications}

通过 ntfy、Pushover、Gotify、Telegram、Discord、电子邮件或 webhook 发送打印、进度、错误和耗材通知，附带摄像头快照。每条通知的文本和图片都可编辑，也可以添加自己的通知。

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*打印完成通知*

[pushraker](https://github.com/noon92/pushraker) 内置于固件，但在设置之前不会发送任何内容：从 [Firmware Config](firmware_config.md)（`http://<printer>/notifications/`）顶部的链接列表打开**推送通知**。

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*通知模板编辑器*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*通过电子邮件通知耗材不足*

## 已知问题 {#known-issues}

1. 错误（截至 `pushraker` 0.4.7）：如果只启用电子邮件作为通知目标，设置界面将拒绝保存。  
   解决方法：在 `Push` 下启用推送通知，添加虚构的 `ntfy` 服务器，例如 `https://example.invalid`，或直接点击 `Use public server`，然后关闭推送通知并点击保存。不会通过 ntfy 发送通知（已通过日志确认）。

## pushraker 文档 {#pushraker-documentation}

- [设置](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [选择服务](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [编辑通知](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [自定义通知](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [故障排查](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [完整指南](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

问题和想法：Snapmaker Discord 上的 [pushraker 频道](https://discord.com/channels/1086575708903571536/1561488591228510308)。
