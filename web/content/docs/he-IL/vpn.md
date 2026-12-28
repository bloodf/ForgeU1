---
title: "גישה מרחוק דרך VPN (ניסיוני)"
---

# גישה מרחוק דרך VPN (ניסיוני) {#vpn-remote-access-experimental}

שלטו במדפסת מרחוק באמצעות ספק VPN.

> **הערה**: רכיבי ספקי VPN יורדים לפי הצורך כשהמשתמש מפעיל אותם. לפרטים על ניהול רכיבים חיצוניים, ראו [מבנה שילוב רכיבי צד שלישי](design/third_party.md).

> **אזהרה**: תכונה זו ניסיונית. שירותי VPN צורכים משאבי מעבד וזיכרון נוספים ועלולים לפגוע באיכות ההדפסה או באמינותה בעת הדפסה פעילה. מומלץ להשבית את ה־VPN בזמן הדפסה או לעקוב מקרוב אחר ביצועי המערכת.

## ספקים נתמכים {#supported-providers}

- **none** – ‏VPN מושבת (ברירת מחדל)
- **tailscale** – גישה למדפסת ב[רשת Tailnet](https://tailscale.com) שלכם

## Tailscale {#tailscale}

- גישה מלאה למדפסת מכל מקום
- אין צורך בהעברת יציאות

### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור גישה מרחוק ובחרו Tailscale תחת ספק VPN. הפעולה תוריד ותתקין אוטומטית את Tailscale.

### הגדרה ידנית (מתקדם) {#manual-setup-advanced}

הגדרת Tailscale דורשת [גישת SSH](ssh_access.md) למדפסת.

**שלב 1:** הורידו את Tailscale (נדרש חיבור לאינטרנט):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**שלב 2:** ערכו את `extended/extended2.cfg` והגדירו את `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**שלב 3:** הפעילו את שירות ה־VPN:
```bash
/etc/init.d/S99vpn restart
```

**שלב 4:** התחברו ל־Tailnet שלכם באמצעות [הפקודה tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

הערה: אפשר להשתמש ב־`tailscale up --ssh` כדי להפעיל את [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh), שמאמת את החיבור דרך Tailscale בלי סיסמאות ומפתחות SSH נפרדים.

### אפשרות להפעלת תעודות SSL {#optional-enable-ssl-certificates}

‏Tailscale יכולה ליצור תעודות SSL של Let's Encrypt למדפסת באמצעות [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

גלשו בחיבור מאובטח ל־`https://lava.${YOUR_TAILNET}.ts.net/`

הערה: בטעינה הראשונה יצירת התעודה נמשכת כדקה.

הערה: משתמשים מתקדמים יכולים להפעיל את [Funnel](https://tailscale.com/kb/1223/funnel) כדי לחשוף את Fluidd או Mainsail לאינטרנט הציבורי. לשמירה על האבטחה, עשו זאת רק אם אתם מבינים היטב את משמעות ההגדרה.
