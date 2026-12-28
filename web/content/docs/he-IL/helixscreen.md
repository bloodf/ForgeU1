---
title: "‏HelixScreen למסך המגע (ניסיוני)"
---

# ‏HelixScreen למסך המגע (ניסיוני) {#helixscreen-touchscreen-gui-experimental}

החליפו את ממשק מסך המגע המקורי של Snapmaker ב־[HelixScreen](https://github.com/prestonbrown/helixscreen), ממשק צד שלישי למסכי מגע עם Klipper.

> **הערה**: ‏HelixScreen יורד לפי הצורך כאשר המשתמש בוחר בו. ראו
> [מבנה שילוב רכיבי צד שלישי](design/third_party.md) לפרטים על אופן
> הניהול של רכיבים חיצוניים.

> **אזהרה**: התכונה ניסיונית ומחליפה את ממשק היצרן כולו.
> תכונות מסך Snapmaker שלא קיימות ב־HelixScreen אינן זמינות
> כל עוד הוא נבחר. אפשר לחזור לממשק היצרן באמצעות שינוי הגדרה אחת.

## אפשרויות {#options}

- **snapmaker** – ממשק מסך המגע המקורי של Snapmaker (ברירת מחדל)
- **helixscreen** – HelixScreen

## שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור רכיבי Snapmaker ובחרו HelixScreen תחת ממשק מסך המגע. הפעולה מורידה ומתקינה את HelixScreen (כ־46 מגה־בתים ב־`/oem/apps/helixscreen`) ואז מאתחלת את המדפסת להחלת השינוי. ממשק התצוגה מוחלף רק בזמן ש־`lmd` עולה.

בחירה חוזרת ב־Snapmaker מסירה את `/oem/apps/helixscreen` ומאתחלת את המדפסת. מעבר נוסף ל־HelixScreen יוריד אותו מחדש.

## הגדרה ידנית (מתקדם) {#manual-setup-advanced}

נדרשת [גישת SSH](ssh_access.md) למדפסת.

**שלב 1:** הורידו את HelixScreen (נדרש חיבור לאינטרנט):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**שלב 2:** ערכו את `extended/extended2.cfg` והגדירו את `gui`:

```ini
[components]
gui: helixscreen
```

**שלב 3:** אתחלו.

## אופן הפעולה {#how-it-works}

ממשק היצרן הוא `/usr/bin/gui`, ו־`/usr/bin/lmd` מפעיל אותו כתהליך בן ומפקח עליו לפי נתיב שמובנה בקובץ הבינארי. אין סקריפט אתחול או משגר שאפשר להפנות לנתיב אחר. לכן הטריגר `/etc/hooks/lmd.d/30-helixscreen.sh` מעגן את קובץ ההפעלה `helix-screen` מעל `/usr/bin/gui` באמצעות bind mount לפני ש־`lmd` עולה. כך `lmd` מפעיל את HelixScreen באמצעות exec ומפקח עליו כפי שהיה עושה עם ממשק היצרן. קובץ ההפעלה המקורי אינו מופעל, ולכן אינו תופס את השליטה הראשית ב־DRM והעברת התצוגה מתבצעת ללא הפרעה.

ה־bind mount מתבצע בכל הפעלה של `lmd` ונשמר רק בזיכרון. בחירה ב־`snapmaker` או אתחול בלי ההגדרה מחזירים את התנהגות היצרן בלי צורך לבטל שינויים בדיסק.

[מסך מרוחק](remote_screen.md) ממשיך לפעול. ‏HelixScreen מרנדר באמצעות DRM ואינו כותב למאגר התצוגה שממנו `fb-http` מצלם. לכן הוא מקבל הוראה לשקף כל פריים שמרונדר אל `/dev/fb0`.

## הגדרות {#settings}

‏HelixScreen כותב את ההגדרות, ערכות הנושא ושיוכי הסלילים אל `printer_data/config/extended/helixscreen/` כדי שיישמרו גם לאחר אתחול ושדרוג קושחה. כברירת מחדל הוא היה שומר אותם בתיקיית ההתקנה שלו, שמוחלפת בכל הורדה של גרסה חדשה.

‏`extended-recover` מעביר את התיקייה הצידה, ו־`full-recover` מסיר אותה יחד עם שאר התצורה המורחבת. ראו [שמירת נתונים](data_persistence.md).

## זיהוי פגמי הדפסה באמצעות AI {#ai-defect-detection}

זיהוי פגמי ההדפסה המובנה (`defect_detection.py` ושירות המצלמה `lmd`) נשאר פעיל כאשר `gui: helixscreen` נבחר. מכיוון ש־HelixScreen אינו מציג את תפריט ה־AI של קושחת היצרן, הפעילו או השביתו את הזיהוי הכללי, זיהוי הספגטי, בדיקות משטח ההדפסה וזיהוי גושי פילמנט סביב הדיזה בהגדרות קושחה (**זיהוי פגמי הדפסה באמצעות AI**) או דרך `/server/ai_detection/status` ו־`/server/ai_detection/config` (ראו [ממשקי API וחוזים של U1 המורחבת](u1_apis.md)).

## מגבלות ידועות {#known-limitations}

- **אסור להגדיר את המצלמה למושבתת.** במקרה זה `lmd` אינו מופעל כלל,
  והוא זה שמפעיל את ממשק התצוגה. הדבר חל גם על ממשק היצרן.
