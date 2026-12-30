---
title: "תמיכה ב־RFID חיצוני"
---

# תמיכה ב־RFID חיצוני {#external-rfid-support}

המסמך מגדיר את חוזה השילוב עם RFID חיצוני ב־ForgeU1. לתהליך הבנייה והעבודה עם שכבות, ראו [בנייה מקוד המקור](../development.md).

## שדות `filament_detect` {#filament_detect-fields}

האובייקט `filament_detect` שומר את מצב הפילמנט לכל ערוץ ב־`FILAMENT_INFO_STRUCT`. אותם שמות שדות:

- מוחזרים על ידי `GET /printer/objects/query?filament_detect` ב־`result.status.filament_detect.info[channel]`
- מתקבלים על ידי `POST /printer/filament_detect/set` באובייקט `info` (שדות שניתנים לכתיבה בלבד. מפתחות לא מוכרים נדחים)

שדות הניתנים לכתיבה:

| שדה | סוג | ערכים מתקבלים או תבנית | הערות |
|---|---|---|---|
| `VENDOR` | `string` | כל מחרוזת | |
| `MAIN_TYPE` | `string` | `PLA`,‏ `PETG`,‏ `ABS`,‏ `TPU`,‏ `PVA`,‏ `ASA`,‏ `PA`,‏ `PA-CF`,‏ `PA-GF`,‏ `PC`,‏ `PETG-CF`,‏ `PLA-CF`,‏ `PEBA`,‏ `TPE`,‏ `PAHT-CF`,‏ `PA6-CF`,‏ `PA6-GF`,‏ `ASA-CF` | ערכים אחרים מתקבלים אך אינם ממופים לפרוטוקול RFID |
| `SUB_TYPE` | `string` | `Basic`,‏ `Matte`,‏ `SnapSpeed`,‏ `Silk`,‏ `Support`,‏ `HF`,‏ `95A`,‏ `95A HF` | ערכים אחרים מתקבלים אך אינם ממופים לפרוטוקול RFID |
| `RGB_1` | `int` | ערך RGB כמספר שלם | |
| `RGB_2` | `int` | ערך RGB כמספר שלם | בקריאה נדרש ‏`COLOR_NUMS` >= 2 |
| `RGB_3` | `int` | ערך RGB כמספר שלם | בקריאה נדרש ‏`COLOR_NUMS` >= 3 |
| `RGB_4` | `int` | ערך RGB כמספר שלם | בקריאה נדרש ‏`COLOR_NUMS` >= 4 |
| `RGB_5` | `int` | ערך RGB כמספר שלם | בקריאה נדרש ‏`COLOR_NUMS` >= 5 |
| `MULTI_MODE` | `int` | `0` = מקטע, `1` = מעבר צבע | מצב תצוגה רב־צבעי (ערכי Snapmaker). מדווח בתור `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | מספר שלם בטווח 0–255 | |
| `HOTEND_MIN_TEMP` | `int` | מספר שלם | |
| `HOTEND_MAX_TEMP` | `int` | מספר שלם | |
| `BED_TEMP` | `int` | מספר שלם | |
| `CARD_UID` | `list[int]` | מערך מספרים שלמים המייצגים בתים | מציין שתג נמצא פיזית, ללא תלות בנתוני הפילמנט |
| `CARD_TYPE` | `string` | `NTAG`,‏ `M1` | סוג החומרה של התג, ללא תלות בנתוני הפילמנט |
| `SKU` | `int` | מספר שלם | |

שדות לקריאה בלבד (מוחזרים בשאילתה, `set` אינו מקבל אותם):

| שדה | הערות |
|---|---|
| `ARGB_COLOR` | נגזר מתוך: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` כאשר `info` מכיל לפחות שדה פילמנט אחד מלבד `CARD_UID` |
| `CARD_EVENT_TIME` | `float`,‏ `self.reactor.monotonic()` במועד האחרון שרשומת הערוץ נכתבה על ידי `filament_detect/set` או באמצעות קריאה ישירה של חומרת M1 או NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | נגזר ממספר שדות `RGB_x` שסופקו (לפחות 1) |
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

## חוזה API של `filament_detect/set` {#api-contract-filament_detectset}

נקודת קצה:

- `POST /printer/filament_detect/set`

