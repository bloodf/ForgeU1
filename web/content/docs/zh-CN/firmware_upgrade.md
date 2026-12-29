---
title: "固件升级通道"
---

# 固件升级通道 {#firmware-upgrade-channels}

ForgeU1 通过 Firmware Config 直接从 [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) GitHub Releases 更新，并阻止上游 Snapmaker 和 `paxx12` OTA 检查。

## ForgeU1 GitHub Releases 更新 {#forgeu1-github-releases-updates}

`bloodf/ForgeU1` 的每个构建（本地、拉取请求、滚动和发行版）均在 `/etc/FIRMWARE_SOURCE_URL` 中嵌入 `https://github.com/bloodf/ForgeU1`，省略 `/etc/FIRMWARE_UPGRADE_URL`，并在构建时（`01_store_version.sh`）和启动时（`10-firmware-imposter.sh`）拒绝上游 `paxx12` 镜像 URL。使用旧版 `bloodf/SnapmakerU1-Extended-Firmware` 来源 URL 刷写的现有打印机仍可从 `bloodf/ForgeU1` 下载经验证的发行资源。

在 Firmware Config 的**集成 → 固件升级通道**下配置通道，设置存储在 `extended/extended2.cfg` 中：

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto**（默认）— 当 `/etc/FULLVERSION` 包含 `-develop-` 时检查 `rolling`，发行构建检查 `stable`。
- **stable** — 查询 `https://api.github.com/repos/<owner>/<repo>/releases/latest` 中最新的非预发行构建。
- **testing** — 查询 `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` 并选择除 `rolling` 外最新的非草稿发行版。
- **rolling** — 查询 `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` 中的滚动 `develop` 构建。
- **none** — 禁用 ForgeU1 更新检查并隐藏**检查固件升级**。

此更新程序从 Firmware Config（`fork-firmware-upgrade.py`）运行，使用 `/usr/local/bin/curl`（已安装时）和 `--proto =https --proto-redir =https`；更改通道时不需要 Snapmaker Cloud 或重启：

1. **检查固件升级**读取 `/etc/FIRMWARE_SOURCE_URL`、`/etc/BUILD_PROFILE`（`extended`、`extended-afc` 或 `extended-multiace`）和 `/etc/FULLVERSION`，匹配当前配置的 `U1_<profile>_*_upgrade.bin` 资源，验证下载 URL 是否符合允许的 `bloodf/ForgeU1` 前缀（或设备配置的 GitHub 仓库前缀），从发行说明的 `## Checksums` 表中解析字节大小和 SHA256 摘要，将发行版本与 `/etc/FULLVERSION` 比较，并在有可用更新时写入 `/run/fork-upgrade/pending.json`（位于模式为 `0700` 的目录中）。
2. 存在 `/run/fork-upgrade/pending.json` 时显示**安装固件升级**，验证 `github.com` 上的 `pending.json` 与 `/etc/BUILD_PROFILE` 及允许的仓库 `releases/download/` 前缀匹配，仅通过 HTTPS 下载匹配的 `.bin` 资源，依据已检查的发行元数据验证精确字节大小和 SHA256 摘要（不匹配时移除临时文件并中止），然后运行 `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`。

Firmware Config 和触摸屏更新 API 会在版本变更列表之前列出 `## Notice` 中的段落和项目符号列表。安装基础镜像或模块化层之前，请先阅读这些警告。

在保留旧版 **安装固件升级** 操作的固件中，打印机会在运行 `curl` 前检查已保存的下载地址。打印机只接受通过 HTTPS 下载且来自 `/etc/FIRMWARE_SOURCE_URL` 所指定 GitHub 仓库的发布文件。如果该配置文件不存在，默认使用 `bloodf/ForgeU1`。

`firmware-upgrade-install` 和 `fork-firmware-upgrade-install` 均设置 `block_while_printing: true`，使 Firmware Config 在打印活动时拒绝启动升级。

实现参见 [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware)。

如需不重新刷写完整 `.bin` 镜像的约 8–15 MB 较小更新，请参阅[拆分模块化固件更新](modular_updates.md)。

## MCU 固件 {#mcu-firmware}

原厂固件在每次升级时刷写主 MCU 和每个打印头 MCU。启用**集成 → 跳过已是最新版本的 MCU 刷写**（`extended/extended2.cfg` 中的 `[components] skip_current_mcu_flash: true`）后，`systemUpgrade.sh` 会先读取每个 MCU 的运行版本，跳过已运行升级文件中版本的 MCU。这可加快相同原厂基础版本的构建之间的升级，同时仍刷写版本不同或无法读取的 MCU。

默认情况下（`skip_current_mcu_flash: false`），`systemUpgrade.sh` 与原厂一样刷写所有 MCU。

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

升级由正在升级的原固件执行，因此启用该选项后从下次固件升级开始生效。

实现参见 [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu)。

## 触摸屏 GUI OTA 端点 {#touchscreen-gui-ota-endpoint}

登录 Snapmaker Cloud 时，原厂固件会定期询问 `https://id.snapmaker.com/api/device/firmware/latest` 是否有新构建。

ForgeU1 通过 `libfirmware-imposter.so`（`10-firmware-imposter.sh`）将 `unisrv` 更新检查重定向到 `https://forgeu1.vercel.app/api/device/firmware/latest`（除非 `[components] fork_upgrade` 为 `none`），仅发送非个人构建参数：`channel`、`version`、`fullversion`（基础 `/etc/FULLVERSION`）、`build_version` 和 `build_profile`。`libfirmware-imposter.so` 从重写的 `/latest` 请求及对同一源的后续请求（如 `/api/device/firmware/upgrade_desc` 和 `/api/device/firmware/current`）中移除 `Authorization` 标头。

ForgeU1 省略 `/etc/FIRMWARE_UPGRADE_URL`，在 Firmware Config 中隐藏旧版 `components.upgrade`，并在构建和启动时拒绝 `paxx12` / `snapmakeru1-extended-firmware.pages.dev` 镜像 URL。
