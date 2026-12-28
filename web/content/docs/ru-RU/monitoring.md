---
title: "Мониторинг"
---

# Мониторинг {#monitoring}


Передавайте метрики принтера в системы мониторинга, например Grafana, Home Assistant или DataDog. Отслеживайте ход печати, температуру и рабочие параметры.

## Доступные функции {#available-features}

### Встроенные метрики API Moonraker {#moonraker-api-built-in-metrics}

Метрики всегда доступны на принтерах с Moonraker. Их используют следующие клиенты:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Интеграция Moonraker для Home Assistant

API Moonraker также позволяет настроить собственный сбор метрик.

### Экспорт метрик Klipper {#klipper-metrics-exporter}

Передаёт [метрики Klipper](https://github.com/scross01/prometheus-klipper-exporter) через точку HTTP для систем [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). Входящий в комплект `prometheus-klipper-exporter` (`v0.18.0`) включает необязательный модуль `snapmaker_purifier` для метрик верхней крышки Snapmaker U1 (объект Klipper `purifier`).

По умолчанию выключено.

#### Через веб-интерфейс настроек прошивки (рекомендуется) {#using-firmware-config-web-ui-preferred}

В веб-интерфейсе [настроек прошивки](firmware_config.md) откройте раздел мониторинга и включите экспорт метрик Klipper.

#### Ручная настройка {#manual-setup-advanced}

**Шаг 1.** Измените `/home/lava/printer_data/config/extended/extended2.cfg`, чтобы включить экспорт:
```ini
[monitoring]
klipper_exporter: :9101
```

**Шаг 2.** Перезагрузите принтер, чтобы применить изменения.

## Сбор метрик в Home Assistant {#collecting-metrics-with-home-assistant}

**Настройка:**
1. Установите [Home Assistant Community Store (HACS)](https://www.hacs.xyz/docs/use/).
2. Установите [интеграцию Moonraker](https://github.com/marcolivierarsenault/moonraker-home-assistant) через HACS.
   - [Инструкция по установке](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Добавьте интеграцию Moonraker и подключитесь к Snapmaker U1.

После настройки метрики можно просматривать в Home Assistant или пересылать другим системам, например [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## Мониторинг через AllMyPrinters {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) — приложение для Android, iOS и браузера. Для него доступен необязательный агент, который можно разместить у себя (Docker, дополнение Home Assistant, Windows, macOS). Приложение подключается к U1 через API Moonraker и показывает ход печати, температуры, камеру и катушки в каждой печатающей головке.

В ForgeU1 приложение также использует:
- [службы камер](camera_support.md), включая переключение на камеру USB;
- катушки [Spoolman](spoolman.md), включая метки, хранящиеся в `card_uids`;
- [удалённый экран](remote_screen.md) для просмотра дисплея U1 и нажатий на нём (только через агент).

Приложение и агент бесплатны. Для некоторых функций агента требуется платный тариф.

## Сбор метрик через OpenMetrics/Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus и Grafana {#prometheus-and-grafana}

После включения prometheus-klipper-exporter уже работает на принтере. Инструкция по настройке: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example.

Укажите в Prometheus IP-адрес и порт принтера. Docker на принтере настраивать не нужно.

Для этих метрик нужен образ Base `1.1.0`. Ограничьте доступ к экспортёру доверенной сетью. Замените `<printer>` сетевым именем принтера. Чтобы исключить устройства подачи филамента, уберите `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` по-прежнему показывает температуру T0. `klipper_extruders_temperature` охватывает инструменты от T0 до T3. `klipper_toolhead_active_extruder_info` указывает активный инструмент. Значение `0` у `filament_detected` означает, что канал пуст, даже если `filament_info` хранит данные последней катушки.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### Агент DataDog {#datadog-agent}

Собирайте метрики Prometheus через [интеграцию OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) для DataDog.

**Настройка:**
1. Создайте `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` на компьютере с агентом DataDog.
   - Пример конфигурации: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml).
2. Укажите в конфигурации IP-адрес принтера.
3. Перезапустите агент DataDog.

**Пример панели мониторинга:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
