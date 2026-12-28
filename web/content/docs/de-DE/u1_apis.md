---
title: "ForgeU1-APIs und Schnittstellenverträge"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Erweiterte U1-APIs und Schnittstellenverträge {#u1-extended-apis-and-contracts}

ForgeU1 bietet abwärtskompatible Schnittstellen für HTTP, WebSocket, Klipper-Status und G-Code für [`u1control`](plugins.md) und andere Moonraker-Clients. Alle Dateien aus Welle 7 liegen in `04-modular-updates`-Pfaden und werden in `U1_layer_<profile>_<version>.tar.gz` ausgeliefert. Das Base-Abbild `.bin` muss auf Druckern mit `f374c821` oder neuer nicht erneut geflasht werden.

## Abfrage unterstützter Funktionen {#capabilities-handshake}

`GET /firmware-config/api/capabilities` liefert versionierte Metadaten zur Diensterkennung in einer einzigen Anfrage:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifiziert die Firmware.
- `"fork": "bloodf"` und `"codename": "bloodf"` bleiben für die Kompatibilität mit `u1control` unverändert.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` oder `"force_logins"`
- `screen_gui`: `"snapmaker"` oder `"helixscreen"`
- `remote_screen_view_only`: boolescher Wert passend zu `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: Liste der Kennungen aktiver Funktionen
- `endpoints`: Zuordnung der Moonraker-Routenpfade
- `spoollink_status` und `spoollink_assign` erscheinen in `features` und `endpoints` nur, wenn `[spoolman] host` in `extended2.cfg` gesetzt ist.
- `cameras`: Array mit Angaben zu `/webcam/` (`internal`) und `/webcam2/` (`usb`, wenn `[camera] usb: paxx12`)

## Authentifizierung {#authentication}

Interne Nginx-Authentifizierungsprüfungen (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) validieren mit `proxy_method GET` gegen `http://apiserver/server/info`. Sie lesen `?token=` aus `$request_uri` aus, weil `$args` in `auth_request`-Unteranfragen leer ist. Sie leiten Folgendes weiter:

- `Authorization` (der Header hat Vorrang vor dem Cookie `moonraker_token`)
- `X-Api-Key`
- Einmal-Token aus dem Abfrageparameter `?token=`

Anonyme Anfragen liefern `401` zurück, wenn `force_logins: true` aktiviert ist. `[authorization]` in `authorization.cfg` setzt `enable_api_key: true`. Wenn Moonraker nicht erreichbar ist (`502`/`504`), bleibt `/firmware-config/api/` für vertrauenswürdige LAN- und VPN-Clients erreichbar (`200`). Das gilt für die Bereiche `10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10` und `::1`, sofern die Web-Authentifizierung deaktiviert ist (`/oem/printer_data/config/extended/moonraker/authorization.cfg` fehlt). Bei aktiver Web-Authentifizierung oder einer Client-Adresse außerhalb dieser Bereiche lautet die Antwort `401`.

## Metadaten zum Schutz laufender Drucke {#print-protection-metadata}

Alle Einstellungen und Aktionen in Firmware Config, die `S60klipper` oder `S61moonraker` neu starten oder `reboot` ausführen, setzen `block_while_printing: true`. `GET /firmware-config/api/settings` enthält für jede Einstellung und jede Option stets den booleschen Wert `block_while_printing`.

## Status von Luftreiniger und SpoolLink {#purifier-and-spoollink-status}

- Der Klipper-Status `purifier` ergänzt `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool) und `exhaust_min_speed` (float).
- Moonraker `GET /server/spoollink/status` liefert `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` oder `"native"`) und `assign_supported`.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`–`3`, `spool_id`, optional `card_uid`) weist eine Spule ohne G-Code zu. `spool_id: 0` hebt die Zuweisung auf. Siehe [Endpunkt für die Zuweisung](spoolman.md#assign-endpoint).
- Beide SpoolLink-Routen liefern `404`, wenn `[spoolman] host` nicht gesetzt ist, weil die Komponente dann nicht geladen wird.

## RFID-API {#rfid-api}

`rfid_api` kapselt Klippers `filament_tag_writer`-Webhooks (`filament_tag_writer/peek`, `write`, `cancel`, `status`) und meldet bei reinen Leseabfragen dekodierte NTAG213-Nutzdaten:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, optionale OpenSpool-Felder und `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (enthält `channels` aus `filament_detect` und `print_task_config`)

Die Antworten enthalten strukturiertes JSON mit `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` und `message`.

## Dauerhafte Druckplanung {#persistent-print-scheduler}

`print_schedule` speichert den aktiven Auftrag atomar unter `/oem/printer_data/config/extended/print_schedule.json` und aktiviert die Planung bei `server:klippy_ready` erneut:

- `POST /server/print_schedule/set` (`filename`, `start_at`, optional `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Benachrichtigungen senden `notify_print_schedule_changed` (`print_schedule:changed`). Aufträge, die länger als `300 s` überfällig sind, wechseln zu `missed_schedule_window`. Aufträge starten nicht, wenn `print_stats.state` den Status `printing` oder `paused` hat (`printer_busy`). `POST /server/print_schedule/set` liefert `404`, wenn `file_manager` verfügbar ist und `filename` fehlt. Trifft `cancel` während eines laufenden Startvorgangs ein, wartet es auf dessen Abschluss und meldet `started` oder `failed`, ohne den Druck zu stoppen. Wenn ein Auftrag bereits vorheizt und abgebrochen, ersetzt oder überfällig wird (`missed_schedule_window`), sendet `print_schedule` für die beim Vorheizen aktiven Heizungen `M140 S0` und `M141 S0`, bevor es `idle_timeout` wiederherstellt. Das gilt nur, wenn kein Druck läuft (`print_stats.state` ist weder `printing` noch `paused` oder `unknown`). Vor dem Start wird `extruder_map` über `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` und `preferences` über `SET_PRINT_PREFERENCES` angewendet. Nur bekannte Schlüssel werden akzeptiert: `filament_entangle_sen` nimmt `low`, `medium` oder `high` an. `end_unload_filament` nimmt einen booleschen Wert oder `0`/`1` an und gilt für alle vier Druckköpfe. Schalter wie `bed_leveling` / `auto_bed_leveling` werden zu `BED_LEVEL` normalisiert und nehmen einen booleschen Wert oder `0`/`1` an.

## Kalibrierungs-API {#calibration-api}

- `GET /server/calibration/summary`: liefert `smart_flow` (`current_k` aus `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` oder vom aktiven Objekt `extruder*.pressure_advance`; `lanes.e0..e3`), `input_shaper` (Filter und Frequenzen aus `snapmaker/input_shaper.json`, vom aktiven Objekt `input_shaper` oder aus `configfile.settings.input_shaper` sowie `graphs_enabled` und erkannte `artifacts`), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) und `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: liefert freigegebene PNG- und CSV-Kalibrierungsdateien (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Optionale Klipper-Anpassungen in Firmware Config (Standard `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: erhöht `[phase_stepping_calibrate] scan_max_frequency` auf `750.0`.
- `adaptive_pa_coil`: ergänzt `APA_COIL_RUN_ALL`, das `T{ext}` auswählt, `extruder{ext}` aufheizt und das werkseitige `FLOW_MEASURE_K TEMP={temp}` ausführt.
- `RESULTAT_PHASE_STEPPING`: immer verfügbares Statusmakro mit reinem Lesezugriff.

