---
title: "גישה מרחוק דרך הענן (ניסיוני)"
---

# גישה מרחוק דרך הענן (ניסיוני) {#cloud-remote-access-experimental}


שלטו במדפסת מרחוק דרך ספקי גישה בענן.

> **הערה**: רכיבי ספקי הענן יורדים לפי הצורך כשהמשתמש מפעיל אותם. לפרטים על ניהול רכיבים חיצוניים, ראו [מבנה שילוב רכיבי צד שלישי](design/third_party.md).

> **אזהרה**: תכונה זו ניסיונית. שירותי ענן צורכים משאבי מעבד וזיכרון נוספים ועלולים לפגוע באיכות ההדפסה או באמינותה בעת הדפסה פעילה. מומלץ לעקוב מקרוב אחר ביצועי המערכת.

## ספקים נתמכים {#supported-providers}

- **none** – גישה דרך הענן מושבתת (ברירת מחדל)
- **octoeverywhere** – גישה מרחוק דרך [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- גישה מרחוק למדפסת מכל מקום
- זיהוי כשלי הדפסה באמצעות AI ושליחת התראות
- שידורי מצלמה וסרטוני הילוך מהיר
- אין צורך בהעברת יציאות או בהגדרת VPN

### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור גישה מרחוק ובחרו OctoEverywhere תחת ספק ענן. הפעולה תוריד ותתקין אוטומטית את התוסף OctoEverywhere ותציג הוראות לקישור החשבון.

### הגדרה ידנית (מתקדם) {#manual-setup-advanced}

**שלב 1:** הורידו את OctoEverywhere (נדרש חיבור לאינטרנט):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**שלב 2:** ערכו את `extended/extended2.cfg` והגדירו את `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**שלב 3:** הפעילו את שירות הענן:
```bash
/etc/init.d/S99cloud restart
```

**שלב 4:** כדי לקשר את החשבון, הורידו את `octoeverywhere.log` מ־Mainsail או מ־Fluidd כדי למצוא את כתובת הקישור לחשבון. פתחו את הכתובת בדפדפן כדי לקשר את המדפסת לחשבון OctoEverywhere.com שלכם.

זקוקים לעזרה? פנו אל [התמיכה של OctoEverywhere עבור Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
