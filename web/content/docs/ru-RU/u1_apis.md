---
title: "API и контракты ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Расширенные API и контракты U1 {#u1-extended-apis-and-contracts}

ForgeU1 предоставляет обратно совместимые контракты HTTP, WebSocket, статуса Klipper и G-code для [`u1control`](plugins.md) и других клиентов Moonraker. Все файлы этапа 7 находятся внутри путей `04-modular-updates` и поставляются в `U1_layer_<profile>_<version>.tar.gz`. Перепрошивать базовую `.bin` на принтерах с `f374c821` или новее не нужно.

## Согласование возможностей {#capabilities-handshake}

`GET /firmware-config/api/capabilities` за один запрос возвращает метаданные обнаружения с версией:

- `api_version`: `1`
- `"brand": "ForgeU1"` идентифицирует прошивку.
- `"fork": "bloodf"` и `"codename": "bloodf"` сохраняются для совместимости с `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` или `"force_logins"`
- `screen_gui`: `"snapmaker"` или `"helixscreen"`
- `remote_screen_view_only`: логическое значение, соответствующее `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: список идентификаторов активных функций
- `endpoints`: отображение путей маршрутов Moonraker
- `spoollink_status` и `spoollink_assign` перечислены в `features` и `endpoints` только когда `[spoolman] host` задан в `extended2.cfg`
- `cameras`: массив с описаниями `/webcam/` (`internal`) и `/webcam2/` (`usb` при `[camera] usb: paxx12`)

## Аутентификация {#authentication}

Внутренние проверки подлинности nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) выполняют `proxy_method GET` через `http://apiserver/server/info`. Они извлекают `?token=` из `$request_uri`, поскольку `$args` пуст внутри подзапросов `auth_request`, и передают:

- `Authorization` (заголовок имеет приоритет перед cookie `moonraker_token`)
- `X-Api-Key`
- одноразовые токены `?token=` из строки запроса

Анонимные запросы получают `401`, когда включён `force_logins: true`. `[authorization]` в `authorization.cfg` задаёт `enable_api_key: true`. Если Moonraker недоступен (`502`/`504`), `/firmware-config/api/` остаётся доступным (`200`) для доверенных клиентов локальной сети и VPN (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`), когда веб-аутентификация выключена (`/oem/printer_data/config/extended/moonraker/authorization.cfg` отсутствует). Если веб-аутентификация включена или адрес клиента вне этих диапазонов, возвращается `401`.

## Метаданные защиты печати {#print-protection-metadata}

Все параметры и действия в настройках прошивки, которые перезапускают `S60klipper` или `S61moonraker` либо выполняют `reboot`, устанавливают `block_while_printing: true`. В `GET /firmware-config/api/settings` всегда есть логическое поле `block_while_printing` у каждой настройки и каждого варианта.

## Состояние очистителя и SpoolLink {#purifier-and-spoollink-status}

- В состоянии `purifier` Klipper добавлены `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool) и `exhaust_min_speed` (float).
- `GET /server/spoollink/status` в Moonraker возвращает `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` или `"native"`) и `assign_supported`.
- `POST /server/spoollink/assign` в Moonraker (`channel` `0`–`3`, `spool_id`, необязательный `card_uid`) назначает катушку без G-code. `spool_id: 0` снимает назначение. См. [Эндпоинт назначения катушки](spoolman.md#assign-endpoint).
- Оба маршрута SpoolLink возвращают `404`, если `[spoolman] host` не задан, поскольку компонент не загружен.

## API RFID {#rfid-api}

`rfid_api` вызывает вебхуки `filament_tag_writer` Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) и при запросах только на чтение возвращает декодированные данные NTAG213:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, необязательные поля OpenSpool и `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (включает `channels` из `filament_detect` и `print_task_config`)

В ответе структурированный JSON с `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` и `message`.

## Планировщик печати с сохранением заданий {#persistent-print-scheduler}

`print_schedule` атомарно сохраняет активное задание в `/oem/printer_data/config/extended/print_schedule.json` и заново ставит его на таймер при `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, необязательные `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Уведомления передают `notify_print_schedule_changed` (`print_schedule:changed`). Задания, просроченные более чем на `300 s`, переходят в `missed_schedule_window`. Запуск отклоняется, когда `print_stats.state` находится в состоянии `printing` или `paused` (`printer_busy`). `POST /server/print_schedule/set` возвращает `404`, когда `file_manager` доступен, а `filename` отсутствует. Если `cancel` поступает во время запуска, он ждёт его завершения и сообщает `started` или `failed` без остановки печати. Если задание уже начало предварительный нагрев, но отменено, заменено или просрочено (`missed_schedule_window`), `print_schedule` отправляет `M140 S0` и `M141 S0` для всех активных нагревателей предварительного нагрева перед восстановлением `idle_timeout`. Это происходит только при отсутствии активной печати (`print_stats.state` не равен `printing`, `paused` или `unknown`). Перед запуском `extruder_map` применяется через `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>`, а `preferences` — через `SET_PRINT_PREFERENCES`. Принимаются только известные ключи. `filament_entangle_sen` принимает `low`, `medium` или `high`. `end_unload_filament` принимает логическое значение либо `0`/`1` и применяется ко всем четырём головкам. Ключи переключателей, такие как `bed_leveling` и `auto_bed_leveling`, приводятся к `BED_LEVEL` и принимают логическое значение либо `0`/`1`.

## API калибровки {#calibration-api}

- `GET /server/calibration/summary` возвращает `smart_flow` (`current_k` из `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` или текущего `extruder*.pressure_advance`, а также `lanes.e0..e3`), `input_shaper` (фильтры и частоты из `snapmaker/input_shaper.json`, текущего `input_shaper` или `configfile.settings.input_shaper`, а также `graphs_enabled` и найденные `artifacts`), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) и `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]` возвращает разрешённые файлы калибровки PNG/CSV (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Тонкие настройки Klipper, включаемые вручную в настройках прошивки (по умолчанию `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked` повышает `[phase_stepping_calibrate] scan_max_frequency` до `750.0`.
- `adaptive_pa_coil` добавляет `APA_COIL_RUN_ALL`, который выбирает `T{ext}`, нагревает `extruder{ext}` и запускает штатный `FLOW_MEASURE_K TEMP={temp}`.
- `RESULTAT_PHASE_STEPPING` — всегда доступный макрос состояния только для чтения.

## Телеметрия состояния {#health-telemetry}

- `GET /server/u1_health` возвращает `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (ОЗУ, подкачка, группы cgroup `ext/*` и `oom_kills`), `thermal` (`cpu_c` считывается непосредственно из `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` — с необязательного датчика температуры хоста Klipper `temperature_sensor Mainboard`, который по умолчанию выключен и возвращает `null`, пока его не включат в настройках прошивки, `cavity_c` — из `temperature_sensor cavity`, а также `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (из `u1_toolchange_stats` и `extruder_switch_recorder`) и `alerts`.
- При появлении нового кода предупреждения отправляется событие WebSocket `notify_u1_health_alert` (`u1_health:alert`).

## API управления камерой {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` и `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` и `/webcam2/api/controls`

Поддерживает `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), необработанный `controls`, `preset` (`"light_on"`, `"light_off"`, `"default"`) и `save_preset` (`"light_on"`, `"light_off"`). Пресеты хранятся в `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` синхронизирует `03_usb_camera.cfg` с `[camera] usb` и `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), чтобы `/webcam2/` оставался зарегистрированным в `/server/webcams/list`.

