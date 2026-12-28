---
title: "RFID 格式与读取器设计"
---

# RFID 格式与读取器设计 {#rfid-format--reader-design}

Snapmaker U1 通过读取料盘上的 RFID 标签自动检测耗材属性。耗材装入进料器时读取标签，卸载耗材时清除数据。

**固件支持：**
- **原厂：**采用 Snapmaker 专有格式的 Mifare Classic 1K
- **扩展：**通过 OpenSpool、OpenRFID 或外部读取器支持自定义标签

OpenSpool 载荷格式和字段参考参见 [OpenSpool 格式设计](openspool.md)。

## 读取器 {#readers}

各检测系统或硬件读取器可识别的内容。

| 读取器 | 作者 | 硬件 | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | 支持 |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker（内置，默认） | [Snapmaker](https://github.com/Snapmaker) | 内置 | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | 内置 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| 外部 - wasikuss：[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 外部 — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| 外部 - baze：[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 外部 — ESP32-C3 + PN532，可通过浏览器刷机，[可打印外壳](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**说明：**

- **SpoolLink** 表示读取器即使无法解析标签内容
  （未知格式、加密或空白），也会向打印机报告标签 UID，因此仍可通过 [SpoolLink](../spoolman.md#apps) UID 关联查找料盘。
- Bambu 和 Creality 需要提供加密密钥（参见
  下方的 [Bambu / Creality 料盘配置](#enabling-openrfid)）。
- 外部读取器位于打印机外部，例如干燥箱上，
  并通过网络将标签推送到 U1。使用外部读取器时，请将 RFID 检测系统设为**外部**。许可证：wasikuss 为 MIT，baze 为 CC BY-NC 4.0。

## 应用 {#apps}

以下社区应用可创建和写入耗材标签。最快的方法是使用 PrintTag-Web：在 Android 的 Chrome 中打开，输入耗材详情，然后将 NTAG215/216 标签贴近手机。任何写入包含 JSON 的 NDEF（MIME 类型 `application/json`）的应用也可使用。

| 应用 | 作者 | 平台 | 读取 | 写入 | 厂商标签 | 源代码 | 支持 |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android（[Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)） | OpenSpool | OpenSpool，包括全部 U1 扩展字段 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID)（源代码） | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool | OpenSpool | Bambu、Snapmaker、QIDI、Anycubic、Elegoo、Creality | [GitHub](https://github.com/ni4223/SpoolPainter)（GPL-3.0） | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 推荐码：`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight 测试版](https://testflight.apple.com/join/Y4BmejQk)；从源代码构建） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE；Mifare Classic 和无法识别的标签仅支持 UID | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE | ELEGOO、OpenTag3D、Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid)（AGPL-3.0） | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool app](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android、iOS | OpenSpool（基本字段） | OpenSpool（基本字段） | – | [GitHub](https://github.com/spuder/OpenSpoolMobile)（源代码） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android（Chrome，Web NFC） | OpenSpool、OpenPrintTag | OpenSpool、OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web)（源代码） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)）、iOS（[App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)） | OpenPrintTag、OpenTag3D、OpenSpool、任意 NDEF | OpenPrintTag、OpenTag3D、OpenSpool、任意 NDEF | – | 闭源 | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows、macOS、Linux（桌面端，推荐 ACR122U USB NFC 读取器） | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager)（MIT） | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android（[Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)）、iOS（[App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)） | TigerTag | TigerTag | – | 闭源 | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS（[App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | - | 闭源 | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS（[App Store](https://spoolflux.dingdongclick.de/)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | - | 闭源 | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | OpenSpool（包括 `spool_id` 和 `subtype`） | – | 闭源 | — |

**说明：**

- 自定义标签仅可由运行 ForgeU1（或上游扩展固件）的 U1 读取。
- PrintTag-Web 需要 Android 上的 Chrome（Web NFC API）；不能在
  iOS、桌面版 Chrome 或其他浏览器上读写标签。
- 使用 **NFC Tools** 检查现有标签的类型和 NDEF 记录。
- 同时将标签关联到 Spoolman 料盘的应用列于
  [Spoolman 集成](../spoolman.md#apps)。

## 启用 OpenRFID {#enabling-openrfid}

OpenRFID 检测系统基于 [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) 项目，是 Snapmaker 内置耗材标签检测的替代方案。它增加了对多个厂商带标签料盘的支持。

如需启用，请进入 [firmware-config](../firmware_config.md) 网页界面，转到 **Snapmaker 组件 > 耗材检测**，选择 **OpenRFID** 或 **OpenRFID（强制通用厂商）**。

- **OpenRFID** - 按品牌和类型识别耗材。Snapmaker Orca 不识别的料盘会在 Snapmaker Orca 中隐藏。
- **OpenRFID（强制通用厂商）** - 与 OpenRFID 相同，但料盘标记为 Generic，因此始终显示在 Snapmaker Orca 中。
- **外部** - 完全禁用内置读取器，适用于[外部读取器](#readers)。

| 系统 | 默认启用 | 备注 |
|--------|-------------------|---------|
| Bambu | 否 | 需要额外配置（见下文） |
| Creality | 否 | 需要额外配置（见下文） |
| Anycubic | 是 | - |
| Snapmaker | 是 | - |
| Elegoo | 否 | 带 RFID 标签的 Elegoo 料盘读取不可靠 |
| [OpenSpool](https://openspool.io/) | 是 | - |
| [OpenTag3D](https://opentag3d.info/) | 是 | - |
| TigerTag | 是 | 完全离线的实现 |
| Qidi | 是 | - |
| [SpoolEase](https://spoolease.io/) | 否 | NTAG NDEF 标签；启用处理器后可使用 |

**Bambu / Creality 料盘配置**

Bambu 和 Creality 带标签料盘需要认证密钥。请将其添加到 OpenRFID 用户配置文件：

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

对于 **Bambu** 料盘：
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bambu“Support”料盘以标签上注明的基础材料名称（`PETG`、`ABS`、`PA` 或 `PLA`）和子类型 `Support` 加载。没有名称时使用 `PLA`。

对于 **Creality** 料盘：
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

编辑后重启打印机。

**启用默认禁用的标签系统**

部分标签格式默认禁用，例如因为读取不可靠。要启用，请在 `/oem/printer_data/config/extended/openrfid_user.cfg` 中删除标签处理器的 `#` 前缀：

```
# [elegoo_tag_processor]
```

[SpoolEase](https://spoolease.io/) 标签（NTAG NDEF）也受支持，但默认未启用。要使用，请将处理器添加到同一文件：

```ini
[spoolease_tag_processor]
```

## RFID 料架映射 {#rfid-holder-mapping}

在**耗材检测**下，四个方块显示从正面（触摸屏一侧）观察的实体料盘架及其分配的工具头。选择两个料盘架预览新分配，然后选择**应用交换**。每个工具头恰好分配给一个料盘架。页面重新读取映射前，控件保持禁用。如果日志显示设置已保存但服务重启失败，请刷新页面并在打印前重启打印机。重复交换会撤销更改。

映射存储在 `extended2.cfg` 中，与所选检测提供程序和 multiACE 模式无关。

- **Snapmaker：**对工具头的请求会读取其映射的实体料盘架，
  结果存储在该工具头名下。
- **OpenRFID：**生成的读取器槽位设置将选定的实体
  天线连接到映射的工具头。这些设置在 `openrfid_user.cfg` 之后加载，因此 Firmware Config 映射优先于其中自定义的 `slot_0_reader` 至 `slot_3_reader` 部分。OpenRFID 的其他选项（例如标签处理器密钥）不受影响。
- **外部：**仅选择外部检测时显示**外部读取器通道**
  选项。外部读取器通常在 API 的 `channel` 字段中发送目标工具头，因此默认设置保留该行为。只有当外部读取器发送料盘架索引时才选择**实体料盘架（应用映射）**。

更改映射会保存设置并重启 Klipper；OpenRFID 处于活动状态时也会重启。仅在没有打印任务运行时应用更改。

## RFID 读取器功率 {#rfid-reader-power}

如何选择设置：参见[指南](../firmware_config.md#rfid-reader-power-slots-3-and-4)。

槽位 3 和 4 共用一个读取器芯片（槽位 1 和 2 也是如此）。两者仅线圈选择不同，因此选择槽位 3 时，槽位 4 的线圈仍可能唤醒槽位 4 的标签，导致其与正确标签冲突或代替正确标签响应。在 [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) 中，槽位 3 受到槽位 4 上带标签料盘的影响，涉及 NTAG、Mifare Classic（Bambu Lab）和 Snapmaker 标签。标签位于料盘轮毂侧时未观察到反向影响，但在槽位 3 使用 Snapmaker 料盘时，仅降低槽位 3 功率会使槽位 4 无法读取，因此两个槽位一起降低功率。仅报告了槽位 3 和 4 的问题。

`reduced` 将槽位 3 和 4 的原厂 `rf_power` 选项设为 `low`（约为全功率的四分之一：CWGsP 0x10、CWGsN 0x4，为硬件上报告有效的值）；`stock` 不作更改。此设置适用于 Snapmaker 和 OpenRFID 检测，并存储在 `extended2.cfg` 中：

```ini
[rfid_power]
slot34: reduced
```

未设置或无效值表示 `stock`（会记录警告）。每次 Klipper 启动时，`extended/klipper/rfid_slot34_reduced.cfg` 会链接到存储的低功率配置（仅 Snapmaker 检测）或被移除。降低功率时，OpenRFID 会将功率设置应用到分配给实体料盘架 3 和 4 的工具头，即使跨侧交换后也是如此。这些设置在 `openrfid_user.cfg` 之前加载，因此自定义功率值仍优先。

自固件 2.2.0 起，Klipper 的 `[fm175xx_reader]` 具有每通道 `rf_power` 选项（`max`、`high`、`medium`、`low`）。`reduced` 将 `soc_ch_2_rf_power`（槽位 3）和 `soc_ch_1_rf_power`（槽位 4）设为 `low`。原厂配置将所有通道设为 `max`，但 `printer_v2.cfg` 例外，其槽位 3 设为 `medium`。因此，在这些板上使用 Snapmaker 检测时，`stock` 对槽位 3 表示 `medium`。OpenRFID 读取器不读取这些选项，`stock` 使用全功率。

高级：对于 Snapmaker 检测，在 `extended/klipper/` 中创建名称排序位于 `rfid_slot34_reduced.cfg` 之后的文件即可覆盖单个值，例如 `[fm175xx_reader]` 下的 `soc_ch_2_rf_power: medium`。对于 OpenRFID，请在 `openrfid_user.cfg` 的 `[gpio_enabled_rfid_reader slot_N_reader]` 上设置 `cw_gsp` / `cw_gsn`。

## 手动命令 {#manual-commands}

- 读取标签：`FILAMENT_DT_UPDATE CHANNEL=<n>`
- 清除标签数据：`FILAMENT_DT_CLEAR CHANNEL=<n>`
- 检查当前标签：`FILAMENT_DT_QUERY CHANNEL=<n>`
- 识别或写入标签：参见[写入标签](#writing-tags)

## 清除无标签料盘 {#clearing-a-spool-without-a-tag}

装载耗材但未找到标签时，槽位会保留先前标签或 Spoolman 设置的料盘。在 **Snapmaker 组件 > 耗材检测**下将**无标签时清除料盘**设为**启用**，可改为空置槽位。该设置为 `extended2.cfg` 的 `[components]` 下的 `rfid_clear_stale`，默认关闭。

- 它适用于 Snapmaker 检测，在装载耗材和每次 Klipper
  启动时生效。因此，通过 Spoolman 分配的无标签料盘会在每次 Klipper 启动时移除
- 有响应但无法读取的标签不会使槽位清空
- 用户设置的耗材会保留

## 写入标签 {#writing-tags}

以下命令默认关闭。在 [firmware-config](../firmware_config.md) 的 **Snapmaker 组件 > 耗材检测**下将 **RFID 标签写入器**设为**启用**；Klipper 将重启。该设置为 `extended2.cfg` 的 `[components]` 下的 `rfid_tag_writer`。

使用 Snapmaker 检测时，打印机通过自身读取器将 OpenSpool 标签写入 NTAG215 和 NTAG216。OpenRFID 或外部检测禁用 Klipper 读取器，因此不可用；此时命令返回 `built-in RFID reader is disabled`。`CHANNEL` 范围为 `0` 至 `3`，与 `FILAMENT_DT_UPDATE` 使用相同通道。

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` 报告标签的 `UID`、类型、
  内容（`empty`、`OpenSpool <brand> <type> <subtype> #<colour>` 或 `other data`）以及是否可写。读取器在 60 秒后停止。通道上没有标签时返回 `channel <n>: no tag`。无标签、读取失败和超时会在控制台报告，而不是作为命令错误，因为命令错误会在 U1 屏幕上引发机器异常。只有被拒绝的命令（例如读取器忙或正在打印）才是命令错误
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` 写入
  一条 OpenSpool 记录。可选项：`BRAND`（默认 `Generic`）、`SUBTYPE`、`MIN_TEMP`、`MAX_TEMP`、`BED_MIN_TEMP`、`BED_MAX_TEMP`、`ALPHA`（0 至 255）、`WEIGHT`（g）、`DIAMETER`（mm）、`ADDITIONAL_COLORS`（最多 4 个，以逗号分隔的 `RRGGBB`）、`OVERWRITE=1`。`UID` 和颜色只接受十六进制数字，颜色可选带 `#`，`UID` 可选带 `:` 分隔符。标签检查通过且开始写入页面时，命令返回 `writing tag <UID> (<n> pages)`，或返回拒绝信息。结束时会在控制台输出一次结果。如果检查超过 30 秒，命令返回 `checking tag <UID>`，随后以相同方式输出结果。读取器在 120 秒后于下一步停止写入并判定失败；如果最后一页已经写入，仍以写入成功结束。因超时停止的查看或写入以 `state` `failed` 结束
- `FILAMENT_TAG_CANCEL` 在下一页写入前停止正在运行的写入。查看
  无法取消：它会占用 G-code 队列直至结束

读取器完成上一个任务前会拒绝新命令，超时后也是如此。

进度位于 `filament_tag_writer` 打印机对象中：`state`（`idle`、`peek`、`writing`、`done`、`failed`、`cancelled`）、`channel`、`uid`、`progress`、`total` 和 `message`。

写入的标签不会加载到耗材槽位。运行 `FILAMENT_DT_UPDATE CHANNEL=<n>` 可将其作为普通标签读取。

规则：

- 除非 `print_stats` 报告 `standby`、`complete`、
  `cancelled` 或 `error`，否则命令会被拒绝。命令运行时、每次选择标签和每次检查读取之前，以及每次写入页面前都会检查状态、时间限制和 `FILAMENT_TAG_CANCEL`。这是尽力而为的保护，不存在打印启动锁：如果打印在写入页面期间开始，会在下一页之前检测到，因此一次页面写入，包括最后一次写入第 4 页，可能与打印启动重叠
- `UID` 必须是 `FILAMENT_TAG_PEEK` 报告的标签。只有读取器芯片计时器结束且
  没有响应或错误的唤醒才算无标签。碰撞（包括与计时器同时报告的碰撞）、因主机自身时间限制结束的唤醒、标签响应唤醒后的超时或任何其他错误都会结束任务，不再重试
- 页面写入或回读在收到 NAK、无响应或回读数据错误后会
  重试。此时发生碰撞或任何其他错误会结束任务且不重试，标签状态如下所述
- 通道 `0` 和 `1` 共用一个读取器芯片，`2` 和 `3` 也一样。
  同一对中的另一个通道必须无响应或返回其他标签的 `UID`；若为同一标签、碰撞或错误则拒绝
- 只写入 NTAG215 和 NTAG216：`GET_VERSION` 必须为
  `0004040201001103` 或 `0004040201001303`，能力容器必须为 `E1 10 3E 00` 或 `E1 10 6D 00`。NTAG213、其他类似 NTAG 的标签、MIFARE Classic、设置了锁定位的标签、密码保护从能力容器数据区内开始的标签（NTAG215 低于第 128 页，NTAG216 低于第 222 页）、启用 UID 或计数器镜像的标签、配置页无法读取的标签，或以 `E1` 开头的 `UID` 均会被拒绝
- 重试写入时会重新选择标签并再次检查另一通道，
  且 `GET_VERSION`、第 0 至 3 页、锁定页和配置页必须与首次检查一致。数据区必须包含检查时的数据及已写入的页面，而重试的页面必须包含旧数据或新数据；其他情况均视为另一张标签
- 只写入第 4 至 127 页，因此两种标签的记录均限制为
  496 字节。第 0 至 3 页、锁定字节、配置页和密码页绝不会写入
- 已有数据的标签在未指定 `OVERWRITE=1` 时会被拒绝。空标签指
  终止符之前的 TLV 仅包含 NULL TLV、长度为 3 的单字节锁定及内存控制 TLV 和空 NDEF 消息 TLV，且标签不能解析为 OpenSpool。检查会读取能力容器给出的整个数据区，NTAG215 为 496 字节，NTAG216 为 872 字节，尽管只写入第 4 至 127 页
- 首次写入前，会将新记录与标签的
  第 0 至 3 页及其后数据一起解析。先清空第 4 页，再写入第 5 页及之后的页面，最后写入第 4 页。对该计划中的每次页面写入，都会按普通扫描读取标签的方式（第 0 至 134 页）解析该页旧字节和新字节的所有混合情况，结果必须是旧内容、空内容或新记录。清空第 4 页依次尝试 `03 00 FE 00`、`FE 00 00 00`、`FE FE FE FE`，否则保持原样直到结束，选用第一个通过检查的方案。如果新记录无法解析或没有通过检查的清空方案，则任务停止，标签保持不变
- 每页写入后都会回读，最后会回读并解析
  整条记录。中途停止的写入，包括写入一半的页面，会使标签读取为原内容、空内容或新记录。`filament_protocol_ndef` 在完整标签镜像的第 3 页读取能力容器，因此会跳过看似能力容器的 `UID` 字节。遇到保留 TLV 类型或长度不是 3 的锁定或内存控制 TLV 时停止，并拒绝超出能力容器指定数据区的 NDEF 消息。位于该区域内但超出读取数据的 NDEF 消息（NTAG216 普通扫描时超过 520 字节）会返回其中完整的记录
- WRITE 帧等待标签响应 25 ms，超过 NTAG
  EEPROM 写入可能需要的 10 ms
- 标签访问在读取器线程的正常读取之间运行，不会
  更改耗材槽位或 `CARD_EVENT_TIME`

## 故障排查 {#troubleshooting}

**未检测到标签：**
- 确认标签为 NTAG213/215/216 或 Mifare Classic 1K — U1 硬件
  不支持 ISO15693 标签（OpenPrintTag）
- 将标签放在距读取器天线 1–3 cm 范围内
- 确保标签贴在靠近 U1 外壳的一侧，具体取决于料盘装载在打印机的哪一侧
- 如果存在厂商标签，例如 Bambu Lab 耗材标签，通常会干扰读取用户提供的标签（可以用铝箔胶带盖住厂商标签）
- 手动读取标签：先执行 `FILAMENT_DT_UPDATE CHANNEL=<n>`，再执行 `FILAMENT_DT_QUERY CHANNEL=<n>`
- 对于 OpenRFID 问题，打开 Fluidd 的 **Logs** 并获取 `openrfid.log`

**无法读取 NTAG 标签：**
- NTAG213/215/216 支持需要 ForgeU1；原厂固件仅
  支持采用 Snapmaker 专有格式的 Mifare Classic 1K
- NTAG213 有 144 字节的数据区。如果其中没有打印机可读取的记录，
  标签仍会报告其 `CARD_UID`