מבנה הבקשה:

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

| שדה | חובה | סוג | ערכים מתקבלים |
|---|---|---|---|
| `channel` | כן | `int` | `0..3` |
| `info` | לא | `object` | לפי כללי העדכון בהמשך |
| `clear` | לא | `int` או `bool` | `0` (ברירת מחדל) או `1`. עם `1` וללא שדות פילמנט, מרוקן את החריץ גם ב־`print_task_config` |

תשובה:

- הצלחה: `{"state": "success"}`
- שגיאה: `{"state": "error", "message": "..."}`

### כללי עדכון {#set-semantics}

לנקודת הקצה יש ארבעה מצבים לפי שדות הפילמנט הקיימים ב־`info`. ‏`CARD_UID` אינו תלוי במצב. אפשר לצרף אותו בכל מצב כדי לציין שתג פיזי קיים, גם כשהתג אינו מכיל נתוני פילמנט:

| מצב | תוכן `info` | `OFFICIAL` | אופן העדכון |
|---|---|---|---|
| עדכון מלא | שדה פילמנט אחד או יותר (עם `CARD_UID` או בלעדיו) | `true` | קריאה ל־`_filament_info_update` ושיקוף של `print_task_config` |
| יש תג ללא נתונים | `CARD_UID` בלבד | `false` | השמה ישירה. `print_task_config` נשאר כפי שהוא |
| אין נתוני פילמנט | ריק (`{}`) | `false` | השמה ישירה. שדות הפילמנט חוזרים לברירות המחדל של `FILAMENT_INFO_STRUCT`. ‏`print_task_config` נשאר כפי שהוא |
| לא נקרא תג | חסר | ללא שינוי, או `false` | כל עוד החריץ מכיל `CARD_UID` שאינו אפס, רק `state` עובר למצב המתנה והרשומה נשמרת. אחרת ההתנהגות זהה ל־`info` ריק |

`clear: 1` משנה את שלושת המצבים האחרונים. אם החריץ רשמי ב־`print_task_config`, המערכת קוראת ל־`_filament_info_update` כדי לרוקן אותו גם שם. פילמנט שהמשתמש הגדיר אינו רשמי ולעולם אינו מוסר. עם `clear: 1` וללא `info`, הרשומה מתנקה גם אם יש בה `CARD_UID`.

