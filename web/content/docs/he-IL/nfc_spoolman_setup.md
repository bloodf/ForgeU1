---
title: "מדריך להגדרת תגי NFC ו־Spoolman"
---

# מדריך להגדרת תגי NFC ו־Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>מאת [ni4223](https://github.com/ni4223)</sub>

הצמידו תג NFC לסליל והמדפסת תזהה אותו מיד כשתטענו אותו. היצרן, החומר והצבע ימולאו אוטומטית, ו־[Spoolman](https://github.com/Donkie/Spoolman) יעקוב אחר כמות הפילמנט שנותרה.

**רוצים שהמדפסת רק תזהה את הסלילים שלכם?** אין צורך ב־Spoolman. בצעו את סעיף 1. בסעיף 3 הגדירו את זיהוי הפילמנט ל־OpenRFID והשאירו את שילוב Spoolman כבוי. אחר כך עברו ישירות ל[סעיף 5](#5-writing-tags-without-spoolman).

## תוכן העניינים {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. הפעלת Spoolman וזיהוי פילמנט](#3-enable-spoolman-and-filament-detection)
- [4. כתיבת תגים באמצעות האפליקציה](#4-writing-tags-with-the-app)
- [5. כתיבת תגים ללא Spoolman](#5-writing-tags-without-spoolman)
- [6. מנהל הפילמנט](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

הורידו את הקושחה מ[דף הגרסאות של ForgeU1](https://github.com/bloodf/ForgeU1/releases). פתחו את **Assets** והורידו את הקובץ עם הסיומת `_upgrade.bin`, שגודלו כ־260 מגה־בתים. אין צורך להוריד את קובצי קוד המקור.

לשילוב OrcaSlicer עם פרופילי RFID ועם Spoolman, ראו [תוספים וכלים משלימים](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***למדריך הזה נדרשת קושחת ForgeU1 (או גרסה v1.6.0 ואילך של פרויקט המקור).***

![קבצים להורדה בגרסת GitHub](screenshots/github-releases.png)

### התקנת הקושחה {#installing-the-firmware}

ראו את [מדריך ההתקנה](install.md).

כשאתם ליד המדפסת, הפעילו את המצב המתקדם. הוא כבוי כברירת מחדל ותצטרכו אותו כדי לגשת לדף ההגדרות בהמשך. במסך המגע עברו אל **Settings** ופתחו את **Maintenance**:

![הגדרות עם סימון של Maintenance](screenshots/advanced-mode-1-maintenance.png)

לאחר מכן בחרו **Advanced Mode**, הפעילו אותו ואתחלו את המדפסת:

![תחזוקה עם סימון של Advanced Mode](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

דלגו על סעיף זה אם אתם רק רוצים שהמדפסת תזהה את הסלילים. ראו את ההערה בתחילת המדריך.

Spoolman הוא מסד נתונים לפילמנט שלכם. הוא אינו חלק מהקושחה ואתם מפעילים אותו בעצמכם. אני משתמש ב־Raspberry Pi, אבל יתאימו גם NAS, מחשב נייד ישן, מחשב זעיר או מחשב שולחני. המכשיר צריך להיות פעיל בזמן ההדפסה כדי שהמדפסת תוכל לחפש בו סלילים.

לפני שממשיכים, הגדירו אותו לפי [מדריך ההתקנה של Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). בסיום יהיה זמין דף אינטרנט ב־`http://<server-ip>:7912`. חזרו לכאן אחרי שתוודאו שהדף נפתח.

המדפסת מתקשרת עם Spoolman דרך הרשת. ודאו שהוא נגיש מהמדפסת, בנוסף למחשב שלכם. תנו גם למכשיר הזה כתובת IP קבועה או הקצו לו כתובת קבועה בנתב. אם הכתובת משתנה, המדפסת מפסיקה למצוא סלילים בלי להציג התראה.

## 3. הפעלת Spoolman וזיהוי פילמנט {#3-enable-spoolman-and-filament-detection}

פתחו את `http://<printer-ip>/firmware-config/` בדפדפן. כתובת ה־IP של המדפסת מופיעה בהגדרות הרשת במסך המגע, ונראית למשל כך: `192.168.1.50`. אם הדף אינו נטען, המצב המתקדם עדיין כבוי. חזרו לסעיף 1.

![איתור כתובת ה־IP של המדפסת](screenshots/printer-ip.png)

בהגדרות קושחה עברו אל **הגדרות ← שילובים**.

![הגדרות בממשק הקושחה](screenshots/snapmaker-components.png)

**זיהוי פילמנט.** הגדירו ל־**OpenRFID**. הוא קורא יותר פורמטים של תגים מקורא היצרן, כולל תגי יצרן של Bambu, ‏Elegoo, ‏Creality ואחרים. לפרטים, ראו [פורמט RFID ומבנה הקורא](design/rfid.md).

**AFC Lite דרך Fluidd/Mainsail.** הגדירו ל־**מופעל**. האפשרות מציגה את ארבעת ערוצי ההזנה ב־Fluidd או ב־Mainsail ואת הסליל הטעון בכל ערוץ. ראו [AFC-Lite](afc-lite.md).

**שילוב Spoolman.** הגדירו ל־**מופעל** והזינו את הכתובת מסעיף 2, כולל `http://` ומספר היציאה:

```
http://192.168.1.100:7912
```

המדפסת בודקת שהיא יכולה להגיע ל־Spoolman לפני השמירה. אם מופיעה שגיאה, הכתובת שגויה או ש־Spoolman אינו פעיל. לאחר שמירה מוצלחת Klipper ו־Moonraker מופעלים מחדש אוטומטית וחוזרים לפעול תוך כמה שניות. אין צורך לאתחל את המדפסת.

## 4. כתיבת תגים באמצעות האפליקציה {#4-writing-tags-with-the-app}

רכשו תגי **NTAG215** או **NTAG216**.

***על סליל SnapSpeed שסופק עם U1 כבר יש תג Snapmaker. אפשר לבדוק באמצעותו את תהליך הקריאה והמיפוי לפני שיגיעו התגים שהזמנתם.***

השלבים הבאים משתמשים באפליקציה שלי, [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

אפליקציות נוספות של הקהילה עושות עבודה דומה ומופיעות ב[דף אפליקציות הקהילה](spoolman.md#apps).

### חיבור האפליקציה ל־Spoolman {#point-the-app-at-spoolman}

פתחו את **Settings**, הדביקו את הכתובת של Spoolman ולחצו על **Save**.

### תיוג סליל חדש {#tag-a-new-spool}

1. מלאו **יצרן**, **חומר** ו**צבע**.
2. הצמידו תג ריק לטלפון.

הסליל נוצר ב־Spoolman והתג נכתב באותה פעולה.

### תיוג סליל שכבר נמצא ב־Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. פתחו את בורר הסלילים והקלידו בתיבת החיפוש. אפשר לחפש לפי חומר, יצרן
   או צבע.
2. בחרו בסליל ואז הצמידו את התג לטלפון.

| הגדרות | סליל חדש | חיפוש |
|---|---|---|
| ![הגדרות SpoolPainter עם הכתובת של Spoolman](screenshots/spoolpainter-settings.png) | ![המסך הראשי של SpoolPainter](screenshots/spoolpainter-main.png) | ![חיפוש בבורר הסלילים](screenshots/spoolpainter-search.png) |

### הצמדת תג לכל צד של הסליל {#put-a-tag-on-each-side}

הקורא נמצא בתוך גוף המדפסת, ולכן רק תג שפונה אליו ייקרא. אחרי הכתיבה הראשונה האפליקציה מציעה לשייך תג נוסף.

*אפשר להשתמש שוב בתגים בלי לבטל שיוך מראש. אם התג כבר שייך לסליל אחר, האפליקציה תבקש אישור בעת הכתיבה ותעביר אותו לסליל החדש.*

### תגי יצרן {#vendor-tags}

האפליקציה קוראת תגי Bambu, ‏Snapmaker, ‏QIDI, ‏Anycubic, ‏Elegoo ו־Creality וממלאת מהם את הטופס. השיוך נעשה לפי UID והאפליקציה אינה כותבת לשבב.

עבור Bambu ו־Creality נדרשת תחילה הגדרה חד־פעמית לכל יצרן תחת **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="טופס המציג את הנתונים שנקראו מתג היצרן">

## 5. כתיבת תגים ללא Spoolman {#5-writing-tags-without-spoolman}

המדפסת יכולה לזהות סלילים גם בלי Spoolman. השאירו את כתובת Spoolman ריקה ב־**Settings**. בוררי הסליל והפילמנט ייעלמו ורק שדות הפילמנט יישארו.

מלאו את השדות, לחצו על **Write to NFC** והצמידו תג לטלפון. המדפסת תקרא את פרטי הפילמנט ישירות מהתג. המלאי והמעקב אחר המשקל שנותר זמינים דרך Spoolman בלבד.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter ללא הגדרה של Spoolman">

## 6. מנהל הפילמנט {#6-filament-manager}

פתחו את `http://<printer-ip>/filament/` כדי לראות מה זוהה כטעון במדפסת. לכל מזין מוצג כרטיס עם היצרן, החומר והצבע שנקלטו, וסימון שמראה אם הפרטים הגיעו מהתג עצמו, מ־Spoolman או מהזנה ידנית.

![מנהל הפילמנט](screenshots/filament-manager.png)

**קריאת תגי סלילים** קוראת שוב את כל ארבעת הערוצים. השתמשו בה אחרי החלפת סליל כדי לוודא שהתג נקלט. אם Spoolman מחובר, בכל כרטיס מופיע גם הכפתור **⊕ סליל** לבחירה ידנית.
