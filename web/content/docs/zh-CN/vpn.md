---
title: "VPN 远程访问（实验性）"
---

# VPN 远程访问（实验性） {#vpn-remote-access-experimental}

使用 VPN 提供商远程控制打印机。

> **注意**：用户启用 VPN 提供商时才按需下载。外部组件的管理方式参见[第三方集成设计](design/third_party.md)。

> **警告**：此功能处于实验阶段。VPN 服务会消耗额外 CPU 和内存资源，可能影响活动打印期间的打印质量或可靠性。建议打印时禁用 VPN 或密切监控系统性能。

## 支持的提供商 {#supported-providers}

- **none** - 禁用 VPN（默认）
- **tailscale** - 在 [Tailnet](https://tailscale.com) 上访问打印机

## Tailscale {#tailscale}

- 从任何位置完全访问打印机
- 无需端口转发

### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的远程访问部分，在 VPN 提供商下选择 Tailscale。这会自动下载并安装 Tailscale。

### 手动设置（高级） {#manual-setup-advanced}

Tailscale 设置需要通过 [SSH 访问](ssh_access.md)打印机。

**步骤 1**：下载 Tailscale（需要互联网连接）：
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**步骤 2**：编辑 `extended/extended2.cfg`，设置 `vpn`：
```ini
[remote_access]
vpn: tailscale
```

**步骤 3**：启动 VPN 服务：
```bash
/etc/init.d/S99vpn restart
```

**步骤 4**：使用 [tailscale up 命令](https://tailscale.com/kb/1241/tailscale-up)登录 tailnet：
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

注意：可以使用 `tailscale up --ssh` 启用 [tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh)，无需密码和密钥。

### 可选：启用 SSL 证书 {#optional-enable-ssl-certificates}

Tailscale 可以使用 [Tailscale Serve](https://tailscale.com/kb/1312/serve) 为打印机生成 Let's Encrypt SSL 证书：

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

安全访问：`https://lava.${YOUR_TAILNET}.ts.net/`

注意：首次加载时生成证书需要一分钟。

注意：高级用户可以启用 [Funnel](https://tailscale.com/kb/1223/funnel)，将 Fluidd/Mainsail 暴露到公共互联网。只有充分了解如何保持安全时才这样做。