## Обнаружение дефектов с помощью ИИ независимо от экрана {#screen-independent-ai-defect-detection}

Обнаружение дефектов с помощью ИИ (`defect_detection.py` и серверная часть `lmd`) остаётся активным при любом значении `[components] gui` (`snapmaker` или `helixscreen`). И `/etc/hooks/lmd.d/25-ai-detection-guard.sh`, и `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` сохраняют параметры `/home/lava/printer_data/config/snapmaker/defect_detection.json` по умолчанию и записывают предупреждение, если `[camera] internal` имеет значение `none`. Инициализация и предупреждения работают даже при остановке `lmd`.

- `GET /server/ai_detection/status` (`lmd_running` проверяет `lmd.pid` с резервным вариантом `/proc/[0-9]*/comm`)
- `POST /server/ai_detection/config` (подмножество `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` или `"bed"`, проверка стола отклоняется во время печати и паузы)

В настройках прошивки в разделе **Обнаружение дефектов с помощью ИИ** через `/usr/local/share/firmware-config/bin/ai-detection-ctl` доступны общий переключатель, обнаружение «спагетти», посторонних предметов на столе и налипания на сопло. Если `force_logins: true` активен, передаются `Authorization` и `X-Api-Key`. Перезапуск Klipper не требуется.

## Независимая реализация предварительных проверок, быстрой повторной печати, ночного режима и управления на лету {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Закрытые двоичные файлы прошивок, например `fluid-u1`, не входят в сборку, поскольку для них нет исходников под лицензией, совместимой с GPL-3.0. Равнозначные возможности реализованы независимо в модульном слое с поддержкой отката:

