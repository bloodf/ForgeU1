---
title: "DragonBreath 和 Panda Breath 腔体加热器"
---

# 腔室加热器 {#chamber-heater}

Snapmaker U1 可通过 Klipper 驱动外部腔体加热器，使用刷入以下两种固件之一的 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) 板：

- **[DragonBreath](#dragonbreath) — 推荐**。刷入
  Panda Breath 板的社区开源固件。该固件持续维护，具有设备端安全机制，也是本固件标准支持的方案。
- **[Panda Breath](#panda-breath)**。BIQU 的原厂固件，通过其
  WebSocket API 控制。

两者均为带 HEPA/活性炭空气过滤的 300 W PTC 腔体加热器，并且都作为标准 `heater_generic` 提供给 Klipper，因此切片软件的腔体温度命令（`M141`/`M191`）可直接使用。**同一时间只能启用一个。**

如果已有 Panda Breath，可以通过 Wi-Fi 进行无需 USB 的[迁移](#migrating-from-panda-breath-no-usb)，将其转换为 DragonBreath。

## 风险和保修 {#risks-and-warranty}

> 以下内容适用于**任一**腔体加热器——这些风险源于在 U1 中使用高温
> 腔体，而非特定设备。

### 保修 {#warranty}

安装和使用腔体加热器会显著提高机箱内的持续工作温度。这会使电子元件、电机和其他部件在超出额定条件下加速磨损。由热应力升高造成的任何损坏不太可能属于保修范围。**风险自负。**

### 主板过热 {#motherboard-overheating}

U1 主板的散热余量不足以长期承受较高的腔体温度。已有主板过热导致打印中途失败的记录。RK3562 主处理器在 85 °C 开始降频，影响 Klipper 实时性能并导致运动或通信错误。

**使用腔体加热器前，必须为主板增加主动散热。**

MakerWorld 上提供的可打印散热方案：

- [Snapmaker U1 MCU 主板散热风扇支架](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — 覆盖包括 RK3562 主处理器在内的整个主板（**推荐**）。
- [Snapmaker U1 驱动器散热（6015）](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — 仅冷却步进驱动器；**不**覆盖 RK3562 主处理器，单独使用不足以散热。

另请参阅：[Snapmaker U1 风扇改装概览](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — 讨论其他风扇改装方案的社区帖子（有待评估）。

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) 是 Panda Breath 板的社区开源固件。它驱动相同的 PTC 加热器和过滤风机，增加设备端安全机制（传感器检查、目标值限制、加热元件功率回退、超温关闭、冷却气流和通信看门狗），并作为 `heater_generic` 与 Klipper 集成。

> ⚠️ **安全**。DragonBreath 驱动**市电供电**的加热器，且**不提供
> 保修**。故障可能导致过热、火灾或损坏。使用风险自负，
> **切勿在无人看管时运行**。必须增加主板散热，参见
> [风险和保修](#risks-and-warranty)。

## 前提条件 {#prerequisites}

1. **安装主板散热装置** — 参见[风险和保修](#risks-and-warranty)。
2. 一块**已刷入 DragonBreath 固件并配置**到
   网络的 Panda Breath 板 — 参见[设备设置](#device-setup)，或[迁移](#migrating-from-panda-breath-no-usb)现有 Panda Breath。
3. 为 DragonBreath 设备设置**静态 DHCP 租约** — Klipper 每次打印都通过 IP
   地址连接设备，因此 IP 不得更改。

## 启用 {#enabling}

在 `http://<printer-ip>/firmware-config/` 的 Firmware Config 网页界面中，打开 **集成 → PandaBreath / DragonBreath 腔体加热器**，选择 **DragonBreath（推荐）**。

系统会要求：

- 阅读警告并输入 **`I UNDERSTAND`** 接受，以及
- 输入 DragonBreath 设备的 **IP 地址**。

启用后会写入 Klipper 配置并重启 Klipper。它**不会**修改设备：DragonBreath 自行保持与打印机的连接（参见[用法](#usage)），因此设备必须已经刷机并完成配置。

> 如果当前已启用 Panda Breath，两者互斥 — 请先将
> 设置改为**禁用**，或使用
> [迁移到 DragonBreath](#migrating-from-panda-breath-no-usb)。

![DragonBreath 腔体加热器设置](screenshots/dragonbreath-setting.png)

## 从 Panda Breath 迁移（无需 USB） {#migrating-from-panda-breath-no-usb}

如果已配置 Panda Breath，Firmware Config 提供**迁移到 DragonBreath**操作，可通过 Wi-Fi 转换，无需 USB 或手动刷机：

1. 它将附带的 DragonBreath 固件刷入板子的**非活动** OTA 槽位，
   并重启进入该槽位。原厂固件保留在另一个槽位，因此更改**可以回退**。
2. 首次启动时会从原厂配置**继承** Wi-Fi 和 Moonraker 设置，
   因此设备无需重新配置即可连接网络。
3. Panda 绑定会被删除，DragonBreath Klipper 配置
   会写入其位置。

![迁移到 DragonBreath](screenshots/dragonbreath-migrate.png)

如需回退，在设备上选择 **Settings → Maintenance → Boot inactive slot**，重启至原厂槽位（下次 DragonBreath 固件更新覆盖该槽位之前有效）。

## 设备设置 {#device-setup}

如果不进行迁移，请直接设置设备：

1. **刷入 DragonBreath**。在**原厂** Panda Breath 网页界面中，打开 **Firmware
   Update** 并上传 [DragonBreath releases](https://github.com/plastikman/DragonBreath/releases) 中的 `dragonbreath-<version>.bin`。原厂固件会将其写入非活动槽位并重启进入该槽位。
2. **Wi-Fi**。首次启动时，DragonBreath 会从原厂
   配置继承 Wi-Fi 凭据。如果无法连接（例如网络已更改），它会启动接入点 **`DragonBreath_XXXX`**（密码 **`987654321`**）；连接后设置页面会自动打开，也可访问 `http://192.168.4.1`。
3. **控制源**。在设备的 **`/setup`** 页面（接入点门户中也有）将
   **Control source** 设置为 **Klipper / Moonraker**（默认值），并输入打印机的 Moonraker 主机地址。这是单选项，其他控制源（Bambu、Home Assistant、Klipper-MQTT）互斥。
4. **静态 DHCP**。为设备保留 IP；Klipper 每次
   打印都通过 IP 连接设备。

完整设备文档参见 [DragonBreath 仓库](https://github.com/plastikman/DragonBreath)。

## 配置文件 {#configuration-file}

启用后会写入由用户管理的连接配置：

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

在 Fluidd/Mainsail 中或通过 SSH 编辑它以更改 IP 或端口，然后重启 Klipper：

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- 只有在设备上设置了**控制令牌**时才需要 `token`（存储在
  设备的 NVS 中）；Klipper 将其作为 `X-DragonBreath-Auth` 标头发送。未配置令牌时请保持注释状态。
- 加热器本身在**固件管理**的文件
  （`dragonbreath_heater.cfg`）中定义，该文件会自动包含。**不要编辑它** — 固件升级时会覆盖该文件。它将可设置的腔体目标温度限制为 **70 °C**，这是 DragonBreath 固件强制执行的硬限制。

## 用法 {#usage}

DragonBreath 在 Fluidd/Mainsail 中显示为腔体加热器（`heater_generic dragonbreath`）和过滤开关。使用标准 G-code：

| 命令 | 效果 |
|---------|--------|
| `M141 S45` | 将腔体目标温度设为 45 °C |
| `M191 S45` | 将腔体目标温度设为 45 °C 并等待达到目标 |
| `M141 S0` | 关闭腔体加热 |

在切片软件中照常设置耗材配置的腔体温度 — 起始 G-code 中的 `M141`/`M191` 命令会自动处理。起始宏示例、热床与腔体加热顺序以及 OrcaSlicer 命令顺序陷阱参见[使用腔体加热器](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md)。

**过滤风机**。风机是简单的开关输出（`output_pin dragonbreath_filter`）— 使用 `SET_PIN PIN=dragonbreath_filter VALUE=1`（开）/ `VALUE=0`（关）控制。为确保安全，设备在加热或冷却期间拒绝**开启**它；始终允许**关闭**。

**控制原理**。没有独立的自动/手动模式。Klipper 向设备发送目标温度并保持心跳“租约”；DragonBreath 在自身控制器上自主维持该目标，且**如果 Klipper 停止或崩溃，会锁定关闭加热器**（通过通信看门狗）。腔体遵循切片软件或宏的命令，设备提供后备安全保护。

### 原生命令 {#native-command}

| 命令 | 说明 |
|---------|-------------|
| `DRAGONBREATH_RESET` | 清除已锁定的 DragonBreath 设备故障 |

## 禁用 {#disabling}

将 **集成 → PandaBreath / DragonBreath 腔体加热器**设为**禁用**。Klipper 配置会被删除，Klipper 会重启。这不会回退设备固件 — 如何将板子重启回原厂固件，请参见[从 Panda Breath 迁移](#migrating-from-panda-breath-no-usb)。

## 故障排查 {#troubleshooting}

**Klipper 显示加热器错误 / `verify_heater` 失败**。DragonBreath 加热较慢，报告温度的精度为 1 °C；受管理的配置已采用较宽松的 `verify_heater` 时间窗口。如果仍然触发，请检查打印机与设备之间的 Wi-Fi。

**无法连接设备**。设置静态 DHCP 租约并在 `dragonbreath.cfg` 中使用 IP 地址；mDNS 可能不可靠。

**打印中途加热器被锁定关闭**。如果 Klipper 连接中断，设备会关闭加热器（通信看门狗）。检查 Wi-Fi 稳定性，然后使用 `DRAGONBREATH_RESET` 清除锁定故障。

**无法访问 / 网络丢失**。在设备上按住 **Power + Auto 5 秒**，清除网络和配置并返回设置接入点。固件不受影响，加热器会关闭。

**长时间高温打印时打印失败或打印机重启**。这是主板过热的症状。参见[主板过热](#motherboard-overheating)。

---

# Panda Breath {#panda-breath}

集成运行**原厂**固件的 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation)。本固件通过逆向工程实现 Panda Breath WebSocket API，并将设备作为标准 Klipper `heater_generic` 提供，因此切片软件的腔体温度命令（`M141`/`M191`）可直接使用。

> 如果正在设置新设备或希望使用持续维护的方案，请改用
> [DragonBreath](#dragonbreath)。

## 前提条件 {#prerequisites-1}

1. **安装主板散热装置** — 参见[风险和保修](#risks-and-warranty)。
2. 运行固件 **v1.0.3 或 v1.0.4** 的 Panda Breath 设备。（v1.0.4 仅增加了
   可选的 Home Assistant MQTT 接口；此集成使用的 WebSocket 控制路径未变，因此两个版本在此处的表现相同。）
3. 在路由器上为打印机和 Panda Breath 设备均设置
   **静态 DHCP 租约**。设置期间打印机 IP 会写入 Panda Breath 设备，重启后不得更改。Klipper 每次打印都通过 IP 地址连接 Panda Breath。
4. 关闭并重新接通 Panda Breath 电源，等待至少 5 秒后再启用。

## 启用 {#enabling-1}

在 Firmware Config 网页界面的 **集成 → PandaBreath / DragonBreath 腔体加热器 → Panda Breath** 下启用。

设置过程中，网页界面会要求输入 Panda Breath IP 地址，并自动将设备绑定到打印机。

Panda 自动模式在 Klipper 控制下将腔体加热至目标温度，然后将保温和冷却交给 Panda 原生自动模式（需要设备固件 v1.0.3 或 v1.0.4）。还存在旧版纯 `heater_generic` **手动模式**，但已隐藏 — 如果打印中途设备或网络失联，它的安全性较低，不建议使用。

## 配置文件 {#configuration-file-1}

启用后，配置文件位于：

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

如需更改 IP 地址或端口，请直接在 Fluidd/Mainsail 中或通过 SSH 编辑该文件：

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

保存后重启 Klipper。

## 用法 {#usage-1}

启用后，Panda Breath 在 Fluidd/Mainsail 中显示为腔体加热器。使用标准 G-code 命令控制：

| 命令 | 效果 |
|---------|--------|
| `M141 S45` | 将腔体目标温度设为 45 °C |
| `M191 S45` | 将腔体目标温度设为 45 °C 并等待达到目标 |
| `M141 S0` | 关闭腔体加热 |

在切片软件中照常设置耗材配置的腔体温度 — 起始 G-code 中的 `M141`/`M191` 命令会自动处理。

### 同时加热热床和腔体 {#heating-the-bed-and-chamber-together}

如需在腔体加热时使用热床，请先在机器起始 G-code 中启动热床，然后使用不等待的 `M141` 设置腔体目标温度：

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` 是 OrcaSlicer 的腔体温度占位符。`M191` 会等待，因此在腔体达到温度前不会执行其后的命令。如果这些行之前有 `M191`，它是切片软件添加的：请关闭耗材配置中的腔体温度控制选项，否则热床会保持关闭直至腔体达到温度。

### 等待冷却 {#waiting-for-cool-down}

如果打印开始时腔体温度高于目标温度，`M191` 会等待冷却。如需立即开始，请在 Firmware Config 中将 **集成 → Panda Breath 冷却等待**设为**禁用**。启用 Panda Breath 后会显示该设置。等待腔体升温的行为不变。

PLA 等材料在高温腔体中可能软化并堵塞，因此在加热打印之后打印这些材料时请保持等待功能开启。

### 原生命令 {#native-commands}

以下附加命令可直接控制设备：

| 命令 | 参数 | 说明 |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | 启用/禁用 Panda 原生自动模式 |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | 启动原生耗材干燥周期 |
| `PANDA_BREATH_DRY_STOP` | — | 停止正在运行的干燥周期 |

## 禁用 {#disabling-1}

通过 **集成 → PandaBreath / DragonBreath 腔体加热器 → 禁用**进行禁用。设备会自动解除与打印机的绑定，配置文件也会删除。

## 故障排查 {#troubleshooting-1}

**Klipper 显示加热器错误 / verify_heater 失败**

Panda Breath 是加热较慢的外部加热器，温度报告精度为 1 °C。默认 `verify_heater` 配置使用延长的增益检查和错误时间窗口以避免误报。如果仍出现错误，请检查打印机与 Panda Breath 设备之间的 WiFi 连接。

**无法通过 `PandaBreath.local` 连接设备**

mDNS 解析可能不可靠。请设置静态 DHCP 租约并在 `panda_breath.cfg` 中直接使用 IP 地址。

**长时间高温打印时打印失败或打印机重启**

这是主板过热的症状。散热方案参见[主板过热](#motherboard-overheating)。

---

## 相关文档 {#related-documentation}

- [固件配置](firmware_config.md) — 通过网页界面的集成选项启用腔体加热器
- [Klipper 和 Moonraker 自定义包含文件](klipper_includes.md) — 进一步自定义生成的 `dragonbreath.cfg` / `panda_breath.cfg`
- [DragonBreath](https://github.com/plastikman/DragonBreath) — 设备固件、安全机制和设置
- [使用腔体加热器](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — 控制流程和切片软件起始 G-code 指南
