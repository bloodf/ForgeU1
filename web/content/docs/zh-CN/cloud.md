---
title: "云端远程访问（实验性）"
---

# 云端远程访问（实验性） {#cloud-remote-access-experimental}


使用云端远程访问提供商远程控制打印机。

> **注意**：用户启用云提供商时才按需下载。外部组件的管理方式参见[第三方集成设计](design/third_party.md)。

> **警告**：此功能处于实验阶段。云服务会消耗额外 CPU 和内存资源，可能影响活动打印期间的打印质量或可靠性。建议密切监控系统性能。

## 支持的提供商 {#supported-providers}

- **none** - 禁用云访问（默认）
- **octoeverywhere** - 通过 [OctoEverywhere.com](https://octoeverywhere.com) 远程访问

## OctoEverywhere {#octoeverywhere}

- 从任何位置远程访问打印机
- AI 打印失败检测和通知
- 摄像头流和延时摄影
- 无需端口转发或 VPN 配置

### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的远程访问部分，在云提供商下选择 OctoEverywhere。这会自动下载并安装 OctoEverywhere 插件，并显示账户关联说明。

### 手动设置（高级） {#manual-setup-advanced}

**步骤 1**：下载 OctoEverywhere（需要互联网连接）：
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**步骤 2**：编辑 `extended/extended2.cfg`，设置 `cloud`：
```ini
[remote_access]
cloud: octoeverywhere
```

**步骤 3**：启动云服务：
```bash
/etc/init.d/S99cloud restart
```

**步骤 4**：从 Mainsail 或 Fluidd 下载 `octoeverywhere.log`，找到账户关联 URL。将 URL 在浏览器中打开，以将打印机关联到 OctoEverywhere.com 账户。

**需要帮助**？请访问 [OctoEverywhere Snapmaker U1 支持](https://octoeverywhere.com/s/snapmaker-u1)。