- `GET /server/print_preflight?filename=<gcode>` сравнивает метаданные слайсера (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) с `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) и `extruder*.nozzle_diameter` каждого инструмента, пропускает слоты с `filament_weight <= 0` (`status: "unused"`) и возвращает `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job` возвращает последнее задание из `history` Moonraker (при его отсутствии из `print_stats.filename`) вместе с текущим результатом предварительной проверки.
- `POST /server/print_preflight/reprint` принимает необязательные `filename`, `force` (по умолчанию `false`) и `run_bed_check` (по умолчанию `false`). Возвращает `409` при `printing`/`paused` или при провале предварительной проверки с `force=false`. При необходимости запускает `DEFECT_DETECTION_DETECT_BED` перед `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` и `CHAMBER_SOAK_CANCEL` с объектом состояния Klipper `u1_chamber_soak` (вызывает `SET_PURIFIER_MODE` с `DESIRE_TEMP`, используя `MODE=2` при нагреве, `MODE=3` при поддержании температуры и `MODE=0` при отмене или истечении времени ожидания).
- Объект состояния Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) согласован со штатным `SET_PAUSE_AT_LAYER`.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` с объектом состояния Klipper `u1_quiet_mode` (ограничения применяются на лету без перезапуска Klipper и восстанавливаются при отключении). Ограничения перемещения должны быть конечными числами в пределах штатного диапазона (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` и `POST /server/night_mode/toggle`: сохраняемый тихий или ночной режим по расписанию (`HH:MM` задаёт интервал в пределах суток или через полночь) хранится в `/oem/printer_data/config/extended/night_mode.json`. Доступны необязательное приглушение подсветки сенсорного экрана (`/sys/class/backlight/backlight/brightness`, `bl_power=1` при `backlight_pct=0`), `manual_override` с автоматическим сбросом на ближайшей границе расписания и событие WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` принимает два необязательных логических параметра. `enable` вручную включает или выключает ночной режим (без параметра текущее состояние меняется на противоположное). `clear_override: true` сбрасывает ручную настройку, возвращает управление расписанию и игнорирует `enable`. Для ограничений перемещения отклоняются бесконечные, неопределённые и выходящие за диапазон значения (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode` возвращает `{"view_only":true|false}` на основе `/run/remote-screen-view-only` и `[web] remote_screen_view_only`. При `true` запрос `POST /screen/touch` возвращает `403`, а `/screen/snapshot` и `/screen/stream` остаются активными.
- Объект состояния Klipper `u1_toolchange_stats` объединяет время смены каждого инструмента (`last_duration_s`, `avg_duration_s`, `max_duration_s`) и исключения парковки с `extruder_switch_recorder`. Для каждого успешного переключения время измеряется от `toolhead.set_grab_complete(False)` (после выполнения перемещений из очереди и поиска начала координат при смене, пока установлен `activating_move`) до подтверждения захвата через `extruder:activate_extruder`. Замер относится к захваченному инструменту. В него входят парковка, захват, проверка датчиков и ожидание вентилятора. Печать, нагрев, продувка и очистка после смены, неудачные попытки и `ACTIVATE_EXTRUDER` исключены. При перезапуске Klipper замеры сбрасываются.

## Умная подача филамента при смене инструмента {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` подаёт филамент в установленный инструмент над жёлобом для отходов. Вызывайте команду после смены инструмента во время печати. Задания без этой команды используют заданную последовательность смены.

| Параметр | Значение |
| --- | --- |
| `TOOL` | Обязательный логический индекс инструмента. Карта экструдеров задания должна сопоставлять его с установленным инструментом. |
| `PREV` | Предыдущий логический индекс инструмента. Если он неизвестен, используйте `-1`. Время парковки отслеживается для сопоставленного физического инструмента. |
| `FIRST` | Установите `1`, чтобы пропустить дополнительную подачу, если инструмент уже заправлен для первого использования. |
| `RESTORE` | Длина втягивания при смене инструмента в миллиметрах, которую нужно компенсировать в жёлобе. Указывайте только ту часть втягивания, которую слайсер не компенсирует при следующей подаче. |
| `MIN`, `MAX` | Длины экструзии в миллиметрах. Подача линейно увеличивается от `MIN` при `SKIP` до `MAX` при `IDLE`. |
| `IDLE`, `SKIP` | Пороговые значения времени парковки в секундах. Если известно, что парковка длилась меньше `SKIP`, дополнительная подача пропускается. Обязательны условия `0 <= SKIP < IDLE` и `0 <= MIN <= MAX`. |
| `SPEED` | Скорость подачи при экструзии в мм/мин с учётом штатных ограничений экструзии и действующего коэффициента скорости подачи. |
| `TEMP` | Температура активного сопла в °C. Установите `0`, чтобы использовать текущую температуру без ожидания. Сопло должно быть достаточно горячим для экструзии. |

При неизвестном времени парковки или если после парковки инструмента была пауза, используется `MAX`. Если оба индекса соответствуют одному физическому инструменту, применяется только `RESTORE`. Команда использует штатную последовательность отсечения филамента, очистки сопла и выхода из жёлоба.

Для пресета U1 в OrcaSlicer, который ждёт достижения температуры перед захватом нового инструмента, добавьте команду после выбора инструмента и имеющегося вызова `SM_PRINT_PREEXTRUDE_FILAMENT` при первом использовании. Сохраните перемещения головки для обхода препятствий и команды нагревателя из пресета. Выберите профиль с продувкой в жёлоб и настройте `RESTORE` в соответствии с его втягиванием. В этом примере компенсацию втягивания выполняет слайсер.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
