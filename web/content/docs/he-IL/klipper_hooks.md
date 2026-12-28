---
title: "טריגרים לאירועי הדפסה ב־Klipper"
---

# טריגרים לאירועי הדפסה ב־Klipper {#klipper-print-hooks}

ForgeU1 מתקנת את `fluidd.cfg` כדי להוסיף מערכת טריגרים עבור `PRINT_START`, `PRINT_END` ו־`CANCEL_PRINT`. תכונות ופקודות מאקרו מותאמות יכולות להגיב לאירועי הדפסה בלי לשנות מאקרו של היצרן.

## איך זה עובד {#how-it-works}

בסיום `PRINT_START`, בתוך `PRINT_END` ובתוך `CANCEL_PRINT`, המאקרו המתוקן קורא ל־`RUN_PRINT_HOOKS` (שמסופק על ידי `klippy/extras/print_hooks.py`) כאשר `print_hooks` נטען. כל `gcode_macro` תואם פועל בנפרד. אם טריגר נכשל, הוא רושם שגיאה ביומן ומציג הודעה במסוף, בלי לעצור את הטריגרים הבאים, את `TURN_OFF_HEATERS` או את `CANCEL_PRINT_BASE`.

| אירוע | תחילית הטריגר | מועד הפעלה |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **אחרי** המאקרו המקורי |
| `PRINT_END` | `_PRINT_END_` | **לפני** המאקרו המקורי |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **אחרי** `CANCEL_PRINT_BASE`, `M400` ו־`TURN_OFF_HEATERS` |

`_PRINT_END_` פועל לפני חניית ראש ההדפסה וכיבוי גופי החימום, כדי שטריגרים של ניקוי יוכלו להסתיים לפני הכיבוי. `_CANCEL_PRINT_` פועל אחרי `CANCEL_PRINT_BASE`, `M400` ו־`TURN_OFF_HEATERS`, כך שגופי החימום כבר כבויים כשטריגרים של ביטול פועלים.

אפשר להפעיל או להשבית את התכונה בהגדרות קושחה תחת **התאמות ← טריגרים לאירועי הדפסה ב־Klipper** ‏(`[print_hooks] enabled` בתוך `extended/klipper/01_print_hooks.cfg`).

## רישום טריגר {#registering-a-hook}

צרו `gcode_macro` עם התחילית המתאימה בכל קובץ `.cfg` ש־Klipper טוען. המיקום המומלץ הוא `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

אין צורך לשנות פקודות מאקרו קיימות. הטריגרים מתגלים בזמן הריצה מתוך התצורה הפעילה.

## סדר הפעלת הטריגרים {#hook-ordering}

הטריגרים מתגלים דרך `printer.lookup_objects('gcode_macro')` ומופעלים בסדר אלפביתי לפי שם המאקרו. אם חשוב להפעילם בסדר מסוים, השתמשו בתחילית מספרית בשם המאקרו (למשל `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## העברת פרמטרים {#passing-parameters}

טריגרים אינם מקבלים פרמטרים. אם טריגר זקוק לערכים שתוכנת החיתוך מספקת (כמו טמפרטורת המשטח), קראו אותם מתוך `printer.configfile.settings` או דרך משתנה `gcode_macro` משותף.

## דוגמה לתאורת LED בתא ההדפסה {#example-cavity-led}

הדליקו את תאורת ה־LED בתא בתחילת הדפסה וכבו אותה כשההדפסה מסתיימת או מתבטלת.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
