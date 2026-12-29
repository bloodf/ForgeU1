---
title: "עדכוני קושחה מודולריים נפרדים"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# עדכוני קושחה מודולריים נפרדים {#split-modular-firmware-updates}

ForgeU1 מחלק את העדכונים לשלוש שכבות. אחרי צריבת `.bin` הבסיס, אפשר לעדכן בנפרד את תכונות ההרחבה ואת היישומים הכלולים מתוך [גרסאות ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## שכבות {#layers}

| שכבה | קובץ גרסה | גודל טיפוסי | מתי מתעדכנת |
|---|---|---|---|
| בסיס `.bin` | `U1_<profile>_<version>_upgrade.bin` | כ־260 MB | שדרוגי מערכת ההפעלה המקורית של Snapmaker, עדכוני ליבה ומודולים, צריבת מיקרו־בקרים או שינויים בסקריפטים לאתחול מוקדם ולשחזור |
| שכבת הרחבה | `U1_layer_<profile>_<version>.tar.gz` | כ־8–15 MB | ממשק ושרת הגדרות הקושחה, SpoolLink, מנהל הפילמנט, תצורות OpenRFID, ‏Fluidd ו־Mainsail, מקטעי nginx, פעולות מחזור חיים וקובצי Python מתוקנים של Klipper ו־Moonraker |
| יישומים עצמאיים | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB לכל יישום | `helixscreen`, ‏`octoeverywhere`, ‏`tailscale`, ‏`multiace`, ‏`syncthing` (`v2.2.0`) |

קובץ המניפסט מעדכן רק יישומים שמוגדרים בקושחת הבסיס המותקנת. [Syncthing](syncthing.md) דורש ForgeU1 Base בגרסה `v1.1.0` ומעלה, ו־MultiACE דורש את הפרופיל `extended-multiace`.

רכיבי ליבת האתחול, SSH ‏(`S50dropbear`), ‏`S49extended-config`, ‏`S49modular-layer`, ‏`extended-module`, ‏`fake-service`, ‏`limits-helper.sh` וסקריפטי השחזור נשארים תמיד בתמונת הבסיס SquashFS לקריאה בלבד. שכבה מודולרית אינה יכולה לדרוס אותם.

## אופן הפעולה {#how-it-works}

1. בהגדרות הקושחה (**סקירה כללית** או **עדכונים וגיבוי**), לחצו על **בדיקה אם יש עדכון מודולרי** (משתמש ב־`[components] fork_upgrade`, ברירת המחדל `auto`).
   - אם הגרסה כוללת את `U1_apps_manifest_<version>.json`, ‏`extended-module` מאמת את קידומת כתובת המאגר, את הגודל בבתים ואת ערך SHA256 שלו, בודק את שם מארח ה־HTTPS של כל רשומה מול הגדרת חבילת הבסיס וכותב ל־`/oem/modules/extended-pkg/<name>.override` דריסות של נתונים בלבד.
   - אם הגרסה כוללת את `U1_layer_<profile>_<version>.tar.gz` שתואם ל־`/etc/BUILD_PROFILE` ולגרסה חדשה יותר, `extended-module` כותב את `/run/modular-upgrade/pending-layer.json`.
2. לחצו על **התקנת שכבת ההרחבה המודולרית** כדי להוריד אותה, לאמת את הגודל ואת SHA256, לחלץ בבטחה אל `/oem/modules/extended/layer-<version>`, לאמת את `manifest.json` ‏(`profile` ו־`base_version`), לעדכן אטומית את הקישורים הסמליים `active`/`previous` ולהפעיל מחדש.
3. באתחול, `S49modular-layer` מריץ את `extended-module boot-activate` אחרי `S49extended-config` ולפני `S49nginx_conf`, ‏`S50dropbear`, ‏`S60klipper`, ‏`S61moonraker` ו־`S90lmd`.
   - עיגוני bind לקריאה בלבד מחליפים את `bind_dirs` ואת `bind_files`, מלבד `etc/nginx/fluidd.d`, שמנסה תחילה את `overlayfs` עם אפשרות כתיבה על גבי tmpfs (כדי ש־`bespok3d-pkg` יוכל להציב קישורים סמליים `web-location`) וחוזר לעיגון bind לקריאה בלבד אם `overlayfs` אינו זמין.
   - `overlay_dirs` ‏(`klippy`, ‏`moonraker`, ‏`origin_printer_data/config`) מנסים תחילה `overlayfs` עם אפשרות כתיבה על גבי tmpfs, אחר כך `overlayfs` לקריאה בלבד, ואם `overlayfs` אינו זמין, חוזרים לעיגוני bind לקריאה בלבד לכל קובץ בנפרד.
4. `S99modular-confirm` מבצע בדיקות ברקע (30 ניסיונות במרווחים של 3 שניות, כ־90 שניות בסך הכול) ומריץ את `extended-module confirm-boot` לאחר ש־Moonraker עונה ב־HTTP ‏`200` או `401` ב־`http://127.0.0.1:7125/server/info`, שממשק הגדרות הקושחה עונה ב־HTTP ‏`200` ב־`http://127.0.0.1:9091/api/enabled` (כאשר `[web] firmware_config` הוא `true` ו־`/oem/printer_data/.fluidd` קיים), וש־Klipper ‏(`klippy.py`) פועל. הוא אינו דורש ש־Klipper יהיה במצב `ready` ואינו בודק את `S50nginx` או `S90lmd`. אם שירות אחר נכשל והבדיקות האלה עוברות, השתמשו ידנית ב־**חזרה לשכבה המודולרית הקודמת** או ב־`extended-module rollback`.

## בטיחות ושחזור {#safety-and-recovery}

- **נעילה לגרסת הבסיס:** שכבות מחייבות התאמה מדויקת של `/etc/BASE_VERSION`. אם תצרבו `.bin` מלא חדש יותר עם גרסת בסיס אחרת, `boot-activate` ישבית את השכבה הישנה ויבצע אתחול נקי מתמונת הבסיס.
- **הגנה מפני לולאת אתחול:** אם שני אתחולים רצופים אינם מגיעים ל־`confirm-boot`, ‏`S49modular-layer` מחזיר אוטומטית את `active` ל־`previous` (או משבית את השכבה ומאתחל מתמונת הבסיס כאשר אין `previous`).
- **חזרה ידנית לגרסה קודמת:** לחצו על **חזרה לשכבה המודולרית הקודמת** בהגדרות הקושחה, או הריצו את `extended-module rollback` דרך SSH.
- **שחזור באמצעות USB:** ‏`extended-recover.txt` מנקה את `active`, ‏`.boot-pending` ו־`/oem/modules/extended-pkg/*.override`. ‏`full-recover.txt` מסיר את `/oem/modules` לחלוטין.
- **אבטחת דריסות תצורה:** ‏`extended-pkg` לעולם אינו מחיל את `source` על קובצי `.override`. הוא מפענח רק את `PKG_VERSION`, ‏`PKG_URL` ‏(`https://`), ‏`PKG_SHA256` (64 ספרות הקסדצימליות) ו־`PKG_STRIP_COMPONENTS` ‏(`0` או `1`).

## בניית קובצי גרסה מודולריים מקומית {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## השבתת עדכונים מודולריים {#disabling-modular-updates}

הגדירו את **שילובים ← עדכונים מודולריים (שכבה ויישומים)** ל־**מושבת** (`[components] modular_updates: false` ב־`extended2.cfg`).
