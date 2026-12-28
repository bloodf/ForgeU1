---
title: "גישה מרחוק למסך"
---

# גישה מרחוק למסך {#remote-screen-access}


צפו במסך המגע של המדפסת ושלטו בו מרחוק מכל דפדפן.

## תכונות {#features}

- שיקוף מלא של המסך עם תמיכה בשליטת מגע
- פועל בדפדפנים במחשב, בטאבלט ובטלפון
- משתמש באימות של Fluidd או Mainsail
- תמיכה באפליקציית אינטרנט מתקדמת (PWA)

## גישה {#access}

לאחר ההפעלה: ‏`http://<printer-ip>/screen/`

## הפעלת המסך המרוחק {#enabling-remote-screen}

המסך המרוחק מושבת כברירת מחדל.

### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור ממשק האינטרנט והפעילו גישה מרחוק למסך.

### הגדרה ידנית (מתקדם) {#manual-setup-advanced}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg` והגדירו את remote_screen ל־true:
```ini
[web]
remote_screen: true
```

**שלב 2:** ערכו את `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` והגדירו את enabled ל־true:
```ini
[webcam gui]
enabled: true
```

**שלב 3:** אתחלו את המדפסת כדי להחיל את השינויים.

**עריכה דרך Fluidd או Mainsail:**
1. הפעילו את **Advanced Mode** בהגדרות המדפסת
2. פתחו את הכרטיסייה Configuration ב־Fluidd או ב־Mainsail
3. ערכו את קובצי התצורה
4. שמרו ואתחלו

**עריכה דרך SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## פתרון תקלות {#troubleshooting}

**אין גישה למסך המרוחק:**
- ודאו שהמסך המרוחק מופעל בשני קובצי התצורה
- אתחלו את המדפסת אחרי ההפעלה
- בדקו שממשקי Fluidd ו־Mainsail פועלים כרגיל

**המסך נראה קפוא:**
- רעננו את הדף בדפדפן
- בדקו אם המסך הפיזי של המדפסת מגיב
- הפעילו מחדש את השירות: הריצו את `ssh lava@<printer-ip>` ואז את `sudo /etc/init.d/S99fb-http restart`

## מצב צפייה בלבד {#view-only-mode}

שנו את **מצב מסך מרוחק** ב[הגדרות קושחה](firmware_config.md) תחת **ממשק אינטרנט** כדי לעבור בין `Control (Touch Enabled)` ל־`View Only (Touch Blocked)`. ההגדרה נשמרת ב־`[web] remote_screen_view_only` בקובץ `extended2.cfg` ושולטת ב־`/run/remote-screen-view-only`:

- `GET /screen/mode` מחזיר `{"view_only":true}` או `{"view_only":false}` (לאחר אימות).
- במצב צפייה בלבד, `/screen/touch` מחזיר `403`, ו־`/screen/snapshot` ו־`/screen/stream` ממשיכים לספק פריימים.

## פרטים טכניים {#technical-details}

המסך המרוחק משתמש בשרת HTTP קל המבוסס על Python ‏(`fb-http.py`), שמצלם תמונות ממאגר התצוגה ומעבד קלט מגע. השרת נגיש דרך nginx. לפרטי המימוש, ראו את [קובץ ה־README של שכבת ההרחבה](../overlays/firmware-extended/61-app-remote-screen/README.md).
