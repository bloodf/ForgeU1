---
title: "Реализация AFC-Lite"
---

# Реализация AFC-Lite {#afc-lite-stub-implementation}

**Экспериментальная функция.** Её могут удалить в любой момент без предупреждения.

## Обзор {#overview}

Слой совместимости имитирует [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/), чтобы во Fluidd и Mainsail отображались панели AFC. Он только сообщает состояние и не управляет оборудованием AFC.

## Назначение {#why-this-exists}

Позволяет управлять экструдерами U1 через интерфейс `Fluidd/Mainsail`.

## Возможности {#what-it-provides}

**Отображение состояния:**

- Совместимые с AFC точки API состояния для интерфейсов Fluidd и Mainsail.
- Сопоставление четырёх экструдеров U1 с каналами AFC (E0–E3).
- Отображение данных филамента из `print_task_config`.
- В окне запуска печати Fluidd можно выбрать канал для каждого инструмента. Moonraker передаёт
  метаданные `filament_weights` и `filament_colors`. Для файлов, загруженных до обновления, повторите сканирование метаданных.

**Макросы:**

- `CHANGE_TOOL` — обёртка для `AUTO_FEEDING`.
- `LANE_UNLOAD` — обёртка для `AUTO_FEEDING UNLOAD=1`.
- `SET_COLOR` — обёртка для `SET_PRINT_FILAMENT_CONFIG`.
- `SET_MATERIAL` — обёртка для `SET_PRINT_FILAMENT_CONFIG`.
- `SET_MAP` — обёртка для `SET_PRINT_EXTRUDER_MAP`.

## Ограничения {#limitations}

**Недоступно:**

- Интеграция со Spoolman (запланирована для будущей версии).
- Учёт филамента и базы данных.
- Настройка резервного канала на случай окончания филамента.
- Сопоставление одного экструдера с несколькими логическими инструментами.
- Оборудование AFC (распределители, буферы и другие устройства).

**Технические ограничения:**

- Параметры конфигурации AFC.cfg не действуют в AFC-Lite.
- Изменение цвета, материала и других параметров филамента с RFID через AFC не поддерживается и приводит к ошибке.
- Массу нельзя изменить. Она зафиксирована на 1000 г.
- Резервный канал на случай окончания филамента нельзя изменить.
- Все операции с филаментом выполняются штатным `AUTO_FEEDING` U1.
- Доступно только отображение состояния, без управления оборудованием AFC.

## Включение и отключение {#enablingdisabling}

> **AFC Lite и полный AFC-Klipper-Add-On нельзя включить
> одновременно.** Включение полного дополнения сначала отключает AFC Lite.
> Пока полное дополнение активно, включить AFC Lite нельзя.
> Сначала отключите полное дополнение.

Включите функцию в настройках Fluidd или Mainsail в разделе **Интеграции > AFC Lite через Fluidd/Mainsail** либо вручную:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Для отключения:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Примеры {#examples}

**Синхронизация со Snapmaker Orca:**

![Синхронизация AFC со Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Переназначение инструментов:**

![Переназначение инструментов AFC](images/afc_tools.gif)

## См. также {#see-also}

- [Интеграция со Spoolman](spoolman.md) — автоматический поиск катушки, привязка UID метки и отслеживание активной катушки через SpoolLink.
