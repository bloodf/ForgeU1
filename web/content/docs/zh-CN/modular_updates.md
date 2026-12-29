---
title: "拆分模块化固件更新"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 拆分模块化固件更新 {#split-modular-firmware-updates}

ForgeU1 将更新拆分为三层。刷入基础 `.bin` 后，可以从 [ForgeU1 发行版](https://github.com/bloodf/ForgeU1/releases)分别更新扩展功能和随附应用。

## 层 {#layers}

| 层 | 发行产物 | 典型大小 | 更新时机 |
|---|---|---|---|
| 基础 `.bin` | `U1_<profile>_<version>_upgrade.bin` | 约 260 MB | 原厂 Snapmaker 操作系统版本升级、内核/模块更新、MCU 刷写或早期启动/恢复脚本更改 |
| 扩展层 | `U1_layer_<profile>_<version>.tar.gz` | 约 8–15 MB | Firmware Config 界面/后端、SpoolLink、耗材管理器、OpenRFID 配置、Fluidd/Mainsail、nginx 片段、钩子及打补丁的 Klipper/Moonraker Python 文件 |
| 独立应用 | `U1_apps_manifest_<version>.json` + `extended-pkg` | 每个 2–25 MB | `helixscreen`、`octoeverywhere`、`tailscale`、`multiace`、`syncthing` (`v2.2.0`) |

清单只能更新已安装的基础固件中定义的应用。[Syncthing](syncthing.md) 需要 ForgeU1 Base `v1.1.0` 或更高版本，MultiACE 需要 `extended-multiace` 配置。

核心启动、SSH（`S50dropbear`）、`S49extended-config`、`S49modular-layer`、`extended-module`、`fake-service`、`limits-helper.sh` 和恢复脚本始终保留在只读 SquashFS 基础镜像中，不能被模块化层覆盖。

## 工作方式 {#how-it-works}

1. 在 Firmware Config（**概览**或**更新与备份**）中点击**检查模块化更新**（使用 `[components] fork_upgrade`，默认 `auto`）。
   - 如果发行版包含 `U1_apps_manifest_<version>.json`，`extended-module` 会验证其仓库 URL 前缀、字节大小和 SHA256 摘要，根据基础软件包定义验证每个条目的 HTTPS 主机名，并将仅含数据的覆盖项写入 `/oem/modules/extended-pkg/<name>.override`。
   - 如果发行版包含与 `/etc/BUILD_PROFILE` 匹配且版本较新的 `U1_layer_<profile>_<version>.tar.gz`，`extended-module` 会写入 `/run/modular-upgrade/pending-layer.json`。
2. 点击**安装模块化扩展层**以下载、验证大小和 SHA256、安全解压到 `/oem/modules/extended/layer-<version>`、验证 `manifest.json`（`profile` 和 `base_version`）、原子更新 `active`/`previous` 符号链接并重启。
3. 启动时，`S49modular-layer` 在 `S49extended-config` 之后、`S49nginx_conf`、`S50dropbear`、`S60klipper`、`S61moonraker` 和 `S90lmd` 之前运行 `extended-module boot-activate`。
   - 只读绑定挂载替换 `bind_dirs` 和 `bind_files`，但 `etc/nginx/fluidd.d` 除外：它先尝试由可写 tmpfs 支持的 `overlayfs`（以便 `bespok3d-pkg` 放置 `web-location` 符号链接），如果 `overlayfs` 不可用则回退到只读绑定挂载。
   - `overlay_dirs`（`klippy`、`moonraker`、`origin_printer_data/config`）先尝试由可写 tmpfs 支持的 `overlayfs`，然后尝试只读 `overlayfs`，如果 `overlayfs` 不可用则回退到逐文件只读绑定挂载。
4. `S99modular-confirm` 在后台轮询（30 次，每次间隔 3 秒，共约 90 秒），当 Moonraker 在 `http://127.0.0.1:7125/server/info` 上响应 HTTP `200` 或 `401`、Firmware Config 在 `http://127.0.0.1:9091/api/enabled` 上响应 HTTP `200`（当 `[web] firmware_config` 为 `true` 且 `/oem/printer_data/.fluidd` 存在时），且 Klipper（`klippy.py`）正在运行时，运行 `extended-module confirm-boot`。它不要求 Klipper `ready`，也不检查 `S50nginx` 或 `S90lmd`；如果这些检查通过但其他服务失败，请手动使用**回滚模块化层**或 `extended-module rollback`。

## 安全与恢复 {#safety-and-recovery}

- **基础版本锁定**：层要求 `/etc/BASE_VERSION` 完全匹配。如果刷入基础版本不同的较新完整 `.bin`，`boot-activate` 将禁用过期层并从基础镜像正常启动。
- **启动循环保护**：如果连续两次启动未达到 `confirm-boot`，`S49modular-layer` 会自动将 `active` 回滚到 `previous`（如果不存在 `previous`，则禁用该层并从基础镜像启动）。
- **手动回滚**：在 Firmware Config 中点击**回滚模块化层**，或通过 SSH 运行 `extended-module rollback`。
- **USB 恢复：**`extended-recover.txt` 清除 `active`、`.boot-pending` 和 `/oem/modules/extended-pkg/*.override`。`full-recover.txt` 完全移除 `/oem/modules`。
- **覆盖项安全性：**`extended-pkg` 从不对 `.override` 文件执行 `source`；它仅解析 `PKG_VERSION`、`PKG_URL`（`https://`）、`PKG_SHA256`（64 位十六进制）和 `PKG_STRIP_COMPONENTS`（`0` 或 `1`）。

## 在本地构建模块化产物 {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## 禁用模块化更新 {#disabling-modular-updates}

将<strong>集成 → 模块化更新（层和应用）</strong>设为**已禁用**（`extended2.cfg` 中的 `[components] modular_updates: false`）。
