---
title: "Klipper 调整"
---

# Klipper 调整 {#klipper-tweaks}

Klipper 配置和打印机功能的高级实验性调整。这些设置通过[固件配置](firmware_config.md) Web 界面配置。**热床类型**位于**设置 → Snapmaker 组件**下，**按对象打印安全暂停**和**自适应网格对象处理**位于**设置 → 打印首选项**下，本页其余设置位于**设置 → 调整**下。打印活动时会阻止重启 Klipper 的设置。

> **警告**：这些实验性功能可能修改底层打印机设置。启用后请谨慎使用并密切监控打印机。

## 使用 `gd32h757` 芯片的主板 {#mainboards-with-the-gd32h757-chip}

某些打印机的主板使用 `gd32h757` 芯片。它们加载 `printer_v2.cfg` 而非 `printer.cfg`，并在没有 TMC 驱动器的情况下驱动 X、Y 和 Z 电机。可在系统日志中查找 `Main MCU model:` 进行检查。

这些主板上会隐藏 **TMC AutoTune**、**TMC 降低电流**、**驱动器风扇加速**和**最高速度**，因为它们针对 TMC 主板设计。完整 AFC-Klipper-Add-On 也会隐藏。其他设置和 `extended/klipper/` 中您自己的文件照常工作。

`extended/klipper/` 中的文件不得使用 `[tmc2240 stepper_x]`、`[tmc2240 stepper_y]` 或 `[tmc2209 stepper_z]`，否则 Klipper 无法启动。如果之前的 `tmc_autotune.cfg`、`tmc_current.cfg` 或 `10_max_speed.cfg` 存在于其中，请将其删除。

详情参见[打印机版本](design/printer_versions.md)。

## TMC AutoTune {#tmc-autotune}

调整 X 和 Y TMC2240 步进电机驱动器的 SpreadCycle 斩波和延迟寄存器。

原厂 `2.2.0` 固件以 SpreadCycle 模式运行 X 和 Y TMC2240 驱动器（未启用 StealthChop 和 CoolStep 阈值），并在归位后通过 `SET_TMC_FIELDS` 应用 `TOFF=5`、`TBL=1`、`HSTRT=7`、`HEND=8`、`TPFD=2` 和 `SLOPE_CONTROL=2`。由于 StealthChop（`driver_PWM_*`）和 CoolStep（`driver_SE*`）寄存器在原厂 SpreadCycle 模式下无效，`tmc_autotune.cfg` 将其省略，仅保留活动的 SpreadCycle 参数（`driver_TOFF`、`driver_HSTRT`、`driver_HEND: 9`、`driver_TBL`、`driver_TPFD`、`driver_MULTISTEP_FILT`、`driver_IHOLDDELAY` 和 `driver_IRUNDELAY`）。

**功能：**
- 将 `stepper_x` 和 `stepper_y` 上的 `driver_HEND` 从原厂 `8` 提高到 `9`（归位后的 `SET_TMC_FIELDS` 宏也会采用）
- 设置 `driver_MULTISTEP_FILT: True`、`driver_IHOLDDELAY: 12` 和 `driver_IRUNDELAY: 0`
- 保留原厂 `driver_TOFF: 5`、`driver_HSTRT: 7`、`driver_TBL: 1` 和 `driver_TPFD: 2`

**风险：**
- 可能改变电机共振或使电机运行温度升高
- 可能导致重负载下扭矩降低或丢步
- 更改覆盖原厂默认值的底层驱动参数

**建议：**
- 启用或禁用此调整后重新运行电机振动补偿（输入整形器 / `SHAPER_CALIBRATE`）
- 首次使用时监控电机温度
- 正式生产前先用简单打印测试
- 如遇问题，请恢复为禁用

**配置**：在固件配置 Web 界面的**设置 → 调整 → TMC AutoTune**下配置。打印活动时不可更改。

## 驱动器风扇加速 {#driver-fan-boost}

**设置 → 调整 → 驱动器风扇加速**默认关闭。在 TMC2240 主板上，它允许 X 和 Y 驱动器温度提高电源风扇转速。温度较高的驱动器在 55 °C 时设定 40% 的最低转速，并在 75 °C 时升至 100%。低于 52 °C 或两个驱动器温度均不可用时，最低转速限制解除。原厂喷嘴规则仍可要求更高转速。

