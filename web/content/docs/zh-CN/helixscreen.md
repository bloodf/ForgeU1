---
title: "HelixScreen 触摸屏界面（实验性）"
---

# HelixScreen 触摸屏界面（实验性） {#helixscreen-touchscreen-gui-experimental}

使用第三方 Klipper 触摸屏界面 [HelixScreen](https://github.com/prestonbrown/helixscreen) 替换原厂 Snapmaker 触摸屏界面。

> **注意**：用户选择 HelixScreen 时才按需下载。有关
> [第三方集成设计](design/third_party.md)，了解
> 外部组件的管理方式。

> **警告**：此功能处于实验阶段，会完全替换原厂界面。
> 选择 HelixScreen 期间，Snapmaker 屏幕中不属于 HelixScreen 的功能
> 不可用。只需更改一个设置即可切回原厂界面。

## 选项 {#options}

- **snapmaker** - 原厂 Snapmaker 触摸屏界面（默认）
- **helixscreen** - HelixScreen

## 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的 Snapmaker 组件部分，在触摸屏界面下选择 HelixScreen。此操作会下载并安装 HelixScreen（约 46 MB，存入 `/oem/apps/helixscreen`），然后重启打印机以应用 — 仅在 `lmd` 启动时切换界面。

再次选择 Snapmaker 会删除 `/oem/apps/helixscreen` 并重启，因此切回 HelixScreen 时会重新下载。

## 手动设置（高级） {#manual-setup-advanced}

需要通过 [SSH 访问](ssh_access.md)打印机。

**步骤 1：**下载 HelixScreen（需要互联网连接）：

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**步骤 2：**编辑 `extended/extended2.cfg`，设置 `gui`：

```ini
[components]
gui: helixscreen
```

**步骤 3：**重启。

## 工作方式 {#how-it-works}

原厂界面是 `/usr/bin/gui`，由 `/usr/bin/lmd` 从编译进二进制文件的路径派生并监控 — 没有可重定向的 init 脚本或启动器。因此 `/etc/hooks/lmd.d/30-helixscreen.sh` 钩子在 `lmd` 启动前将 `helix-screen` 二进制文件绑定挂载到 `/usr/bin/gui`，使 `lmd` 像处理原厂界面一样执行和监控 HelixScreen。原厂二进制文件不会启动，因此不会取得 DRM master，显示可以顺利交接。

每次 `lmd` 启动时都会应用绑定挂载，且它仅存在于内存中，因此选择 `snapmaker`（或未设置该选项时重启）即可恢复原厂行为，无需撤销磁盘上的更改。

[远程屏幕](remote_screen.md)仍可使用：HelixScreen 通过 DRM 渲染，从不写入 `fb-http` 截取的帧缓冲区，因此会要求它将每个渲染帧镜像到 `/dev/fb0`。

## 设置 {#settings}

HelixScreen 将设置、主题和料盘分配写入 `printer_data/config/extended/helixscreen/`，因此重启和固件升级后均会保留。默认情况下，它会将这些数据保存在自身安装目录内，而该目录在每次下载新版本时会被替换。

该目录会由 `extended-recover` 移至其他位置，并由 `full-recover` 连同其他扩展配置一起删除 — 参见[数据持久化](data_persistence.md)。

## AI 缺陷检测 {#ai-defect-detection}

选择 `gui: helixscreen` 时，设备上的 AI 缺陷检测（`defect_detection.py` 和 `lmd` 摄像头后端）保持运行。由于 HelixScreen 不提供原厂 AI 设置菜单，请在 Firmware Config（**AI 缺陷检测**）或通过 `/server/ai_detection/status` 和 `/server/ai_detection/config` 切换总检测、意面条检测、构建板检查和喷嘴结团检测（参见 [U1 扩展 API 和约定](u1_apis.md)）。

## 已知限制 {#known-limitations}

- **摄像头不能设为禁用。**在该情况下 `lmd` 完全不会启动，
  它负责启动界面 — 这也适用于原厂界面。
