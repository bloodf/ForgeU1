---
title: "API et contrats ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# API et contrats étendus U1 {#u1-extended-apis-and-contracts}

ForgeU1 fournit des contrats HTTP, WebSocket, d’état Klipper et G-code rétrocompatibles pour [`u1control`](plugins.md) et d’autres clients Moonraker. Tous les fichiers de la vague 7 se trouvent dans des chemins `04-modular-updates` et sont fournis dans `U1_layer_<profile>_<version>.tar.gz` sans reflasher la base `.bin` sur les imprimantes utilisant `f374c821` ou une version ultérieure.

## Négociation des capacités {#capabilities-handshake}

`GET /firmware-config/api/capabilities` renvoie les métadonnées de découverte versionnées en une requête :

- `api_version`: `1`
- `"brand": "ForgeU1"` identifie le micrologiciel.
- `"fork": "bloodf"` et `"codename": "bloodf"` restent inchangés pour assurer la compatibilité avec `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode` : `"none"` ou `"force_logins"`
- `screen_gui` : `"snapmaker"` ou `"helixscreen"`
- `remote_screen_view_only` : booléen correspondant à `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features` : liste des identifiants de fonctionnalités actives
- `endpoints` : correspondance des chemins de routes Moonraker
- `spoollink_status` et `spoollink_assign` ne figurent dans `features` et `endpoints` que lorsque `[spoolman] host` est défini dans `extended2.cfg`
- `cameras` : tableau décrivant `/webcam/` (`internal`) et `/webcam2/` (`usb` lorsque `[camera] usb: paxx12`)

## Authentification {#authentication}

Les contrôles d’authentification internes nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) valident auprès de `proxy_method GET` contre `http://apiserver/server/info` (en extrayant `?token=` de `$request_uri` car `$args` est vide dans les sous-requêtes `auth_request`) et transmettent :

- `Authorization` (l’en-tête prime sur le cookie `moonraker_token`)
- `X-Api-Key`
- les jetons à usage unique `?token=` de la requête

Les requêtes anonymes renvoient `401` lorsque `force_logins: true` est activé. `[authorization]` dans `authorization.cfg` définit `enable_api_key: true`. Lorsque Moonraker est inaccessible (`502`/`504`), `/firmware-config/api/` reste accessible (`200`) aux clients LAN/VPN de confiance (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) si Web Authentication est désactivé (`/oem/printer_data/config/extended/moonraker/authorization.cfg` est absent), et renvoie `401` si Web Authentication est activé ou si l’adresse du client est hors de ces plages.

## Métadonnées de protection des impressions {#print-protection-metadata}

Tous les réglages et actions Firmware Config qui redémarrent `S60klipper`, redémarrent `S61moonraker` ou exécutent `reboot` définissent `block_while_printing: true`. `GET /firmware-config/api/settings` inclut toujours le booléen `block_while_printing` sur chaque réglage et chaque option.

## État du purificateur et de SpoolLink {#purifier-and-spoollink-status}

- L’état Klipper `purifier` ajoute `exhaust_manual_lock` (booléen), `exhaust_manual_override` (booléen) et `exhaust_min_speed` (flottant).
- Moonraker `GET /server/spoollink/status` renvoie `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` ou `"native"`) et `assign_supported`.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`-`3`, `spool_id`, `card_uid` facultatif) affecte une bobine sans G-code ; `spool_id: 0` l’efface. Voir [Point d’affectation](spoolman.md#assign-endpoint).
- Les deux routes SpoolLink renvoient `404` lorsque `[spoolman] host` n’est pas défini, car le composant n’est pas chargé.

## API RFID {#rfid-api}

`rfid_api` encapsule les webhooks `filament_tag_writer` de Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) et renvoie les données NTAG213 décodées lors des lectures ponctuelles en lecture seule :

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, champs OpenSpool facultatifs et `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (inclut `channels` de `filament_detect` et `print_task_config`)

Les réponses renvoient du JSON structuré avec `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` et `message`.

## Planificateur d’impression persistant {#persistent-print-scheduler}

`print_schedule` stocke la tâche active de manière atomique dans `/oem/printer_data/config/extended/print_schedule.json` et la réarme sur `server:klippy_ready` :

