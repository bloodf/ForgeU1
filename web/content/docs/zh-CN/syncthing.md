---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing 在可信设备之间共享 G-code 等文件。它是实验性功能，默认关闭，需要 ForgeU1 v1.1.0 Base 固件。启用时 ForgeU1 会下载固定版本的稳定 Linux arm64 发布包。

## 设置 Syncthing {#set-up-syncthing}

1. 在 [Firmware Config](firmware_config.md) 中启用网页身份验证，并登录 Fluidd 或 Mainsail。请使用可信网络。
2. 打印机空闲时，在 Firmware Config 中打开**集成**并启用 **Syncthing**。下载需要互联网连接。
3. 打开 **Syncthing** 链接，或在同一打印机地址上访问 `/syncthing/`。在 **Actions → Settings → GUI** 中立即设置界面用户名和密码。Syncthing 启动时没有自己的界面凭据。网页身份验证关闭时，Moonraker 信任的客户端可在设置密码前访问界面。
4. 通过设备 ID 添加每台设备，并选择专用文件夹进行共享。请将打印机配置、凭据和活动打印所需的文件放在共享文件夹之外。仅与可信设备配对。

界面监听 `127.0.0.1:8384`。Fluidd 和 Mainsail 代理 `/syncthing/` 并检查 Moonraker 授权。启用网页身份验证时，浏览器除需要配置的 Syncthing 界面登录外，还需要有效的 Moonraker 登录。Firmware Config 中的服务更改遵循**保护活动打印**设置。

## 资源使用和恢复 {#resource-use-and-recovery}

Syncthing 以 `lava` 身份运行，在打印机上限制为单 CPU 亲和性、`nice 10` 和 `192 MiB` cgroup 内存限制。ForgeU1 管理升级。大型扫描和传输仍会占用 CPU、存储和网络带宽。

状态保存在 `/oem/printer_data/syncthing/` 中，包括设备密钥、配置、数据库和日志。禁用 Syncthing 会删除下载的程序，保留状态和共享文件。如果启用 Syncthing 且启动时程序缺失，ForgeU1 会尝试在后台恢复。下载错误请查看 `/run/syncthing-download.log`。

两种 USB 恢复触发方式均会将 Syncthing 恢复为默认禁用状态。`extended-recover.txt` 还会保留 Syncthing 状态和共享文件。使用 `full-recover.txt` 前请备份数据。

## 发布版安全性 {#release-security}

ForgeU1 当前固定使用 `2.2.0`。[Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) 跟踪的 Syncthing 文件系统沙箱修复不包含在此版本中。ForgeU1 使用稳定版。在修复进入稳定版之前，请将同步限制在专用文件夹和可信设备范围内。
