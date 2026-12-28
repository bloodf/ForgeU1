---
title: "Supervisión"
---

# Supervisión {#monitoring}


Exponga las métricas de la impresora para integrarlas con sistemas de supervisión como Grafana, Home Assistant o DataDog. Consulte el progreso de impresión, las temperaturas y los datos de funcionamiento.

## Funciones disponibles {#available-features}

### Métricas integradas de la API de Moonraker {#moonraker-api-built-in-metrics}

Siempre activadas en todas las impresoras que ejecutan Moonraker. Es una función básica necesaria para las aplicaciones cliente:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Integración Moonraker de Home Assistant

Puede crear una recopilación de métricas personalizada con la API de Moonraker.

### Exportador de métricas de Klipper {#klipper-metrics-exporter}

Expone [métricas de Klipper](https://github.com/scross01/prometheus-klipper-exporter) mediante un punto de acceso HTTP para sistemas [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). El `prometheus-klipper-exporter` incluido (`v0.18.0`) contiene el módulo opcional `snapmaker_purifier` para las métricas de la cubierta superior de Snapmaker U1 (objeto Klipper `purifier`).

Desactivado de forma predeterminada.

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abra la interfaz web de [firmware-config](firmware_config.md), vaya a la sección Supervisión y active Klipper Metrics Exporter.

#### Configuración manual (avanzada) {#manual-setup-advanced}

**Paso 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para activar el exportador:
```ini
[monitoring]
klipper_exporter: :9101
```

**Paso 2:** Reinicia la impresora para que los cambios surtan efecto.

## Recopilar métricas con Home Assistant {#collecting-metrics-with-home-assistant}

**Configuración:**
1. Instale [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Instale [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) mediante HACS
   - [Instrucciones de instalación](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Añada la integración Moonraker y conéctela a su Snapmaker U1

Una vez configurada, puede ver las métricas en Home Assistant o enviarlas a otros sistemas como [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Supervisión con AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) es una aplicación para Android, iOS y el navegador, con un agente opcional autoalojado (Docker, complemento de Home Assistant, Windows, macOS). Se conecta a la U1 mediante la API de Moonraker y muestra el progreso de impresión, las temperaturas, la cámara y las bobinas de cada cabezal.

Con ForgeU1 también usa:
- el [sistema de cámara](camera_support.md), incluido el cambio a una cámara USB
- las bobinas de [Spoolman](spoolman.md), incluidas las etiquetas guardadas en `card_uids`
- la [pantalla remota](remote_screen.md), para ver y tocar la pantalla de la U1 (solo con el agente)

La aplicación y el agente son gratuitos. Algunas funciones del agente requieren un plan de pago.

## Recopilar métricas con OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus y Grafana {#prometheus-and-grafana}

prometheus-klipper-exporter ya se está ejecutando en la impresora cuando está activado. Instrucciones de configuración: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Configure Prometheus para que apunte a la dirección IP y el puerto de la impresora (no necesita configurar Docker en la impresora).

### Agente de DataDog {#datadog-agent}

Use la [integración OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) de DataDog para recopilar métricas de Prometheus.

**Configuración:**
1. Cree `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` en el equipo que ejecuta DataDog Agent
   - Ejemplo de configuración: [overlays/firmware-extended/66-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/66-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Edite la configuración para establecer la dirección IP de la impresora
3. Reinicie DataDog Agent

**Ejemplo de panel:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
