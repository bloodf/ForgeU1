---
title: "Monitoramento"
---

# Monitoramento {#monitoring}


Disponibilize métricas da impressora para integração com sistemas de monitoramento como Grafana, Home Assistant ou DataDog. Acompanhe o progresso da impressão, temperaturas e dados operacionais.

## Recursos disponíveis {#available-features}

### Métricas integradas à API do Moonraker {#moonraker-api-built-in-metrics}

Sempre ativadas em todas as impressoras com Moonraker. Este é um recurso essencial exigido por aplicativos clientes:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Integração Moonraker do Home Assistant

Você pode criar uma coleta personalizada de métricas usando a API do Moonraker.

### Exportador de métricas do Klipper {#klipper-metrics-exporter}

Disponibiliza [métricas do Klipper](https://github.com/scross01/prometheus-klipper-exporter) por um endpoint HTTP para sistemas [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). O `prometheus-klipper-exporter` incluído (`v0.18.0`) contém o módulo opcional `snapmaker_purifier` para métricas da tampa superior da Snapmaker U1 (objeto Klipper `purifier`).

Desativado por padrão.

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web do [firmware-config](firmware_config.md), vá para a seção Monitoring e ative Klipper Metrics Exporter.

#### Configuração manual (avançado) {#manual-setup-advanced}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar o exportador:
```ini
[monitoring]
klipper_exporter: :9101
```

**Etapa 2:** Reinicie a impressora para aplicar as alterações.

## Coleta de métricas com o Home Assistant {#collecting-metrics-with-home-assistant}

**Configuração:**
1. Instale o [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Instale a [integração Moonraker](https://github.com/marcolivierarsenault/moonraker-home-assistant) pelo HACS
   - [Instruções de instalação](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Adicione a integração Moonraker e conecte-a à sua Snapmaker U1

Após a configuração, você pode visualizar as métricas no Home Assistant ou encaminhá-las para outros sistemas, como o [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Monitoramento com AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) é um aplicativo para Android, iOS e navegador, com um agente opcional hospedado por você (Docker, complemento do Home Assistant, Windows, macOS). Ele se conecta à U1 pela API do Moonraker e mostra o progresso da impressão, temperaturas, câmera e bobinas em cada cabeçote.

Com o ForgeU1, ele também usa:
- a [estrutura de câmera](camera_support.md), incluindo a troca para uma câmera USB
- bobinas do [Spoolman](spoolman.md), incluindo etiquetas armazenadas em `card_uids`
- a [tela remota](remote_screen.md), para visualizar e tocar na tela da U1 (somente com o agente)

O aplicativo e o agente são gratuitos. Alguns recursos do agente exigem um plano pago.

## Coleta de métricas com OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus e Grafana {#prometheus-and-grafana}

O prometheus-klipper-exporter já está em execução na sua impressora quando ativado. Instruções de configuração: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Aponte o Prometheus para o endereço IP e a porta da impressora (não é necessário configurar Docker na impressora).

### Agente DataDog {#datadog-agent}

Use a [integração OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) do DataDog para coletar métricas do Prometheus.

**Configuração:**
1. Crie `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` no computador que executa o agente DataDog
   - Exemplo de configuração: [overlays/firmware-extended/66-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/66-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Edite a configuração para definir o endereço IP da impressora
3. Reinicie o agente DataDog

**Exemplo de painel:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
