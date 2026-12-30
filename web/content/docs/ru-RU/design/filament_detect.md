---
title: "Поддержка внешнего RFID"
---

# Поддержка внешнего RFID {#external-rfid-support}

Этот документ определяет контракт интеграции внешнего RFID с ForgeU1. Сведения о сборке и работе с оверлеями приведены в разделе [Сборка из исходников](../development.md).

## Поля `filament_detect` {#filament_detect-fields}

Объект `filament_detect` хранит состояние филамента по каждому каналу в `FILAMENT_INFO_STRUCT`. Те же имена полей:

- возвращаются `GET /printer/objects/query?filament_detect` по адресу `result.status.filament_detect.info[channel]`
- принимаются `POST /printer/filament_detect/set` в объекте `info` (доступное для записи подмножество, неизвестные ключи отклоняются)

Поля, доступные для записи:

| Поле | Тип | Допустимые значения или формат | Примечания |
|---|---|---|---|
| `VENDOR` | `string` | Любая строка | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Другие значения принимаются, но не сопоставляются со значениями протокола RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Другие значения принимаются, но не сопоставляются со значениями протокола RFID |
| `RGB_1` | `int` | Целое значение RGB | |
| `RGB_2` | `int` | Целое значение RGB | Для чтения требуется `COLOR_NUMS` >= 2 |
| `RGB_3` | `int` | Целое значение RGB | Для чтения требуется `COLOR_NUMS` >= 3 |
| `RGB_4` | `int` | Целое значение RGB | Для чтения требуется `COLOR_NUMS` >= 4 |
| `RGB_5` | `int` | Целое значение RGB | Для чтения требуется `COLOR_NUMS` >= 5 |
| `MULTI_MODE` | `int` | `0` — сегменты, `1` — градиент | Режим отображения нескольких цветов (значения Snapmaker), возвращается как `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Целое число от 0 до 255 | |
| `HOTEND_MIN_TEMP` | `int` | Целое число | |
| `HOTEND_MAX_TEMP` | `int` | Целое число | |
| `BED_TEMP` | `int` | Целое число | |
| `CARD_UID` | `list[int]` | Массив целых чисел размером в байт | Показывает, что метка физически присутствует, независимо от данных филамента |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Аппаратный тип метки, независимо от данных филамента |
| `SKU` | `int` | Целое число | |

Поля только для чтения (возвращаются при запросе, не принимаются `set`):

| Поле | Примечания |
|---|---|
| `ARGB_COLOR` | Вычисляется: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true`, если `info` содержит хотя бы одно поле филамента, кроме `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` в момент последней записи в канал через `filament_detect/set` или при прямом чтении оборудования M1/NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Вычисляется по числу переданных полей `RGB_x` (минимум 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## Контракт API: `filament_detect/set` {#api-contract-filament_detectset}

Эндпоинт:

- `POST /printer/filament_detect/set`

Структура запроса:

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| Поле | Обязательное | Тип | Допустимые значения |
|---|---|---|---|
| `channel` | Да | `int` | `0..3` |
| `info` | Нет | `object` | См. правила записи ниже |
| `clear` | Нет | `int` или `bool` | `0` (по умолчанию) или `1`. Если передать `1` без полей филамента, слот также очищается в `print_task_config` |

Ответ:

- Успех: `{"state": "success"}`
- Ошибка: `{"state": "error", "message": "..."}`

### Правила записи {#set-semantics}

Эндпоинт работает в четырёх режимах в зависимости от полей филамента в `info`. Поле `CARD_UID` независимо от режима. Его можно передать, чтобы отметить физическое присутствие метки, даже если она не содержит данных филамента:

| Режим | Содержимое `info` | `OFFICIAL` | Способ обновления |
|---|---|---|---|
| Полное обновление | Одно или несколько полей филамента (± `CARD_UID`) | `true` | Вызывается `_filament_info_update` и отражается `print_task_config` |
| Метка есть, данных нет | Только `CARD_UID` | `false` | Прямое присваивание, `print_task_config` не меняется |
| Нет данных филамента | Пусто (`{}`) | `false` | Прямое присваивание. Поля филамента сбрасываются к значениям `FILAMENT_INFO_STRUCT` по умолчанию, `print_task_config` не меняется |
| Метка не прочитана | Отсутствует | Без изменений или `false` | Пока в слоте есть ненулевой `CARD_UID`, только `state` переводится в состояние простоя, а запись сохраняется. Иначе поведение совпадает с пустым `info` |

`clear: 1` меняет поведение последних трёх режимов. Если слот в `print_task_config` помечен как официальный, вызывается `_filament_info_update`, чтобы очистить его и там. Заданный пользователем филамент не считается официальным и никогда не удаляется. Если передать `clear: 1` без `info`, запись очищается, даже если содержит `CARD_UID`.

Чтобы очистить слот, считыватель должен отправить `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Если считыватель не обнаружил метку, он опускает `info`. Одна неудачная попытка чтения не удаляет ранее прочитанную карточку. Запись очищается при извлечении филамента с `FILAMENT_DT_CLEAR` или при вызове с пустым `info` либо `clear: 1`.

`CARD_UID` и `CARD_TYPE` удаляются до вычисления `has_params`, поэтому ни одно из этих полей не учитывается в `OFFICIAL`. `CARD_TYPE` заполняется автоматически при чтении оборудования (`NTAG` через `filament_protocol_ndef`, `M1` через `filament_protocol`).

Обычно `channel` идентифицирует целевую печатающую головку. Если для внешнего считывателя включено необязательное сопоставление держателей RFID, поле идентифицирует физический держатель, который преобразуется в номер настроенной головки до обновления состояния филамента. Внешний режим по умолчанию сохраняет совместимость с существующими клиентами API.

## Интеграция с OpenRFID {#openrfid-integration}

OpenRFID вызывает `filament_detect/set` через Moonraker. Способ вызова задаётся в `[components] openrfid_transport` файла `extended2.cfg` или в пункте **Транспорт OpenRFID для Moonraker** в [настройках прошивки](../firmware_config.md):

| Значение | Экспортёр | Файлы конфигурации | С параметром `force_logins` в Moonraker |
|---|---|---|---|
| `socket` (по умолчанию) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` через `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Работает, вход на сокете не требуется |
| `http` (устаревший) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Отклоняется с кодом 401 |

Оба способа передают одинаковые данные. Чтобы переопределить отдельные ключи секции экспортёра в `openrfid_user.cfg`, укажите имя секции, соответствующее выбранному транспорту, например `[moonraker_socket_exporter success_exporter]`.

Экспортёры:

| Экспортёр | Событие | Данные | Результат |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Запись только UID. Аппаратный UID сохраняется, даже если данные метки не удаётся декодировать |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Метка не прочитана. Определение завершается, ранее записанная в слот карточка сохраняется |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Полное обновление данными филамента с метки |

В режиме чтения по запросу пустой UID засчитывается как попытка без обнаружения метки. Когда попытки заканчиваются, OpenRFID отправляет событие `TAG_NOT_PRESENT`.

`success_exporter` отправляет `MULTI_MODE` `1`, если обработчик сообщает `color_mode` `gradient`, и `0` в остальных случаях. Патч `05-openspool-gradient-color-mode.patch` добавляет `color_mode` и чтение `color_type` и `additional_color_hexes` в обработчик OpenSpool в OpenRFID. Патч `19-snapmaker-color-mode.patch` добавляет `color_mode` в обработчик Snapmaker: в метках Snapmaker M1 значение `MULTI_MODE`, равное `0`, даёт `segment`, а любое другое — `gradient`. Остальные обработчики сообщают `0`.

## Входные данные в расширенном формате OpenSpool U1 {#openspool-u1-extended-format-input}

В этой прошивке используется вариант OpenSpool под названием **OpenSpool U1 Extended Format**.

Минимальный набор данных:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Расширенный набор данных:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

Сопоставление полей для расширенного формата OpenSpool U1:

| Поле OpenSpool | `filament_detect/set.info` | Цель в `print_task_config` | Правило |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | Строка передаётся без изменений |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | Рекомендуется верхний регистр |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | Строка передаётся без изменений |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | Нормализуется до `RRGGBB` и преобразуется в целое число. Альфа-канал добавляется позднее |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | Целое число передаётся без изменений и объединяется с `RGB_1` в `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | Хранится только в `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | Хранится только в `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | Сводится к одной температуре стола |
| `protocol` | `N/A` | `N/A` | Только проверка парсером |
| `version` | `N/A` | `N/A` | У эндпоинта нет поля |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | Сопоставляется с `RGB_2`..`RGB_5`. `COLOR_NUMS` вычисляется по общему количеству цветов |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | Преобразование значений OrcaSlicer в значения Snapmaker: `0` (градиент) становится `1`, `1` или отсутствие поля (по умолчанию) становится `0` |
| `diameter` | `N/A` | `N/A` | У эндпоинта нет поля |
| `weight` | `N/A` | `N/A` | У эндпоинта нет поля |

### Пример {#example}

Исходные данные в расширенном формате OpenSpool U1:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

Вызов 1 (преобразование и запись внешним мостом или клиентом):

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

Ответ на вызов 1:

```json
{
  "state": "success"
}
```

Вызов 2 (чтение `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Ответ на вызов 2 (относящиеся к примеру поля):

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

Вызов 3 (чтение `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Ответ на вызов 3 (относящиеся к примеру поля):

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

Преобразования в этом примере:

| Источник | Значение после преобразования | Целевое поле |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| Вычисляемое значение | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| Правило `OFFICIAL` | Непустое `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| Копия идентификатора | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Ссылки {#references}

Оверлеи репозитория:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Исходный код Klipper:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
