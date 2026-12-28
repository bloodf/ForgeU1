---
title: "מימוש התאימות החלקי של AFC-Lite"
---

# מימוש התאימות החלקי של AFC-Lite {#afc-lite-stub-implementation}

**ניסיוני**: התכונה ניסיונית ועשויה להימחק בכל עת ללא הודעה.

## סקירה כללית {#overview}

שכבת תאימות דקה שמדמה את [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) כדי להציג את לוחות AFC ב־Fluidd וב־Mainsail. היא מספקת דיווח מצב בלבד ואינה שולטת בחומרת AFC בפועל.

## מטרת השכבה {#why-this-exists}

לאפשר ניהול של מזיני U1 דרך ממשק `Fluidd/Mainsail`.

## מה השילוב מספק {#what-it-provides}

**שילוב דיווח מצב:**

- נקודות קצה לדיווח מצב תואמות AFC עבור ממשקי Fluidd ו־Mainsail
- ממפה את ארבעת המזינים של U1 לערוצי AFC ‏(E0 עד E3)
- מציגה נתוני פילמנט מ־`print_task_config`
- חלון התחלת הדפסה של Fluidd עם בחירת ערוץ לכל כלי (Moonraker מדווח
  נתוני `filament_weights` ו־`filament_colors`. סרקו מחדש את המטא־נתונים של קבצים שהועלו לפני העדכון)

**פקודות מאקרו:**

- `CHANGE_TOOL` – עוטפת את `AUTO_FEEDING`
- `LANE_UNLOAD` – עוטפת את `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` – עוטפת את `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` – עוטפת את `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` – עוטפת את `SET_PRINT_EXTRUDER_MAP`

## מגבלות {#limitations}

**ללא תמיכה:**

- שילוב Spoolman (מתוכנן לגרסה עתידית)
- מעקב פילמנט ומסדי נתונים
- הגדרת ערוץ למקרה שהפילמנט נגמר
- מיפוי מזין אחד לכמה כלים לוגיים
- חומרת AFC (רכזות, מאגרים והתקנים פיזיים)

**מגבלות טכניות:**

- אף אחת מההגדרות בקובץ AFC.cfg אינה חלה על AFC-Lite
- שינוי פרטי הפילמנט שנטען באמצעות RFID (צבע, חומר וכדומה) דרך AFC אינו נתמך ומחזיר שגיאה
- שינוי המשקל אינו נתמך. המשקל קבוע על 1000 גרם
- שינוי הערוץ למקרה שהפילמנט נגמר אינו נתמך
- כל פעולות הפילמנט משתמשות ב־`AUTO_FEEDING` המובנה ב־U1
- דיווח מצב בלבד, ללא שליטה ממשית ב־AFC

## הפעלה והשבתה {#enablingdisabling}

> **אי אפשר להפעיל את AFC Lite ואת AFC-Klipper-Add-On המלא
> בו־זמנית.** הפעלת התוסף המלא משביתה תחילה את AFC Lite.
> אם התוסף המלא פעיל, הפעלת AFC Lite נדחית.
> השביתו תחילה את התוסף המלא.

הפעילו בהגדרות ב־Fluidd או ב־Mainsail, תחת **שילובים ← AFC Lite דרך Fluidd/Mainsail**, או ידנית:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

להשבתה:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## דוגמאות {#examples}

**סנכרון עם Snapmaker Orca:**

![סנכרון AFC עם Snapmaker Orca](images/afc_snpamaker_orca.gif)

**שינוי מיפוי כלים:**

![שינוי מיפוי כלי AFC](images/afc_tools.gif)

## ראו גם {#see-also}

- [שילוב Spoolman](spoolman.md) – חיפוש סלילים אוטומטי, שיוך לפי UID של כרטיס ומעקב אחר הסליל הפעיל באמצעות רכיב SpoolLink
