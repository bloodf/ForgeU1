---
title: "远程屏幕访问"
---

# 远程屏幕访问 {#remote-screen-access}


从任意网页浏览器远程查看和控制打印机触摸屏。

## 功能 {#features}

- 全屏镜像，支持触摸控制
- 适用于桌面、平板和手机浏览器
- 继承 Fluidd/Mainsail 的身份验证
- 支持渐进式网页应用（PWA）

## 访问 {#access}

启用后：`http://<printer-ip>/screen/`

## 启用远程屏幕 {#enabling-remote-screen}

远程屏幕默认禁用。

### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的网页部分，启用远程屏幕访问。

### 手动设置（高级） {#manual-setup-advanced}

**步骤 1：**编辑 `/home/lava/printer_data/config/extended/extended2.cfg`，将 remote_screen 设为 true：
```ini
[web]
remote_screen: true
```

**步骤 2：**编辑 `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg`，将 enabled 设为 true：
```ini
[webcam gui]
enabled: true
```

**步骤 3：**重启打印机以使更改生效。

**通过 Fluidd/Mainsail 编辑：**
1. 在打印机设置中启用**高级模式**
2. 打开 Fluidd/Mainsail 的 Configuration 标签页
3. 编辑配置文件
4. 保存并重启

**通过 SSH 编辑：**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## 故障排查 {#troubleshooting}

**无法访问远程屏幕：**
- 检查两个配置文件中是否均已启用远程屏幕
- 启用后重启打印机
- 检查 Fluidd/Mainsail 网页界面是否正常工作

**屏幕似乎冻结：**
- 刷新浏览器页面
- 检查打印机实体屏幕是否响应
- 重启服务：先执行 `ssh lava@<printer-ip>`，再执行 `sudo /etc/init.d/S99fb-http restart`

## 仅查看模式 {#view-only-mode}

在 [firmware-config](firmware_config.md) 的**网页**下切换**远程屏幕模式**，在 `Control (Touch Enabled)` 和 `View Only (Touch Blocked)` 之间切换。该设置持久保存在 `extended2.cfg` 的 `[web] remote_screen_view_only` 中，并控制 `/run/remote-screen-view-only`：

- `GET /screen/mode` 返回 `{"view_only":true}` 或 `{"view_only":false}`（需要身份验证）。
- 在仅查看模式下，`/screen/touch` 返回 `403`，而 `/screen/snapshot` 和 `/screen/stream` 继续提供画面帧。

## 技术细节 {#technical-details}

远程屏幕使用轻量 Python HTTP 服务器（`fb-http.py`）捕获帧缓冲区快照并处理触摸输入，通过 nginx 提供服务。实现细节参见[覆盖层 README](../overlays/firmware-extended/61-app-remote-screen/README.md)。