在 Klipper 控制台中运行 `DRIVER_FAN_STATUS`，查看两个温度、加速状态和电源风扇转速。驱动器温度较高时，风扇噪音可能增大。

## TMC 降低电流 {#tmc-reduced-current}

将 X 和 Y 轴步进电机运行电流从 1.2A 降至 1.0A。

**功能：**
- 将 X 和 Y 轴电机电流降至 1.0A
- 降低电机发热
- 降低电机运行噪声

**风险：**
- 可能导致重负载或快速移动时丢步
- 可能导致高要求打印发生层移
- 可能降低高加速度下的定位精度

**建议：**
- 启用或禁用此调整后重新运行电机振动补偿（输入整形器 / `SHAPER_CALIBRATE`）
- 启用后监控打印质量
- 注意层移或定位问题
- 如遇运动问题，请禁用

**配置**：在固件配置 Web 界面的**设置 → 调整 → TMC 降低电流**下配置。打印活动时不可更改。

## 最高速度 {#max-speed}

提高 XY 运动限制并加快工具切换。仅更改运动设置，不更改步进电机驱动器寄存器，因此无传感器归位不受影响。

两个档位均使打印机超出 Snapmaker 出厂运动限制运行；下表的 `Stock` 列是额定配置，其右侧的所有数值均超出机器规格。这些数值经过社区测试，未经厂商验证，额外速度会增加磨损。

数值来自 [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config)。

**两个档位：**

| | 原厂 | 平衡 | 激进 |
|---|---|---|---|
| 最大 XY 速度 | 500 mm/s | 600 mm/s | 750 mm/s |
| 最大加速度 | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| 工具切换速度 | 400 mm/s | 550 mm/s | 700 mm/s |
| 慢速进入停靠座速度 | 60 mm/s | 40 mm/s | 60 mm/s |
| 停靠抓取速度 | 10 mm/s | 30 mm/s | 50 mm/s |
| 工具切换加速度 | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**如何选择**：从 `Balanced` 开始，仅在工具切换可靠后才转到 `Aggressive`。`Balanced` 的进入停靠座速度有意低于原厂值；该移动距离很短，因此靠近停靠座稍慢是预期行为，并非退化。

**要求：**
- 停靠座位置已正确校准
- 皮带张力正确
- 已为打印机校准输入整形器（运行 `SHAPER_CALIBRATE`）
- 原厂配置下工具切换已可靠

**风险：**
- 打印机超出额定限制运行导致磨损加速
- 停靠座位置不准时撞击工具停靠座
- 重负载下层移和丢步
- 驱动器和电机温度升高
- 未校准输入整形器时出现振纹和其他质量缺陷

**建议：**
- 启用前完整校准打印机
- 从 `Balanced` 和小型测试打印开始，观察最初几次工具切换
- 如发现停靠座对齐问题或层移，请禁用

