---
title: "ערוצי שדרוג קושחה"
---

# ערוצי שדרוג קושחה {#firmware-upgrade-channels}

ForgeU1 מתעדכן ישירות מ־GitHub Releases של [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) דרך הגדרות הקושחה וחוסם בדיקות עדכון אלחוטי של Snapmaker ושל `paxx12` במעלה הזרם.

## עדכונים דרך GitHub Releases של ForgeU1 {#forgeu1-github-releases-updates}

כל גרסה של `bloodf/ForgeU1` (בנייה מקומית, בקשת משיכה, גרסה מתגלגלת וגרסת שחרור) כוללת את `https://github.com/bloodf/ForgeU1` ב־`/etc/FIRMWARE_SOURCE_URL`, משמיטה את `/etc/FIRMWARE_UPGRADE_URL` ודוחה כתובות של אתרי מראה של `paxx12` במעלה הזרם בזמן הבנייה (`01_store_version.sh`) ובזמן האתחול (`10-firmware-imposter.sh`). מדפסות קיימות שנצרבו עם כתובת המקור הישנה `bloodf/SnapmakerU1-Extended-Firmware` עדיין יכולות להוריד קובצי גרסה שאומתו מ־`bloodf/ForgeU1`.

הגדירו את הערוץ תחת **שילובים ← ערוץ שדרוג הקושחה** בהגדרות הקושחה. ההגדרה נשמרת ב־`extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (ברירת מחדל) – בודק את `rolling` כאשר `/etc/FULLVERSION` מכיל `-develop-`, ואת `stable` בגרסאות שחרור.
- **stable** – שולח שאילתה אל `https://api.github.com/repos/<owner>/<repo>/releases/latest` כדי למצוא את הבנייה העדכנית ביותר שאינה גרסה מקדימה.
- **testing** – שולח שאילתה אל `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` ובוחר את הגרסה החדשה ביותר שאינה טיוטה ואינה `rolling`.
- **rolling** – שולח שאילתה אל `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` כדי לקבל את הבנייה המתגלגלת `develop`.
- **none** – משבית בדיקות עדכון של ForgeU1 ומסתיר את **בדיקה אם יש שדרוג קושחה**.

מנגנון העדכון מופעל מהגדרות הקושחה (`fork-firmware-upgrade.py`), משתמש ב־`/usr/local/bin/curl` (כאשר מותקן) עם `--proto =https --proto-redir =https` ואינו דורש Snapmaker Cloud או הפעלה מחדש בשינוי ערוץ:

1. **בדיקה אם יש שדרוג קושחה** קוראת את `/etc/FIRMWARE_SOURCE_URL`, ‏`/etc/BUILD_PROFILE` ‏(`extended`, ‏`extended-afc` או `extended-multiace`) ואת `/etc/FULLVERSION`, מאתרת את קובץ `U1_<profile>_*_upgrade.bin` של הפרופיל הנוכחי, מוודאת שכתובת ההורדה תואמת לקידומת המותרת `bloodf/ForgeU1` (או לקידומת מאגר GitHub שהוגדרה במכשיר), מחלצת את הגודל בבתים ואת ערך SHA256 מטבלת `## Checksums` בהערות הגרסה, משווה את גרסת השחרור ל־`/etc/FULLVERSION` וכותבת את `/run/fork-upgrade/pending.json` (בתיקייה עם הרשאות `0700`) כאשר יש עדכון זמין.
2. **התקנת שדרוג קושחה** מופיעה כאשר `/run/fork-upgrade/pending.json` קיים, מוודאת ש־`pending.json` תואם ל־`/etc/BUILD_PROFILE` ולקידומת המאגר המותרת `releases/download/` ב־`github.com`, מורידה את קובץ `.bin` התואם דרך HTTPS בלבד, מאמתת את הגודל המדויק בבתים ואת ערך SHA256 מול המטא־נתונים שנבדקו עבור הגרסה (מוחקת את הקובץ הזמני ומפסיקה את הפעולה בכל מקרה של אי־התאמה) ומריצה את `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

הגדרות הקושחה וממשק ה־API לעדכון של מסך המגע מציגים את הפסקאות ואת פריטי הרשימה שבסעיף `## Notice` לפני רשימת השינויים בגרסה. יש לקרוא את האזהרות האלה לפני התקנת תמונת בסיס או שכבה מודולרית.

