---
title: "安装指南"
---

# 安装指南 {#installation-guide}

通过 USB 驱动器在 Snapmaker U1 上安装 ForgeU1。

> **警告**：安装自定义固件不会自动使产品保修失效，但由安装或使用自定义固件造成或引起的任何损坏均不在保修范围内。使用风险自行承担。详情请参阅 [Snapmaker 使用条款](https://www.snapmaker.com/terms-of-use)。
>
> 自定义固件面向具备相应技术知识的用户。继续之前请确保了解其影响。

## 前提条件 {#prerequisites}

- 格式化为 FAT32 的 USB 驱动器
- 从 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 下载的固件 `.bin` 文件

## 安装步骤 {#installation-steps}

1. **下载固件**
   - 从 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 获取与您的配置匹配的最新 `.bin` 文件：
     - `U1_extended_<version>_upgrade.bin` 用于标准安装
     - `U1_extended-afc_<version>_upgrade.bin` 用于通过 CAN 连接的完整 AFC 硬件（实验性）
     - `U1_extended-multiace_<version>_upgrade.bin` 用于通过 multiACE 使用 Anycubic ACE（实验性）

2. **准备 USB 驱动器**
   - 将 USB 驱动器格式化为 FAT32
   - 将下载的 `.bin` 文件复制到 USB 驱动器的根目录

3. **在打印机上安装**
   - 将 USB 驱动器插入打印机
   - 在打印机触摸屏上依次进入：`Settings` > `About` > `Firmware Version` > `Local Update`
   - 从 USB 驱动器中选择 `.bin` 文件
   - 确认安装
   - 等待更新完成（打印机将重启）

## 安装后 {#post-installation}

安装后，打印机将自动重启。

**后续步骤：**
- [SSH 访问](ssh_access.md) - 通过 SSH 访问打印机
- [固件配置](firmware_config.md) - 在 U1 Studio 或 `extended2.cfg` 中自定义 ForgeU1
- [拆分模块化更新](modular_updates.md) - 初次刷入基础 `.bin` 后应用较小的层更新
- [摄像头支持](camera_support.md) - 配置 WebRTC 摄像头流
- [远程屏幕](remote_screen.md) - 启用远程屏幕访问和仅查看模式
- [NFC 标签与 Spoolman 设置指南](nfc_spoolman_setup.md) - 为料盘贴标签并在 Spoolman 中跟踪
- [配套插件和工具](plugins.md) - 设置 `u1control`、`spooler` 和其他配套工具

## 更新现有安装 {#updating-existing-installations}

ForgeU1 构建在 `/etc/FIRMWARE_SOURCE_URL` 中嵌入 `https://github.com/bloodf/ForgeU1`，并阻止上游 Snapmaker 和 `paxx12` OTA 检查。使用旧版 `bloodf/SnapmakerU1-Extended-Firmware` URL 刷写的现有打印机也可以下载 `bloodf/ForgeU1` 发行资源。从 Firmware Config 更新：

1. 打开 `http://<printer-ip>/firmware-config/` 并进入**概览**或**更新与备份**。
2. 点击**检查模块化更新**以获取同一基础操作系统上约 8–15 MB 的层更新，或点击**检查固件升级**以获取完整 `.bin` 镜像（默认使用 `auto`：发行构建使用 `stable`，滚动构建使用 `rolling`）。
3. 如果列出了适用于您的构建配置的更新，请点击**安装模块化扩展层**或**安装固件升级**。更新程序在刷写前验证仓库前缀、文件大小和 SHA256。

仍可使用 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 中匹配的 `.bin` 通过 USB 本地更新。

## 恢复原厂固件 {#reverting-to-stock-firmware}

如需恢复原始 Snapmaker 固件：

1. 从 [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes) 下载官方 `.bin` 文件
2. 按照上述相同的安装步骤操作

## 刷机恢复 {#flash-recovery}

如果上述恢复方法均未奏效，且打印机因故障处于无法使用的状态（例如 [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028) 中所述卡在打印机设置界面），可以按照 [U1 刷机恢复](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery)步骤直接向打印机主板刷写固件。仅在尝试所有其他可能的解决方案，包括联系 Snapmaker 客户支持团队后，才应执行此操作。

**注意**：刷机恢复有更高的打印机损坏风险，可能损坏主板或因操作不当造成损坏。直接向主板刷写 `.bin` 的用户是在 Snapmaker 文档规定的操作和故障排查指南之外行事。使用风险自行承担。

## 故障排查 {#troubleshooting}

- **更新失败**：确保 USB 驱动器已格式化为 FAT32
- **找不到文件**：确保 `.bin` 文件位于 USB 驱动器的根目录
- **打印机无法启动**：尝试恢复原厂固件
- **Klipper 启动失败**：在 `http://IP/firmware-config` 打开 Firmware Config，进入**操作** / **恢复**，选择**将扩展设置重置为默认值**。这会重置扩展设置并重启打印机。
- **无法访问 Web 界面或卡在设置界面**：在 FAT32 USB 驱动器上放置一个空的触发文件并重启打印机（参见[固件配置](firmware_config.md)中的[恢复与重置](firmware_config.md#recovery--reset)）：
  - `extended-recover.txt` — 将扩展配置重置为默认值
  - `full-recover.txt` — 当 `extended-recover.txt` 不够时，还会清除 `/oem/.printer_data` 和 `/oem/.debug` 并重启
  - `enable-ssh.txt` — 在启动时重新启用 `[remote_access]` `ssh`（可与 `extended-recover.txt` 或 `full-recover.txt` 组合使用）
- **Web 界面或 Wi-Fi 连接问题**：在触摸屏的原厂打印机 Wi-Fi 设置中启用**启用最大兼容性**并重新连接
- 如需更多帮助，请在 [ForgeU1 GitHub 仓库](https://github.com/bloodf/ForgeU1/issues)提出 issue
