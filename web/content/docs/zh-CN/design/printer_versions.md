---
title: "打印机版本"
---

# 打印机版本 {#printer-versions}

U1 有两种主板。`S60klipper` 读取主 MCU 的芯片型号并选择 Klipper 配置。`S99firmware-config` 读取相同型号并创建标志文件，使各功能能够区分主板。

| 标志 | 主 MCU | Klipper 配置 | X、Y 和 Z 驱动 |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240（X、Y）、TMC2209（Z） |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

芯片型号是 `/home/lava/bin/systemUpgrade.sh show-model mcu0` 输出的型号。它可能与固件文件名称不同：`printer-v1` 的原厂文件是 `at32f403a.bin`，但它报告 `stm32f103xe`。

## 其他型号 {#other-models}

其他型号均不生成标志，并记录包含型号的警告。`S60klipper` 仍会在其上使用 `printer.cfg` 启动 Klipper。要支持新主板，请将其型号添加到 `S99firmware-config` 中的 `detect_printer_version` 及上表。

## 标志存在的时机 {#when-the-flags-exist}

- `S99firmware-config` 每次启动时都会在 Web 界面之前创建其中一个标志。重启后标志消失。
- 如果无法读取型号，例如 Klipper 已停止且 MCU 已关闭，它会重试约 5 秒。
  无法识别的型号不会重试。
- 如果无法确定主板，它会记录警告并保留之前启动时的标志（如果有）。
- 没有标志时，仅适用于单一版本的功能保持隐藏。
- Klipper 在标志创建之前启动，因此不要在 `klipper.d` 钩子中使用它们。

## 标记功能 {#marking-a-feature}

在 `firmware-config` 函数中设置 `if`，使其仅在一个版本上显示：

```yaml
if: test -e /var/run/printer-v1
```

对 `gd32h757` 主板的功能使用 `printer-v2`。始终检查必须存在的标志，而不是检查另一个标志是否不存在。要与其他条件组合，请使用列表或 `any`/`all`（参见 [Firmware Config 函数](../development.md#firmware-config-functions)）。

`if` 只隐藏设置，不会删除该设置已创建的文件。

## 更改 Klipper 配置 {#changing-the-klipper-config}

对 `printer.cfg` 的补丁不适用于 `printer_v2.cfg`。请修补两个文件，并使用各自原厂文件中的引脚。`extended/klipper/` 中的文件在两者上都会加载，因此只能使用两者均有的节，除非创建它们的设置仅限一个版本。
