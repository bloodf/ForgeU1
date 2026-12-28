---
title: "监控"
---

# 监控 {#monitoring}


公开打印机指标，以便与 Grafana、Home Assistant 或 DataDog 等监控系统集成。跟踪打印进度、温度和运行数据。

## 可用功能 {#available-features}

### Moonraker API 内置指标 {#moonraker-api-built-in-metrics}

在所有运行 Moonraker 的打印机上始终启用。这是客户端应用所需的核心功能：
- Fluidd、Mainsail
- Orca、Snapmaker Orca
- Mobileraker、Octoapp、OctoPrint、AllMyPrinters
- Home Assistant Moonraker 集成

可以使用 Moonraker API 创建自定义指标采集。

### Klipper 指标导出器 {#klipper-metrics-exporter}

通过 HTTP 端点向 [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) 系统公开 [Klipper 指标](https://github.com/scross01/prometheus-klipper-exporter)。附带的 `prometheus-klipper-exporter`（`v0.18.0`）包含用于 Snapmaker U1 上盖指标的可选 `snapmaker_purifier` 模块（`purifier` Klipper 对象）。

默认禁用。

#### 使用 firmware-config 网页界面（推荐） {#using-firmware-config-web-ui-preferred}

进入 [firmware-config](firmware_config.md) 网页界面的监控部分，启用 Klipper Metrics Exporter。

#### 手动设置（高级） {#manual-setup-advanced}

**步骤 1**：编辑 `/home/lava/printer_data/config/extended/extended2.cfg` 以启用导出器：
```ini
[monitoring]
klipper_exporter: :9101
```

**步骤 2**：重启打印机以使更改生效。

## 使用 Home Assistant 采集指标 {#collecting-metrics-with-home-assistant}

**设置：**
1. 安装 [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. 通过 HACS 安装 [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant)
   - [安装说明](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. 添加 Moonraker 集成并连接到 Snapmaker U1

配置完成后，可以在 Home Assistant 中查看指标，或将其转发到 [DataDog](https://github.com/kamaradclimber/datadog-integration-ha) 等其他系统。

## 使用 AllMyPrinters 监控 {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) 是适用于 Android、iOS 和浏览器的应用，提供可选的自托管代理（Docker、Home Assistant 插件、Windows、macOS）。它通过 Moonraker API 连接 U1，显示打印进度、温度、摄像头和各工具头中的料盘。

与 ForgeU1 配合使用时还支持：
- [摄像头栈](camera_support.md)，包括切换到 USB 摄像头
- [Spoolman](spoolman.md) 料盘，包括存储在 `card_uids` 中的标签
- [远程屏幕](remote_screen.md)，用于查看和点击 U1 显示屏（仅代理）

应用和代理均可免费使用。部分代理功能需要付费计划。

## 使用 OpenMetrics/Prometheus 采集指标 {#collecting-metrics-with-openmetricsprometheus}

### Prometheus 和 Grafana {#prometheus-and-grafana}

启用后 prometheus-klipper-exporter 已在打印机上运行。设置说明：https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

将 Prometheus 指向打印机 IP 地址和端口（打印机上无需设置 Docker）。

这些指标需要 Base `1.1.0`。请仅允许受信任的网络访问导出器。将 `<printer>` 替换为打印机的主机名。如需跳过供料器，请移除 `&modules=snapmaker_filament_feed`。

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` 仍显示 T0 的温度。`klipper_extruders_temperature` 显示 T0 至 T3 的温度，`klipper_toolhead_active_extruder_info` 标识当前工具。即使 `filament_info` 仍保留上一个料盘的信息，`filament_detected` 为 `0` 也表示通道内没有耗材。

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

使用 DataDog 的 [OpenMetrics 集成](https://docs.datadoghq.com/integrations/openmetrics/)采集 Prometheus 指标。

**设置：**
1. 在运行 DataDog Agent 的计算机上创建 `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml`
   - 配置示例：[overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. 编辑配置以设置打印机 IP 地址
3. 重启 DataDog Agent

**仪表盘示例**：https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
