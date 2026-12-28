---
title: "Bespok3d 插件"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d 插件 {#bespok3d-plugins}

ForgeU1 包含 `bespok3d-pkg`，这是一个采用净室方式开发的 GPL-3.0 软件包管理器，可在 Firmware Config 中浏览并安装 [Bespok3d](https://github.com/Bespok3d) 目录中的兼容社区 `.b3` 插件。

`.b3` 格式和索引由 Bespok3d 贡献者根据 `AGPL-3.0-or-later` 维护。ForgeU1 不包含 Bespok3d 源代码或 `.b3` 归档；软件包由打印机通过 HTTPS 按需下载。

## 在 ForgeU1 上的工作方式 {#how-it-works-on-forgeu1}

在 [Firmware Config](firmware_config.md) 中打开**更新与插件**并选择 **Bespok3d** 区域：

1. 点击**刷新目录**以从 `Bespok3d/main-index` 获取 `index.json`。
2. 浏览标记为**兼容**的条目，例如 `panda-pwr`、`u1-audio` 或 `layer-intervalometer`。
3. 直接从 Web 界面安装、更新、控制服务（`start`、`stop`、`restart`）或卸载。

ForgeU1 保持原厂 `S90lmd` 不变，并在 `S99bespok3d-plugins` 下运行插件后台服务，使用 `96M` cgroup 内存限制和可选的 `fake-service` 监管。

## 冲突防护和验证 {#conflict-guards-and-verification}

安装任何 `.b3` 归档前，`bespok3d-pkg` 会：

- 拒绝 ForgeU1 已内置的插件（包括 `fluidd`、`mainsail`、`camera-hw-accel`、`remote-screen`、`spoolman`、`tailscale`、`octoeverywhere`、`pushraker`、`moonraker-auth`、`afc-lite`、`panda-breath`、`timelapse`、`u1-base-*` 和 `rfid-*`）。
- 拒绝 `install.instrument` 差异、`kernel-module` 放置以及与非其所有路径的文件冲突。
- 拒绝非 HTTPS URL、过大的归档（`> 48 MB`）、绝对路径、`..` 路径遍历、ZIP 符号链接，以及未列在 `manifest.json["files"]` 中的文件（`manifest.json` 和 `manifest.json.sig` 除外）。
- 检查目录的 `fingerprint` 变更检测摘要（如有），并验证 `manifest.json["files"]` 中列出的每个 `sha256` 条目。尚未验证分离式 GPG 签名（`manifest.json.sig`）。

每个已安装文件和服务描述符均记录在 `/oem/bespok3d/installed/<name>.json` 中，以便卸载时干净地移除所有放置的符号链接和描述符。

## 活动模块化层要求和 nginx 检查 {#active-modular-layer-requirement-and-nginx-checks}

- **可写 rootfs 覆盖层**：目标为 `/etc/nginx/fluidd.d`（`web-location`）、`/home/lava/klipper/klippy/extras`（`klipper-extra`）或 `/home/lava/moonraker/moonraker/components`（`moonraker-component`）的放置操作需要活动的[模块化扩展层](modular_updates.md)，以便 `extended-module boot-activate` 使用可写的 tmpfs 支持的 `overlayfs` 挂载这些目录。从基础 SquashFS 启动且没有活动模块化层时，这些目录保持只读，`bespok3d-pkg` 在可写性预检时拒绝安装。
- **Nginx 验证：**`bespok3d-pkg` 在安装和更新时使用 `nginx -t` 验证 nginx 配置（出错时回滚），并在启动时的 `S49zbespok3d-relink` 期间验证（缺少 `/var/log/nginx` 和 `/var/cache/nginx` 时创建它们，验证失败时取消链接 `bespok3d-*` 片段，以便 `S50nginx` 启动）。安装或卸载后不会自动重新加载正在运行的 `nginx`；请重新加载 `S50nginx` 或重启，以启用新增或移除的路由。

## 配置 {#configuration}

在<strong>设置 → 集成 → Bespok3d 插件（.b3）</strong>或 `extended2.cfg` 中切换 Bespok3d 插件支持：

```ini
[components]
bespok3d_plugins: true
```

打印机上的 CLI 命令：

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
