---
title: "Коррекция перекоса"
---

# Коррекция перекоса {#skew-correction}

В сборку Klipper для U1 входит модуль `skew_correction` (`klippy/extras/skew_correction.py` в [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Расширенная прошивка позволяет включить его из `extended/klipper/` и загружать в начале каждой печати с помощью [обработчика событий печати](klipper_hooks.md).

## Измерение {#measure}

Создайте `extended/klipper/skew_correction.cfg` с одной строкой и перезапустите Klipper:

```cfg
[skew_correction]
```

Конфигурация загрузит модуль без коррекции и добавит команды работы с перекосом. Напечатайте калибровочный квадрат и измерьте штангенциркулем диагонали `AC` и `BD` и сторону `AD` по [руководству Klipper по коррекции перекоса](https://www.klipper3d.org/Skew_Correction.html). Затем выполните в консоли следующую команду со своими размерами в миллиметрах:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Команда выводит величину перекоса в радианах и градусах без изменения настроек.

## Настройка {#configure}

Добавьте в тот же файл профиль со значением в радианах в `xy_skew` и обработчики:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Перезапустите Klipper. Коррекция действует с конца `PRINT_START` до начала `PRINT_END` или `CANCEL_PRINT`. Чтобы проверить её, выполните `GET_CURRENT_SKEW` во время печати.

## Примечания {#notes}

- В обработчике используйте `SKEW_PROFILE LOAD` вместо `SET_SKEW XY=...`. В модуле U1 команда `SET_SKEW XY=...` не сбрасывает позицию `gcode_move`, поэтому следующее перемещение без явного указания обеих координат `X` и `Y` может сместить головку по X. Команды `SKEW_PROFILE LOAD` и `SET_SKEW CLEAR=1` сбрасывают позицию.
- При смене инструмента `extruder.py` перемещает головку через `toolhead.manual_move` в обход преобразований `gcode_move`. Эти перемещения идут без коррекции.
- При ошибке печати `[virtual_sdcard]` запускает `CANCEL_PRINT` (`on_error_gcode` в `fluidd.cfg`), поэтому обработчик отмены сбрасывает коррекцию. При паузе коррекция сохраняется.
- Чтобы повторить измерение, удалите макрос `_PRINT_START_SKEW`, перезапустите Klipper и напечатайте квадрат.

## См. также {#see-also}

- [Дополнительные файлы конфигурации Klipper и Moonraker](klipper_includes.md)
- [Обработчики событий печати Klipper](klipper_hooks.md)
