---
title: Monitoring
---

# Monitoring


Expose printer metrics for integration with monitoring systems like Grafana, Home Assistant, or DataDog. Track print progress, temperatures, and operational data.

## Available Features

### Moonraker API Built-in Metrics

Always enabled on all printers running Moonraker. This is a core feature required by client applications:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Home Assistant Moonraker integration

You can create custom metrics collection using the Moonraker API.

### Klipper Metrics Exporter

Exposes [Klipper metrics](https://github.com/scross01/prometheus-klipper-exporter) via HTTP endpoint for [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) systems. The bundled `prometheus-klipper-exporter` (`v0.18.0`) includes the optional `snapmaker_purifier` module for Snapmaker U1 top cover metrics (`purifier` Klipper object).

Disabled by default.

#### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Monitoring section, and enable Klipper Metrics Exporter.

#### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg` to enable the exporter:
```ini
[monitoring]
klipper_exporter: :9101
```

**Step 2:** Reboot the printer for changes to take effect.

## Collecting Metrics with Home Assistant

**Setup:**
1. Install [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Install [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) via HACS
   - [Installation instructions](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Add Moonraker integration and connect to your Snapmaker U1

Once configured, you can view metrics in Home Assistant or forward them to other systems like [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Monitoring with AllMyPrinters

[AllMyPrinters](https://allmyprinters.com) is an app for Android, iOS and the browser, with an optional self-hosted agent (Docker, Home Assistant add-on, Windows, macOS). It connects to the U1 through the Moonraker API and shows print progress, temperatures, the camera and the spools in each toolhead.

With ForgeU1 it also uses:
- the [camera stack](camera_support.md), including switching to a USB camera
- [Spoolman](spoolman.md) spools, including tags stored in `card_uids`
- the [remote screen](remote_screen.md), to see and tap the U1 display (agent only)

The app and the agent are free to use. Some agent features need a paid plan.

## Collecting Metrics with OpenMetrics/Prometheus

### Prometheus and Grafana

The prometheus-klipper-exporter is already running on your printer when enabled. Setup instructions:
https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Point Prometheus to your printer's IP address and port (no Docker setup needed on the printer).

These metrics require Base `1.1.0`. Restrict exporter access to a trusted network. Replace `<printer>` with the printer hostname. Omit `&modules=snapmaker_filament_feed` to skip the feeders.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` still reports T0. `klipper_extruders_temperature` covers T0–T3. `klipper_toolhead_active_extruder_info` identifies the active tool. A `filament_detected` value of `0` means the channel is empty even if `filament_info` still describes the last spool.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent

Use DataDog's [OpenMetrics integration](https://docs.datadoghq.com/integrations/openmetrics/) to collect Prometheus metrics.

**Setup:**
1. Create `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` on the computer running DataDog Agent
   - Example config: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Edit config to set your printer's IP address
3. Restart DataDog Agent

**Example Dashboard:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
