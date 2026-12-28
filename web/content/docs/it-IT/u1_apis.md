---
title: "API e contratti ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# API e contratti U1 Extended {#u1-extended-apis-and-contracts}

ForgeU1 fornisce contratti HTTP, WebSocket, stato Klipper e G-code retrocompatibili per [`u1control`](plugins.md) e altri client Moonraker. Tutti i file Wave 7 sono nei percorsi `04-modular-updates` e vengono distribuiti in `U1_layer_<profile>_<version>.tar.gz` senza riflashare la base `.bin` sulle stampanti con `f374c821` o versioni successive.

## Negoziazione delle funzionalità {#capabilities-handshake}

`GET /firmware-config/api/capabilities` restituisce i metadati di rilevamento con versione in una sola richiesta:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifica il firmware.
- `"fork": "bloodf"` e `"codename": "bloodf"` restano invariati per compatibilità con `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` o `"force_logins"`
- `screen_gui`: `"snapmaker"` o `"helixscreen"`
- `remote_screen_view_only`: booleano corrispondente a `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: elenco degli identificatori delle funzioni attive
- `endpoints`: mappa dei percorsi delle route Moonraker
- `spoollink_status` e `spoollink_assign` sono elencati in `features` e `endpoints` solo quando `[spoolman] host` è impostato in `extended2.cfg`
- `cameras`: array che descrive `/webcam/` (`internal`) e `/webcam2/` (`usb` quando `[camera] usb: paxx12`)

## Autenticazione {#authentication}

I controlli di autenticazione interna nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) convalidano con `proxy_method GET` rispetto a `http://apiserver/server/info` (estraendo `?token=` da `$request_uri` perché `$args` è vuoto nelle sottorichieste `auth_request`) e inoltrano:

- `Authorization` (l'intestazione prevale sul cookie `moonraker_token`)
- `X-Api-Key`
- token monouso `?token=` nella query

Le richieste anonime restituiscono `401` quando `force_logins: true` è abilitato. `[authorization]` in `authorization.cfg` imposta `enable_api_key: true`. Quando Moonraker non è raggiungibile (`502`/`504`), `/firmware-config/api/` rimane accessibile (`200`) ai client LAN/VPN attendibili (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) se Web Authentication è disattivata (`/oem/printer_data/config/extended/moonraker/authorization.cfg` è assente), e restituisce `401` se Web Authentication è attiva o l'indirizzo client è fuori da tali intervalli.

## Metadati della protezione di stampa {#print-protection-metadata}

Tutte le impostazioni e azioni Firmware Config che riavviano `S60klipper`, riavviano `S61moonraker` o eseguono `reboot` impostano `block_while_printing: true`. `GET /firmware-config/api/settings` include sempre il booleano `block_while_printing` in ogni impostazione e opzione.

## Stato purificatore e SpoolLink {#purifier-and-spoollink-status}

- Lo stato Klipper `purifier` aggiunge `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool) e `exhaust_min_speed` (float).
- Moonraker `GET /server/spoollink/status` restituisce `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` o `"native"`) e `assign_supported`.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`-`3`, `spool_id`, `card_uid` facoltativo) assegna una bobina senza G-code; `spool_id: 0` la cancella. Vedi [Endpoint di assegnazione](spoolman.md#assign-endpoint).
- Entrambe le route SpoolLink restituiscono `404` quando `[spoolman] host` non è impostato, perché il componente non è caricato.

## API RFID {#rfid-api}

`rfid_api` racchiude i webhook `filament_tag_writer` di Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) e riporta i dati NTAG213 decodificati nelle letture in sola consultazione:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, campi OpenSpool facoltativi e `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (include `channels` da `filament_detect` e `print_task_config`)

Le risposte restituiscono JSON strutturato con `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` e `message`.

## Pianificatore di stampa persistente {#persistent-print-scheduler}

`print_schedule` salva atomicamente il lavoro attivo in `/oem/printer_data/config/extended/print_schedule.json` e si riattiva su `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences` facoltativi)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Le notifiche emettono `notify_print_schedule_changed` (`print_schedule:changed`). I lavori scaduti da oltre `300 s` passano a `missed_schedule_window`. I lavori rifiutano l'avvio quando `print_stats.state` è `printing` o `paused` (`printer_busy`). `POST /server/print_schedule/set` restituisce `404` quando `file_manager` è disponibile e `filename` manca. Un `cancel` ricevuto durante un avvio in corso attende il completamento dell'avvio e segnala `started` o `failed` senza interrompere la stampa. Quando un lavoro che ha già iniziato il preriscaldamento viene annullato, sostituito o scade (`missed_schedule_window`), `print_schedule` invia `M140 S0` e `M141 S0` per ogni riscaldatore di preriscaldamento attivo prima di ripristinare `idle_timeout`, ma solo se non è attiva una stampa (`print_stats.state` non è `printing`, `paused` o `unknown`). Prima dell'avvio, `extruder_map` si applica tramite `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` e `preferences` tramite `SET_PRINT_PREFERENCES` (sono accettate solo chiavi note: `filament_entangle_sen` accetta `low`, `medium` o `high`; `end_unload_filament` accetta un booleano o `0`/`1` e si applica a tutte e quattro le teste; le chiavi di attivazione come `bed_leveling` / `auto_bed_leveling` vengono normalizzate a `BED_LEVEL` e accettano un booleano o `0`/`1`).

## API di calibrazione {#calibration-api}

- `GET /server/calibration/summary`: restituisce `smart_flow` (`current_k` da `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` o `extruder*.pressure_advance` in tempo reale; `lanes.e0..e3`), `input_shaper` (filtri e frequenze da `snapmaker/input_shaper.json`, `input_shaper` in tempo reale o `configfile.settings.input_shaper`, più `graphs_enabled` e `artifacts` rilevati), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) e `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: restituisce gli artefatti di calibrazione PNG/CSV consentiti (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Modifiche Klipper ad attivazione esplicita in Firmware Config (predefinito `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: aumenta `[phase_stepping_calibrate] scan_max_frequency` a `750.0`.
- `adaptive_pa_coil`: aggiunge `APA_COIL_RUN_ALL` che seleziona `T{ext}`, riscalda `extruder{ext}` ed esegue `FLOW_MEASURE_K TEMP={temp}` originale.
- `RESULTAT_PHASE_STEPPING`: macro di stato in sola lettura sempre disponibile.

## Telemetria dello stato {#health-telemetry}

- `GET /server/u1_health`: restituisce `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, cgroup `ext/*` e `oom_kills`), `thermal` (`cpu_c` letto direttamente da `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` dal sensore temperatura host Klipper facoltativo `temperature_sensor Mainboard`, disattivato per impostazione predefinita e `null` fino all'abilitazione in Firmware Config, `cavity_c` da `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (da `u1_toolchange_stats` e `extruder_switch_recorder`) e `alerts`.
- L'evento WebSocket `notify_u1_health_alert` (`u1_health:alert`) viene emesso quando compare un nuovo codice di avviso.

## API dei controlli fotocamera {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` e `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` e `/webcam2/api/controls`

Supporta `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), `controls` grezzo, `preset` (`"light_on"`, `"light_off"`, `"default"`) e `save_preset` (`"light_on"`, `"light_off"`). I preset persistono in `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` mantiene `03_usb_camera.cfg` sincronizzato con `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) affinché `/webcam2/` resti registrato in `/server/webcams/list`.

## Rilevamento difetti IA indipendente dallo schermo {#screen-independent-ai-defect-detection}

Il rilevamento difetti IA (backend `defect_detection.py` + `lmd`) resta attivo indipendentemente da `[components] gui` (`snapmaker` o `helixscreen`). Sia `/etc/hooks/lmd.d/25-ai-detection-guard.sh` sia `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` conservano le impostazioni predefinite `/home/lava/printer_data/config/snapmaker/defect_detection.json` e registrano un avviso se `[camera] internal` è `none`, quindi inizializzazione e avvisi continuano anche quando `lmd` è arrestato.

- `GET /server/ai_detection/status` (`lmd_running` controlla `lmd.pid` con fallback `/proc/[0-9]*/comm`)
- `POST /server/ai_detection/config` (sottoinsieme di `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` o `"bed"`, controllo del piano rifiutato durante stampa o pausa)

Firmware Config espone gli interruttori generale, spaghetti, corpi estranei sul piano e accumuli sull'ugello sotto **AI Defect Detection** tramite `/usr/local/share/firmware-config/bin/ai-detection-ctl` (inoltrando `Authorization` / `X-Api-Key` quando `force_logins: true` è attivo) senza riavviare Klipper.

## Verifica preliminare indipendente, ristampa rapida, modalità notturna e controlli di esecuzione {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

I binari firmware a sorgente chiuso come `fluid-u1` non sono inclusi perché non dispongono di un rilascio dei sorgenti compatibile con GPL-3.0. Funzioni equivalenti sono implementate indipendentemente nel livello modulare che consente il rollback:

- `GET /server/print_preflight?filename=<gcode>`: confronta i metadati dello slicer (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) con `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) e `extruder*.nozzle_diameter` per utensile, saltando gli slot con `filament_weight <= 0` (`status: "unused"`), e restituisce `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: restituisce l'ultimo lavoro da Moonraker `history` (ripiegando su `print_stats.filename`) insieme al risultato della verifica preliminare corrente.
- `POST /server/print_preflight/reprint`: accetta `filename`, `force` (predefinito `false`) e `run_bed_check` (predefinito `false`) facoltativi. Restituisce `409` durante `printing`/`paused` o quando la verifica preliminare fallisce con `force=false`; può eseguire `DEFECT_DETECTION_DETECT_BED` prima di `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` e `CHAMBER_SOAK_CANCEL` con oggetto di stato Klipper `u1_chamber_soak` (chiama `SET_PURIFIER_MODE` con `DESIRE_TEMP`, usando `MODE=2` durante il riscaldamento, `MODE=3` durante il mantenimento e `MODE=0` in caso di annullamento o timeout).
- Oggetto di stato Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) allineato a `SET_PAUSE_AT_LAYER` originale.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` con oggetto di stato Klipper `u1_quiet_mode` (limiti durante l'esecuzione senza riavvio di Klipper, ripristinati alla disabilitazione). I limiti di movimento devono essere finiti e compresi nei limiti originali (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` e `POST /server/night_mode/toggle`: modalità silenziosa/notturna pianificata e persistente (intervallo `HH:MM` notturno o nello stesso giorno) salvata in `/oem/printer_data/config/extended/night_mode.json` con attenuazione facoltativa della retroilluminazione touchscreen (`/sys/class/backlight/backlight/brightness`, `bl_power=1` quando `backlight_pct=0`), `manual_override` che si cancella automaticamente al successivo limite della pianificazione ed evento WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` accetta due booleani facoltativi: `enable` attiva o disattiva manualmente la modalità notturna (senza di esso lo stato corrente si inverte), mentre `clear_override: true` elimina la modifica manuale, torna alla pianificazione e ignora `enable`. I limiti di movimento rifiutano valori non finiti o fuori intervallo (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: restituisce `{"view_only":true|false}` basato su `/run/remote-screen-view-only` e `[web] remote_screen_view_only`. Quando `true`, `POST /screen/touch` restituisce `403` mentre `/screen/snapshot` e `/screen/stream` rimangono attivi.
- Oggetto di stato Klipper `u1_toolchange_stats` che combina le tempistiche di cambio per utensile (`last_duration_s`, `avg_duration_s`, `max_duration_s`) e le eccezioni di parcheggio con `extruder_switch_recorder`. Le durate misurano ogni cambio riuscito da `toolhead.set_grab_complete(False)` (dopo i movimenti in coda e l'eventuale homing di cambio, mentre `activating_move` è impostato) fino alla conferma della presa da parte di `extruder:activate_extruder`, attribuendo il campione all'utensile prelevato. Sono inclusi parcheggio, presa, controlli dei sensori e attesa della ventola; sono esclusi stampa, riscaldamento, spurgo e pulizia dopo il cambio, tentativi falliti e `ACTIVATE_EXTRUDER`; i campioni vengono azzerati al riavvio di Klipper.

## Priming intelligente al cambio utensile {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` esegue il priming dell'utensile montato nello scivolo di spurgo. Chiamalo dopo il cambio utensile durante una stampa. Le stampe che omettono il comando usano la sequenza di cambio esistente.