- `POST /server/print_schedule/set` (`filename`, `start_at`, `preheat_lead_s` facultatif, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Les notifications émettent `notify_print_schedule_changed` (`print_schedule:changed`). Les tâches en retard de plus de `300 s` passent à `missed_schedule_window`. Les tâches refusent de démarrer lorsque `print_stats.state` vaut `printing` ou `paused` (`printer_busy`). `POST /server/print_schedule/set` renvoie `404` lorsque `file_manager` est disponible et que `filename` manque. Un `cancel` reçu pendant un démarrage en cours attend la fin du démarrage et signale `started` ou `failed` sans arrêter l’impression. Lorsqu’une tâche ayant déjà commencé le préchauffage est annulée, remplacée ou devient en retard (`missed_schedule_window`), `print_schedule` envoie `M140 S0` et `M141 S0` pour chaque chauffage de préchauffage actif avant de restaurer `idle_timeout`, mais seulement si aucune impression n’est active (`print_stats.state` ne vaut ni `printing`, ni `paused`, ni `unknown`). Avant le démarrage, `extruder_map` s’applique via `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` et `preferences` via `SET_PRINT_PREFERENCES` (seules les clés connues sont acceptées : `filament_entangle_sen` accepte `low`, `medium` ou `high` ; `end_unload_filament` accepte un booléen ou `0`/`1` et s’applique aux quatre têtes ; les clés d’activation telles que `bed_leveling` / `auto_bed_leveling` sont normalisées en `BED_LEVEL` et acceptent un booléen ou `0`/`1`).

## API de calibration {#calibration-api}

- `GET /server/calibration/summary` : renvoie `smart_flow` (`current_k` depuis `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` ou `extruder*.pressure_advance` en direct ; `lanes.e0..e3`), `input_shaper` (filtres et fréquences depuis `snapmaker/input_shaper.json`, `input_shaper` en direct ou `configfile.settings.input_shaper`, ainsi que `graphs_enabled` et les `artifacts` découverts), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) et `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]` : renvoie les artefacts de calibration PNG/CSV autorisés (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Ajustements Klipper facultatifs dans Firmware Config (par défaut `disabled`, `block_while_printing: true`) :

- `phase_stepping_unlocked` : augmente `[phase_stepping_calibrate] scan_max_frequency` à `750.0`.
- `adaptive_pa_coil` : ajoute `APA_COIL_RUN_ALL` qui sélectionne `T{ext}`, chauffe `extruder{ext}` et exécute `FLOW_MEASURE_K TEMP={temp}` d’origine.
- `RESULTAT_PHASE_STEPPING` : macro d’état en lecture seule toujours disponible.

## Télémétrie de santé {#health-telemetry}

- `GET /server/u1_health` : renvoie `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, cgroups `ext/*` et `oom_kills`), `thermal` (`cpu_c` lu directement depuis `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` depuis le capteur de température hôte Klipper facultatif `temperature_sensor Mainboard`, désactivé par défaut et `null` jusqu’à son activation dans Firmware Config, `cavity_c` depuis `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (depuis `u1_toolchange_stats` et `extruder_switch_recorder`) et `alerts`.
- L’événement WebSocket `notify_u1_health_alert` (`u1_health:alert`) est émis lorsqu’un nouveau code d’alerte apparaît.

## API de commande des caméras {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` et `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` et `/webcam2/api/controls`

Prend en charge `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), `controls` brut, `preset` (`"light_on"`, `"light_off"`, `"default"`) et `save_preset` (`"light_on"`, `"light_off"`). Les préréglages persistent sous `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` maintient `03_usb_camera.cfg` synchronisé avec `[camera] usb` et `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) pour que `/webcam2/` reste enregistré dans `/server/webcams/list`.

## Détection de défauts par IA indépendante de l’écran {#screen-independent-ai-defect-detection}

La détection de défauts par IA (backend `defect_detection.py` + `lmd`) reste active quel que soit `[components] gui` (`snapmaker` ou `helixscreen`). `/etc/hooks/lmd.d/25-ai-detection-guard.sh` et `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` conservent les réglages `/home/lava/printer_data/config/snapmaker/defect_detection.json` par défaut et consignent un avertissement si `[camera] internal` vaut `none`, afin que l’amorçage et les avertissements fonctionnent même lorsque `lmd` est arrêté.

- `GET /server/ai_detection/status` (`lmd_running` vérifie `lmd.pid` avec repli sur `/proc/[0-9]*/comm`)
- `POST /server/ai_detection/config` (sous-ensemble de `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type` : `"noodle"` ou `"bed"`, contrôle du plateau refusé pendant une impression ou une pause)

Firmware Config expose les options générale, spaghetti, objet étranger sur le plateau et amas sur la buse sous **AI Defect Detection** via `/usr/local/share/firmware-config/bin/ai-detection-ctl` (en transmettant `Authorization` / `X-Api-Key` lorsque `force_logins: true` est actif), sans redémarrer Klipper.

## Vérification avant impression, réimpression rapide, mode nuit et commandes d’exécution réimplémentés indépendamment {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Les binaires de micrologiciels à source fermée tels que `fluid-u1` ne sont pas inclus car leurs sources ne sont pas publiées sous une licence compatible GPL-3.0. Des capacités équivalentes sont réimplémentées indépendamment dans la couche modulaire avec retour arrière :

- `GET /server/print_preflight?filename=<gcode>` : compare les métadonnées du trancheur (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) à `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) et à `extruder*.nozzle_diameter` par outil, en ignorant les emplacements avec `filament_weight <= 0` (`status: "unused"`), et renvoie `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job` : renvoie la dernière tâche depuis `history` de Moonraker (avec repli sur `print_stats.filename`) et son résultat de vérification actuel.
- `POST /server/print_preflight/reprint` : accepte `filename`, `force` (par défaut `false`) et `run_bed_check` (par défaut `false`) facultatifs. Renvoie `409` pendant `printing`/`paused` ou si la vérification échoue avec `force=false` ; exécute éventuellement `DEFECT_DETECTION_DETECT_BED` avant `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` et `CHAMBER_SOAK_CANCEL` avec l’objet d’état Klipper `u1_chamber_soak` (appelle `SET_PURIFIER_MODE` avec `DESIRE_TEMP`, en utilisant `MODE=2` pendant la chauffe, `MODE=3` pendant le maintien et `MODE=0` à l’annulation ou au délai dépassé).
- Objet d’état Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) aligné sur `SET_PAUSE_AT_LAYER` d’origine.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` avec l’objet d’état Klipper `u1_quiet_mode` (limites en cours d’exécution sans redémarrage de Klipper, restaurées à la désactivation). Les limites de mouvement doivent être finies et comprises dans les limites d’origine (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` et `POST /server/night_mode/toggle` : mode silencieux ou nuit planifié et persistant (plage `HH:MM` sur une nuit ou une journée), stocké dans `/oem/printer_data/config/extended/night_mode.json` avec réduction facultative du rétroéclairage tactile (`/sys/class/backlight/backlight/brightness`, `bl_power=1` lorsque `backlight_pct=0`), `manual_override` automatiquement effacé au prochain changement de plage, et événement WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` accepte deux booléens facultatifs : `enable` active ou désactive le mode nuit par remplacement manuel (sans lui, l’état actuel est inversé) ; `clear_override: true` supprime le remplacement, revient à la planification et ignore `enable`. Les limites de mouvement refusent les valeurs non finies ou hors plage (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode` : renvoie `{"view_only":true|false}` basé sur `/run/remote-screen-view-only` et `[web] remote_screen_view_only`. Lorsque `true`, `POST /screen/touch` renvoie `403` tandis que `/screen/snapshot` et `/screen/stream` restent actifs.
- Objet d’état Klipper `u1_toolchange_stats` combinant les durées de changement par outil (`last_duration_s`, `avg_duration_s`, `max_duration_s`) et les exceptions de stationnement avec `extruder_switch_recorder`. Les durées mesurent chaque changement réussi depuis `toolhead.set_grab_complete(False)` (après les mouvements en file et toute prise d’origine liée au changement, lorsque `activating_move` est défini) jusqu’à la confirmation de prise par `extruder:activate_extruder`, et attribuent la mesure à l’outil pris. Le stationnement, la prise, les contrôles de capteurs et l’attente des ventilateurs sont inclus ; l’impression, la chauffe, la purge et l’essuyage après changement, les tentatives échouées et `ACTIVATE_EXTRUDER` sont exclus ; les mesures sont réinitialisées au redémarrage de Klipper.

