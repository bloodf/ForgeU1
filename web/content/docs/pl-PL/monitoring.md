---
title: "Monitorowanie"
---

# Monitorowanie {#monitoring}


Udostępniaj metryki drukarki do integracji z systemami monitorowania, takimi jak Grafana, Home Assistant lub DataDog. Śledź postęp druku, temperatury i dane eksploatacyjne.

## Dostępne funkcje {#available-features}

### Wbudowane metryki API Moonrakera {#moonraker-api-built-in-metrics}

Zawsze włączone we wszystkich drukarkach z Moonrakerem. To podstawowa funkcja wymagana przez aplikacje klienckie:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Integracja Moonrakera z Home Assistant

Za pomocą API Moonrakera można zbierać własne metryki.

### Eksporter metryk Klippera {#klipper-metrics-exporter}

Udostępnia [metryki Klippera](https://github.com/scross01/prometheus-klipper-exporter) przez punkt końcowy HTTP dla systemów [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). Dołączony `prometheus-klipper-exporter` (`v0.18.0`) zawiera opcjonalny moduł `snapmaker_purifier` do metryk górnej pokrywy Snapmaker U1 (obiekt Klippera `purifier`).

Domyślnie wyłączone.

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Monitorowanie i włącz Eksporter metryk Klippera.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`, aby włączyć eksporter:
```ini
[monitoring]
klipper_exporter: :9101
```

**Krok 2.** Uruchom drukarkę ponownie, aby zastosować zmiany.

## Zbieranie metryk w Home Assistant {#collecting-metrics-with-home-assistant}

**Konfiguracja:**
1. Zainstaluj [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Zainstaluj [integrację Moonrakera](https://github.com/marcolivierarsenault/moonraker-home-assistant) przez HACS
   - [Instrukcja instalacji](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Dodaj integrację Moonrakera i połącz się z Snapmaker U1

Po konfiguracji możesz wyświetlać metryki w Home Assistant lub przekazywać je do innych systemów, np. [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Monitorowanie w AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) to aplikacja na Androida, iOS oraz do przeglądarki z opcjonalnym agentem na własnym urządzeniu (Docker, dodatek Home Assistant, Windows, macOS). Łączy się z U1 przez API Moonrakera i pokazuje postęp druku, temperatury, obraz z kamery i szpule przypisane do poszczególnych głowic.

W ForgeU1 korzysta również z:
- [obsługi kamer](camera_support.md), w tym przełączania na kamerę USB
- szpul [Spoolmana](spoolman.md), w tym tagów zapisanych w `card_uids`
- [zdalnego ekranu](remote_screen.md) do wyświetlania i obsługi ekranu U1 (tylko agent)

Aplikacja i agent są bezpłatne. Niektóre funkcje agenta wymagają płatnego planu.

## Zbieranie metryk w OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus i Grafana {#prometheus-and-grafana}

Po włączeniu prometheus-klipper-exporter działa już na drukarce. Instrukcja konfiguracji: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Skieruj Prometheusa na adres IP i port drukarki. Docker na drukarce nie jest potrzebny.

Te metryki wymagają obrazu Base `1.1.0`. Ogranicz dostęp do eksportera do zaufanej sieci. Zastąp `<printer>` nazwą hosta drukarki. Aby pominąć podajniki, usuń `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` nadal podaje temperaturę T0. `klipper_extruders_temperature` obejmuje narzędzia od T0 do T3. `klipper_toolhead_active_extruder_info` wskazuje aktywne narzędzie. Wartość `0` w `filament_detected` oznacza pusty kanał, nawet jeśli `filament_info` nadal zawiera dane ostatniej szpuli.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### Agent DataDog {#datadog-agent}

Użyj [integracji OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) DataDog, aby zbierać metryki Prometheusa.

**Konfiguracja:**
1. Utwórz `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` na komputerze z agentem DataDog
   - Przykładowa konfiguracja: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Wpisz w konfiguracji adres IP drukarki
3. Uruchom ponownie agenta DataDog

**Przykładowy pulpit:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
