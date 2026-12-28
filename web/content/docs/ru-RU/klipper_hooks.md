---
title: "Обработчики событий печати Klipper"
---

# Обработчики событий печати Klipper {#klipper-print-hooks}

ForgeU1 изменяет `fluidd.cfg`, добавляя систему обработчиков для `PRINT_START`, `PRINT_END` и `CANCEL_PRINT`. Функции и пользовательские макросы могут реагировать на этапы печати без изменений заводских макросов.

## Принцип работы {#how-it-works}

В конце `PRINT_START`, а также в `PRINT_END` и `CANCEL_PRINT` изменённый макрос вызывает `RUN_PRINT_HOOKS` (из `klippy/extras/print_hooks.py`), если загружен `print_hooks`. Каждый подходящий `gcode_macro` выполняется независимо. При сбое сведения об ошибке попадают в журнал и консоль, а последующие обработчики, `TURN_OFF_HEATERS` и `CANCEL_PRINT_BASE` продолжают выполняться.

| Событие | Префикс обработчика | Момент вызова |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **После** исходного макроса |
| `PRINT_END` | `_PRINT_END_` | **Перед** исходным макросом |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **После** `CANCEL_PRINT_BASE`, `M400` и `TURN_OFF_HEATERS` |

`_PRINT_END_` срабатывает до парковки и выключения нагревателей, чтобы обработчики могли завершить очистку до отключения. `_CANCEL_PRINT_` срабатывает после `CANCEL_PRINT_BASE`, `M400` и `TURN_OFF_HEATERS`, поэтому к моменту запуска обработчиков отмены нагреватели уже выключены.

Функцию можно включить или отключить в настройках прошивки в разделе **Дополнительные настройки > Обработчики событий печати Klipper** (`[print_hooks] enabled` в `extended/klipper/01_print_hooks.cfg`).

## Регистрация обработчика {#registering-a-hook}

Создайте `gcode_macro` с нужным префиксом в любом файле `.cfg`, загружаемом Klipper. Рекомендуемое место — `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Изменять существующие макросы не требуется. Система находит обработчики в активной конфигурации во время работы.

## Порядок выполнения обработчиков {#hook-ordering}

Система находит обработчики через `printer.lookup_objects('gcode_macro')` и выполняет их в алфавитном порядке по именам макросов. Если порядок важен, добавьте в начало имён числовые префиксы (например, `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Передача параметров {#passing-parameters}

Обработчики не получают параметров. Если нужны значения из слайсера (например, температура стола), прочитайте их из `printer.configfile.settings` или через общую переменную `gcode_macro`.

## Пример управления подсветкой камеры {#example-cavity-led}

Включает подсветку камеры при начале печати и выключает её после завершения или отмены.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