## Amorçage intelligent au changement d’outil {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` amorce l’outil monté dans la goulotte de purge. Appelez cette commande après le changement d’outil pendant une impression. Les impressions qui l’omettent conservent leur séquence de changement existante.

| Paramètre | Signification |
| --- | --- |
| `TOOL` | Indice logique d’outil obligatoire. La correspondance des extrudeurs de l’impression doit le résoudre vers l’outil monté. |
| `PREV` | Indice logique de l’outil précédent. Utilisez `-1` s’il est inconnu. Les durées de stationnement sont suivies par outil physique associé. |
| `FIRST` | Définissez à `1` pour ignorer l’amorçage supplémentaire lorsque l’outil a déjà été amorcé pour sa première utilisation. |
| `RESTORE` | Millimètres de rétraction du changement d’outil à restaurer dans la goulotte. Ne renseignez que la rétraction que le trancheur omettra lors de sa prochaine reprise. |
| `MIN`, `MAX` | Longueurs d’extrusion en millimètres. L’amorçage augmente linéairement de `MIN` à `SKIP` jusqu’à `MAX` à `IDLE`. |
| `IDLE`, `SKIP` | Seuils de durée de stationnement en secondes. Un stationnement connu inférieur à `SKIP` ignore l’amorçage supplémentaire. Exige `0 <= SKIP < IDLE` et `0 <= MIN <= MAX`. |
| `SPEED` | Vitesse d’extrusion en mm/min, soumise aux limites d’extrusion d’origine et au facteur de vitesse actif. |
| `TEMP` | Température active de la buse en °C. Définissez à `0` pour utiliser la température actuelle sans attendre. La buse doit être assez chaude pour extruder. |

Une durée de stationnement inconnue ou une pause depuis le stationnement de l’outil utilise `MAX`. Lorsque les deux indices correspondent au même outil physique, seul `RESTORE` s’applique. La commande utilise le chemin d’origine de coupe, d’essuyage et de sortie de la goulotte.

Pour un préréglage OrcaSlicer U1 qui attend la température avant de prendre le nouvel outil, ajoutez la commande après sa sélection d’outil et son appel `SM_PRINT_PREEXTRUDE_FILAMENT` existant de première utilisation. Conservez les mouvements de dégagement de la tête et les commandes de chauffage du préréglage. Utilisez un profil configuré pour purger dans la goulotte et réglez `RESTORE` selon son comportement de rétraction. Cet exemple laisse la reprise de rétraction au trancheur.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
