---
title: "תוספי Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# תוספי Bespok3d {#bespok3d-plugins}

ForgeU1 כולל את `bespok3d-pkg`, מנהל חבילות ברישיון GPL-3.0 שנכתב באופן עצמאי. הוא מאפשר לעיין בתוספי הקהילה התואמים מסוג `.b3` שבקטלוג [Bespok3d](https://github.com/Bespok3d) ולהתקין אותם מתוך ממשק הגדרות הקושחה.

תורמי Bespok3d מתחזקים את תבנית `.b3` ואת האינדקס תחת `AGPL-3.0-or-later`. ‏ForgeU1 אינו כולל קוד מקור של Bespok3d או ארכיוני `.b3`. המדפסת מורידה את החבילות לפי דרישה דרך HTTPS.

## אופן הפעולה ב־ForgeU1 {#how-it-works-on-forgeu1}

פתחו את **עדכונים ותוספים** ב[הגדרות הקושחה](firmware_config.md) ובחרו את האזור **Bespok3d**:

1. לחצו על **רענון קטלוג** כדי להוריד את `index.json` מ־`Bespok3d/main-index`.
2. עיינו בפריטים המסומנים **תואם**, כגון `panda-pwr`, ‏`u1-audio` או `layer-intervalometer`.
3. התקינו, עדכנו, נהלו שירותים (`start`, ‏`stop`, ‏`restart`) או הסירו תוספים ישירות מממשק האינטרנט.

ForgeU1 שומר על `S90lmd` המקורי ומריץ שירותי רקע של תוספים תחת `S99bespok3d-plugins` עם מגבלת זיכרון cgroup של `96M` ופיקוח אופציונלי של `fake-service`.

## מניעת התנגשויות ואימות {#conflict-guards-and-verification}

לפני התקנת ארכיון `.b3` כלשהו, `bespok3d-pkg`:

- דוחה תוספים שכבר מובנים ב־ForgeU1 (לרבות `fluidd`, ‏`mainsail`, ‏`camera-hw-accel`, ‏`remote-screen`, ‏`spoolman`, ‏`tailscale`, ‏`octoeverywhere`, ‏`pushraker`, ‏`moonraker-auth`, ‏`afc-lite`, ‏`panda-breath`, ‏`timelapse`, ‏`u1-base-*` ו־`rfid-*`).
- דוחה הבדלים מסוג `install.instrument`, הצבות ב־`kernel-module` והתנגשויות עם קבצים בנתיבים שאינם בבעלותו.
- דוחה כתובות שאינן HTTPS, ארכיונים גדולים מדי (`> 48 MB`), נתיבים מוחלטים, יציאה מהנתיב באמצעות `..`, קישורים סמליים ב־ZIP וקבצים שאינם רשומים ב־`manifest.json["files"]` (למעט `manifest.json` ו־`manifest.json.sig`).
- בודק את ערך הגיבוב `fingerprint` לזיהוי שינוי בקטלוג (אם קיים) ומאמת כל רשומת `sha256` שמופיעה ב־`manifest.json["files"]`. חתימות GPG נפרדות (`manifest.json.sig`) עדיין אינן מאומתות.

כל קובץ שהותקן וכל מתאר שירות נרשמים ב־`/oem/bespok3d/installed/<name>.json`, כך שהסרת ההתקנה מסירה כראוי את כל הקישורים הסמליים והמתארים שנוספו.

## דרישה לשכבה מודולרית פעילה ובדיקות nginx {#active-modular-layer-requirement-and-nginx-checks}

- **שכבות כיסוי של מערכת קובצי השורש הניתנות לכתיבה:** הצבת קבצים ב־`/etc/nginx/fluidd.d` ‏(`web-location`), ‏`/home/lava/klipper/klippy/extras` ‏(`klipper-extra`) או `/home/lava/moonraker/moonraker/components` ‏(`moonraker-component`) דורשת [שכבת הרחבה מודולרית](modular_updates.md) פעילה כדי ש־`extended-module boot-activate` יעגן את התיקיות האלה עם `overlayfs` שניתן לכתיבה על גבי tmpfs. באתחול מבסיס SquashFS ללא שכבה מודולרית פעילה, התיקיות נשארות לקריאה בלבד ו־`bespok3d-pkg` דוחה את ההתקנה בבדיקה המקדימה של אפשרות הכתיבה.
- **אימות nginx:** ‏`bespok3d-pkg` מאמת את תצורת nginx עם `nginx -t` בהתקנה ובעדכון (ומחזיר למצב הקודם במקרה של שגיאה), ובמהלך `S49zbespok3d-relink` באתחול (יוצר את `/var/log/nginx` ואת `/var/cache/nginx` אם הם חסרים, ומנתק קישורים למקטעי `bespok3d-*` אם האימות נכשל כדי ש־`S50nginx` יוכל לעלות). הוא אינו טוען מחדש אוטומטית מופע פעיל של `nginx` לאחר התקנה או הסרה. טענו מחדש את `S50nginx` או הפעילו מחדש כדי להחיל הוספה או הסרה של נתיבים.

## תצורה {#configuration}

הפעילו או השביתו תמיכה בתוספי Bespok3d דרך **הגדרות ← שילובים ← תוספי Bespok3d ‏(.b3)** או ב־`extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

פקודות שורת פקודה במדפסת:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
