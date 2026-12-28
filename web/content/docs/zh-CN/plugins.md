---
title: "配套插件和工具"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 配套插件和工具 {#companion-plugins-and-tools}

这些开源插件和硬件工具旨在与 **ForgeU1** 和 Snapmaker U1 搭配使用。

## OrcaSlicer 插件 {#orcaslicer-plugins}

| 项目 | 用途 | 如何与 ForgeU1 配合 |
| --- | --- | --- |
| [U1 Control（`u1control`）](https://github.com/bloodf/u1control) | 用于打印设置的 OrcaSlicer 2.5+ 插件，支持工具头映射、实时摄像头、RFID 耗材配置、Spoolman 同步、文件管理器和固件设置 | 读取 `GET /firmware-config/api/capabilities` 并使用 [Wave 7 API](u1_apis.md)（`X-Api-Key`、Bearer、cookie 或 `?token=` 身份验证） |
| [Spooler](https://github.com/bloodf/spooler) | 用于 OrcaSlicer 的 Spoolman 库存工具，可自动同步耗材配置并显示实时打印机槽位 | 与 [SpoolLink](spoolman.md) 配合，使切片配置与已加载料盘匹配 |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | 根据 Spoolman 耗材成本、能源、人工、费用、批量定价和报价计算每块打印板的价格 | 从 ForgeU1 使用的同一 Spoolman 实例读取耗材成本数据 |
| [Embedder](https://github.com/bloodf/embedder) | 为 OrcaSlicer 2.5+ 创建带自动打印暂停的磁铁和 NFC 凹槽 | 与 Klipper `PAUSE`/`RESUME` 和 ForgeU1 按对象打印安全暂停配合使用 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | 按零件实际几何形状排列打印板，使凹形互相嵌合 | 纯切片端布局工具，兼容 ForgeU1 打印任务 |

## 配套硬件和桌面工具 {#companion-hardware-and-desktop-tools}

| 项目 | 用途 | 如何与 ForgeU1 配合 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | 开源 ESP32-S3 耗材秤，具备 NFC、本地 Web 库存、可选 Spoolman 和可打印 CAD | 与 ForgeU1 [OpenRFID](design/rfid.md#enabling-openrfid) 和 [Spoolman](spoolman.md) 一起跟踪料盘剩余重量和标签 |
| [PeekForge](https://github.com/bloodf/peekforge) | macOS 快速查看扩展，支持 3D 打印 / CAD 文件（STL、多色 3MF、STEP、IGES、GLB、OBJ）和 Markdown | 在 macOS 上本地预览导出的 U1 打印板和仓库指南 |

## 在 ForgeU1 中使用 U1 Control {#using-u1-control-with-forgeu1}

1. 在 OrcaSlicer 2.5+ 中安装 [U1 Control](https://github.com/bloodf/u1control)。
2. 将其指向打印机地址（`http://<printer-ip>`）。
3. 如果在 [Firmware Config](firmware_config.md) 中启用了**需要登录**（`force_logins: true`），请提供 Moonraker API 密钥（`X-Api-Key`）或登录，以便通过 `/firmware-config/`、`/screen/` 和 `/webcam*/` 上的 nginx 身份验证检查。
4. `u1control` 调用 `GET /firmware-config/api/capabilities` 以检测 `brand: "ForgeU1"`、当前层版本、摄像头、屏幕 GUI、仅查看模式和可用端点。

完整端点参考请参阅 [ForgeU1 API 和契约](u1_apis.md)。
