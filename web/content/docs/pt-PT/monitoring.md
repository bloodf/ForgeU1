---
title: "Monitorização"
---

# Monitorização {#monitoring}


Disponibilize métricas da impressora para integração com sistemas de monitorização como Grafana, Home Assistant ou DataDog. Acompanhe o progresso da impressão, as temperaturas e os dados de funcionamento.

## Funcionalidades disponíveis {#available-features}

### Métricas integradas da API Moonraker {#moonraker-api-built-in-metrics}

Sempre ativas em todas as impressoras com Moonraker. É uma funcionalidade principal necessária às aplicações cliente:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Integração Moonraker do Home Assistant

Pode criar uma recolha de métricas personalizada com a API Moonraker.

### Exportador de métricas do Klipper {#klipper-metrics-exporter}

Disponibiliza [métricas do Klipper](https://github.com/scross01/prometheus-klipper-exporter) através de um endpoint HTTP para sistemas [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). O `prometheus-klipper-exporter` incluído (`v0.19.0`) contém o módulo opcional `snapmaker_purifier` para métricas da tampa superior da Snapmaker U1 (objeto Klipper `purifier`).

Desativado por predefinição.

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface Web do [firmware-config](firmware_config.md), vá à secção de monitorização e ative o Klipper Metrics Exporter.

#### Configuração manual (avançado) {#manual-setup-advanced}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar o exportador:
```ini
[monitoring]
klipper_exporter: :9101
```

**Passo 2:** Reinicie a impressora para aplicar as alterações.

## Recolher métricas com o Home Assistant {#collecting-metrics-with-home-assistant}

**Configuração:**
1. Instale o [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Instale a [integração Moonraker](https://github.com/marcolivierarsenault/moonraker-home-assistant) através do HACS
   - [Instruções de instalação](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Adicione a integração Moonraker e ligue-a à Snapmaker U1

Depois de configurada, pode ver as métricas no Home Assistant ou enviá-las para outros sistemas como o [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Monitorização com o AllMyPrinters {#monitoring-with-allmyprinters}

O [AllMyPrinters](https://allmyprinters.com) é uma aplicação para Android, iOS e navegador, com um agente opcional alojado pelo utilizador (Docker, suplemento Home Assistant, Windows, macOS). Liga-se à U1 através da API Moonraker e mostra o progresso da impressão, as temperaturas, a câmara e as bobinas em cada cabeça de ferramenta.

Com o ForgeU1 também utiliza:
- a [infraestrutura de câmara](camera_support.md), incluindo a mudança para uma câmara USB
- bobinas do [Spoolman](spoolman.md), incluindo etiquetas guardadas em `card_uids`
- o [ecrã remoto](remote_screen.md), para ver e tocar no ecrã da U1 (apenas agente)

A aplicação e o agente são gratuitos. Algumas funcionalidades do agente requerem um plano pago.

## Recolher métricas com OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus e Grafana {#prometheus-and-grafana}

O prometheus-klipper-exporter já está em execução na impressora quando ativado. Instruções de configuração: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Configure o Prometheus com o endereço IP e a porta da impressora (não é necessário configurar Docker na impressora).

Estas métricas requerem a Base `1.1.0`. Restrinja o acesso ao exportador a uma rede de confiança. Substitua `<printer>` pelo nome da impressora na rede. Para ignorar os alimentadores, remova `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` continua a indicar a temperatura de T0. `klipper_extruders_temperature` abrange T0 a T3. `klipper_toolhead_active_extruder_info` identifica a ferramenta ativa. O valor `0` em `filament_detected` indica um canal vazio, mesmo que `filament_info` ainda descreva a última bobina.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### Agente DataDog {#datadog-agent}

Utilize a [integração OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) do DataDog para recolher métricas Prometheus.

**Configuração:**
1. Crie `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` no computador que executa o agente DataDog
   - Exemplo de configuração: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Edite a configuração para definir o endereço IP da impressora
3. Reinicie o agente DataDog

**Painel de exemplo:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