קורא שמבקש לרוקן חריץ חייב לשלוח `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

קורא שלא מוצא תג משמיט את `info`. כשל קריאה בודד אינו מסיר כרטיס שנקרא בעבר. הרשומה מתנקה בהוצאת הפילמנט, עם `FILAMENT_DT_CLEAR`, או בקריאה שבה `info` או `clear: 1` ריק.

`CARD_UID` ו־`CARD_TYPE` מוסרים לפני החישוב של `has_params`, ולכן הם אף פעם אינם נספרים ב־`OFFICIAL`. ‏`CARD_TYPE` מתמלא אוטומטית בקריאה מהחומרה (`NTAG` דרך `filament_protocol_ndef`,‏ `M1` דרך `filament_protocol`).

בדרך כלל `channel` מזהה את ראש ההדפסה שאליו מיועדים הנתונים. כשמיפוי מחזיקי RFID האופציונלי מופעל לקורא חיצוני, הערך מזהה את המחזיק הפיזי, וממופה לראש ההדפסה שהוגדר לפני עדכון מצב הפילמנט. מצב הקורא החיצוני כברירת מחדל תואם ללקוחות ה־API הקיימים.

## שילוב openrfid {#openrfid-integration}

OpenRFID קורא ל־`filament_detect/set` דרך Moonraker. ‏`[components] openrfid_transport` ב־`extended2.cfg`, או ההגדרה **אמצעי התקשורת של OpenRFID עם Moonraker** ב[הגדרות הקושחה](../firmware_config.md), קובעים את אופן התקשורת:

| ערך | מייצא נתונים | קובצי הגדרות | עם `force_logins` של Moonraker |
|---|---|---|---|
| `socket` (ברירת מחדל) | `moonraker_socket_exporter`,‏ JSON-RPC‏ `printer.filament_detect.set` דרך `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`,‏ `openrfid_u1_{vendor,generic}_socket.cfg` | פועל, השקע אינו דורש התחברות |
| `http` (מצב ישן) | `webhook_exporter`,‏ `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`,‏ `openrfid_u1_{vendor,generic}_http.cfg` | נדחה עם קוד 401 |

שני המצבים שולחים את אותם הנתונים. מקטע ייצוא נתונים ב־`openrfid_user.cfg` שמשנה רק חלק מהמפתחות במקטע שלמעלה צריך להשתמש בשם המקטע של אמצעי התקשורת שנבחר, לדוגמה `[moonraker_socket_exporter success_exporter]`.

מייצאי נתונים:

| מייצא נתונים | אירוע | נתונים | השפעה |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | הגדרה של UID בלבד. שומר את ה־UID של החומרה גם אם אי אפשר לפענח את תוכן התג |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | לא נקרא תג. מסיים את הזיהוי ומשאיר את הכרטיס שכבר נמצא בחריץ |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | עדכון מלא בנתוני הפילמנט של התג |

במצב קריאה לפי בקשה, UID ריק נחשב לניסיון שבו לא זוהתה תגית. כשלא נותרו ניסיונות, OpenRFID שולח את האירוע `TAG_NOT_PRESENT`.

`success_exporter` שולח את `MULTI_MODE`‏ `1` כאשר המעבד מדווח על `color_mode`‏ `gradient`, ואת `0` במקרים האחרים. הטלאי `05-openspool-gradient-color-mode.patch` מוסיף את `color_mode` ואת הקריאה של `color_type` ו־`additional_color_hexes` למעבד OpenSpool של OpenRFID. הטלאי `19-snapmaker-color-mode.patch` מוסיף את `color_mode` למעבד Snapmaker: בתגי Snapmaker M1, ערך `0` של `MULTI_MODE` נותן `segment` וכל ערך אחר נותן `gradient`. המעבדים האחרים מדווחים על `0`.

## קלט בתבנית OpenSpool U1 Extended {#openspool-u1-extended-format-input}

הקושחה הזאת משתמשת בגרסת OpenSpool בשם **OpenSpool U1 Extended Format**.

תוכן מזערי:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

תוכן מורחב:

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

פרופיל המיפוי של OpenSpool U1 Extended:

| שדה OpenSpool | `filament_detect/set.info` | יעד `print_task_config` | כלל |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | העברת המחרוזת כפי שהיא |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | מומלץ להשתמש באותיות רישיות |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | העברת המחרוזת כפי שהיא |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | נרמול ל־`RRGGBB` והמרה למספר שלם. ערוץ השקיפות נוסף בהמשך |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | העברת המספר השלם כפי שהוא ושילוב עם `RGB_1` בתור `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | נשמר ב־`filament_detect` בלבד |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | נשמר ב־`filament_detect` בלבד |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | מאוחדים לטמפרטורת משטח אחת |
| `protocol` | `N/A` | `N/A` | אימות במנתח בלבד |
| `version` | `N/A` | `N/A` | אין שדה בנקודת הקצה |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | ממופה ל־`RGB_2`..`RGB_5`. ‏`COLOR_NUMS` נגזר ממספר הצבעים הכולל |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | המרת ערכי OrcaSlicer לערכי Snapmaker: ‏`0` (מעבר צבע) הופך ל־`1`, ו־`1` או ערך חסר (ברירת מחדל) הופך ל־`0` |
| `diameter` | `N/A` | `N/A` | אין שדה בנקודת הקצה |
| `weight` | `N/A` | `N/A` | אין שדה בנקודת הקצה |

### דוגמה {#example}

תוכן המקור של OpenSpool U1 Extended:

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

קריאה 1 (המרה וכתיבה דרך גשר חיצוני או לקוח חיצוני):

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

תשובה לקריאה 1:

```json
{
  "state": "success"
}
```

קריאה 2 (קריאת `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

תשובה לקריאה 2 (שדות רלוונטיים):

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

קריאה 3 (קריאת `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

תשובה לקריאה 3 (שדות רלוונטיים):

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

שלבי ההמרה בדוגמה:

| מקור | ערך לאחר המרה | שדה יעד |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| ערך נגזר | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| כלל `OFFICIAL` | `info` שאינו ריק | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| זהות משוקפת | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## מקורות {#references}

שכבות שינוי במאגר:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

קוד המקור של Klipper:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