**注意**：此调整不能与 [TMC 降低电流](#tmc-reduced-current)组合使用；以 1.0A 运行 X/Y 电机并提高这些速度限制尚未经过测试。Firmware Config 会拒绝该组合并提示先禁用哪个调整项。[TMC AutoTune](#tmc-autotune) 可与最高速度同时使用；两者不再修改任何相同设置。

**配置**：此功能**只能**通过固件配置 Web 界面配置，不支持手动配置。

## 热床类型 {#heated-bed-type}

选择已安装热床的配置。默认值为 `Stock`；仅在安装该热床时选择 `R3men Graphite Bed`。

**功能：**
- 应用 R3men 热敏电阻定义和热床加热器设置，包括 120°C 的最高温度
- 将 Z 轴限位和最大位置设为 265 mm，并将停靠移动限制在 260.5 mm
- 选择更改后重启 Klipper

**热敏电阻说明**：原厂热床和 R3men 热床均使用标准 100K NTC 热敏电阻。R3men 配置使用不同的 beta 值（`4157.62`）来有意引入温度测量偏移，因此热床实际温度高于显示温度。R3men 添加此偏移以帮助热床角落达到目标温度，并在其[安装说明](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1)中公布了该值。根据原厂传感器表计算：

| 显示值 | 实际值 |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C（限制） | 123.9°C |

R3men 标定该热床最高可达 130°C。选择 R3men 配置是可选的，但它会选择需要 R3men 热敏电阻定义的 `sensor_type: R3men_bed`。R3men 选项还会更改上述加热器和 Z 轴设置。

要取消 beta 值偏移，同时保留其他 R3men 设置：
1. 在固件配置中选择 `R3men Graphite Bed`
2. 在 Fluidd 或 Mainsail 中打开 `extended/klipper/r3men_bed.cfg`
3. 将 `sensor_type: R3men_bed` 替换为 `sensor_type: Generic 3950`
4. 保存文件并重启 Klipper

`Generic 3950` 是内置 Klipper 热敏电阻类型，不需要自定义定义。固件配置无法单独选择热敏电阻：再次选择 `R3men Graphite Bed` 会覆盖文件并恢复 `sensor_type: R3men_bed`，因此必要时请重复编辑。

**风险：**
- 为其他热床选择 R3men 配置会针对错误的硬件更改加热器和 Z 轴设置
- 错误的加热器或 Z 轴设置可能导致不安全的加热或运动

**建议：**
- 在切片软件的打印机设置中将**可打印高度**设为 260.5 mm。R3men 热床更厚，留给 Z 轴的行程更少
- 选择前请确认已安装 R3men 石墨热床
- 首次加热热床和移动 Z 轴时请密切监控打印机
- 重新安装原厂热床时，请在加热或归位前选择 `Stock`。在此之前，120°C 限制、温度偏移和 265 mm Z 高度仍然生效

**配置**：在固件配置 Web 界面的**设置 → Snapmaker 组件 → 热床类型**下选择已安装的热床。确认警告。Klipper 将重启以应用选择。

## 按对象打印安全暂停 {#print-by-object-safe-pause}

防止按对象打印任务暂停或恢复时，工具头撞到较高的已完成对象。

**功能：**
- 在 `PRINT_START` 中将 `INNER_PAUSE.max_printed_z` 重置为 `0.0`
- 每当当前 Z 超过存储值时，在 `SET_PRINT_STATS_INFO` 中单调更新 `max_printed_z`，使对每个对象重置 `CURRENT_LAYER` 的切片软件不会清除跟踪的高度
- 暂停时，按原厂 5 mm 下降距离与避开 `max_printed_z` 加上配置间隙（默认 `2.0` mm 或 `5.0` mm）所需距离中的较大值降低热床，上限为 `move_z_max_heigh`
- 恢复时，将 `XY_FIRST=1` 传给 `RESUME_BASE`，使工具头在抬升热床前水平移动到当前对象上方
- 设为 `Disabled` 时，跳过 `INNER_PAUSE` 中的额外 Z 间隙和 `INNER_RESUME` 中的 `XY_FIRST=1`，以恢复原厂暂停和恢复行为

**选项：**
- `Enabled — 2 mm clearance`（默认）：在最高已打印对象上方留出 2 mm 间隙
- `Enabled — 5 mm clearance`：在最高已打印对象上方留出 5 mm 间隙
- `Disabled`：使用原厂暂停下降和斜向恢复移动

**配置**：在固件配置 Web 界面的**设置 → 打印首选项 → 按对象打印安全暂停**下配置。打印活动时不可更改。

## Klipper 生命周期钩子 {#klipper-lifecycle-hooks}

通过 `print_hooks` Klipper 扩展（`RUN_PRINT_HOOKS`）运行使用 `_PRINT_START_`、`_PRINT_END_` 和 `_CANCEL_PRINT_` 前缀注册的自定义 `gcode_macro` 钩子。宏示例参见 [Klipper 打印钩子](klipper_hooks.md)。

**功能：**
- 按宏名称字母排序执行匹配的钩子
- 将每个钩子隔离在独立错误处理程序中：如果一个钩子失败，错误会被记录并输出到控制台，而其余钩子和调用宏继续运行
- 在 `CANCEL_PRINT` 的 `TURN_OFF_HEATERS` 之后运行 `_CANCEL_PRINT_` 钩子，确保执行任何取消钩子前加热器已关闭
- 使用 `{% if 'print_hooks' in printer %}` 保护 `fluidd.cfg` 中的钩子调用，使缺失配置不会引发未知命令错误

**选项：**
- `Enabled (Error-Isolated)`（默认）：在 `extended/klipper/01_print_hooks.cfg` 中设置 `enabled: True`
- `Disabled`：在 `extended/klipper/01_print_hooks.cfg` 中设置 `enabled: False`，跳过所有生命周期钩子

**配置**：在固件配置 Web 界面的**设置 → 调整 → Klipper 生命周期钩子**下配置。打印活动时不可更改。

## 自适应网格对象处理 {#object-processing-for-adaptive-mesh}

启用 Moonraker 文件管理器中的对象处理，以支持自适应网格功能。

**功能：**
- 处理 gcode 文件以提取对象信息
- 为自适应网格调平生成边界
- 允许按对象设置和控制打印

**风险：**
- 大型 gcode 文件（> 100MB）的处理时间可能非常长
- 上传文件时可能出现长时间延迟
- Snapmaker Orca 发送打印时可能长时间停留在 100%
- 文件处理期间内存使用量较高
- 可能导致打印开始前出现延迟

**重要：**
- 仅启用此设置不足以使用自适应网格
- 还必须更新切片软件的起始 gcode 以使用：`BED_MESH_CALIBRATE ADAPTIVE=1`
- 这会指示 Klipper 仅对打印对象所在区域生成网格

**建议：**
- **首选方法**：在切片软件设置中启用 `Exclude Object`，而不是使用此选项
- 切片软件生成的对象标签更可靠，也不需要服务器端处理
- 仅当切片软件不支持排除对象时才启用 Moonraker 对象处理
- 如果经常打印大型 gcode 文件，请禁用
- 启用后监控文件上传时间
- 如果处理过慢，考虑将大型模型拆分成较小的打印任务

**配置**：此功能**只能**通过固件配置 Web 界面配置，不支持手动配置。

## 强制自动热床调平 {#force-auto-bed-leveling}

覆盖打印机的热床网格校准首选项，使每次打印开始前均运行热床网格校准。

- **强制完整网格**：每次打印前运行完整热床网格校准（`extended/klipper/bed_leveling_force.cfg`）。
- **强制自适应网格**：仅探测打印对象覆盖的区域（`extended/klipper/bed_leveling_adaptive_force.cfg`）。自适应网格要求在切片软件中启用**排除对象**，以便 Klipper 接收对象边界数据；否则会回退到完整网格。
- **已禁用**（默认）：遵循正常的 Snapmaker 打印首选项。

在**设置 → 打印首选项 → 强制热床网格校准**下配置。打印活动时不可更改。

## 强制延时摄影 {#force-timelapse}

允许 `TIMELAPSE_START` 绕过 Snapmaker 延时摄影首选项，在切片软件调用延时摄影宏（`extended/klipper/timelapse_force.cfg`）时录制延时视频。

如果切片软件提供两种方式，传统模式会在每次换层时拍照，平滑模式会先将打印头移到停靠位置。强制录制不会选择拍摄方式，也不会补上缺失的宏。

切片软件 G-code 必须调用 `TIMELAPSE_START`、`TIMELAPSE_TAKE_FRAME` 和 `TIMELAPSE_STOP`。

在**设置 → 打印首选项 → 强制延时摄影**下配置（默认为 `disabled`）。打印活动时不可更改。

## 智能流量校准 {#smart-flow-calibration}

跳过自上次成功流量校准后，已加载耗材未被卸载、移除、编辑或重新分配的工具头的打印前流量校准。

**功能：**
- 跟踪通道状态和耗材签名（包括在 `print_task_config` 上定义的 `filament_spool_id`，因此 SpoolLink 直接分配会使通道失效）
- 从 `_PRINT_START_SMART_FLOW` 和校准/预热封装内部运行通道验证，因此即使禁用 Klipper 生命周期钩子也能工作
- 仅在流量校准成功时（`flow_calibrator.py` 的 `SUCCESS=1`）将通道记录为有效，防止缓存回退默认值
- 使用由 `klipper.d/20-smart-flow-vars.sh` 管理的独立 `smart_flow_save_variables.cfg` 符号链接；当其他活动配置（例如 `multiACE`）已定义 `[save_variables]` 时，不再添加
- 提供 `SMART_FLOW_RESET` 和 `SMART_FLOW_MARK_VALID` 宏，每个宏均接受可选的 `EXTRUDER=0..3` 参数

**配置**：在**设置 → 打印首选项 → 智能流量校准**下配置（默认为 `disabled`）。打印活动时不可更改。

## 快速喷嘴冷却 {#fast-nozzle-cooldown}

在精确 Z 轴归位前的最后喷嘴冷却阶段使用实验性模型冷却风扇辅助。在**设置 → 打印首选项 → 快速喷嘴冷却**下启用。默认禁用，打印期间不可更改此设置。

在切片软件的起始 G-code 中，找到 `FINELY_CLEAN_NOZZLE_STAGE_2` 之后、精确 `G28 Z` 之前最后一个活动喷嘴 `M109`。仅将该等待替换为 `FAST_NOZZLE_COOLDOWN S=<temperature>`，并保留切片软件的目标值。例如，将 `M109 S130` 替换为 `FAST_NOZZLE_COOLDOWN S=130`。保留两个喷嘴清洁阶段、辅助风扇命令以及所有归位和探测步骤。

该命令以相同温度运行原厂 `M109` 等待。启用设置时，它还会在冷却期间运行模型冷却风扇，并在高于目标约 5 °C 时恢复之前的转速。`[fast_nozzle_cooldown]` 配置选项 `settle_margin` 以 °C 设置该余量。保留其他 `M109` 命令，包括工具切换和流量校准等待。

## 排风扇控制 {#exhaust-fan-controls}

为保温腔室模式下的净化器排风扇添加可选的手动覆盖锁定和最低气流控制。

**功能：**
- **排气风扇手动锁定**：腔体模式运行时，通过 `exhaust_fan`（包括 `0%`）或 `control/purifier` 手动设置的速度会保持至模式返回空闲、打印停止或运行 `SET_PURIFIER EXHAUST_LOCK=0`。如果腔体达到临界温度，风扇仍会升至全速，且临界温度警报会暂停打印
- **排气风扇最低速度**：手动锁定未启用时，预热和热腔模式下将排气风扇保持在 `10%`、`20%` 或 `30%`，而不是 `0%`

**配置**：在 **设置 → 打印首选项 → 排气风扇手动锁定**和**排气风扇最低速度**下配置（默认分别为 `disabled` 和 `0%`）。打印过程中不可更改。

## 打印开始步骤 {#print-start-steps}

OrcaSlicer 的 U1 配置文件会在打印开始时调用原厂固件的三个命令。这些命令作用于本次打印使用的工具头。打印机从文件中读取使用了哪些工具头，因此无论从 OrcaSlicer、Fluidd、Mainsail、Snapmaker Orca 还是触摸屏开始打印，命令的效果都相同。

| 命令 | 作用 |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | 依次拾取每个工具头一次，每个约 5 秒 |
| `SM_PRINT_AUTO_FEED` | 将已在送料器中但未到达工具头的耗材进料 |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | 在工具头首次使用时冲刷 20 mm 耗材，每个约 15 秒 |

OrcaSlicer 的混合 `0.4+0.6 nozzle` 配置文件没有这些命令。如需使用，请从 0.4 mm 配置文件复制起始 G-code 和换料 G-code。

每个命令在 **设置 → 打印首选项** 下都有对应设置，默认开启。打印过程中不可更改。

| 设置 | 关闭后 |
|---|---|
| 打印开始时检查工具头 | 无法拾取的工具头会在打印中首次使用时才暴露 |
| 打印开始时进料 | 打印会在首次使用未进料的工具头时暂停。断料后恢复打印时仍会装载新料盘 |
| 首次使用时冲刷 | 每个工具头的最初几条线可能偏细 |

关闭冲刷后，喷嘴在打印前也不会为此加热到打印温度再降温，该过程约需一分钟。在第一个 `G28 Z` 之前挤出的起始 G-code 不会改变。

## 主板温度传感器 {#mainboard-temperature-sensor}

添加 `[temperature_sensor Mainboard]` 条目，使用 Klipper 的 `temperature_host` 传感器在仪表盘上显示主处理器温度。

- 限制：`0` 至 `100` °C（超过 `100` °C 时 Klipper 关闭）
- 在 **设置 → 调整 → 主板温度传感器**下配置（默认为 `disabled`）。打印过程中不可更改。

## Z 轴加速度 {#z-acceleration}

将 `[printer] max_z_accel` 从原厂的 `500` mm/s² 改为 `300`、`200` 或 `100` mm/s²，降低 Z 抬升噪声。

- 在 **设置 → 调整 → Z 轴加速度**下配置（默认为 `stock`）。打印过程中不可更改。

## 空闲超时 {#idle-timeout}

将 `[idle_timeout] timeout` 从原厂的 `5` 分钟（`300` 秒）改为 `10`、`20`、`30` 或 `60` 分钟（`600`、`1200`、`1800` 或 `3600` 秒）。

- 在 **设置 → 调整 → 空闲超时**下配置（默认为 `stock`）。打印过程中不可更改。

## 圆弧分辨率 {#arc-resolution}

将 `[gcode_arcs] resolution` 从原厂的 `0.5` mm 改为 `0.1` mm，以细化圆弧分段（密集圆弧运动会略微增加主机 CPU 占用）。

- 在 **设置 → 调整 → 圆弧分辨率**下配置（默认为 `stock`）。打印过程中不可更改。

## 输入整形器图表 {#input-shaper-graphs}

启用 `[resonance_tester] debug: 1`，使 `SHAPER_CALIBRATE` 和 `TEST_RESONANCES` 写入振动补偿 CSV 摘要；如果 Python 中安装了 `matplotlib`，还会生成 PNG 图表。

- 启用开关时会检查 `python3` 是否存在 `matplotlib`，并报告 PNG 输出是否可用
- 包含 Klipper 补丁 `14_resonance_tester_debug_shapers.patch`，使 `debug: 1` 不再在 `TEST_RESONANCES` 期间触发 `TypeError` 关闭
- 在 **设置 → 调整 → 输入整形图表**下配置（默认为 `disabled`）。打印过程中不可更改。

## 配置方法 {#how-to-configure}

1. 打开打印机的网页界面（Fluidd 或 Mainsail）
2. 在菜单中选择 **Firmware Config**
3. 转到 **设置 → 调整**
4. 为每项调整选择所需选项
5. 如出现警告对话框，请确认
6. Klipper 将自动重启以应用更改

Klipper 重启后更改立即生效（无需重启设备）。

## 技术细节 {#technical-details}

这些调整通过在 `/oem/printer_data/config/extended/` 中添加、更新或删除配置文件实现：
- `klipper/01_print_hooks.cfg` - Klipper 生命周期钩子启用/禁用设置（`[print_hooks]`）
- `klipper/pbo_safe_pause.cfg` - 按对象打印安全暂停覆盖符号链接（`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`；使用默认的 2 mm 时不存在）
- `klipper/smart_flow_calibration.cfg` 和 `klipper/smart_flow_save_variables.cfg` - 智能流量校准宏及受保护的 `[save_variables]` 符号链接
- `klipper/fast_nozzle_cooldown.cfg` - 为 `FAST_NOZZLE_COOLDOWN` 启用风扇辅助
- `klipper/purifier_exhaust_manual_lock.cfg` 和 `klipper/purifier_exhaust_min_*.cfg` - 排气风扇锁定和最低速度覆盖设置
- `klipper/host_temperature_sensor.cfg`、`klipper/z_accel_*.cfg`、`klipper/idle_timeout_*.cfg`、`klipper/gcode_arcs_fine.cfg`、`klipper/shaper_graphs.cfg` - 可选 Klipper 调整
- `klipper/tmc_autotune.cfg` - TMC AutoTune SpreadCycle 参数
- `klipper/tmc_current.cfg` - 降低电流设置
- `klipper/10_max_speed.cfg` - 最大速度运动限制和换工具速度（两个档位均安装到此文件）
- `klipper/r3men_bed.cfg` - R3men 石墨热床加热器和 Z 轴设置
- `moonraker/object_processing.cfg` - Moonraker 对象处理设置
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - 已关闭的打印开始步骤

如果这些文件存在，主打印机配置会自动包含它们。Firmware Configuration 界面可能覆盖手动更改。

R3men 热敏电阻定义由固件单独提供，并包含在 Klipper 配置中。
