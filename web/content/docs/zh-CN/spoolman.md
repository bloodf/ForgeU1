---
title: "Spoolman 集成"
---

# Spoolman 集成 {#spoolman-integration}

通过 [Spoolman](https://github.com/Donkie/Spoolman) 自动同步耗材元数据并跟踪料盘。

> 首次设置？请参见
> [NFC 标签和 Spoolman 设置指南](nfc_spoolman_setup.md)。

## 提供的功能 {#what-it-provides}

- 通过 ID 或 RFID 卡 UID 查找 Spoolman 料盘，并将其
  元数据（厂商、材料、变体、颜色）应用于挤出机通道。
- 自动将 RFID 卡 UID 与料盘关联，因此扫描
  已知卡片时无需手动操作即可加载其耗材。
- 当后续读取该通道时未发现标签，会清除先前通过卡片加载的料盘，
  避免屏幕和活动料盘继续显示已移除的料盘。通道上没有卡片时使用 `SET_SPOOL_ID` 分配的料盘会保留，标签响应但无法读取的料盘也会保留。由**标签缺失时清除料盘**控制（`extended2.cfg` 中 `[spoolman]` 下的 `clear_missing_card`，默认启用）。
- 在 Moonraker 中跟踪活动料盘，以便 Spoolman 在打印时更新剩余
  耗材重量。
- 在 Moonraker 作业历史的 `auxiliary_data` 中，通过 `spool_usage` 按料盘 ID 记录用量（毫米）。跳过未分配料盘的通道。这项记录不会在 Spoolman 中重复扣减耗材。

## 截图 {#screenshots}

**耗材管理器**（`/filament/`）会协调各通道的官方标签数据、用户设置的耗材、活动 Spoolman 料盘和原始 RFID 标签：

![耗材管理器](screenshots/filament-manager.png)

## 启用 {#enabling}

在 [firmware-config](firmware_config.md) 网页界面的**设置 > 集成 > Spoolman 集成**下启用，并输入包含协议和端口的 Spoolman URL（例如 `http://192.168.1.100:7912`）。将同一开关设为**禁用**即可关闭。

## 创建料盘 {#creating-a-spool}

**Spoolman** 对话框的**创建**标签页为检测到的标签创建并分配新料盘。对于尚未分配料盘且标签报告 UID 的任何通道，该选项均可用；已有料盘的通道应改为分配料盘。标签包含厂商、材料、颜色等数据时会预填表单；空白或第三方标签使用选色板默认值并需手动填写，然后通过 UID 链接到新料盘。耗材名称和密度会随所选材料、子类型和颜色变化，直至手动编辑。表单使用与**用户**相同的选色板，直径、密度和温度位于**高级**下。

![创建标签页，根据检测到的标签预填](screenshots/filament-manager-spoolman-create-spool.png)

提交时会再次检查 UID 归属：如果标签已属于某个料盘，将分配该料盘而非创建重复项。使用[原生标签](#card-uid-storage)时，标签会在新料盘创建后立即与其关联；否则存储在 `card_uids` 中。

## 分配料盘 {#assigning-a-spool}

卡片的 **Spoolman** 按钮打开的**分配**标签页列出每个料盘存储的卡片 UID。已分配给该挤出机的料盘排在最前，其次是与检测到的标签具有相同耗材（厂商、材料、变体和颜色相同）的料盘，列于**建议的料盘**下。可用它存储料盘的第二个标签，或将空白标签关联到现有料盘。将鼠标悬停在卡片的 Spoolman 标记上可列出料盘存储的 UID。

![分配标签页，建议的料盘列在最前](screenshots/filament-manager-spoolman-suggested-spools.png)

## 卡片 UID 存储 {#card-uid-storage}

SpoolLink 将 RFID 卡与料盘的对应关系记录在两个存储位置之一，可在 firmware-config 的 **Spoolman 标签存储**下选择。启用 Spoolman 集成后会显示该设置。原生标签为实验性功能。

- **Card UIDs**（默认）— `card_uids` 料盘额外字段。适用于所有
  Spoolman 版本和[下方](#apps)列出的所有应用。
- **Spoolman 原生标签** — Spoolman 的 NFC/RFID 标签，显示在料盘的
  **Tags** 部分。需要 Spoolman v0.27.0 或更高版本，以及支持原生标签的应用；[不受支持的应用](#not-supported-apps)将无法再找到料盘。

切换时会将所有现有关联移至新存储位置并从旧位置清除，期间 Moonraker 停止运行。列在多个料盘上或无法迁移的卡片会保留原位并报告；请在 Spoolman 中修复，然后在 firmware-config 的故障排除下运行**重试 Spoolman 标签迁移**。迁移到原生标签时，如果卡片已作为标签关联到其他料盘，会删除该卡片的 `card_uids` 条目，因为该标签是较新的关联。耗材管理器使用相同的存储位置。

该设置以 `tag_store`（`card_uids` 或 `native`）存储在 `extended2.cfg` 的 `[spoolman]` 部分。手动编辑会切换存储位置，但不会迁移任何关联。

## 卡片缓存 {#card-cache}

SpoolLink 将每张扫描卡片上次查找到的料盘保存在 `/oem/printer_data/config/extended/spoollink/<UID>.json` 中。仅在扫描卡片时无法访问 Spoolman 才使用缓存。

条目会过期，避免不再使用的卡片永久保留。条目连续 14 天未写入时会被删除。

**时间以 Spoolman 的时钟计算，而非打印机时钟**。打印机时钟可能不正确或未同步（NTP 无法访问、没有电池供电的时钟），这可能导致条目过早删除或永久保留。每个 Spoolman 响应都在 `Date` 标头中包含其时间，SpoolLink 使用该时间：

- 每次成功扫描都会覆盖该卡片的条目，并将其文件
  修改时间（`mtime`）设为该响应中的 Spoolman 时间。写入条目不依赖于此；如果设置时间失败，条目仍会写入
- 新一天的首个 Spoolman 响应（按 Spoolman 的 UTC 日历）会启动
  过期清理，删除超过 14 天的条目。Klippy 就绪时，SpoolLink 会向 Spoolman 请求时间（`GET /api/v1/info`），因此首次清理无需等待扫描。此后，每次午夜后首次成功访问 Spoolman 的扫描会启动下一次清理，因此持续运行多日的打印机也会进行清理
- 清理运行不等待 Spoolman 或扫描，也不会与
  缓存条目写入交错进行。Spoolman 无法访问时不会删除任何内容。如果 Klippy 就绪时 Spoolman 未运行，首次清理会在首次成功访问它的扫描时启动
- 更新后的首次清理只会将现有条目的 `mtime` 设为
  Spoolman 时间，使其 14 天期限从此时开始。缓存目录中的标记文件 `.spoolman-time` 记录此操作已完成。无法设置 `mtime` 的条目会被跳过并发出警告，不影响其他条目
- 如果响应中没有可用的 `Date` 标头（例如代理
  移除了该标头），任何条目都不会过期，缓存保持不变

启用 **Spoolman 卡片缓存清理**（默认启用）时，SpoolLink 还会在每次 Klipper 就绪时将缓存与 Spoolman 比较。料盘已变化的条目会重写。不再属于任何活动料盘的卡片条目会被删除，例如料盘已归档或标签已转移时，以防 Spoolman 无法访问时此类卡片解析到旧料盘。属于多个料盘的卡片保持不变。无法读取 Spoolman 或其返回 1000 个及以上料盘时，不会更改任何内容。该设置为 `extended2.cfg` 的 `[spoolman]` 部分中的 `cache_reconcile`。

14 天未扫描的卡片将不再存在于缓存中。如果下次扫描时无法访问 Spoolman，则无法离线解析该卡片。

## 耗材数据 {#filament-data}

SpoolLink 将 Spoolman 耗材的厂商、材料、变体和颜色应用于挤出机通道。

### 变体 {#variant}

耗材额外字段 `variant` 设置子类型。该字段为空时，Snapmaker 耗材的子类型为 `Basic`，其他所有厂商的子类型为空。输入 `-` 或 `none` 也可让 Snapmaker 耗材的子类型为空。

启用**保留标签子类型**（默认启用）时，空的 `variant` 会使用扫描标签中存储的子类型（如果有）。`variant`、`-` 和 `none` 仍优先。该设置为 `extended2.cfg` 的 `[spoolman]` 部分中的 `keep_tag_subtype`。

### 颜色 {#colors}

打印机最多存储 5 种颜色。Spoolman 耗材的更多颜色会被忽略。

启用 **Spoolman 透明度和渐变**（默认启用）时，还会应用另外两个值：

- **透明度**。Spoolman 将颜色存储为 `RRGGBB` 或 `RRGGBBAA`，其中
  最后两位是 alpha。它以 `ALPHA` 的形式应用。6 位颜色不透明（`0xFF`）。打印机每种耗材只有一个 alpha 值，因此多色耗材使用第一种颜色的 alpha。
- **多色方向**。Spoolman 的 `multi_color_direction` 设置
  `MULTI_MODE`：`coaxial` 使用 `1`（渐变），`longitudinal` 或未设置时使用 `0`（分段）。

禁用时，`ALPHA` 为 `0xFF`，`MULTI_MODE` 为 `0`。该设置为 `extended2.cfg` 的 `[spoolman]` 部分中的 `extended_colors`。

## 重复标签保护 {#duplicate-tag-guard}

RFID 读取器可能读到相邻槽位料盘的标签。启用 **Spoolman 重复标签保护**（默认启用）时，SpoolLink 会忽略已在其他工具头上的标签并记录警告，避免第一个料盘被重复分配。移动料盘后，清除原工具头即可解析其标签。手动分配料盘从不受阻止。

此保护覆盖 SpoolLink 分配的内容。标签本身存储的耗材数据由 Klipper 应用，不受过滤。

禁用此功能可通过同一标签将一个料盘分配给多个工具头。该设置为 `extended2.cfg` 的 `[spoolman]` 部分中的 `duplicate_uid_guard`。

## 在 Fluidd 中选择料盘 {#selecting-a-spool-in-fluidd}

在 Fluidd 或 Mainsail 的 Spoolman 面板中选择料盘会设置 Moonraker 的活动料盘。默认情况下，SpoolLink 会将其改回活动工具头的料盘。

启用**分配在 Fluidd 中选择的料盘**（默认关闭）时，所选料盘会分配给活动工具头，效果与 `SET_SPOOL_ID` 相同：应用耗材数据，并将该工具头上的标签关联到料盘。

- 已在某个工具头上的料盘不会分配给另一个工具头
- 清除活动料盘不会清除工具头。请使用
  `SET_SPOOL_ID SPOOL_ID=0` 或耗材管理器
- 如果无法分配料盘，活动料盘会恢复为
  工具头的料盘，错误记录在 `moonraker.log` 中

该设置为 `extended2.cfg` 的 `[spoolman]` 部分中的 `fluidd_assign`。

## 位置镜像 {#location-mirroring}

启用**镜像 Spoolman 位置**时（位于**设置 > 集成**下，默认关闭），SpoolLink 会使每个料盘的 Spoolman 位置与其装载的工具头保持一致：

- 在挤出机 `T<n>` 上装载料盘会将其 Spoolman 位置设为
  `<printer> T<n>`（替换任何先前位置，包括手动设置的位置），因此 Spoolman 和任何 Spoolman 应用中的位置列都会显示料盘的实际位置，即使 OrcaSlicer 已关闭且直接在打印机上扫描标签也是如此。
- 卸载料盘时会清除其位置，但仅当该位置仍
  指向该工具头时（`<printer> T<n>`）。手动设置的位置（如“抽屉”、架子或另一台打印机的槽位）在卸载时会保留。
- `print_task_config.filament_spool_id` 仍是读取
  各工具头上料盘的权威数据来源；此功能只写入 Spoolman 的位置列。所有 Spoolman 写入均为尽力而为：失败会记录日志，绝不会中断绑定。
- 与 Spoolman 的连接恢复时，会再次写入已装载料盘的
  位置。在此期间卸载的料盘会保留旧位置。

打印机名称默认为打印机主机名。启用该设置时可输入其他名称，或留空以恢复使用主机名。它以 `printer_name` 存储在 `extended2.cfg` 的 `[spoolman]` 下。由于此功能在打印机的 Moonraker 中运行，它同样覆盖 RFID 扫描、`SET_SPOOL_ID` 和 OrcaSlicer 绑定 — u1control OrcaSlicer 插件提供同样的可选功能（[bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)），但仅在 OrcaSlicer 打开时触发。

## 应用 {#apps}

有关与 ForgeU1 和 Spoolman 配套的 OrcaSlicer 插件和硬件（`u1control`、`spooler`、`orca_print_calculator`、`spoolancer`），参见[配套插件和工具](plugins.md)。

以下社区应用支持 SpoolLink，装载耗材时扫描标签即可自动查找其料盘。不支持 Spoolman 原生标签的应用单独列为[不受支持](#not-supported-apps)。

| 应用 | 作者 | 平台 | 读取 | SpoolLink 支持 | 旧版料盘 | Spoolman 标签 | 源代码 | 支持作者 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android（[发布版](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest)；或从源代码构建） | OpenSpool；通过 UID 读取任意标签（NTAG、Mifare Classic） | 参考实现 — 通过 UID 将标签关联到料盘，从 OpenSpool 标签预填 | ✅（参见说明） | ✅（参见说明） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps)（GPL-3.0） | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS（[发布版](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA — 通过 AltStore 等工具侧载；从源代码构建需要付费 Apple Developer 账号以获取 NFC 权限） | OpenSpool；通过 UID 读取任意标签（仅 NTAG — iOS 不支持 Mifare Classic） | 参考实现 — 通过 UID 将标签关联到料盘，从 OpenSpool 标签预填 | ✅（参见说明） | ✅（参见说明） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps)（GPL-3.0） | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool；Bambu Lab、Snapmaker、QIDI、Anycubic、Elegoo、Creality（厂商解码并预填；Bambu Lab 和 Creality 各需品牌密钥）；通过 UID 配对任意标签 | 将标签关联到料盘；创建并配对料盘、多标签绑定、厂商标签配对 | ✅（参见说明） | ✅（参见说明） | [GitHub](https://github.com/ni4223/SpoolPainter)（GPL-3.0） | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 推荐码：`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight 测试版](https://testflight.apple.com/join/Y4BmejQk)；或从源代码构建） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE；通过 UID 读取其他任意标签（包括 Mifare Classic） | 将标签 UID 关联到料盘，包括只能通过 UID 关联的 Mifare Classic 及其他无法读取内容的标签 | – | ✅（参见说明） | [GitHub](https://github.com/marko-p/SpoolKid)（AGPL-3.0，参见说明） | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android（[发布版](https://github.com/GeorgHo/SpoolStudio/releases/latest)） | OpenSpool；Bambu Lab（使用用户提供的密钥）；旧版 Spool Studio 标签（用于转换）；通过 UID 读取任意标签 | 通过 NFC 卡 UID 将标签关联到料盘；写入兼容 Paxx12 的 OpenSpool 标签并显示打印机报告的工具头状态 | ✅（参见说明） | ✅（参见说明） | [GitHub](https://github.com/GeorgHo/SpoolStudio)（MIT） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | 读写时通过 UID 将标签关联到料盘，存入 `card_uids`，并在 Spoolman 0.27.0+ 中存为 Spoolman 原生标签；写入兼容 Paxx12 的 OpenSpool 标签；每个料盘支持多个标签；将标签用于其他料盘时会转移其 UID | ✅（参见说明） | ✅ 据作者说明（参见说明） | 闭源 | — |

### 不受支持的应用 {#not-supported-apps}

这些应用不支持 Spoolman 原生标签，只将关联存储在 `card_uids` 中。仅当[卡片 UID 存储](#card-uid-storage)设为 **Card UIDs**（默认）时可用；切换到 **Spoolman 原生标签**后将无法找到料盘。

| 应用 | 作者 | 平台 | 读取 | SpoolLink 支持 | 旧版料盘 | Spoolman 标签 | 源代码 | 支持作者 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows、Linux（桌面端，ACR122U USB NFC 读取器；[发布版](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)） | OpenSpool（NTAG）；Mifare Classic 仅支持 UID | 将标签关联到料盘（每个料盘最多 2 个标签） | ✅（参见说明） | **不支持** — 仅 `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger)（MIT） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | 自托管（Windows；[发布版](https://github.com/MKloberg/3dmrp/releases/latest)），手机通过 Android 上的 Chrome 使用 | 通过 UID 读取任意标签（Web NFC 扫描选择；不解析内容） | 打印农场管理器 — 将标签关联到料盘，NFC 扫描选择；还提供 AFC 通道控制和 U1 触摸屏镜像 | –（参见说明） | **不支持** — 仅 `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp)（源代码，无许可证） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### 应用说明 {#app-notes}

- **旧版料盘**表示应用将旧标签转换为 SpoolLink
  关联，使 SpoolLink 出现之前贴标的料盘仍可被查找：
  - **SpoolLink 应用**（Android 和 iOS）— 带有 OpenSpool
    `spool_id` 的扫描标签会自动关联到对应料盘。
  - **SpoolPainter** — 带有 OpenSpool `spool_id` 的扫描标签
    会查找其料盘并提供重新配对选项。
  - **SpoolTagger** — 启动时一次迁移整个 Spoolman
    库。
  - **FilaSpool** — 读取 OpenSpool、OpenPrintTag 和 OpenTag3D 标签；
    如果扫描标签的 `spool_id` 属于其
    Spoolman 关联料盘之一，则会将该标签 UID 注册到料盘，
    因此无需重写以前写入的标签。没有 `spool_id` 的标签
    （包括 OpenTag3D）会读取耗材数据，但不会关联。
  - **3DMRP** — 自 v0.8.1 起写入当前格式；旧关联
    在下次重新扫描时更新。
  - **Spool Studio** — v3 确认后可转换由其旧版
    （SpoolLink 之前）料盘 ID 格式写入的标签；v2 稳定版仍
    可用于 SpoolLink 之前的旧固件。
- **Spoolman 标签**表示应用可读取和写入 Spoolman 原生 NFC/RFID
  标签（Spoolman v0.27.0 或更高版本），因此当[卡片 UID 存储](#card-uid-storage)设为 **Spoolman 原生标签**时仍可用。除另有说明外，请将应用设为与打印机相同的存储位置：打印机只读取一个位置。
  - **SpoolLink 应用**（Android 和 iOS）— 从 v0.2.0 起，**Settings → Tag
    Storage** 可选择 **Card UIDs**（默认）或 **Spoolman native tags**；
    只读取和写入所选存储位置。
  - **SpoolPainter** — 从 v2.5.0 起，**Settings → Spoolman tag storage** 可选择
    **Card UIDs**（默认）或 **Spoolman native tags**；仅读写所选
    存储位置。切换时会将关联复制到新位置并
    保留旧关联。
  - **SpoolKid** — 从 v0.24 起，两个存储位置各有独立开关；
    读取时原生标签优先，可在 Settings 中复制两者之间的关联。从
    v0.37 起会启用打印机读取的存储位置并将关联复制到该位置。
  - **Spool Studio** — 从 v3.1.0 起支持。从 v3.1.3 起，每个服务器可设置
    同时使用两个存储位置（默认，读取时原生标签优先）、仅使用
    `card_uids` 或仅使用原生标签。Settings 也可将 `card_uids` 关联复制
    到原生标签。
  - **FilaSpool** — 在 Spoolman v0.27.0 或更高版本上写入两个存储位置，因此
    适用于打印机的任一设置。这是作者的
    说明；应用为闭源，无法核实。
- **源代码**：除 FilaSpool 外，每个应用最新发布版的源代码均
  公开。
  - **SpoolKid** — 至 v0.9 为 MIT 许可的开源软件，此后私下开发。
    自 v0.34（2026 年 11 月）起再次公开源代码，现使用 AGPL-3.0。
  - **3DMRP** — 仓库公开，但没有许可证文件。
- 3DMRP 的 Android 支持指基于 Chrome 的移动端 NFC 客户端（Web NFC
  API）；打印农场服务器本身仅在 Windows 上运行。
- 将耗材数据（材料、颜色、温度）写入标签的应用
  列于 [RFID 格式与读取器设计](design/rfid.md#apps)。

## 外部读取器 {#external-readers}

社区硬件读取器将检测到的标签推送到打印机内置读取器使用的同一 `filament_detect/set` webhook。要通过 UID 将标签解析为 Spoolman 料盘，读取器必须报告每个检测到的标签的 UID — 即使无法读取其内容也要报告 — 与 [OpenRFID](design/rfid.md#enabling-openrfid) 无法解析标签时回退到仅报告 UID 的方式相同。不带 `info` 的调用会保留槽位中现有卡片。如需清除槽位，请发送空的 `info` 和 `"clear": 1`，参见[设置语义](design/filament_detect.md#set-semantics)。

| 项目 | 作者 | SpoolLink 支持 | 源代码 | 支持作者 |
|---------|--------|--------------------|--------|---------------------|
| 外部 - wasikuss：[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 部分支持 — 仅当标签内容通过 OpenSpool JSON 验证时才报告；无法读取、空白或厂商格式的标签从不报告，因此无法通过 UID 查找这些料盘 | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader)（MIT） | — |
| 外部 - baze：[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 完全支持 — 默认报告每个检测到的标签的 UID（“仅 UID”模式）；可选择切换到同时发送 OpenSpool 元数据的完整读取模式，但会跳过无效的 OpenSpool 标签 | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader)（CC BY-NC 4.0） | — |

两种读取器的硬件和设置详情参见 [RFID 格式与读取器设计](design/rfid.md#readers)。

## GCode 命令 {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

将 Spoolman 料盘分配给挤出机通道。读取通道的 RFID 卡 UID，将其绑定到料盘（以便下次扫描时自动查找），并将耗材元数据应用于通道：

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| 参数 | 默认值 | 说明 |
|-----------|---------|-------------|
| `LANE` | — | 通道名称（例如 `E0`）；启用 [AFC-Lite](afc-lite.md) 时通过它解析，否则从名称本身解析 |
| `CHANNEL` | — | 挤出机通道索引（`0`-`3`），用于替代 `LANE` |
| `SPOOL_ID` | `0` | Spoolman 料盘 ID；`0` 清除分配并解除通道卡片与 Spoolman 的关联，因此下次扫描不会重新分配 |

该宏由 Spoolman 集成本身提供，因此只要启用 Spoolman 就可用，无论是否使用 AFC-Lite。安装 AFC-Klipper-Add-On 时（Klipper 的 `extras` 中存在 `AFC_utils.py`）不会提供该宏，因为它有自己的 `SET_SPOOL_ID`。

作为 G-code，它会等待仍在运行的命令，例如耗材装载。[分配端点](#assign-endpoint)则不会等待。

## 分配端点 {#assign-endpoint}

`POST /server/spoollink/assign`（JSON-RPC `server.spoollink.assign`）无需 G-code 即可完成与 `SET_SPOOL_ID` 相同的操作，因此在挤出机装载期间也可使用。耗材管理器使用此端点。

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| 参数 | 默认值 | 说明 |
|-----------|---------|-------------|
| `channel` | — | 挤出机通道索引（`0`-`3`） |
| `spool_id` | — | Spoolman 料盘 ID；`0` 清除分配并解除卡片关联 |
| `card_uid` | `""` | RFID 卡 UID 的十六进制值；为空时使用通道上的卡片 |

应用料盘后，它会返回 `channel`、`spool_id` 和使用的 `card_uid`，或返回错误。与 `SET_SPOOL_ID SPOOL_ID=0` 不同，清除操作不会重置挤出机的流量校准。

料盘必须存在：如果 Spoolman 未返回请求的料盘，则不会应用任何内容，即使卡片关联到其他料盘也是如此。

## 料盘丢失日志 {#spool-drop-log}

如需查找工具头丢失料盘的原因，请启用 **Spoolman 料盘丢失日志**（`extended2.cfg` 的 `[spoolman]` 部分中的 `log_spool_drops`，默认关闭）。每当工具头的料盘 ID 变为 `0` 时，包括 Klipper 重启后，都会向 `moonraker.log` 写入一行：

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` 是通道（`0`-`3`），`spool_id` 是原有料盘。其他值为丢失时的状态。

## 故障排查 {#troubleshooting}

### Fluidd 中的 Spoolman 实时更新不工作 {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd 报告“Live updates from Spoolman aren't working”，Spoolman 日志显示 `Refused a websocket handshake from an untrusted origin`。浏览器为获取这些更新直接连接 Spoolman，而 Spoolman 拒绝来自其他地址提供的页面。

在 Spoolman 环境中将 `SPOOLMAN_CORS_ORIGIN` 设为打开 Fluidd 或 Mainsail 使用的地址，包括 `http://`，然后重启 Spoolman。多个地址用逗号分隔：

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` 允许所有地址，这会让访问过的任何网站读取和修改 Spoolman 数据。仅在可信网络上使用。参见 [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703)。

## 已知冲突 {#known-conflicts}

- **SpoolLink 之前残留的 Spoolman 宏**。如果在切换到 SpoolLink 之前
  曾手动配置 Spoolman（例如使用包含 `CHANGE_SPOOL` 和相关宏的社区 `spoolman_multi_tool` 风格 Klipper 包含文件），该文件会与集成冲突，可能导致 Klipper 无法启动，并出现如下错误：

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  在此处启用 Spoolman 前，请重命名或删除旧包含文件（例如添加 `.bak` 后缀）。已报告的案例和解决方法参见 [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479)。

## 限制 {#limitations}

- 打印机必须能够通过 HTTP 访问 Spoolman。
- 创建和 RFID 分配需要 Spoolman 当前的 v1 API。
- UID 归属检查使用与 SpoolLink 相同的 1000 个候选料盘限制。
- 未关联料盘的扫描卡片只会记录在
  `moonraker.log` 中，不会显示在 Klipper 控制台。

有关通信格式、自定义字段和组件流程，参见[设计说明](design/spoolman.md)。有关显示 `spool_id` 的 AFC 通道状态，参见 [AFC-Lite](afc-lite.md)。
