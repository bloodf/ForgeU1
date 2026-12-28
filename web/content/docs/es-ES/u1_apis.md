---
title: "API y contratos de ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# API y contratos extendidos de U1 {#u1-extended-apis-and-contracts}

ForgeU1 proporciona contratos HTTP, WebSocket, de estado de Klipper y G-code compatibles con versiones anteriores para [`u1control`](plugins.md) y otros clientes Moonraker. Todos los archivos de la fase 7 se encuentran en rutas `04-modular-updates` y se distribuyen en `U1_layer_<profile>_<version>.tar.gz` sin volver a flashear la base `.bin` en impresoras con `f374c821` o posterior.

## Negociación de capacidades {#capabilities-handshake}

`GET /firmware-config/api/capabilities` devuelve metadatos de descubrimiento versionados en una sola solicitud:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifica el firmware.
- `"fork": "bloodf"` y `"codename": "bloodf"` permanecen sin cambios para mantener la compatibilidad con `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` o `"force_logins"`
- `screen_gui`: `"snapmaker"` o `"helixscreen"`
- `remote_screen_view_only`: booleano que coincide con `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: lista de identificadores de funciones activas
- `endpoints`: mapa de rutas de Moonraker
- `spoollink_status` y `spoollink_assign` solo se enumeran en `features` y `endpoints` cuando `[spoolman] host` está establecido en `extended2.cfg`
- `cameras`: matriz que describe `/webcam/` (`internal`) y `/webcam2/` (`usb` cuando `[camera] usb: paxx12`)

## Autenticación {#authentication}

Las comprobaciones de autenticación interna de nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) validan con `proxy_method GET` frente a `http://apiserver/server/info` (extrayendo `?token=` de `$request_uri` porque `$args` está vacío dentro de las subsolicitudes `auth_request`) y reenvían:

- `Authorization` (la cabecera prevalece sobre la cookie `moonraker_token`)
- `X-Api-Key`
- tokens de un solo uso `?token=` de la consulta

Las solicitudes anónimas devuelven `401` cuando `force_logins: true` está activado. `[authorization]` en `authorization.cfg` establece `enable_api_key: true`. Cuando Moonraker no está disponible (`502`/`504`), `/firmware-config/api/` sigue accesible (`200`) para clientes LAN/VPN de confianza (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) si la autenticación web está desactivada (`/oem/printer_data/config/extended/moonraker/authorization.cfg` está ausente), y devuelve `401` si la autenticación web está activada o la dirección del cliente está fuera de esos rangos.

## Metadatos de protección de impresión {#print-protection-metadata}

Todos los ajustes y acciones de Firmware Config que reinician `S60klipper`, reinician `S61moonraker` o ejecutan `reboot` establecen `block_while_printing: true`. `GET /firmware-config/api/settings` siempre incluye el booleano `block_while_printing` en cada ajuste y cada opción.

## Estado del purificador y SpoolLink {#purifier-and-spoollink-status}

