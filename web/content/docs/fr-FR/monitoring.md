---
title: "Supervision"
---

# Supervision {#monitoring}


Exposez les métriques de l’imprimante pour les intégrer à des systèmes de supervision comme Grafana, Home Assistant ou DataDog. Suivez la progression, les températures et les données de fonctionnement.

## Fonctions disponibles {#available-features}

### Métriques intégrées à l’API Moonraker {#moonraker-api-built-in-metrics}

Toujours activées sur toutes les imprimantes utilisant Moonraker. Cette fonction essentielle est nécessaire aux applications clientes :
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Intégration Moonraker Home Assistant

Vous pouvez créer une collecte de métriques personnalisée avec l’API Moonraker.

### Exportateur de métriques Klipper {#klipper-metrics-exporter}

Expose les [métriques Klipper](https://github.com/scross01/prometheus-klipper-exporter) via un point de terminaison HTTP pour les systèmes [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). Le `prometheus-klipper-exporter` inclus (`v0.18.0`) comprend le module facultatif `snapmaker_purifier` pour les métriques du couvercle supérieur Snapmaker U1 (objet Klipper `purifier`).

Désactivé par défaut.

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Monitoring et activez Klipper Metrics Exporter.

#### Configuration manuelle (avancé) {#manual-setup-advanced}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` pour activer l’exporteur :
```ini
[monitoring]
klipper_exporter: :9101
```

**Étape 2 :** redémarrez l’imprimante pour appliquer les modifications.

## Collecter les métriques avec Home Assistant {#collecting-metrics-with-home-assistant}

**Configuration :**
1. Installez [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/)
2. Installez [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) via HACS
   - [Instructions d’installation](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Ajoutez l’intégration Moonraker et connectez-la à votre Snapmaker U1

Une fois configurée, vous pouvez consulter les métriques dans Home Assistant ou les transmettre à d’autres systèmes comme [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Supervision avec AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) est une application pour Android, iOS et navigateur, avec un agent auto-hébergé facultatif (Docker, module Home Assistant, Windows, macOS). Elle se connecte à l’U1 par l’API Moonraker et affiche la progression, les températures, la caméra et les bobines de chaque tête d’outil.

Avec ForgeU1, elle utilise aussi :
- le [système de caméra](camera_support.md), y compris le passage à une caméra USB
- les bobines [Spoolman](spoolman.md), y compris les étiquettes stockées dans `card_uids`
- l’[écran à distance](remote_screen.md), pour voir et toucher l’écran U1 (agent uniquement)

L’application et l’agent sont gratuits. Certaines fonctions de l’agent nécessitent un abonnement payant.

## Collecter les métriques avec OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus et Grafana {#prometheus-and-grafana}

Une fois activé, prometheus-klipper-exporter fonctionne déjà sur votre imprimante. Instructions de configuration : https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Configurez Prometheus avec l’adresse IP et le port de l’imprimante (aucune configuration Docker nécessaire sur l’imprimante).

Ces métriques nécessitent la Base `1.1.0`. Limitez l’accès à l’exportateur à un réseau de confiance. Remplacez `<printer>` par le nom d’hôte de l’imprimante. Pour ignorer les chargeurs de filament, retirez `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` indique toujours la température de T0. `klipper_extruders_temperature` couvre T0 à T3. `klipper_toolhead_active_extruder_info` indique l’outil actif. La valeur `0` de `filament_detected` signale un canal vide, même si `filament_info` conserve les données de la dernière bobine.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

Utilisez l’[intégration OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) de DataDog pour collecter les métriques Prometheus.

**Configuration :**
1. Créez `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` sur l’ordinateur exécutant DataDog Agent
   - Exemple de configuration : [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Modifiez la configuration avec l’adresse IP de votre imprimante
3. Redémarrez DataDog Agent

**Exemple de tableau de bord :** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
