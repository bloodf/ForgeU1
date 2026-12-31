---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![גרסה אחרונה](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![גרסה מקדימה](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) היא קושחה מותאמת, מודולרית ובקוד פתוח למדפסת התלת־ממד Snapmaker U1 בעלת ארבעה ראשי הדפסה. היא מבוססת על `2.2.0.262` המקורי. התיעוד זמין ב־[forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 הוא מזלג של [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) ברישיון `GPL-3.0-or-later`. ‏ForgeU1 הוא פרויקט עצמאי שאינו משויך ל־Snapmaker.

![הגדרות קושחת ForgeU1 בממשק Studio](screenshots/firmware-config.png)

> **אזהרה**: התקנת קושחה מותאמת אינה מבטלת אוטומטית את האחריות למוצר, אך האחריות אינה מכסה נזק שנגרם עקב ההתקנה או השימוש בקושחה המותאמת, או שניתן לייחס להם. השימוש באחריותכם בלבד. לפרטים ראו את [תנאי השימוש של Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> קושחה מותאמת מיועדת למשתמשים בעלי ידע טכני מתאים. ודאו שאתם מבינים את ההשלכות לפני שתמשיכו.

## תחילת העבודה {#getting-started}

### התקנה {#installation}

הורידו את הקושחה מדף [הגרסאות של ForgeU1](https://github.com/bloodf/ForgeU1/releases). קראו את [הערות הגרסה](https://github.com/bloodf/ForgeU1/releases/latest) ופעלו לפי [מדריך ההתקנה](install.md).

פתחו את **עזרה ותיעוד** ב[הגדרות קושחה](firmware_config.md) כדי לקרוא את המדריכים באנגלית ללא חיבור לאינטרנט. האתר, הגדרות קושחה ומנהל הפילמנט תומכים ב־15 שפות.

### תוספים נלווים {#companion-plugins}

שלבו את ForgeU1 עם [U1 Control ‏(`u1control`)](https://github.com/bloodf/u1control), ‏[Spooler](https://github.com/bloodf/spooler), ‏[Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), ‏[Embedder](https://github.com/bloodf/embedder), ‏[Orca Organizer](https://github.com/bloodf/orca_organizer), ‏[Spoolancer](https://github.com/bloodf/spoolancer) ו־[PeekForge](https://github.com/bloodf/peekforge). ראו [תוספים וכלים נלווים](plugins.md).

### בנייה מקוד המקור {#building-from-source}

להוראות Docker ראו את [מדריך הבנייה](development.md). אתר התיעוד מבוסס Next.js עבור Vercel משתמש ב־`web/`.

## קהילה {#community}

הצטרפו ל[שרת Discord של Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) ובקרו בערוץ **#u1-printer** כדי ליצור קשר עם משתמשי ForgeU1 אחרים, לשתף חוויות ולקבל עזרה.

## תכונות {#features}

**ממשק אינטרנט, ממשקי API ותצורה:**

- [הגדרות קושחה](firmware_config.md) – התאימו את ForgeU1 באמצעות ממשק האינטרנט U1 Studio, התיעוד הלא מקוון או `extended2.cfg`
- [ממשקי API וחוזים של ForgeU1](u1_apis.md) – תיאום יכולות, ממשקי API ל־RFID, למצלמות, לתקינות ולבינה מלאכותית, תזמון הדפסות, ייצוב טמפרטורה, מצב שקט ובדיקות מקדימות
- [עדכונים מודולריים נפרדים](modular_updates.md) – עדכנו שכבות הרחבה (כ־8–15 MB) ויישומים עצמאיים ללא צריבה מחדש של `.bin` הבסיס
- [Fluidd או Mainsail](firmware_config.md#web) (לבחירה) – בחרו את ממשק האינטרנט המועדף עליכם עם ערכות העיצוב של Snapmaker U1 Studio
- [ערוצי שדרוג קושחה](firmware_upgrade.md) – עדכנו ישירות מ־GitHub Releases של ForgeU1 עם אימות SHA-256
- [שם מארח למדפסת](hostname.md) – הגדירו את שם המארח ב־DHCP וב־DNS המקומי לפי שם המדפסת או ערך מותאם אישית
- [תוספים וכלים נלווים](plugins.md) – תוספי OrcaSlicer וכלי חומרה ומחשב נלווים ל־ForgeU1

**מצלמות ומדיה:**

- [תמיכה במצלמות](camera_support.md) – מערך מצלמות עם האצת חומרה והזרמת WebRTC למצלמה הפנימית ולמצלמות USB
- [מסך מרוחק](remote_screen.md) – צפו במסך המדפסת ושלטו בו מרחוק, עם אפשרות למצב צפייה בלבד
- [ממשק מסך המגע HelixScreen](helixscreen.md) – החליפו את ממשק מסך המגע המקורי בממשק Klipper של צד שלישי, HelixScreen
- [תרגומי מסך המגע](touchscreen_translations.md) – בחרו פולנית, איטלקית או פורטוגזית, או העלו תרגום מותאם אישית
- [HTTPS](https.md) – הגדירו תעודות שרת ואימות לקוח לפי הצורך
- [Syncthing](syncthing.md) – סנכרנו תיקיות נבחרות עם מכשירים מהימנים
- [שאלה לבינה מלאכותית](assistant.md) – בדקו את מצב המדפסת ומצאו מדריכים מקומיים, עם אפשרות להשתמש במודל שבדפדפן
- תמיכה בצילום בהילוך מהיר – הקליטו סרטוני הדפסה בהילוך מהיר עם ניקוי אוטומטי
- [כלי לשחזור סרטוני הילוך מהיר](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) – שחזרו סרטוני הילוך מהיר שאינם ניתנים להפעלה

**התאמה אישית של Klipper:**

- [הכללת קובצי תצורה מותאמים ב־Klipper וב־Moonraker](klipper_includes.md) – הוסיפו קובצי תצורה מותאמים דרך Fluidd או Mainsail
- [פעולות מחזור ההדפסה של Klipper](klipper_hooks.md) – הגיבו ל־`PRINT_START`, ל־`PRINT_END` ול־`CANCEL_PRINT` בלי לשנות מאקרואים מקוריים
- [תיקון חוסר ניצבות](skew_correction.md) – תקנו מסגרת XY שאינה ניצבת באמצעות `skew_correction` של Klipper ופעולת מחזור הדפסה
- [התאמות Klipper](tweaks.md) – [מיטוב בקרי TMC](tweaks.md#tmc-autotune), ‏[זרם מופחת](tweaks.md#tmc-reduced-current), ‏[בחירת משטח הדפסה מחומם](tweaks.md#heated-bed-type) ו[עיבוד עצמים לכיול רשת מותאם](tweaks.md#object-processing-for-adaptive-mesh), כולם ניסיוניים
- [רכיב AFC-Lite](afc-lite.md) – שכבת תאימות ניסיונית לממשק AFC ב־Fluidd וב־Mainsail
- [Anycubic ACE דרך multiACE](multiace.md) – תמיכה ניסיונית ב־Anycubic ACE בפרופיל הגרסה `extended-multiace`
- [מחמם תא הדפסה Panda Breath](panda_breath.md) – שילוב מחמם התא בהספק 300 ואט ומסנן האוויר BIQU Panda Breath באמצעות `heater_generic` של Klipper
- [מזיני פילמנט](filament_feeders.md) – בחירת מערך ההזנה, לרבות טעינה מקדימה ארוכה יותר ל־[BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) ללא עריכה ידנית של `filament_feed.py` או של `printer.cfg`
- [מעקף לראש הדפסה תקול](faulty_toolhead.md) – מעקף זמני לתרמיסטור תקול בראש הדפסה אחד כדי להמשיך להשתמש בראשים האחרים
- [החלפת ראש הדפסה במהלך הדפסה](switch_print_extruder.md) – העברה ידנית של הדפסה פעילה לראש הדפסה אחר באמצעות `SWITCH_PRINT_EXTRUDER`
- [ראש הדפסה חלופי](backup_toolhead.md) – המשך הדפסה בראש הדפסה אחר כאשר סליל נתקע או נגמר
- [תמיכה בתגי RFID לפילמנט](design/rfid.md) – תמיכה בתגי NTAG213/215/216 ב[תבנית OpenSpool](design/openspool.md)
- [זיהוי פילמנט חלופי](design/rfid.md#enabling-openrfid) – שיטות זיהוי חלופיות עם תמיכה מורחבת בסלילים ובתגים של Bambu, ‏Creality, ‏Anycubic ויצרנים אחרים
- [שילוב Spoolman](spoolman.md) – סנכרון אוטומטי של מטא־נתוני פילמנט ומעקב אחר סלילים דרך Spoolman. הסלילים מזוהים לפי מזהה סליל או לפי UID של כרטיס RFID. אפשר לתייג ולשייך סלילים עם [יישומים נלווים של הקהילה](spoolman.md#apps)
- [מדריך להגדרת תגי NFC ו־Spoolman](nfc_spoolman_setup.md) – הוראות לתיוג סלילים ומעקב אחריהם ב־Spoolman

**ניטור והתראות:**

- [ניטור](monitoring.md) – שילוב עם Prometheus, ‏Home Assistant, ‏DataDog ומערכות ניטור אחרות
- [התראות דחיפה](notifications.md) – התראות הדפסה, התקדמות ושגיאה עם תמונות מהמצלמה וקודי שגיאה דרך [ntfy](https://ntfy.sh), ‏Gotify, ‏[Pushover](https://pushover.net), ‏Telegram, ‏Discord, דוא״ל או webhook, לפי מה שהוגדר בהגדרות הקושחה
- התראות Moonraker דרך Apprise – שלחו התראות הדפסה ל־Discord, ‏Telegram, ‏Slack וליותר מ־90 שירותים ([שירותי התראה מותאמים](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**גישה מרחוק:**

- [גישה מרחוק באמצעות VPN](vpn.md) – גישה מרחוק מאובטחת דרך Tailscale
- [גישה מרחוק דרך הענן](cloud.md) – שירות גישה מרחוק מבוסס ענן למדפסות תלת־ממד

## תמיכה {#support}

דווחו על [תקלות ב־ForgeU1](https://github.com/bloodf/ForgeU1/issues) ב־GitHub. לרשימת התורמים לגרסה ראו [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md).