## Systemzustandsdaten {#health-telemetry}

- `GET /server/u1_health`: liefert `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, Swap, `ext/*`-cgroups und `oom_kills`), `thermal` (`cpu_c` direkt aus `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` vom optionalen Klipper-Hosttemperatursensor `temperature_sensor Mainboard`, der standardmäßig deaktiviert ist und bis zur Aktivierung in Firmware Config `null` liefert, `cavity_c` aus `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (aus `u1_toolchange_stats` und `extruder_switch_recorder`) und `alerts`.
- Das WebSocket-Ereignis `notify_u1_health_alert` (`u1_health:alert`) wird bei einem neuen Warncode gesendet.

## API für Kameraeinstellungen {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` und `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` und `/webcam2/api/controls`

Unterstützt `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), den Rohwert `controls`, `preset` (`"light_on"`, `"light_off"`, `"default"`) und `save_preset` (`"light_on"`, `"light_off"`). Voreinstellungen bleiben unter `/oem/printer_data/config/extended/camera/` gespeichert.

`/etc/hooks/moonraker.d/15-usb-camera.sh` hält `03_usb_camera.cfg` mit `[camera] usb` und `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) synchron, damit `/webcam2/` in `/server/webcams/list` registriert bleibt.

## KI-Fehlererkennung unabhängig vom Bildschirm {#screen-independent-ai-defect-detection}

Die KI-Fehlererkennung (`defect_detection.py` + `lmd`-Backend) bleibt unabhängig von `[components] gui` (`snapmaker` oder `helixscreen`) aktiv. Sowohl `/etc/hooks/lmd.d/25-ai-detection-guard.sh` als auch `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` behalten die Standardwerte von `/home/lava/printer_data/config/snapmaker/defect_detection.json` bei und protokollieren eine Warnung, wenn `[camera] internal` auf `none` steht. Initialisierung und Warnungen funktionieren daher auch bei gestopptem `lmd`.

- `GET /server/ai_detection/status` (`lmd_running` prüft `lmd.pid` mit `/proc/[0-9]*/comm` als Rückfall)
- `POST /server/ai_detection/config` (Teilmenge von `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` oder `"bed"`, die Druckbettprüfung wird bei laufendem oder pausiertem Druck abgelehnt)

Firmware Config bietet unter **KI-Fehlererkennung** Schalter für die gesamte Erkennung, Spaghetti, Fremdkörper auf der Druckplatte und Filamentklumpen an der Düse. Die Schalter nutzen `/usr/local/share/firmware-config/bin/ai-detection-ctl`, das `Authorization` / `X-Api-Key` weiterleitet, wenn `force_logins: true` aktiv ist. Klipper startet dabei nicht neu.

## Unabhängig implementierte Druckstartprüfung, schneller Nachdruck, Nachtmodus und Laufzeitsteuerung {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Proprietäre Firmware-Binärdateien wie `fluid-u1` sind nicht enthalten, weil ihr Quellcode nicht unter einer GPL-3.0-kompatiblen Lizenz veröffentlicht wurde. Entsprechende Funktionen wurden unabhängig in der modularen Schicht mit Rollback-Schutz implementiert:

- `GET /server/print_preflight?filename=<gcode>`: vergleicht Slicer-Metadaten (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) mit `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) und `extruder*.nozzle_diameter` je Werkzeug. Überspringt Schächte mit `filament_weight <= 0` (`status: "unused"`) und liefert `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: liefert den letzten Auftrag aus Moonraker `history` (ersatzweise `print_stats.filename`) und das aktuelle Ergebnis seiner Druckstartprüfung.
- `POST /server/print_preflight/reprint`: akzeptiert optional `filename`, `force` (Standard `false`) und `run_bed_check` (Standard `false`). Liefert `409` bei `printing`/`paused` oder wenn die Druckstartprüfung mit `force=false` fehlschlägt. Führt optional `DEFECT_DETECTION_DETECT_BED` vor `start_print` aus.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` und `CHAMBER_SOAK_CANCEL` mit dem Klipper-Statusobjekt `u1_chamber_soak` (ruft `SET_PURIFIER_MODE` mit `DESIRE_TEMP` auf, mit `MODE=2` beim Aufheizen, `MODE=3` beim Halten und `MODE=0` bei Abbruch oder Zeitüberschreitung).
- Klipper-Statusobjekt `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`), abgestimmt auf das werkseitige `SET_PAUSE_AT_LAYER`.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` mit Klipper-Statusobjekt `u1_quiet_mode`. Die Begrenzungen gelten zur Laufzeit ohne Klipper-Neustart. Beim Deaktivieren werden die vorherigen Werte wiederhergestellt. Bewegungsgrenzen müssen endlich sein und innerhalb der Werksgrenzen liegen (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` und `POST /server/night_mode/toggle`: dauerhafter Zeitplan für den Ruhe- oder Nachtmodus (`HH:MM` über Nacht oder innerhalb eines Tages), gespeichert unter `/oem/printer_data/config/extended/night_mode.json`. Unterstützt optional gedimmte Touchscreen-Hintergrundbeleuchtung (`/sys/class/backlight/backlight/brightness`, `bl_power=1` bei `backlight_pct=0`), `manual_override` mit automatischem Zurücksetzen am nächsten Umschaltzeitpunkt des Zeitplans und das WebSocket-Ereignis `notify_night_mode_changed` (`night_mode:changed`). `toggle` nimmt zwei optionale boolesche Werte an: `enable` schaltet den Nachtmodus manuell ein oder aus. Fehlt der Wert, wechselt der aktuelle Zustand. `clear_override: true` hebt den manuellen Eingriff auf, kehrt zum Zeitplan zurück und ignoriert `enable`. Bewegungsgrenzen lehnen nicht endliche Werte und Werte außerhalb des Bereichs ab (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: liefert `{"view_only":true|false}` auf Basis von `/run/remote-screen-view-only` und `[web] remote_screen_view_only`. Wenn `true`, liefert `POST /screen/touch` den Wert `403`, während `/screen/snapshot` und `/screen/stream` aktiv bleiben.
- Klipper-Statusobjekt `u1_toolchange_stats`. Es kombiniert Werkzeugwechselzeiten je Werkzeug (`last_duration_s`, `avg_duration_s`, `max_duration_s`) und Ausnahmen beim Parken mit `extruder_switch_recorder`. Jeder erfolgreiche Wechsel wird ab `toolhead.set_grab_complete(False)` gemessen, nachdem anstehende Bewegungen und etwaige Referenzfahrten für den Wechsel abgeschlossen sind und während `activating_move` gesetzt ist. Die Messung endet, wenn `extruder:activate_extruder` die Aufnahme bestätigt, und wird dem aufgenommenen Werkzeug zugeordnet. Sie umfasst Parken, Aufnehmen, Sensorprüfungen und Wartezeit für den Lüfter. Drucken, Aufheizen, Spülen und Abstreifen nach dem Wechsel, fehlgeschlagene Versuche und `ACTIVATE_EXTRUDER` zählen nicht dazu. Ein Klipper-Neustart setzt die Messwerte zurück.

## Intelligentes Priming beim Werkzeugwechsel {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` fördert Filament im eingesetzten Werkzeug vor, während es über dem Spülschacht steht. Rufe den Befehl beim Drucken nach dem Werkzeugwechsel auf. Ohne diesen Befehl bleibt die bisherige Werkzeugwechselsequenz aktiv.

| Parameter | Bedeutung |
| --- | --- |
| `TOOL` | Erforderlicher logischer Werkzeugindex. Die Extruderzuordnung des Druckauftrags muss ihn dem eingesetzten Werkzeug zuordnen. |
| `PREV` | Vorheriger logischer Werkzeugindex. Wenn er unbekannt ist, verwende `-1`. Parkzeiten werden je zugeordnetem physischem Werkzeug erfasst. |
| `FIRST` | Setze den Wert auf `1`, um zusätzliches Priming zu überspringen, wenn das Werkzeug bereits für seinen ersten Einsatz vorbereitet wurde. |
| `RESTORE` | Länge des Filamentrückzugs beim Werkzeugwechsel, die im Schacht wieder vorgeschoben werden soll, in Millimetern. Gib nur den Anteil an, den der Slicer bei seiner nächsten Rückzugskompensation auslässt. |
| `MIN`, `MAX` | Extrusionslängen in Millimetern. Das Priming steigt linear von `MIN` bei `SKIP` bis `MAX` bei `IDLE`. |
| `IDLE`, `SKIP` | Schwellenwerte für die Parkzeit in Sekunden. Bei einer bekannten Parkzeit unter `SKIP` entfällt das zusätzliche Priming. Es gilt `0 <= SKIP < IDLE` und `0 <= MIN <= MAX`. |
| `SPEED` | Extrusionsvorschub in mm/min unter Berücksichtigung der werkseitigen Extrusionsgrenzen und der aktiven Vorschubkorrektur. |
| `TEMP` | Aktive Düsentemperatur in °C. Setze den Wert auf `0`, um die aktuelle Temperatur ohne Wartezeit zu verwenden. Die Düse muss heiß genug zum Extrudieren sein. |

Bei unbekannter Parkzeit oder einer Pause nach dem Parken des Werkzeugs gilt `MAX`. Wenn beide Indizes demselben physischen Werkzeug zugeordnet sind, gilt nur `RESTORE`. Der Befehl nutzt die werkseitige Abschneide- und Abstreifsequenz sowie die vorgesehene Ausfahrt aus dem Spülschacht.

Wenn ein U1-Profil in OrcaSlicer vor dem Aufnehmen des neuen Werkzeugs auf die Temperatur wartet, füge den Befehl nach der Werkzeugauswahl und dem vorhandenen Aufruf von `SM_PRINT_PREEXTRUDE_FILAMENT` für den ersten Einsatz ein. Behalte die Freifahrbewegungen des Druckkopfs und die Heizbefehle des Profils bei. Verwende ein Profil mit Spülung im Spülschacht und stelle `RESTORE` passend zu dessen Rückzugsverhalten ein. In diesem Beispiel übernimmt der Slicer die Rückzugskompensation.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
