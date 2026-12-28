---
title: "AFC-Lite 存根实现"
---

# AFC-Lite 存根实现 {#afc-lite-stub-implementation}

**实验性功能**：此功能处于实验阶段，可能随时删除，恕不另行通知。

## 概览 {#overview}

模拟 [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) 的轻量兼容层，使 Fluidd/Mainsail 能显示 AFC 界面面板。这只是状态报告存根，不实现实际 AFC 硬件控制。

## 功能目的 {#why-this-exists}

提供通过 `Fluidd/Mainsail` 界面管理 U1 挤出机的能力。

## 提供的功能 {#what-it-provides}

**状态集成：**

- 为 Fluidd/Mainsail 界面提供兼容 AFC 的状态端点
- 将 U1 的 4 个挤出机映射到 AFC 通道（E0-E3）
- 显示来自 `print_task_config` 的耗材信息
- Fluidd 打印启动对话框支持为每个工具选择通道（Moonraker 报告
  `filament_weights` 和 `filament_colors` 元数据；更新前上传的文件需重新扫描元数据）

**宏：**

- `CHANGE_TOOL` - 封装 `AUTO_FEEDING`
- `LANE_UNLOAD` - 封装 `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - 封装 `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - 封装 `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - 封装 `SET_PRINT_EXTRUDER_MAP`

## 限制 {#limitations}

**不支持：**

- Spoolman 集成（计划在未来版本提供）
- 耗材跟踪和数据库
- 断料后备用通道配置
- 将单个挤出机映射到多个逻辑工具
- AFC 硬件（集线器、缓冲器、物理设备）

**技术限制：**

- 所有 AFC.cfg 配置设置均不适用于 AFC-Lite
- 不支持通过 AFC 更改 RFID 加载的耗材信息（颜色、材料等），操作会导致错误
- 不支持更改重量，重量固定为 1000 g
- 不支持更改断料备用通道
- 所有耗材操作均使用 U1 原生的 `AUTO_FEEDING`
- 仅报告状态，不进行实际 AFC 控制

## 启用/禁用 {#enablingdisabling}

> **AFC Lite 和完整 AFC-Klipper-Add-On 不能同时
> 启用**。启用完整插件会先关闭 AFC Lite；
> 完整插件处于活动状态时启用 AFC Lite 会被拒绝 —
> 请先禁用完整插件。

在 Fluidd/Mainsail 设置的 **集成 > 通过 Fluidd/Mainsail 使用 AFC Lite**下启用，或手动启用：

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

禁用方法：

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## 示例 {#examples}

**Snapmaker Orca 同步：**

![AFC Snapmaker Orca 同步](images/afc_snpamaker_orca.gif)

**工具重新映射：**

![AFC 工具重新映射](images/afc_tools.gif)

## 另请参阅 {#see-also}

- [Spoolman 集成](spoolman.md) — 通过 SpoolLink 组件自动查找料盘、绑定卡片 UID 和跟踪活动料盘
