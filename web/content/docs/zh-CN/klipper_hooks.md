---
title: "Klipper 打印钩子"
---

# Klipper 打印钩子 {#klipper-print-hooks}

ForgeU1 修改 `fluidd.cfg`，为 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 添加钩子系统。功能和自定义宏无需修改原厂宏即可响应打印生命周期事件。

## 工作原理 {#how-it-works}

当 `print_hooks` 已加载时，修改后的宏会在 `PRINT_START` 末尾、`PRINT_END` 中以及 `CANCEL_PRINT` 中调用 `RUN_PRINT_HOOKS`（由 `klippy/extras/print_hooks.py` 提供）。每个匹配的 `gcode_macro` 独立运行：失败的钩子会记录错误并输出控制台消息，但不会中止后续钩子、`TURN_OFF_HEATERS` 或 `CANCEL_PRINT_BASE`。

| 事件 | 钩子前缀 | 调用时机 |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | 原始操作**之后** |
| `PRINT_END` | `_PRINT_END_` | 原始操作**之前** |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | `CANCEL_PRINT_BASE`、`M400` 和 `TURN_OFF_HEATERS` **之后** |

`_PRINT_END_` 在停放和关闭加热器之前运行，以便清理钩子在关闭前完成。`_CANCEL_PRINT_` 在 `CANCEL_PRINT_BASE`、`M400` 和 `TURN_OFF_HEATERS` 之后运行，因此取消钩子执行时加热器已经关闭。

可在 Firmware Config 的 **调整 > Klipper 生命周期钩子**中启用或禁用此功能（`extended/klipper/01_print_hooks.cfg` 中的 `[print_hooks] enabled`）。

## 注册钩子 {#registering-a-hook}

在 Klipper 加载的任意 `.cfg` 文件中创建带有匹配前缀的 `gcode_macro`。建议放在 `extended/klipper/` 中。

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

无需修改现有宏。钩子在运行时从当前配置中发现。

## 钩子顺序 {#hook-ordering}

钩子通过 `printer.lookup_objects('gcode_macro')` 发现，并按宏名称的字母顺序执行。如果钩子之间的顺序很重要，请在宏名称中使用数字前缀（例如 `_PRINT_END_10_SPOOLMAN`、`_PRINT_END_20_NOTIFY`）。

## 传递参数 {#passing-parameters}

钩子不接收参数。如果钩子需要切片软件提供的值（例如热床温度），请从 `printer.configfile.settings` 或共享的 `gcode_macro` 变量读取。

## 示例：腔体 LED {#example-cavity-led}

打印开始时打开腔体 LED，打印结束或取消时关闭。

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
