---
title: "Дополнительные файлы конфигурации Klipper и Moonraker"
---

# Дополнительные файлы конфигурации Klipper и Moonraker {#klipper-and-moonraker-custom-includes}


Добавляйте собственные файлы конфигурации Klipper и Moonraker через веб-интерфейс Fluidd или Mainsail.

Файлы конфигурации автоматически подключаются из следующих каталогов:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Использование {#usage}

1. Откройте Fluidd или Mainsail (`http://<printer-ip>`).
2. Перейдите на вкладку **Конфигурация**.
3. Откройте папку **extended/klipper/** или **extended/moonraker/**.
4. Создайте файлы `.cfg` со своими настройками.
5. После внесения изменений перезапустите соответствующую службу.

### Пример макроса Klipper {#example-custom-klipper-macro}

Создайте файл `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Примеры настройки камер см. в разделе [Поддержка камер](camera_support.md#configuration).

## Важные примечания {#important-notes}

- Все файлы `.cfg` в `extended/klipper/` и `extended/moonraker/` подключаются автоматически.
- Файлы конфигурации сохраняются после перезагрузки.
- Не изменяйте и не удаляйте файлы-заглушки `00_keep.cfg`.
- При недопустимых настройках Klipper или Moonraker не запустится.
- Внимательно проверьте изменения перед печатью.

## Восстановление конфигурации {#configuration-recovery}

Если из-за недопустимых настроек Moonraker перестал работать и принтер не подключается к Wi-Fi, см. инструкции в разделе [Настройки прошивки — восстановление и сброс](firmware_config.md#recovery--reset).

## См. также {#see-also}

- [Обработчики событий печати Klipper](klipper_hooks.md) — реакция на события `PRINT_START`, `PRINT_END` и `CANCEL_PRINT` из дополнительных файлов конфигурации
