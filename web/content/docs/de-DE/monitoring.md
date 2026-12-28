---
title: "Überwachung"
---

# Überwachung {#monitoring}


Stelle Druckermesswerte für Überwachungssysteme wie Grafana, Home Assistant oder DataDog bereit. Verfolge Druckfortschritt, Temperaturen und Betriebsdaten.

## Verfügbare Funktionen {#available-features}

### Integrierte Messwerte der Moonraker-API {#moonraker-api-built-in-metrics}

Auf jedem Drucker mit Moonraker immer aktiv. Diese Grundfunktion benötigen folgende Clients:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Moonraker-Integration für Home Assistant

Mit der Moonraker-API kannst du eigene Messwerte erfassen.

### Exporter für Klipper-Messwerte {#klipper-metrics-exporter}

Stellt [Klipper-Messwerte](https://github.com/scross01/prometheus-klipper-exporter) über einen HTTP-Endpunkt für [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) bereit. Das mitgelieferte `prometheus-klipper-exporter` (`v0.18.0`) enthält das optionale Modul `snapmaker_purifier` für Messwerte zur oberen Abdeckung des Snapmaker U1 (Klipper-Objekt `purifier`).

Standardmäßig deaktiviert.

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md), wechsle zu „Überwachung“ und aktiviere den Klipper-Messwert-Exporter.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`, um den Exporter zu aktivieren:
```ini
[monitoring]
klipper_exporter: :9101
```

**Schritt 2:** Starte den Drucker neu, um die Änderungen zu übernehmen.

## Messwerte mit Home Assistant erfassen {#collecting-metrics-with-home-assistant}

**Einrichtung:**
1. Installiere den [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/).
2. Installiere die [Moonraker-Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) über HACS.
   - [Installationsanleitung](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Füge die Moonraker-Integration hinzu und verbinde sie mit deinem Snapmaker U1.

Nach der Einrichtung kannst du die Messwerte in Home Assistant ansehen oder an andere Systeme wie [DataDog](https://github.com/kamaradclimber/datadog-integration-ha) weiterleiten.

## Überwachung mit AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) ist eine App für Android, iOS und den Browser mit einem optionalen selbst gehosteten Agenten für Docker, als Home-Assistant-Add-on oder für Windows und macOS. Die App verbindet sich über die Moonraker-API mit dem U1 und zeigt Druckfortschritt, Temperaturen, Kamera und Spulen je Druckkopf an.

Mit ForgeU1 nutzt die App zusätzlich:
- das [Kamerasystem](camera_support.md), einschließlich des Wechsels zu einer USB-Kamera
- [Spoolman](spoolman.md)-Spulen, einschließlich der in `card_uids` gespeicherten Tags
- den [Bildschirmfernzugriff](remote_screen.md) zum Anzeigen und Bedienen des U1-Touchscreens (nur mit Agent)

App und Agent sind kostenlos nutzbar. Manche Agent-Funktionen erfordern ein kostenpflichtiges Abo.

## Messwerte mit OpenMetrics/Prometheus erfassen {#collecting-metrics-with-openmetricsprometheus}

### Prometheus und Grafana {#prometheus-and-grafana}

Sobald der prometheus-klipper-exporter aktiviert ist, läuft er auf deinem Drucker. Anleitung zur Einrichtung: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Richte Prometheus auf die IP-Adresse und den Port deines Druckers. Auf dem Drucker musst du Docker nicht einrichten.

Diese Messwerte erfordern Base `1.1.0`. Beschränken Sie den Zugriff auf den Exporter auf ein vertrauenswürdiges Netzwerk. Ersetzen Sie `<printer>` durch den Hostnamen des Druckers. Entfernen Sie `&modules=snapmaker_filament_feed`, um die Filamentzufuhr auszulassen.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` zeigt weiterhin die Temperatur von T0 an. `klipper_extruders_temperature` erfasst T0 bis T3. `klipper_toolhead_active_extruder_info` gibt das aktive Werkzeug an. Der Wert `0` bei `filament_detected` kennzeichnet einen leeren Kanal, auch wenn `filament_info` noch die letzte Spule beschreibt.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

Erfasse Prometheus-Messwerte mit der [OpenMetrics-Integration](https://docs.datadoghq.com/integrations/openmetrics/) von DataDog.

**Einrichtung:**
1. Lege `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` auf dem Rechner an, auf dem DataDog Agent läuft.
   - Beispielkonfiguration: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Trage die IP-Adresse deines Druckers in die Konfiguration ein.
3. Starte DataDog Agent neu.

**Beispielübersicht:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
