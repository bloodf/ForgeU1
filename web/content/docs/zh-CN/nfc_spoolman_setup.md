---
title: "NFC 标签和 Spoolman 设置指南"
---

# NFC 标签和 Spoolman 设置指南 {#nfc-tags--spoolman-setup-guide}

<sub>作者：[ni4223](https://github.com/ni4223)</sub>

在料盘上贴上 NFC 标签，打印机在装载时即可识别并填入品牌、材料和颜色，[Spoolman](https://github.com/Donkie/Spoolman) 则跟踪剩余耗材量。

**只想让打印机识别料盘**？无需 Spoolman。完成第 1 节，然后在第 3 节将耗材检测设为 OpenRFID，保持 Spoolman 集成关闭。接着直接转到[第 5 节](#5-writing-tags-without-spoolman)。

## 目录 {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. 启用 Spoolman 和耗材检测](#3-enable-spoolman-and-filament-detection)
- [4. 使用应用写入标签](#4-writing-tags-with-the-app)
- [5. 不使用 Spoolman 写入标签](#5-writing-tags-without-spoolman)
- [6. 耗材管理器](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

从 [ForgeU1 发布页面](https://github.com/bloodf/ForgeU1/releases)获取固件。打开 **Assets**，下载以 `_upgrade.bin` 结尾的文件，约 260 MB。无需下载源代码文件。

有关 OrcaSlicer 与 RFID 配置和 Spoolman 的集成，参见[配套插件和工具](plugins.md)（`u1control`、`spooler`、`spoolancer`）。

***本指南需要 ForgeU1（或上游 v1.6.0 及更高版本）。***

![GitHub 发布文件](screenshots/github-releases.png)

### 安装固件 {#installing-the-firmware}

参见[安装指南](install.md)。

在打印机上启用高级模式。该模式默认关闭，稍后访问设置页面时需要它。在触摸屏上进入**设置**并打开**维护**：

![设置页面，突出显示维护](screenshots/advanced-mode-1-maintenance.png)

然后打开**高级模式**，将其启用并重启打印机：

![维护页面，突出显示高级模式](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

如果只想让打印机识别料盘，请跳过此步骤，参见顶部的说明。

Spoolman 是耗材数据库。它不属于固件，需要自行运行。作者使用 Raspberry Pi，但 NAS、旧笔记本电脑、迷你电脑或台式机均可。唯一的实际要求是在打印时保持其开机，否则打印机无法查询。

继续之前，请按照 [Spoolman 安装指南](https://github.com/Donkie/Spoolman/wiki/Installation)完成设置。完成后会有一个位于 `http://<server-ip>:7912` 的网页。完成后返回本指南。

打印机通过网络与其通信，因此打印机必须能够访问它，仅笔记本电脑能够访问是不够的。也请为该设备设置固定 IP 或在路由器上保留地址，否则地址更改后打印机将不再找到料盘，且不会提示。

## 3. 启用 Spoolman 和耗材检测 {#3-enable-spoolman-and-filament-detection}

在浏览器中打开 `http://<printer-ip>/firmware-config/`。打印机 IP 可在触摸屏的网络设置中找到，格式类似 `192.168.1.50`。如果页面无法加载，说明尚未开启高级模式，请返回第 1 节。

![查找打印机 IP 地址](screenshots/printer-ip.png)

在 Firmware-config 中转到**设置** > **集成**。

![Firmware Config 设置](screenshots/snapmaker-components.png)

**耗材检测**。设为 **OpenRFID**。它能读取比原厂读取器多得多的标签格式，包括 Bambu、Elegoo、Creality 等厂商的原厂标签。详见 [RFID 格式与读取器设计](design/rfid.md)。

**通过 Fluidd/Mainsail 使用 AFC Lite**。设为**启用**。这会在 Fluidd 或 Mainsail 中显示四个通道，显示每个通道装载的料盘。参见 [AFC-Lite](afc-lite.md)。

**Spoolman 集成**。设为**启用**，并输入第 2 节中的 Spoolman 地址，包含 `http://` 和端口：

```
http://192.168.1.100:7912
```

保存前打印机会检查是否能访问 Spoolman，因此出现错误表示地址不正确或 Spoolman 未运行。保存成功后，Klipper 和 Moonraker 会自行重启，数秒后恢复。无需重启设备。

## 4. 使用应用写入标签 {#4-writing-tags-with-the-app}

购买 **NTAG215** 或 **NTAG216** 标签。

***U1 随附的 SnapSpeed 料盘已有 Snapmaker 标签，因此可以在新标签到货前检查读取和映射流程。***

以下步骤使用作者开发的 [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app) 应用。

其他社区应用也有类似功能，列于[社区应用页面](spoolman.md#apps)。

### 将应用连接到 Spoolman {#point-the-app-at-spoolman}

打开 **Settings**，粘贴 Spoolman 地址，然后点击 **Save**。

### 为新料盘写入标签 {#tag-a-new-spool}

1. 填写**品牌**、**材料**和**颜色**。
2. 将空白标签贴近手机。

应用会一次完成在 Spoolman 中创建料盘和写入标签。

### 为 Spoolman 中已有的料盘写入标签 {#tag-a-spool-thats-already-in-spoolman}

1. 打开料盘选择器并在搜索框中输入。材料、品牌和颜色
   均可用于搜索。
2. 选择料盘，然后将标签贴近手机。

| 设置 | 新料盘 | 搜索 |
|---|---|---|
| ![SpoolPainter 设置，Spoolman URL](screenshots/spoolpainter-settings.png) | ![SpoolPainter 主屏幕](screenshots/spoolpainter-main.png) | ![搜索料盘选择器](screenshots/spoolpainter-search.png) |

### 两侧各贴一个标签 {#put-a-tag-on-each-side}

读取器位于打印机外壳内，只有标签朝向读取器时才能读取。首次写入后，应用会提供配对另一个标签的选项。

*标签可以重复使用，无需先解除映射。如果标签已属于另一个料盘，应用会在写入时询问，并将其转移到新料盘。*

### 厂商标签 {#vendor-tags}

Bambu、Snapmaker、QIDI、Anycubic、Elegoo 和 Creality 标签可被读取并自动填充表单。配对通过 UID 完成，不会向芯片写入数据。

Bambu 和 Creality 各需先在 **Settings** 中完成一次设置。

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. 不使用 Spoolman 写入标签 {#5-writing-tags-without-spoolman}

不使用 Spoolman 也能识别料盘。在 **Settings** 中将 Spoolman 地址留空，料盘和耗材选择器就会消失，只保留耗材字段。

填写这些字段，点击 **Write to NFC**，然后将标签贴近手机。打印机直接从标签读取耗材详情。此方式没有 Spoolman 的库存和剩余重量跟踪功能。

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. 耗材管理器 {#6-filament-manager}

打开 `http://<printer-ip>/filament/` 查看打印机识别到的装载状态。每个挤出机都有一张卡片，显示读取到的品牌、材料和颜色，以及表示数据来源的标记：标签、Spoolman 或手动输入。

![耗材管理器](screenshots/filament-manager.png)

**读取料盘标签**会重新读取全部四个通道，更换料盘后可用于检查标签是否生效。如果已连接 Spoolman，每张卡片还会显示 **⊕ 料盘**按钮，以便手动选择。