| Parametro | Significato |
| --- | --- |
| `TOOL` | Indice logico dell'utensile obbligatorio. La mappa degli estrusori della stampa deve risolverlo nell'utensile montato. |
| `PREV` | Indice logico dell'utensile precedente. Usa `-1` se sconosciuto. I tempi di parcheggio sono tracciati per utensile fisico associato. |
| `FIRST` | Imposta su `1` per saltare il priming aggiuntivo quando l'utensile è già stato preparato per il primo uso. |
| `RESTORE` | Millimetri di retrazione del cambio utensile da ripristinare nello scivolo. Imposta solo la retrazione che lo slicer ometterà dalla successiva deretrazione. |
| `MIN`, `MAX` | Lunghezze di estrusione in millimetri. Il priming aumenta linearmente da `MIN` a `SKIP` fino a `MAX` a `IDLE`. |
| `IDLE`, `SKIP` | Soglie del tempo di parcheggio in secondi. Un parcheggio noto più breve di `SKIP` salta il priming aggiuntivo. Richiedono `0 <= SKIP < IDLE` e `0 <= MIN <= MAX`. |
| `SPEED` | Velocità di avanzamento dell'estrusione in mm/min, soggetta ai limiti di estrusione originali e alla regolazione della velocità attiva. |
| `TEMP` | Temperatura attiva dell'ugello in °C. Imposta su `0` per usare la temperatura corrente senza attendere. L'ugello deve essere abbastanza caldo per estrudere. |

Un tempo di parcheggio sconosciuto o una pausa successiva al parcheggio dell'utensile usa `MAX`. Quando entrambi gli indici corrispondono allo stesso utensile fisico, si applica solo `RESTORE`. Il comando usa il percorso originale di taglio, pulizia e uscita dallo scivolo.

Per un preset OrcaSlicer U1 con attesa della temperatura prima di prelevare il nuovo utensile, aggiungi il comando dopo la selezione dell'utensile e la chiamata `SM_PRINT_PREEXTRUDE_FILAMENT` esistente per il primo uso. Mantieni i movimenti di spazio libero della testa e i comandi dei riscaldatori del preset. Usa un profilo configurato per spurgare nello scivolo e imposta `RESTORE` in base al comportamento di retrazione. Questo esempio lascia la deretrazione allo slicer.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