- El estado `purifier` de Klipper añade `exhaust_manual_lock` (booleano), `exhaust_manual_override` (booleano) y `exhaust_min_speed` (decimal).
- `GET /server/spoollink/status` de Moonraker devuelve `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` o `"native"`) y `assign_supported`.
- `POST /server/spoollink/assign` de Moonraker (`channel` `0`-`3`, `spool_id`, `card_uid` opcional) asigna una bobina sin G-code; `spool_id: 0` la borra. Consulte [Punto de asignación](spoolman.md#assign-endpoint).
- Ambas rutas de SpoolLink devuelven `404` cuando `[spoolman] host` no está establecido, porque el componente no está cargado.

## API RFID {#rfid-api}

`rfid_api` encapsula los webhooks `filament_tag_writer` de Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) e informa de cargas NTAG213 decodificadas en lecturas exploratorias de solo lectura:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, campos OpenSpool opcionales y `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (incluye `channels` de `filament_detect` y `print_task_config`)

Las respuestas devuelven JSON estructurado con `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` y `message`.

## Programador persistente de impresión {#persistent-print-scheduler}

`print_schedule` guarda el trabajo activo de forma atómica en `/oem/printer_data/config/extended/print_schedule.json` y se rearma en `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map` y `preferences` opcionales)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Las notificaciones emiten `notify_print_schedule_changed` (`print_schedule:changed`). Los trabajos vencidos con más de `300 s` pasan a `missed_schedule_window`. Los trabajos rechazan el inicio cuando `print_stats.state` es `printing` o `paused` (`printer_busy`). `POST /server/print_schedule/set` devuelve `404` cuando `file_manager` está disponible y falta `filename`. Un `cancel` que llega durante un inicio en curso espera a que termine e informa `started` o `failed` sin detener la impresión. Cuando un trabajo que ya comenzó el precalentamiento se cancela, sustituye o vence (`missed_schedule_window`), `print_schedule` envía `M140 S0` y `M141 S0` para los calentadores de precalentamiento activos antes de restaurar `idle_timeout`, pero solo si no hay una impresión activa (`print_stats.state` no es `printing`, `paused` ni `unknown`). Antes de comenzar, `extruder_map` se aplica mediante `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` y `preferences` mediante `SET_PRINT_PREFERENCES` (solo se aceptan claves conocidas: `filament_entangle_sen` acepta `low`, `medium` o `high`; `end_unload_filament` acepta un booleano o `0`/`1` y se aplica a los cuatro cabezales; las claves de interruptor como `bed_leveling` / `auto_bed_leveling` se normalizan a `BED_LEVEL` y aceptan un booleano o `0`/`1`).

## API de calibración {#calibration-api}

- `GET /server/calibration/summary`: devuelve `smart_flow` (`current_k` de `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` o `extruder*.pressure_advance` en directo; `lanes.e0..e3`), `input_shaper` (filtros y frecuencias de `snapmaker/input_shaper.json`, `input_shaper` en directo o `configfile.settings.input_shaper`, más `graphs_enabled` y `artifacts` detectados), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) y `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: devuelve artefactos PNG/CSV de calibración permitidos (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Ajustes opcionales de Klipper en Firmware Config (predeterminado `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: aumenta `[phase_stepping_calibrate] scan_max_frequency` a `750.0`.
- `adaptive_pa_coil`: añade `APA_COIL_RUN_ALL` que selecciona `T{ext}`, calienta `extruder{ext}` y ejecuta el `FLOW_MEASURE_K TEMP={temp}` original.
- `RESULTAT_PHASE_STEPPING`: macro de estado de solo lectura siempre disponible.

## Telemetría de estado {#health-telemetry}

- `GET /server/u1_health`: devuelve `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, intercambio, cgroups `ext/*` y `oom_kills`), `thermal` (`cpu_c` leído directamente de `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` del sensor opcional de temperatura del host `temperature_sensor Mainboard` de Klipper, desactivado de forma predeterminada y `null` hasta activarlo en Firmware Config, `cavity_c` de `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (de `u1_toolchange_stats` y `extruder_switch_recorder`) y `alerts`.
- El evento WebSocket `notify_u1_health_alert` (`u1_health:alert`) se emite cuando aparece un nuevo código de alerta.

## API de controles de cámara {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` y `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` y `/webcam2/api/controls`

Admite `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), `controls` sin procesar, `preset` (`"light_on"`, `"light_off"`, `"default"`) y `save_preset` (`"light_on"`, `"light_off"`). Los ajustes predefinidos persisten en `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` mantiene `03_usb_camera.cfg` sincronizado con `[camera] usb` y `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) para que `/webcam2/` permanezca registrado en `/server/webcams/list`.

## Detección de defectos con AI independiente de la pantalla {#screen-independent-ai-defect-detection}

La detección de defectos con AI (backend `defect_detection.py` + `lmd`) permanece activa independientemente de `[components] gui` (`snapmaker` o `helixscreen`). Tanto `/etc/hooks/lmd.d/25-ai-detection-guard.sh` como `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` conservan los ajustes predeterminados `/home/lava/printer_data/config/snapmaker/defect_detection.json` y registran una advertencia si `[camera] internal` es `none`, por lo que la inicialización y las advertencias siguen funcionando cuando `lmd` está detenido.

- `GET /server/ai_detection/status` (`lmd_running` comprueba `lmd.pid` con `/proc/[0-9]*/comm` como alternativa)
- `POST /server/ai_detection/config` (subconjunto de `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` o `"bed"`; comprobación de cama rechazada durante impresión o pausa)

Firmware Config ofrece interruptores generales, de espagueti, de objetos extraños en la placa y de acumulación en la boquilla en **Detección de defectos con AI** mediante `/usr/local/share/firmware-config/bin/ai-detection-ctl` (reenvía `Authorization` / `X-Api-Key` cuando `force_logins: true` está activo), sin reiniciar Klipper.

## Comprobación previa de impresión de desarrollo independiente, reimpresión rápida, modo nocturno y controles de ejecución {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Los binarios de firmware de código cerrado como `fluid-u1` no se incluyen porque no tienen una versión de código fuente compatible con GPL-3.0. Se implementan capacidades equivalentes mediante desarrollo independiente dentro de la capa modular con reversión segura:

- `GET /server/print_preflight?filename=<gcode>`: compara metadatos del laminador (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) con `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) y `extruder*.nozzle_diameter` por herramienta, omitiendo ranuras con `filament_weight <= 0` (`status: "unused"`), y devuelve `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: devuelve el último trabajo de `history` de Moonraker (recurriendo a `print_stats.filename`) junto con su resultado actual de comprobación previa.
- `POST /server/print_preflight/reprint`: acepta `filename` opcional, `force` (predeterminado `false`) y `run_bed_check` (predeterminado `false`). Devuelve `409` durante `printing`/`paused` o cuando falla la comprobación previa con `force=false`; opcionalmente ejecuta `DEFECT_DETECTION_DETECT_BED` antes de `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` y `CHAMBER_SOAK_CANCEL` con objeto de estado de Klipper `u1_chamber_soak` (llama a `SET_PURIFIER_MODE` con `DESIRE_TEMP`, usando `MODE=2` durante el calentamiento, `MODE=3` durante el mantenimiento y `MODE=0` al cancelar o agotar el tiempo).
- Objeto de estado de Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) alineado con el `SET_PAUSE_AT_LAYER` original.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` con objeto de estado de Klipper `u1_quiet_mode` (límites en ejecución sin reiniciar Klipper, restaurados al desactivar). Los límites de movimiento deben ser finitos y estar dentro de los límites originales (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` y `POST /server/night_mode/toggle`: modo silencioso/nocturno programado persistente (intervalo `HH:MM` nocturno o del mismo día) guardado en `/oem/printer_data/config/extended/night_mode.json` con atenuación opcional de la retroiluminación de pantalla táctil (`/sys/class/backlight/backlight/brightness`, `bl_power=1` cuando `backlight_pct=0`), `manual_override` que se borra automáticamente en el siguiente límite del horario y evento WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` acepta dos booleanos opcionales: `enable` activa o desactiva el modo nocturno como anulación manual (sin él, cambia el estado actual) y `clear_override: true` elimina la anulación, vuelve al horario e ignora `enable`. Los límites de movimiento rechazan valores no finitos o fuera de rango (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: devuelve `{"view_only":true|false}` respaldado por `/run/remote-screen-view-only` y `[web] remote_screen_view_only`. Cuando `true`, `POST /screen/touch` devuelve `403` mientras `/screen/snapshot` y `/screen/stream` siguen activos.
- Objeto de estado de Klipper `u1_toolchange_stats` que combina tiempos de cambio por herramienta (`last_duration_s`, `avg_duration_s`, `max_duration_s`) y excepciones de estacionamiento con `extruder_switch_recorder`. Las duraciones miden cada cambio correcto desde `toolhead.set_grab_complete(False)` (después de los movimientos en cola y de cualquier búsqueda de origen del cambio, mientras `activating_move` está establecido) hasta que `extruder:activate_extruder` confirma la recogida, atribuyendo la muestra a la herramienta recogida. Incluye estacionamiento, recogida, comprobaciones de sensores y espera del ventilador; excluye impresión, calentamiento, purga y limpieza posteriores al cambio, intentos fallidos y `ACTIVATE_EXTRUDER`; las muestras se restablecen al reiniciar Klipper.

## Purga inteligente en el cambio de herramienta {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` purga la herramienta montada en el conducto de purga. Llámelo después del cambio de herramienta durante una impresión. Las impresiones que omiten el comando usan su secuencia de cambio existente.

