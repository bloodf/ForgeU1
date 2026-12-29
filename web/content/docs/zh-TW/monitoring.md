---
title: "監控"
---

# 監控 {#monitoring}


公開印表機指標，以整合 Grafana、Home Assistant 或 DataDog 等監控系統。追蹤列印進度、溫度與操作資料。

## 可用功能 {#available-features}

### Moonraker API 內建指標 {#moonraker-api-built-in-metrics}

在所有執行 Moonraker 的印表機上持續啟用。這是用戶端應用程式需要的核心功能：
- Fluidd、Mainsail
- Orca、Snapmaker Orca
- Mobileraker、Octoapp、OctoPrint、AllMyPrinters
- Home Assistant Moonraker 整合

您可以使用 Moonraker API 自訂指標收集方式。

### Klipper 指標匯出器 {#klipper-metrics-exporter}

透過 HTTP 端點向 [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) 系統提供 [Klipper 指標](https://github.com/scross01/prometheus-klipper-exporter)。內附的 `prometheus-klipper-exporter`（`v0.19.0`）包含選用的 `snapmaker_purifier` 模組，用於 Snapmaker U1 上蓋指標（`purifier` Klipper 物件）。

預設為停用。

#### 使用 firmware-config 網頁介面（建議） {#using-firmware-config-web-ui-preferred}

前往 [firmware-config](firmware_config.md) 網頁介面的 Monitoring 區段，啟用 Klipper Metrics Exporter。

#### 手動設定（進階） {#manual-setup-advanced}

**步驟 1：** 編輯 `/home/lava/printer_data/config/extended/extended2.cfg` 以啟用匯出器：
```ini
[monitoring]
klipper_exporter: :9101
```

**步驟 2：** 重新啟動印表機以套用變更。

## 使用 Home Assistant 收集指標 {#collecting-metrics-with-home-assistant}

**設定：**
1. 安裝 [Home Assistant Community Store（HACS）](https://www.hacs.xyz/docs/use/)
2. 透過 HACS 安裝 [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant)
   - [安裝說明](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. 新增 Moonraker 整合並連線至 Snapmaker U1

設定完成後，您可以在 Home Assistant 查看指標，或轉送至 [DataDog](https://github.com/kamaradclimber/datadog-integration-ha) 等其他系統。

## 使用 AllMyPrinters 監控 {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) 是 Android、iOS 和瀏覽器應用程式，可選用自行託管的代理程式（Docker、Home Assistant 附加元件、Windows、macOS）。它透過 Moonraker API 連接 U1，顯示列印進度、溫度、相機畫面及各工具頭中的線軸。

搭配 ForgeU1 時，它也會使用：
- [相機系統](camera_support.md)，包括切換至 USB 相機
- [Spoolman](spoolman.md) 線軸，包括儲存在 `card_uids` 的標籤
- [遠端螢幕](remote_screen.md)，用於查看及點按 U1 螢幕（僅限代理程式）

應用程式及代理程式可免費使用。部分代理程式功能需要付費方案。

## 使用 OpenMetrics/Prometheus 收集指標 {#collecting-metrics-with-openmetricsprometheus}

### Prometheus 和 Grafana {#prometheus-and-grafana}

啟用 prometheus-klipper-exporter 後，它已在印表機上執行。設定說明：https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

將 Prometheus 指向印表機的 IP 位址與連接埠（印表機上不需設定 Docker）。

這些指標需要 Base `1.1.0`。請僅允許受信任的網路存取匯出器。將 `<printer>` 替換為印表機的主機名稱。若要略過送料器，請移除 `&modules=snapmaker_filament_feed`。

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` 仍顯示 T0 的溫度。`klipper_extruders_temperature` 顯示 T0 至 T3 的溫度，`klipper_toolhead_active_extruder_info` 標示目前使用的工具。即使 `filament_info` 仍保留上一捲線材的資訊，`filament_detected` 為 `0` 也表示通道內沒有線材。

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

使用 DataDog 的 [OpenMetrics 整合](https://docs.datadoghq.com/integrations/openmetrics/)收集 Prometheus 指標。

**設定：**
1. 在執行 DataDog Agent 的電腦上建立 `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml`
   - 設定範例：[overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. 編輯設定，指定印表機的 IP 位址
3. 重新啟動 DataDog Agent

**儀表板範例：** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
