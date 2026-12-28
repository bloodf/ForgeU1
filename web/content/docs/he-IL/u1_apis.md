---
title: "ממשקי API וחוזים של ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# ממשקי API וחוזים מורחבים של U1 {#u1-extended-apis-and-contracts}

ForgeU1 מספק חוזי HTTP,‏ WebSocket, מצב Klipper ו־G-code עם תאימות לאחור עבור [`u1control`](plugins.md) ולקוחות Moonraker אחרים. כל קובצי סבב 7 נמצאים תחת נתיבי `04-modular-updates` ומופצים ב־`U1_layer_<profile>_<version>.tar.gz` בלי לצרוב מחדש את `.bin` הבסיסי במדפסות עם `f374c821` ואילך.

## משא ומתן על יכולות {#capabilities-handshake}

`GET /firmware-config/api/capabilities` מחזיר מטא־נתונים לגילוי יכולות עם מספר גרסה בבקשה אחת:

- `api_version`: `1`
- `"brand": "ForgeU1"` מזהה את הקושחה.
- `"fork": "bloodf"` ו־`"codename": "bloodf"` נשארים כפי שהם לצורך תאימות עם `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`:‏ `"none"` או `"force_logins"`
- `screen_gui`:‏ `"snapmaker"` או `"helixscreen"`
- `remote_screen_view_only`: ערך בוליאני התואם ל־`[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: רשימת מזהים של תכונות פעילות
- `endpoints`: מיפוי נתיבי Moonraker
- ‏`spoollink_status` ו־`spoollink_assign` מופיעים ב־`features` וב־`endpoints` רק אם `[spoolman] host` מוגדר ב־`extended2.cfg`
- `cameras`: מערך המתאר את `/webcam/` (`internal`) ואת `/webcam2/` (`usb` כאשר `[camera] usb: paxx12`)

## אימות {#authentication}

בדיקות האימות הפנימיות של nginx‏ (`/firmware-config/auth_check`,‏ `/auth_check`,‏ `/webcam_auth_check`) משתמשות ב־`proxy_method GET` כדי לבצע אימות מול `http://apiserver/server/info`. הן מחלצות את `?token=` מתוך `$request_uri` כי `$args` ריק בבקשות משנה של `auth_request`, ומעבירות את הפריטים הבאים:

- `Authorization` (לכותרת יש קדימות על פני העוגייה `moonraker_token`)
- `X-Api-Key`
- אסימונים חד־פעמיים בפרמטר השאילתה `?token=`

בקשות אנונימיות מחזירות `401` כאשר `force_logins: true` מופעל. `[authorization]` ב־`authorization.cfg` מגדיר את `enable_api_key: true`. כשאין גישה ל־Moonraker‏ (`502`/`504`), ‏`/firmware-config/api/` נשאר נגיש (`200`) ללקוחות מהימנים ברשת המקומית או ב־VPN‏ (`10.0.0.0/8`,‏ `127.0.0.0/8`,‏ `169.254.0.0/16`,‏ `172.16.0.0/12`,‏ `192.168.0.0/16`,‏ `100.64.0.0/10`,‏ `fe80::/10`,‏ `::1`), כל עוד אימות בממשק האינטרנט כבוי (`/oem/printer_data/config/extended/moonraker/authorization.cfg` חסר). אם האימות מופעל או שכתובת הלקוח מחוץ לטווחים האלה, הוא מחזיר `401`.

## מטא־נתונים להגנה על הדפסות {#print-protection-metadata}

כל הגדרה או פעולה בהגדרות הקושחה שמפעילה מחדש את `S60klipper` או את `S61moonraker`, או מריצה את `reboot`, קובעת את `block_while_printing: true`. ‏`GET /firmware-config/api/settings` תמיד כולל את הערך הבוליאני `block_while_printing` בכל הגדרה ואפשרות.

## מצב המטהר ו־SpoolLink {#purifier-and-spoollink-status}

