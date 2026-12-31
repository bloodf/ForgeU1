---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![最新发行版](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![预发行版](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) 是基于原厂 `2.2.0.262` 的开源模块化自定义固件，适用于 Snapmaker U1 四工具头 3D 打印机。文档发布于 [forgeu1.vercel.app](https://forgeu1.vercel.app)。

ForgeU1 是 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) 的分支，采用 `GPL-3.0-or-later` 许可证。ForgeU1 独立于 Snapmaker，与其没有关联。

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **警告**：安装自定义固件不会自动使产品保修失效，但由安装或使用自定义固件造成或引起的任何损坏均不在保修范围内。使用风险自行承担。详情请参阅 [Snapmaker 使用条款](https://www.snapmaker.com/terms-of-use)。
>
> 自定义固件面向具备相应技术知识的用户。继续之前请确保了解其影响。

## 入门 {#getting-started}

### 安装 {#installation}

从 [ForgeU1 发行版](https://github.com/bloodf/ForgeU1/releases)下载固件。阅读[发行说明](https://github.com/bloodf/ForgeU1/releases/latest)并按照[安装指南](install.md)操作。

在 [Firmware Config](firmware_config.md) 中打开**帮助与文档**，即可离线阅读英文指南。网站、Firmware Config 和耗材管理器支持 15 种语言。

### 配套插件 {#companion-plugins}

将 ForgeU1 与 [U1 Control（`u1control`）](https://github.com/bloodf/u1control)、[Spooler](https://github.com/bloodf/spooler)、[Orca Print Calculator](https://github.com/bloodf/orca_print_calculator)、[Embedder](https://github.com/bloodf/embedder)、[Orca Organizer](https://github.com/bloodf/orca_organizer)、[Spoolancer](https://github.com/bloodf/spoolancer) 和 [PeekForge](https://github.com/bloodf/peekforge) 搭配使用。参见[配套插件和工具](plugins.md)。

### 从源码构建 {#building-from-source}

Docker 操作说明请参阅[构建指南](development.md)。面向 Vercel 的 Next.js 文档站点使用 `web/`。

## 社区 {#community}

加入 [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) 并访问 **#u1-printer** 频道，与其他 ForgeU1 用户交流、分享经验和获取帮助。

## 功能 {#features}

**Web、API 和配置：**

- [固件配置](firmware_config.md) - 通过 U1 Studio Web 界面、离线文档或 `extended2.cfg` 自定义 ForgeU1
- [ForgeU1 API 和契约](u1_apis.md) - 功能握手、RFID/摄像头/健康状态/AI API、打印调度器、热浸、静音模式和预检
- [拆分模块化更新](modular_updates.md) - 更新扩展层（约 8–15 MB）和独立应用，无需重新刷写基础 `.bin`
- [Fluidd 或 Mainsail](firmware_config.md#web)（可选）- 选择带 Snapmaker U1 Studio 主题的首选 Web 界面
- [固件升级通道](firmware_upgrade.md) - 从 ForgeU1 GitHub Releases 直接更新，并进行 SHA-256 校验
- [打印机主机名](hostname.md) - 使用打印机名称或自定义值设置 DHCP 和本地 DNS 主机名
- [配套插件和工具](plugins.md) - 适用于 ForgeU1 的 OrcaSlicer 插件及配套硬件和桌面工具

**摄像头与媒体：**

- [摄像头支持](camera_support.md) - 硬件加速摄像头栈，为内置和 USB 摄像头提供 WebRTC 流
- [远程屏幕](remote_screen.md) - 远程查看和控制打印机屏幕，可选仅查看模式
- [HelixScreen 触摸屏 GUI](helixscreen.md) - 使用第三方 HelixScreen Klipper 界面替换原厂触摸屏界面
- [触摸屏翻译](touchscreen_translations.md) - 选择波兰语、意大利语或葡萄牙语，或上传自定义翻译
- [HTTPS](https.md) - 设置服务器证书和可选的客户端身份验证
- [Syncthing](syncthing.md) - 与可信设备同步选定文件夹
- [Ask AI](assistant.md) - 检查打印机状态并查找本地指南，可选使用浏览器模型
- 延时摄影支持 - 录制打印延时视频并自动清理
- [延时视频恢复工具](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - 恢复无法播放的延时视频

**Klipper 自定义：**

- [Klipper 和 Moonraker 自定义包含文件](klipper_includes.md) - 通过 Fluidd/Mainsail 添加自定义配置文件
- [Klipper 打印钩子](klipper_hooks.md) - 无需修改原厂宏即可响应 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT`
- [歪斜校正](skew_correction.md) - 使用 Klipper 的 `skew_correction` 和打印钩子校正不方正的 XY 框架
- [Klipper 调整](tweaks.md) - 实验性的 [TMC 驱动优化](tweaks.md#tmc-autotune)、[降低电流](tweaks.md#tmc-reduced-current)、[热床选择](tweaks.md#heated-bed-type)和[自适应网格对象处理](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite 存根](afc-lite.md) - 用于 Fluidd/Mainsail 的实验性 AFC 界面兼容层
- [通过 multiACE 使用 Anycubic ACE](multiace.md) - `extended-multiace` 发行配置中对 Anycubic ACE 的实验性支持
- [Panda Breath 腔室加热器](panda_breath.md) - 通过 Klipper `heater_generic` 集成 BIQU Panda Breath 300 W 腔室加热器和空气过滤器
- [耗材进料器](filament_feeders.md) - 选择进料器配置，包括为 [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) 增加耗材预加载长度，无需手动编辑 `filament_feed.py` 或 `printer.cfg`
- [故障工具头旁路](faulty_toolhead.md) - 临时旁路一个故障工具头热敏电阻，使其他工具头仍可使用
- [打印中切换工具头](switch_print_extruder.md) - 使用 `SWITCH_PRINT_EXTRUDER` 手动将正在进行的打印转到另一个工具头
- [备用工具头](backup_toolhead.md) - 料盘卡住或用完时，使用另一个工具头继续打印
- [RFID 耗材标签支持](design/rfid.md) - 支持采用 [OpenSpool 格式](design/openspool.md)的 NTAG213/215/216
- [替代耗材检测](design/rfid.md#enabling-openrfid) - 支持 Bambu、Creality、Anycubic 等厂商的扩展料盘和标签的替代检测实现
- [Spoolman 集成](spoolman.md) - 通过 Spoolman 自动同步耗材元数据并跟踪料盘，通过 ID 或 RFID 卡片 UID 解析料盘，并提供[社区配套应用](spoolman.md#apps)用于标记和关联料盘
- [NFC 标签与 Spoolman 设置指南](nfc_spoolman_setup.md) - 为料盘贴标签并在 Spoolman 中跟踪的分步指南

**监控与通知：**

- [监控](monitoring.md) - 与 Prometheus、Home Assistant、DataDog 和其他监控系统集成
- [推送通知](notifications.md) - 通过 [ntfy](https://ntfy.sh)、Gotify、[Pushover](https://pushover.net)、Telegram、Discord、电子邮件或 webhook 发送含摄像头快照和错误代码的打印、进度及错误通知，在 Firmware Config 中配置
- Moonraker Apprise 通知 - 向 Discord、Telegram、Slack 和 90 多种服务发送打印通知（[自定义通知器](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file)）

**远程访问：**

- [VPN 远程访问](vpn.md) - 通过 Tailscale 安全远程访问
- [云远程访问](cloud.md) - 基于云的 3D 打印机远程访问服务

## 支持 {#support}

在 GitHub 上报告 [ForgeU1 问题](https://github.com/bloodf/ForgeU1/issues)。发行版贡献者请参阅 [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md)。