בגרסאות שעדיין כוללות את הפעולה הישנה **התקנת שדרוג קושחה**, המדפסת בודקת את כתובת ההורדה שנשמרה לפני הפעלת `curl`. היא מקבלת רק קובצי גרסה הזמינים דרך HTTPS במאגר GitHub שמצוין בקובץ `/etc/FIRMWARE_SOURCE_URL`. אם הקובץ חסר, מאגר ברירת המחדל הוא `bloodf/ForgeU1`.

גם `firmware-upgrade-install` וגם `fork-firmware-upgrade-install` מגדירים את `block_while_printing: true` כדי שממשק הגדרות הקושחה ידחה התחלת שדרוג בזמן הדפסה פעילה.

למימוש ראו [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware).

לעדכונים קטנים יותר בגודל כ־8–15 MB ללא צריבה מחדש של תמונת `.bin` המלאה, ראו [עדכוני קושחה מודולריים נפרדים](modular_updates.md).

## קושחת המיקרו־בקרים {#mcu-firmware}

הקושחה המקורית צורבת את המיקרו־בקר הראשי ואת כל המיקרו־בקרים של ראשי ההדפסה בכל שדרוג. כאשר **שילובים ← דילוג על צריבת מיקרו־בקרים עדכניים** מופעל (`[components] skip_current_mcu_flash: true` ב־`extended/extended2.cfg`), ‏`systemUpgrade.sh` קורא תחילה את הגרסה שפועלת בכל מיקרו־בקר ומדלג על אלו שכבר מריצים את הגרסה שבקובץ השדרוג. כך שדרוגים בין בניות המבוססות על אותה גרסת מקור מהירים יותר, ומיקרו־בקרים שגרסתם שונה או אינה ניתנת לקריאה עדיין נצרבים.

כברירת מחדל (`skip_current_mcu_flash: false`), ‏`systemUpgrade.sh` צורב את כל המיקרו־בקרים כמו הקושחה המקורית.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

הקושחה שמותקנת לפני השדרוג מבצעת אותו, ולכן הפעלת האפשרות תיכנס לתוקף החל משדרוג הקושחה הבא.

למימוש ראו [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu).

## נקודת קצה לעדכון אלחוטי של ממשק מסך המגע {#touchscreen-gui-ota-endpoint}

כאשר המשתמש מחובר ל־Snapmaker Cloud, הקושחה המקורית בודקת מדי פעם ב־`https://id.snapmaker.com/api/device/firmware/latest` אם יש גרסה חדשה יותר.

ForgeU1 מפנה בדיקות עדכון של `unisrv` דרך `libfirmware-imposter.so` ‏(`10-firmware-imposter.sh`) אל `https://forgeu1.vercel.app/api/device/firmware/latest` (אלא אם `[components] fork_upgrade` הוא `none`), ושולח רק פרמטרים של הבנייה שאינם אישיים: `channel`, ‏`version`, ‏`fullversion` (בסיס `/etc/FULLVERSION`), ‏`build_version` ו־`build_profile`. ‏`libfirmware-imposter.so` מסיר את הכותרת `Authorization` גם מהבקשה המשוכתבת `/latest` וגם מבקשות המשך לאותו מקור (כגון `/api/device/firmware/upgrade_desc` ו־`/api/device/firmware/current`).

ForgeU1 משמיט את `/etc/FIRMWARE_UPGRADE_URL`, מסתיר את `components.upgrade` הישן בממשק הגדרות הקושחה ודוחה כתובות של אתרי מראה `paxx12` / `snapmakeru1-extended-firmware.pages.dev` הן בזמן הבנייה והן בזמן האתחול.
