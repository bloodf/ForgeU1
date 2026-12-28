---
title: "故障工具头旁路"
---

# 故障工具头旁路 {#faulty-toolhead-bypass}

此固件为工具头损坏的 Snapmaker U1 打印机提供两个 Firmware Config 恢复选项：

- **旁路热敏电阻**：用于错误 `0003-0523-0000-0002`，即工具头的
  MCU 正常且通过 USB 通信，但热敏电阻故障的情况。基于 Snapmaker 官方指南：https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **旁路 MCU（已断开）**：用于工具头 MCU 本身损坏或
  USB 线完全断开，导致 Klipper 无法与其通信的情况。原厂 Klipper 将其视为整台打印机的致命错误；没有此旁路时，一个损坏的工具头电路板会使全部四个工具头无法使用。此旁路将该工具头的 `[mcu]` 指向软件模拟器（参见[工具头 MCU 模拟器](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)），而非真实电路板，使 Klipper 仍可启动。

## 警告 {#warning}

两种旁路仅用于让打印机启动并继续使用其余工具头，直到损坏部件被更换或重新连接。

- **旁路热敏电阻**：启用旁路期间，请勿使用故障工具头
  加热或打印。
- **旁路 MCU（已断开）**：启用此旁路期间，工具头步进电机和加热器
  完全不工作，无法移动、挤出或加热，并不只是“不要用它加热”。**启用前，请将工具头放入停靠座或从打印机上移除。使用此旁路时，Klipper 始终将其视为已停靠。**
- 修复完成后请再次禁用旁路。

## 配置 {#configure}

1. 在打印机屏幕上启用高级模式。
2. 打开 `http://<printer-ip>/firmware-config/`。
3. 进入**设置 -> 故障排查**。
4. 使用每个受影响工具头对应的行：
   `Faulty Toolhead 1`、`Faulty Toolhead 2`、`Faulty Toolhead 3` 或 `Faulty Toolhead 4`。
5. 将该行从**正常**更改为**旁路热敏电阻**（MCU 正常、
   热敏电阻损坏）或**旁路 MCU（已断开）**（MCU 损坏或线缆断开）。
6. Firmware Config 会自动重启工具头模拟器（如适用）和
   Klipper。

更换故障部件后，要撤销此设置，请将每个受影响工具头的行设回**正常**。

## 旁路热敏电阻更改了什么 {#what-bypass-thermistor-changes}

对于所选工具头，此覆盖项：

- 将挤出机温度 `sensor_pin` 重新映射到 `PC5`
- 将挤出机 `max_temp` 提高到 `999`
- 将挤出机 `max_power` 设为 `0.000001`，因为 Klipper 拒绝 `0`
- 将对应喷嘴冷却风扇 `heater_temp` 设为 `999`
- 将对应喷嘴冷却风扇 `fan_speed` 设为 `0`
- 将最后一个 `stepped_temp_table` 条目从 `260, 0.9` 更改为 `260, 0`

工具头映射：

- 工具头 1 -> `[extruder]` 和 `[heater_fan e0_nozzle_fan]`
- 工具头 2 -> `[extruder1]` 和 `[heater_fan e1_nozzle_fan]`
- 工具头 3 -> `[extruder2]` 和 `[heater_fan e2_nozzle_fan]`
- 工具头 4 -> `[extruder3]` 和 `[heater_fan e3_nozzle_fan]`

## 旁路 MCU（已断开）更改了什么 {#what-bypass-mcu-disconnected-changes}

对于所选工具头，此覆盖项：

- 将 `[mcu eN]` 的 `serial` 指向虚拟 MCU 模拟器进程，代替
  （缺失的）物理 USB 串行设备
- 将 `[park_detector extruderN]` 的停靠传感器 `pin` 指向模拟器，
  使工具头即使已从打印机上实际移除，也会被读取为已停靠（避免“Toolhead Swapping Anomaly ... detached”错误）
- 将挤出机 `max_temp` 提高到 `999`
- 将挤出机 `max_power` 设为 `0.000001`，因为 Klipper 拒绝 `0`
- 将对应喷嘴冷却风扇 `heater_temp` 设为 `999`
- 将对应喷嘴冷却风扇 `fan_speed` 设为 `0`
- 将最后一个 `stepped_temp_table` 条目从 `260, 0.9` 更改为 `260, 0`

工具头映射：

- 工具头 1 -> `[mcu e0]`、`[extruder]`、`[heater_fan e0_nozzle_fan]`
- 工具头 2 -> `[mcu e1]`、`[extruder1]`、`[heater_fan e1_nozzle_fan]`
- 工具头 3 -> `[mcu e2]`、`[extruder2]`、`[heater_fan e2_nozzle_fan]`
- 工具头 4 -> `[mcu e3]`、`[extruder3]`、`[heater_fan e3_nozzle_fan]`

模拟器自身的工作方式参见[工具头 MCU 模拟器](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)。

## 实现说明 {#implementation-note}

根据官方指南和原厂 U1 `printer.cfg` 推断：

- 官方指南要求将温度传感器引脚后缀更改为 `PC5`。
- 原厂 U1 配置使用各工具头独立的 MCU 引脚名称（`e0:PA2`、`e1:PA2`、
  `e2:PA2`, `e3:PA2`).
- 因此，此固件对所选工具头将重新映射实现为 `e0:PC5`、`e1:PC5`、
  `e2:PC5` 或 `e3:PC5`。

活动覆盖项安装到：

```text
/oem/printer_data/config/extended/klipper/
```

文件名模式：

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

每个工具头一次只能有一个活动覆盖项；在**旁路热敏电阻**和<strong>旁路 MCU（已断开）</strong>之间切换会移除另一个覆盖项的标记文件。不同工具头可以同时启用不同的旁路。
