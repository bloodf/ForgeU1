---
title: "Monitoraggio"
---

# Monitoraggio {#monitoring}


Esponi le metriche della stampante per l'integrazione con sistemi di monitoraggio come Grafana, Home Assistant o DataDog. Monitora avanzamento di stampa, temperature e dati operativi.

## Funzioni disponibili {#available-features}

### Metriche integrate nell'API Moonraker {#moonraker-api-built-in-metrics}

Sempre abilitate su tutte le stampanti che eseguono Moonraker. Sono una funzione essenziale richiesta dalle applicazioni client:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Integrazione Moonraker di Home Assistant

Puoi creare una raccolta personalizzata di metriche usando l'API Moonraker.

### Esportatore metriche Klipper {#klipper-metrics-exporter}

Espone le [metriche Klipper](https://github.com/scross01/prometheus-klipper-exporter) tramite endpoint HTTP per sistemi [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). Il componente `prometheus-klipper-exporter` (`v0.18.0`) incluso contiene il modulo facoltativo `snapmaker_purifier` per le metriche del coperchio superiore Snapmaker U1 (oggetto Klipper `purifier`).

Disabilitato per impostazione predefinita.

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Monitoring e abilita Klipper Metrics Exporter.

#### Configurazione manuale (avanzata) {#manual-setup-advanced}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg` per abilitare l'esportatore:
```ini
[monitoring]
klipper_exporter: :9101
```

**Passaggio 2:** riavvia la stampante per applicare le modifiche.

## Raccolta delle metriche con Home Assistant {#collecting-metrics-with-home-assistant}

**Configurazione:**
1. Installa [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Installa [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) tramite HACS
   - [Istruzioni di installazione](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Aggiungi l'integrazione Moonraker e connettiti alla tua Snapmaker U1

Dopo la configurazione, puoi visualizzare le metriche in Home Assistant o inoltrarle ad altri sistemi come [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Monitoraggio con AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) è un'app per Android, iOS e browser, con un agente self-hosted facoltativo (Docker, componente aggiuntivo Home Assistant, Windows, macOS). Si connette alla U1 tramite l'API Moonraker e mostra avanzamento di stampa, temperature, fotocamera e bobine in ogni testa di stampa.

Con ForgeU1 usa anche:
- lo [stack delle fotocamere](camera_support.md), incluso il passaggio a una fotocamera USB
- le bobine [Spoolman](spoolman.md), inclusi i tag salvati in `card_uids`
- lo [schermo remoto](remote_screen.md), per vedere e toccare il display U1 (solo agente)

L'app e l'agente sono gratuiti. Alcune funzioni dell'agente richiedono un piano a pagamento.

## Raccolta delle metriche con OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus e Grafana {#prometheus-and-grafana}

Quando abilitato, prometheus-klipper-exporter è già in esecuzione sulla stampante. Istruzioni di configurazione: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Configura Prometheus con l'indirizzo IP e la porta della stampante (non serve configurare Docker sulla stampante).

Queste metriche richiedono la Base `1.1.0`. Limita l’accesso all’esportatore a una rete fidata. Sostituisci `<printer>` con il nome host della stampante. Per escludere gli alimentatori, rimuovi `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` indica ancora la temperatura di T0. `klipper_extruders_temperature` copre da T0 a T3. `klipper_toolhead_active_extruder_info` identifica l’utensile attivo. Il valore `0` in `filament_detected` indica un canale vuoto anche se `filament_info` conserva i dati dell’ultima bobina.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### Agente DataDog {#datadog-agent}

Usa l'[integrazione OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) di DataDog per raccogliere le metriche Prometheus.

**Configurazione:**
1. Crea `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` sul computer che esegue l'agente DataDog
   - Configurazione di esempio: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Modifica la configurazione impostando l'indirizzo IP della stampante
3. Riavvia l'agente DataDog

**Dashboard di esempio:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