- המצב של `purifier` ב־Klipper כולל גם את `exhaust_manual_lock` (בוליאני), `exhaust_manual_override` (בוליאני) ו־`exhaust_min_speed` (מספר בנקודה צפה).
- `GET /server/spoollink/status` ב־Moonraker מחזיר את `enabled`,‏ `spoolman_connected`,‏ `mirror_location`,‏ `printer_name`,‏ `tag_store` (`"card_uids"` או `"native"`) ו־`assign_supported`.
- `POST /server/spoollink/assign` ב־Moonraker‏ (`channel` ‏`0`–`3`,‏ `spool_id` ו־`card_uid` אופציונלי) משייך סליל ללא G-code. ‏`spool_id: 0` מנקה את השיוך. ראו [נקודת קצה לשיוך](spoolman.md#assign-endpoint).
- שני הנתיבים של SpoolLink מחזירים `404` אם `[spoolman] host` אינו מוגדר, מפני שהרכיב לא נטען.

## ממשק API ל־RFID {#rfid-api}

`rfid_api` עוטף את ממשקי ה־webhook של `filament_tag_writer` ב־Klipper‏ (`filament_tag_writer/peek`,‏ `write`,‏ `cancel`,‏ `status`) ומדווח על תוכן מפוענח של תגי NTAG213 בפעולות קריאה בלבד:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`,‏ `uid`,‏ `type`,‏ `color_hex`, שדות אופציונליים של OpenSpool ו־`overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (כולל את `channels` מתוך `filament_detect` ו־`print_task_config`)

התשובות מחזירות JSON מובנה עם `writer_enabled`,‏ `channel`,‏ `state`,‏ `uid`,‏ `chip`,‏ `writable`,‏ `free_bytes`,‏ `current_openspool`,‏ `progress`,‏ `total`,‏ `error_code` ו־`message`.

## תזמון הדפסות שנשמר לאחר אתחול {#persistent-print-scheduler}

`print_schedule` שומר את המשימה הפעילה באופן אטומי ב־`/oem/printer_data/config/extended/print_schedule.json` ומפעיל מחדש את התזמון ב־`server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`,‏ `start_at`, ואפשר גם `preheat_lead_s`,‏ `preheat_bed_temp`,‏ `preheat_chamber_temp`,‏ `extruder_map`,‏ `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

ההתראות שולחות `notify_print_schedule_changed` (`print_schedule:changed`). משימות שמאחרות ביותר מ־`300 s` עוברות למצב `missed_schedule_window`. משימות אינן מתחילות כאשר `print_stats.state` הוא `printing` או `paused` (`printer_busy`). ‏`POST /server/print_schedule/set` מחזיר `404` כאשר `file_manager` זמין ו־`filename` חסר. ‏`cancel` שמגיע בזמן התחלת הדפסה ממתין לסיום ההתחלה ומדווח על `started` או `failed` בלי לעצור את ההדפסה. כשמשימה שכבר התחילה להתחמם מתבטלת, מוחלפת או עוברת את המועד (`missed_schedule_window`), ‏`print_schedule` שולח את `M140 S0` ואת `M141 S0` לכל גופי החימום המקדימים שפעילים לפני שחזור `idle_timeout`, אבל רק כשאין הדפסה פעילה (`print_stats.state` אינו `printing`,‏ `paused` או `unknown`). לפני ההתחלה, `extruder_map` מוחל דרך `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` ו־`preferences` דרך `SET_PRINT_PREFERENCES`. מתקבלים רק מפתחות מוכרים: `filament_entangle_sen` מקבל `low`,‏ `medium` או `high`. ‏`end_unload_filament` מקבל ערך בוליאני או `0`/`1` וחל על כל ארבעת ראשי ההדפסה. מפתחות מתג כגון `bed_leveling` או `auto_bed_leveling` מנורמלים ל־`BED_LEVEL` ומקבלים ערך בוליאני או `0`/`1`.

## ממשק API לכיול {#calibration-api}

- `GET /server/calibration/summary`: מחזיר את `smart_flow` (`current_k` מתוך `flow_calibrator.current_k`,‏ `snapmaker/flow_calibrator.json` או `extruder*.pressure_advance` בזמן אמת, וכן `lanes.e0..e3`), את `input_shaper` (מסננים ותדרים מתוך `snapmaker/input_shaper.json`,‏ `input_shaper` בזמן אמת או `configfile.settings.input_shaper`, וגם `graphs_enabled` ו־`artifacts` שהתגלה), את `phase_stepping` (`state`,‏ `error`,‏ `auto_enable`,‏ `calibration_valid`,‏ `unlocked_enabled`,‏ `result_macro`) ואת `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: מחזיר קובצי פלט PNG ו־CSV של כיול שנכללים ברשימת ההיתרים (`calibration_data_*`,‏ `resonances_*`,‏ `shaper_type_*`,‏ `shaper_calibrate_*`).

כוונוני Klipper שדורשים הפעלה מפורשת בהגדרות הקושחה (ברירת מחדל `disabled`,‏ `block_while_printing: true`):

- `phase_stepping_unlocked`: מעלה את `[phase_stepping_calibrate] scan_max_frequency` ל־`750.0`.
- `adaptive_pa_coil`: מוסיף את `APA_COIL_RUN_ALL`, שבוחר את `T{ext}`, מחמם את `extruder{ext}` ומריץ את `FLOW_MEASURE_K TEMP={temp}` המקורי.
- `RESULTAT_PHASE_STEPPING`: מאקרו לקריאת מצב בלבד, זמין תמיד.

## טלמטריית תקינות {#health-telemetry}

- `GET /server/u1_health`: מחזיר את `emmc` (`pre_eol`,‏ `pre_eol_label`,‏ `life_time_a`,‏ `life_time_b`,‏ `life_time_a_pct`,‏ `life_time_b_pct`), את `memory` (זיכרון RAM, שטח החלפה, cgroups של `ext/*` ו־`oom_kills`), את `thermal` (`cpu_c` נקרא ישירות מ־`/sys/class/thermal/thermal_zone0/temp`. ‏`mainboard_c` מגיע מחיישן טמפרטורת המארח האופציונלי `temperature_sensor Mainboard` של Klipper, שכברירת מחדל כבוי וערכו `null` עד להפעלתו בהגדרות הקושחה. `cavity_c` מגיע מ־`temperature_sensor cavity`, וכן `tmc2240`), את `modular_layer` (`active`,‏ `previous`,‏ `pending_confirmation`,‏ `rolled_back`,‏ `base_version`,‏ `profile`), את `toolchanger` (מתוך `u1_toolchange_stats` ו־`extruder_switch_recorder`) ואת `alerts`.
- אירוע ה־WebSocket‏ `notify_u1_health_alert` (`u1_health:alert`) נשלח כשמופיע קוד התראה חדש.

## ממשק API לבקרת מצלמה {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` ו־`/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` ו־`/webcam2/api/controls`

תומך ב־`exposure`,‏ `gain`,‏ `brightness`,‏ `contrast`,‏ `white_balance`,‏ `flip` (`horizontal`,‏ `vertical`),‏ `controls` גולמי, `preset` (`"light_on"`,‏ `"light_off"`,‏ `"default"`) ו־`save_preset` (`"light_on"`,‏ `"light_off"`). ההגדרות הקבועות נשמרות תחת `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` מסנכרן את `03_usb_camera.cfg` עם `[camera] usb` ו־`[camera] usb_stream_mode` (`webrtc`,‏ `h264`,‏ `mjpeg`) כדי ש־`/webcam2/` יישאר רשום ב־`/server/webcams/list`.

## זיהוי פגמים באמצעות בינה מלאכותית ללא תלות במסך {#screen-independent-ai-defect-detection}

זיהוי פגמים באמצעות בינה מלאכותית (שרת `defect_detection.py` ו־`lmd`) נשאר פעיל בלי תלות ב־`[components] gui` (`snapmaker` או `helixscreen`). ‏`/etc/hooks/lmd.d/25-ai-detection-guard.sh` ו־`/etc/hooks/moonraker.d/25-ai-detection-guard.sh` שומרים על ברירות המחדל של `/home/lava/printer_data/config/snapmaker/defect_detection.json` ומתעדים אזהרה אם `[camera] internal` הוא `none`, כך שתהליך האתחול והאזהרות ממשיכים לפעול גם כש־`lmd` מושבת.

- `GET /server/ai_detection/status` (`lmd_running` בודק את `lmd.pid` וחוזר ל־`/proc/[0-9]*/comm` לפי הצורך)
- `POST /server/ai_detection/config` (תת־קבוצה של `main_enable`,‏ `sensitivity`,‏ `clean_bed_*`,‏ `noodle_*`,‏ `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`:‏ `"noodle"` או `"bed"`. בדיקת משטח נדחית בזמן הדפסה או השהיה)

בהגדרות הקושחה, תחת **זיהוי פגמים באמצעות בינה מלאכותית**, אפשר לשלוט בהפעלה הכללית ובמתגים לזיהוי חוטי פילמנט סבוכים, עצמים זרים על משטח ההדפסה והצטברות חומר בדיזה. ההגדרות עוברות דרך `/usr/local/share/firmware-config/bin/ai-detection-ctl` (שמעביר את `Authorization` או `X-Api-Key` כש־`force_logins: true` פעיל), בלי להפעיל מחדש את Klipper.

## בדיקות מקדימות להדפסה, הדפסה חוזרת מהירה, מצב לילה ובקרה בזמן ריצה במימוש עצמאי {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

קבצים בינאריים של קושחה בקוד סגור, כגון `fluid-u1`, אינם נארזים כי אין קוד מקור שפורסם ברישיון תואם GPL-3.0. היכולות המקבילות פותחו במימוש עצמאי בשכבה המודולרית שתומכת בחזרה בטוחה לגרסה קודמת:

- `GET /server/print_preflight?filename=<gcode>`: משווה מטא־נתונים מתוכנת הפריסה (`filament_type`,‏ `filament_colour`,‏ `filament_weight`,‏ `nozzle_diameter_list` או `nozzle_diameter`) ל־`print_task_config` (`filament_exist`,‏ `filament_type`,‏ `filament_color_rgba`,‏ `extruder_map_table`) ול־`extruder*.nozzle_diameter` של כל ראש הדפסה. מדלג על חריצים עם `filament_weight <= 0` (`status: "unused"`) ומחזיר את `clean_bed_check` (`ai_master_enabled`,‏ `enabled`,‏ `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: מחזיר את המשימה האחרונה מ־`history` של Moonraker (או מ־`print_stats.filename` אם אינו זמין), עם תוצאת הבדיקה המקדימה הנוכחית.
- `POST /server/print_preflight/reprint`: מקבל את `filename`,‏ `force` (ברירת המחדל `false`) ו־`run_bed_check` (ברירת המחדל `false`) כאפשרויות. מחזיר `409` במהלך `printing` או `paused`, או כשהבדיקה המקדימה נכשלת עם `force=false`. יכול להריץ את `DEFECT_DETECTION_DETECT_BED` לפני `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` ו־`CHAMBER_SOAK_CANCEL` עם אובייקט המצב `u1_chamber_soak` של Klipper (קורא ל־`SET_PURIFIER_MODE` עם `DESIRE_TEMP`. משתמש ב־`MODE=2` בעת חימום, ב־`MODE=3` בעת שמירה על הטמפרטורה וב־`MODE=0` בביטול או בתום ההמתנה).
- אובייקט המצב `u1_pause_at_layer` של Klipper‏ (`enabled`,‏ `target_layer`,‏ `current_layer`,‏ `total_layer`,‏ `pause_next_layer`,‏ `macro`) תואם ל־`SET_PAUSE_AT_LAYER` המקורי.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` עם אובייקט המצב `u1_quiet_mode` של Klipper (מגבלות בזמן ריצה ללא הפעלה מחדש של Klipper. הערכים הקודמים משוחזרים בהשבתה). מגבלות התנועה חייבות להיות סופיות ובטווחים של הקושחה המקורית (`velocity <= 500`,‏ `accel <= 20000`,‏ `z_accel <= 500`).
- `GET /server/night_mode/status`,‏ `POST /server/night_mode/config` ו־`POST /server/night_mode/toggle`: מצב שקט או מצב לילה מתוזמן שנשמר אחרי אתחול (חלון `HH:MM` שחוצה חצות או באותו יום) ב־`/oem/printer_data/config/extended/night_mode.json`, עם עמעום אופציונלי של תאורת מסך המגע (`/sys/class/backlight/backlight/brightness`,‏ `bl_power=1` כש־`backlight_pct=0`), ‏`manual_override` שמתבטל אוטומטית בגבול הבא של התזמון ואירוע WebSocket‏ `notify_night_mode_changed` (`night_mode:changed`). ‏`toggle` מקבל שני ערכים בוליאניים אופציונליים: `enable` מפעיל או מכבה את מצב הלילה ידנית (אם חסר, המצב הנוכחי מתהפך), ו־`clear_override: true` מבטל את השליטה הידנית, חוזר לתזמון ומתעלם מ־`enable`. מגבלות התנועה דוחות ערכים לא סופיים או מחוץ לטווח (`velocity <= 500`,‏ `accel <= 20000`,‏ `z_accel <= 500`).
- `GET /screen/mode`: מחזיר את `{"view_only":true|false}`, שמבוסס על `/run/remote-screen-view-only` ועל `[web] remote_screen_view_only`. כאשר `true`, ‏`POST /screen/touch` מחזיר `403`, בעוד `/screen/snapshot` ו־`/screen/stream` נשארים פעילים.
- אובייקט המצב `u1_toolchange_stats` של Klipper משלב זמני החלפה לכל ראש (`last_duration_s`,‏ `avg_duration_s`,‏ `max_duration_s`) וחריגות חניה עם `extruder_switch_recorder`. כל החלפה מוצלחת נמדדת מ־`toolhead.set_grab_complete(False)`, לאחר שהתנועות בתור ואיפוס המיקום לצורך ההחלפה הסתיימו וכאשר `activating_move` מוגדר, עד אישור האיסוף מ־`extruder:activate_extruder`. המדידה משויכת לראש שנאסף. היא כוללת חניה, איסוף, בדיקות חיישנים והמתנה למאוורר, ואינה כוללת הדפסה, חימום, פליטה או ניגוב אחרי החלפה, ניסיונות כושלים ואת `ACTIVATE_EXTRUDER`. המדידות מתאפסות בהפעלה מחדש של Klipper.

## הזרמה חכמה בהחלפת ראש הדפסה {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` מזרים פילמנט בראש המותקן מעל פתח סילוק הפסולת כדי להכין אותו להדפסה. קראו לפקודה אחרי החלפת הראש בזמן הדפסה. הדפסות ללא הפקודה ממשיכות להשתמש ברצף ההחלפה הקיים.

| פרמטר | משמעות |
| --- | --- |
| `TOOL` | מספר הראש הלוגי, שדה חובה. מיפוי המכבשים של ההדפסה חייב להפנות ממנו לראש המותקן. |
| `PREV` | מספר הראש הלוגי הקודם. אם אינו ידוע, השתמשו ב־`-1`. זמני החניה נשמרים לכל ראש פיזי ממופה. |
| `FIRST` | הגדירו ל־`1` כדי לדלג על ההזרמה הנוספת אם הראש כבר הוכן לשימוש הראשון. |
| `RESTORE` | מרחק משיכת הפילמנט בהחלפת ראש, במילימטרים, שיש להזין בחזרה מעל פתח הפסולת. הגדירו אותו רק עבור מרחק שתוכנת הפריסה תשמיט מההזנה הבאה שלה. |
| `MIN`,‏ `MAX` | אורכי הזרמה במילימטרים. ההזרמה גדלה באופן ליניארי מ־`MIN` ב־`SKIP` עד `MAX` ב־`IDLE`. |
| `IDLE`,‏ `SKIP` | ספי משך חניה בשניות. חניה שאורכה ידוע וקצר מ־`SKIP` מדלגת על ההזרמה הנוספת. נדרשים `0 <= SKIP < IDLE` ו־`0 <= MIN <= MAX`. |
| `SPEED` | קצב הזנת פילמנט במ״מ לדקה, בכפוף למגבלות ההזרמה המקוריות ולשינוי המהירות הפעיל. |
| `TEMP` | טמפרטורת הדיזה הפעילה ב־°C. הגדירו `0` כדי להשתמש בטמפרטורה הנוכחית בלי להמתין. הדיזה חייבת להיות חמה מספיק להזרמה. |

אם משך החניה אינו ידוע או שההדפסה הושהתה אחרי חניית הראש, הפקודה משתמשת ב־`MAX`. כששני המספרים ממופים לאותו ראש פיזי, רק `RESTORE` חל. הפקודה משתמשת במסלול המקורי לחיתוך, לניגוב וליציאה מעל פתח סילוק הפסולת.

בפרופיל U1 ב־OrcaSlicer שממתין לטמפרטורה לפני איסוף הראש החדש, הוסיפו את הפקודה אחרי בחירת הראש ואחרי הקריאה הקיימת ל־`SM_PRINT_PREEXTRUDE_FILAMENT` של השימוש הראשון. השאירו את תנועות ההרחקה של הראש ואת פקודות החימום שבפרופיל. השתמשו בפרופיל שמוגדר לפלוט חומר בפתח סילוק הפסולת והגדירו את `RESTORE` בהתאם למשיכת הפילמנט של הפרופיל. בדוגמה הזאת תוכנת הפריסה מזינה בחזרה את הפילמנט שנמשך.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