| Parámetro | Significado |
| --- | --- |
| `TOOL` | Índice lógico de herramienta obligatorio. El mapa de extrusores de la impresión debe resolverlo a la herramienta montada. |
| `PREV` | Índice lógico de la herramienta anterior. Use `-1` si se desconoce. Los tiempos de estacionamiento se registran por herramienta física asignada. |
| `FIRST` | Establezca `1` para omitir la purga adicional cuando la herramienta ya se haya purgado para su primer uso. |
| `RESTORE` | Milímetros de retracción de cambio de herramienta que se restaurarán en el conducto. Establézcalo solo para la retracción que el laminador omitirá en su siguiente desretracción. |
| `MIN`, `MAX` | Longitudes de extrusión en milímetros. La purga aumenta linealmente desde `MIN` en `SKIP` hasta `MAX` en `IDLE`. |
| `IDLE`, `SKIP` | Umbrales de tiempo de estacionamiento en segundos. Un estacionamiento conocido inferior a `SKIP` omite la purga adicional. Exija `0 <= SKIP < IDLE` y `0 <= MIN <= MAX`. |
| `SPEED` | Velocidad de avance de extrusión en mm/min, sujeta a los límites de extrusión originales y al ajuste de velocidad activo. |
| `TEMP` | Temperatura activa de la boquilla en °C. Establezca `0` para usar la temperatura actual sin esperar. La boquilla debe estar lo bastante caliente para extruir. |

Un tiempo de estacionamiento desconocido o una pausa desde que se estacionó la herramienta usa `MAX`. Cuando ambos índices corresponden a la misma herramienta física, solo se aplica `RESTORE`. El comando usa el corte, la limpieza y la ruta de salida del conducto originales.

Para un perfil U1 de OrcaSlicer con espera de temperatura antes de recoger la herramienta nueva, añada el comando después de seleccionar la herramienta y de la llamada `SM_PRINT_PREEXTRUDE_FILAMENT` existente de primer uso. Conserve los movimientos de separación del cabezal y los comandos de calentadores del perfil. Use un perfil configurado para purgar en el conducto y establezca `RESTORE` según su comportamiento de retracción. Este ejemplo deja la desretracción al laminador.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
