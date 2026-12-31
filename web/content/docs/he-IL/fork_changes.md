---
title: "שינויים במזלג"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# שינויים במזלג {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) הוא מזלג `GPL-3.0-or-later` של [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). הוא משלב את קושחת Snapmaker U1 המקורית `2.2.0.262` עם טלאים מהקהילה ותיקונים שהותאמו לאחור מ־`Snapmaker/u1-klipper` ומ־`Snapmaker/u1-moonraker`. ForgeU1 אינו משויך ל־Snapmaker.

## זהות המזלג והגדרות הבנייה {#fork-identity-and-build-configuration}

- **מאגר**: `bloodf/ForgeU1` (השם הקודם היה `bloodf/SnapmakerU1-Extended-Firmware`. הודעות על השינוי מופיעות ב־[README.md](../README.md), ב־[RELEASE.md](../RELEASE.md) וב־[RELEASE.dev.md](../RELEASE.dev.md)).
- **גרסת הקושחה המקורית**: `2.2.0.262`‏ (`U1_2.2.0.262_20261207151246_upgrade.bin`, מוגדרת ב־[vars.mk](../vars.mk)).
- **מספור גרסאות**: ההפצות משתמשות במספור גרסאות סמנטי (`vMAJOR.MINOR.PATCH`, החל מ־`v1.0.0`, עם ברירת מחדל ב־`FORGEU1_VERSION` שב־[vars.mk](../vars.mk)) באמצעות [`scripts/next_version.sh`](../scripts/next_version.sh) ו־[`scripts/generate_changelog.py`](../scripts/generate_changelog.py). הן מתעלמות מתגי `*-paxx12-*` ישנים ממאגר המקור. תצוגות מקדימות מתגלגלות שמופעלות ידנית משתמשות ב־`v<next>-develop-<sha>`, ובקשות מיזוג משתמשות ב־`v<next>-pr<num>`. ‏`GET /firmware-config/api/capabilities` שומר על `"fork": "bloodf"` ועל `"codename": "bloodf"` לתאימות עם `u1control`.
- **עדכונים דרך הרשת**: כל בנייה מטמיעה את `https://github.com/bloodf/ForgeU1`‏ (`FORK_SOURCE_URL` ב־[vars.mk](../vars.mk)) בתוך `/etc/FIRMWARE_SOURCE_URL` וחוסמת מראות עדכון של `paxx12` ממאגר המקור בזמן הבנייה והאתחול. מדפסות שכבר מותקנת עליהן `bloodf/SnapmakerU1-Extended-Firmware` עדיין יכולות להוריד קובצי הפצה של `bloodf/ForgeU1`. **ערוץ שדרוג קושחה** בהגדרות הקושחה מוגדר כברירת מחדל ל־`auto` (`stable` בבניות הפצה, `rolling` בבניות מתגלגלות). הוא תומך ב־`testing` וב־`none`, מאמת את קידומת המאגר, פרופיל הבנייה, הגודל וסכום הביקורת SHA-256 לפני הצריבה, ומשתמש ב־`/usr/local/bin/curl` עם הפניות דרך HTTPS בלבד. עדכון מקומי מ־USB לפי [מדריך ההתקנה](install.md) עדיין זמין.
- **הגבלת Cloudflare Pages**: ‏[`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) מוגבל ל־`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` כך שדחיפה למזלג לא תפרוס את התיעוד של מאגר המקור.
- **שיטת הסנכרון עם מאגר המקור**: שינויים ממאגר המקור משולבים דרך `git merge upstream/develop`. קובצי זהות המזלג והענפים של בקשות המיזוג שמשולבות בו נשארים מעל לקומיטים ממאגר המקור.

## ForgeU1 develop {#forgeu1-develop}

- ב־`64-app-openrfid`, OpenRFID מזהה את קוד החומר `01004` של Creality כ־Hyper Stardust PLA. הוא מדווח `0` הן בטמפרטורת הייבוש והן בזמן הייבוש, כי הפרופיל אינו מציין נתוני ייבוש.
- HelixScreen עודכן מגרסה `1.1.6` לגרסה `1.1.7`. הגרסה החדשה כוללת תיקונים ממאגר המקור למסכי input shaper וברגי המשטח של U1, וחוסמת הזזה של ראש ההדפסה ממסך התנועה בזמן הדפסה. אם HelixScreen כבר מותקן, הפעילו את **שדרוג HelixScreen** ב־Firmware Config לאחר עדכון הקושחה. לא נבדק במדפסת U1 פיזית.
- Pushraker `0.4.10` מחליף את `0.4.9`, מגביל את הזיכרון של תבניות ההתראה ושולח התראות גם עבור קובצי G-code עם זמן, משקל או שם חריגים.

## ForgeU1 1.3.0 {#forgeu1-130}

כדי לעדכן את קורא קובצי המניפסט של `extended-module`, יש להתקין את קובץ ה־Base המלא מסוג `.bin` שמתאים לפרופיל שלכם. הגרסה טרם נבדקה במדפסת U1 פיזית.

- הפרופיל הניסיוני `extended-multiace` משתמש כעת בגרסה `2.02` של multiACE. ‏Firmware Config ותוכנית ההתקנה מתעלמים מהגדרות מקומיות לגרסאות ישנות יותר, כגון `2.01.1`. יש לעדכן את החבילה בנפרד כשהמדפסת במצב סרק. המדפסת תופעל מחדש.
- ב־`64-app-openrfid`, OpenRFID מזהה כעת 72 מזהי מותגים נוספים של TigerTag (210 בסך הכול), והתבנית `vendor` מציגה את השמות התואמים. ה־`unique_id` משתנה עבור 72 המותגים האלה, שקודם לא היו מוכרים, ויש לכך משמעות עבור מייצאים מותאמים אישית.
- מזהה החומר 10222 (MABS) של TigerTag מזוהה כעת ומדווח כ־`ABS`. שאר מיפויי החומרים לא השתנו. הטמפרטורות עדיין נלקחות מהתג. כעת יש ל־MABS ול־ABS ערכי `unique_id` שונים.
- ב־`64-app-openrfid`, `headers` תחת `[webhook_exporter]` בקובץ `openrfid_user.cfg` מקבל כעת אובייקט JSON עם שמות וערכים מסוג טקסט, כגון `headers = {"X-Source": "OpenRFID"}`. ללא כותרות, יש להשמיט את האפשרות או להשתמש ב־`{}`. אפשרות ריקה, `null` או כל ערך לא תקין אחר מונעים רק את שליחת אותו webhook, והשירות ממשיך לפעול. שגיאות שליחה נרשמות ביומן ללא ה־URL.
- ב־`64-app-openrfid`, OpenRFID שומר כעת על מצב הצבע (`MULTI_MODE`) של תגי Snapmaker M1, כך שמעברי צבע לא מוצגים כצבעים מחולקים למקטעים.
- ב־`64-app-openrfid`, OpenRFID מדווח כעת על תת־סוג ריק עבור תגי Snapmaker M1 עם קוד תת־סוג 0, כמו הקושחה המקורית, במקום `Reserved`. ה־`unique_id` לא משתנה.
- ב־Firmware Config, הגדרה שנשמרה מאושרת ברגע שההגדרות נטענות מחדש, בלי להמתין לבדיקות מצב או עדכונים איטיות יותר.

## ForgeU1 1.2.0 {#forgeu1-120}

כדי לעדכן את SSH, את סקריפטי האתחול, את הקבצים הבינאריים של המצלמה, את רכיב הייצוא של Prometheus, את כלי HTTPS ואת `rsync`, יש להתקין את קובץ ה־Base המלא (`.bin`) המתאים לפרופיל שלכם. גרסה זו טרם נבדקה על מדפסת U1 פיזית.

- `64-app-openrfid` כולל את `OpenRFID#40` (מבנה OpenTag3D 2.004, כך שתגיות 2.004 כבר לא רושמות אזהרה על גרסה חדשה יותר) ואת `OpenRFID#31` (עדכון למסד הנתונים של TigerTag שמוסיף 17 חומרים ו־20 מותגים).
- ה־hooks של השירותים שרצים כ־root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) ושמירת ה־Wi-Fi (`49-feature-wifi-persistence`) מכינים קבצים זמניים ב־`/oem/.hook-tmp` (`0700`), שנגיש רק ל־root ונמצא מחוץ לתיקיות בבעלות `lava`. ה־hooks של המצלמה מקבעים תצורה קיימת באמצעות קישור קשיח לפני העתקת גיבויי `.bak`.
- `S49extended-config` ו־`S49modular-layer` מסנכרנים את קובצי ברירת המחדל באמצעות `sync-extended-config`, ומדלגים על נתיבים שבהם `printer_data`, `config`, `extended` או תת־תיקייה הם קישור סמלי, והשחזור (recovery) מדלג על כל רשומת `extended.backup.N` קיימת, כולל קישורים סמליים. שחזור התצורה ב־`firmware-config.py` מכין את הקבצים ב־`/oem/.firmware-config-restore` (`0700`), שנגיש רק ל־root, משתמש ב־`lchown` ומסרב לקישורים סמליים ביעדי ההכנה או ההחלפה. בהרצה כ־root, `extended-config.py` מסרב לקובצי תצורה שהם קישורים סמליים וקורא ל־`fchown` רק על קובצי נעילה שהוא יוצר באופן בלעדי. הוא גם דוחה קבצים לא רגילים, כגון FIFO, בעת קריאה או נעילה. ה־CI של pull requests מריץ את `test_extended_config_sync.py`.
- `67-app-monitoring` מעדכן את `prometheus-klipper-exporter` לגרסה `v0.19.0`, שכוללת במעלה הזרם את אוספי הנתונים של U1, ושומר את אימות ה־hex של צבע הפילמנט מ־ForgeU1. שאר הקריאות של אקסטרודר מיוצאות גם כש־`temperature` חסר או `null`, שדות חסרים מושמטים ואפסים שדווחו נשמרים.
- `60-app-camera` משליך פריימים עודפים של V4L2 לפני הקידוד, כך שזרמי המצלמה הפנימית שומרים על קצב הפריימים המבוקש.
- סקריפטי ה־init של המסך המרוחק, OpenRFID, הענן, ה־VPN ומייצא Prometheus מדווחים `FAIL` כשאי אפשר להפעיל את הדמון, ו־`extended-pkg` מדווח על כשל כשהוא לא מצליח להסיר חבילה.
- `30-feature-ssh` שומר את `authorized_keys_root` ואת `dropbear_ed25519_host_key` ב־`/oem/dropbear/`‏ (`0700`), שנגיש ל־root בלבד, מחוץ ל־`/oem/printer_data/` שבבעלות `lava`. קבצים קיימים מועברים פעם אחת, וקישורים סימבוליים ישנים ב־`/root/.ssh/authorized_keys` מופנים מחדש. `authorized_keys_lava` נשאר ב־`/oem/printer_data/dropbear/`. מאגרי מפתחות שאינם קבצים רגילים, כגון FIFO או תיקיות, נדחים כדי ש־`S50dropbear` לא ייתקע באתחול. [גישת SSH](ssh_access.md) מסביר איך ליצור מחדש מפתח מארח שהועבר.
- Hooks של שירותים שרצים כ־root‏ (`60-app-camera`,‏ `38-feature-spoollink`,‏ `46-feature-u1-apis` ו־`69-app-helixscreen`) בודקים אם יש קישורים סימבוליים בנתיבי `printer_data` וכותבים קובצי הגדרות באופן אטומי דרך קבצים זמניים, וכך מונעים דריסה דרך קישור סימבולי ויציאה של `chown` רקורסיבי מהתיקייה.
- `18_firmware_upgrade.yaml` הישן שומר את מצב השדרוג הממתין ב־`/run/firmware-upgrade`‏ (`0700`), שנגיש ל־root בלבד, במקום ב־`/tmp`. ‏`export-extended-config` יוצר גיבויים בעזרת `tarfile` של Python ומשמיט קישורים קשיחים בין בעלים שונים וקישורים סימבוליים שמפנים אל מחוץ ל־`extended/` ול־`/usr/local/share/`.
- ה־CI של בקשות המיזוג מריץ את `test_init_launch.py`,‏ `test_dropbear_keys.py` (גם מול `S50dropbear` המקורי),‏ `test_camera_hooks.py`,‏ `test_fps_pacer.py`,‏ `test_moonraker_hook.py`,‏ `test_config_backup.py` ואת חבילות הבדיקה `#941` לתמונות ממוזערות של Moonraker בתת־תיקיות (`test_metadata_thumbnails_941.py` ו־`test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` משלב את `OpenRFID#28`, את תיקון טמפרטורת משטח ההדפסה מ־`OpenRFID#32` ואת השיפור בטיפול בכמה צבעים מ־`OpenRFID#37`. כש־`bed_temp` לא מוגדר, OpenTag3D משתמש ב־`min_bed_temp` או ב־`max_bed_temp`. TigerTag מדווח על טמפרטורת משטח ההדפסה מהתג במקום `0`. OpenSpool מתעלם מערכי `additional_color_hexes` שאינם רשימות וכולל את כל הצבעים המפוענחים בחישוב הגיבוב של `unique_id`.
- ה־CI של בקשות המיזוג מריץ את `spool_history_test.py`,‏ `test_openrfid_wrapper.py`,‏ `test_helixscreen_wifi_hook.py` ואת `test_multiace_config_sanitizer.sh`. לולאת הבדיקות של חבילת OpenRFID המותקנת מדלגת על הבדיקה העצמאית של העטיפה.
- `48-feature-https` מעדכן את `acme.sh` לגרסה `3.1.8` ואת `dnspython` לגרסה `2.9.2`. `forgeu1-https` מבקש מפתחות `ec-384` ומשתמש בהחלפת המפתחות המדורגת של `acme.sh` במהלך `--issue`, כך שתחזוקת החידושים המתוזמנת מעבירה אישורי `ec-256` קיימים ללא `--force`.
- `01-system-utils` בונה את `rsync` `3.2.9` (3.2 LTS) מקוד המקור מול OpenSSL 3, וכולל את תיקוני האבטחה והגנת הנתונים של `3.2.8` ו-`3.2.9` תוך שמירה על פרוטוקול 31.

- `octoeverywhered` קורא את מפתח ה־API של Moonraker בתוך תהליך השירות. המפתח אינו מופיע בארגומנטים של ההפעלה בפורמט JSON, במשתני הסביבה, ביומני ההפעלה או ב־`syslog`. השירות יוצר את `octoeverywhere.conf` בהרשאות `0600` אם הקובץ חסר, דוחה קישורים סמליים ועוצר את ההפעלה אם כתיבת ההגדרות של שירות העזר נכשלת. אם הפעלתם את OctoEverywhere כשהאימות של Moonraker היה פעיל, החליפו את מפתח ה־API של Moonraker לאחר העדכון.
- `15_settings_security.yaml` מעביר את הסיסמה החדשה של חשבון `admin` ב־Moonraker אל `curl` דרך הקלט התקני (`--data-binary @-`) במקום בשורת הפקודה. `extended-config.py` פותח קובצי נעילה עם `O_NOFOLLOW` וסוגר את מתאר הקובץ במקרה של שגיאה. `S49extended-config` מסיר קישורים סמליים שבורים לפני העתקת קובצי ברירת המחדל, וכך משחזר את `extended2.cfg` לפני שחזור הגישה ל־SSH דרך USB.
- `30-helixscreen.sh` בודק לפני הגישה לקובץ אם `/oem/printer_data/gui/wpa_supplicant.conf` או אחת מתיקיות האב שלו הם קישורים סמליים. הוא קובע הרשאות `0600` לקובץ הגדרות ה־Wi-Fi השמור ואינו מפעיל מחדש את `wpa_supplicant` אם `chmod` או `chown` נכשלות.
- `S99openrfid` מעביר את הנתיב `/var/run/openrfid.cfg` אל `openrfid.py`. הסקריפט כותב את ההגדרות המשולבות באמצעות `O_NOFOLLOW` ומגדיר את הרשאות הקובץ ל־`0600`. הוא פותח את תיקיית היומנים עם `O_DIRECTORY | O_NOFOLLOW`, בודק את `openrfid.log` באמצעות `fstat` ונמנע ממעקב אחר קישורים סמליים בהחלפת היומן בחצות ובמחיקת גיבויים ישנים. אם הכתיבה לקובץ נדחית, ההודעות ממשיכות להישלח אל `syslog` ואל `stderr`.
- `OpenRFID#47` כאשר ה־UID ריק, OpenRFID חוזר על הקריאה עד למגבלת הניסיונות הקיימת. בקשות שמגיעות במהלך הסריקה שומרות על מלוא מכסת הניסיונות.
- `#725` SpoolLink רושם את הצריכה במילימטרים לכל סליל בהיסטוריית המשימות של Moonraker (`spool_usage`). Moonraker משתמש באסטרטגיית המעקב `basic` עבור שדה זה בהיסטוריה.
- `#1031` אבחון SSH דרך USB ממתין ברקע עד 90 שניות להודעת הזיהוי של Dropbear ולכתובת IPv4 בטווח גלובלי בממשק `eth0` או `wlan0` (דרך DHCP או בהגדרה ידנית).
- `#1023` `#981` Firmware Config בודק את `if_config` בתהליך שלו ומשתמש בשני תהליכונים לכל היותר לקריאה.
- `stream-webrtc` כולל בהצעות את `"iceServers": []` כדי ש־Fluidd `v1.39.0` יעביר מועמדי ICE שמגיעים מאוחר יותר.
- `#553` `#1029` המדריכים מתארים את כל חמש החבילות העצמאיות, כולל Syncthing `v2.2.0`. הם מסבירים כיצד ה־U1 מצלם בהפרשי זמן במצלמה הפנימית וכיצד `fix_timelapse` יכול לשחזר תמונות קיימות.
- כל לקוחות העדכון שומרים על כל הסעיפים שכותרתם `## Notice`. לקוח ה־OTA הישן בודק את כתובת המקור של הקושחה לפני ההורדה.
- החבילה העצמאית של OctoEverywhere עודכנה מגרסה `5.4.1` לגרסה `5.5.2`.
- `OpenRFID#36` OpenRFID קורא את הצבע השני והשלישי בתגי TigerTag.
- `OpenRFID#42` OpenRFID מזהה את כל 18 סוגי החומרים המקוריים של Snapmaker, כולל `PEBA` ו־`TPE`.
- `#1034` בדיקות SpoolLink אוכפות חיפוש קפדני של רכיבים ומוודאות שסריקה חוזרת של הכרטיס טוענת שוב את הסליל גם ללא הרכיב `spoolman` של Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 כולל את השינויים מ־`upstream/develop` עד `cf0fc0d8`. הוא שומר על HelixScreen בגרסה `1.1.6` ועל העוזר שלו במקום `#1026`.
- בגרסת Base `1.1.0` אפשר לחדש את שידור RTSP בנפרד לכל לקוח. נוספו מדדי Prometheus לארבעת ראשי החימום, לכלי הפעיל ולערוצי המזינים.
- הגדרות הקושחה ומנהל הפילמנט חולקים את הגדרת השפה בדפדפן. לוחות הבקרה בדפדפן והאתר תומכים ב־15 שפות, ובהן עברית. [המדריכים לשימוש ללא חיבור לרשת](firmware_config.md) נשארים באנגלית. [תרגומים מותאמים למסך המגע](touchscreen_translations.md) מבוססים על `#1032` ממאגר המקור.
- SpoolLink ומנהל הפילמנט עוברים בין דפי תוצאות ב־Spoolman גם כשיש יותר מ־1,000 סלילים. OpenRFID קורא את הצבע השני בתגי Bambu דו־גוניים בסדר הבתים הנכון (`OpenRFID#50`).
- החלפת ראש שנכשלה מאפסת את קוצב הזמן. [הזרמה חכמה בהחלפת ראש](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), הגברת מאוורר הדרייברים (`#932`) וקירור מהיר של הדיזה (`#903`) דורשים הפעלה מפורשת. בדקו את התאימות ללוח ואת התנהגות המדפסת בהדפסה לפני השימוש.
- [כללים להתקני USB](data_persistence.md#usb-device-rules) דורשים הפעלה נפרדת ומשתמשים בתבנית מוגבלת לכללים (`#1046`,‏ `#1047`). רשתות Wi-Fi שמורות נשמרות לאחר אתחול (`#592`). נתוני האבחון מסתירים ערכי `psk`. החשיפה של המצלמה הפנימית מוגדרת לאוטומטית כברירת מחדל (`#862`).
- התקינו את תמונת הבסיס החדשה כדי לקבל [HTTPS](https.md) (`#848`),‏ [Syncthing](syncthing.md) (`#1042`) ו־Pushraker‏ `0.4.9` (`#1048`). ‏HTTPS ו־Syncthing כבויים כברירת מחדל. Pushraker מגביל את צריכת הזיכרון בקריאת קובצי הדפסה גדולים.
- גם חשיפה ידנית של המצלמה, שמירת רשתות Wi-Fi ו־Ask AI דורשים תמונת בסיס בגרסה `1.1.0`. בגרסאות בסיס ישנות יותר, אספו נתוני אבחון דרך Firmware Config. שורת הפקודה עדיין משתמשת במסנן הישן.
- [שאלה לבינה מלאכותית](assistant.md) היא מימוש נפרד לקריאה בלבד. הוא משתמש במדריכים מקומיים ובמודל אופציונלי בדפדפן. הוא אינו מריץ מודל במדפסת ואינו כולל קוד מ־`paxx12/ai-assistant`.
- כלי אריזת המשאבים במחשב המארח מטפל במספרים שלמים שהסיבית הגבוהה שלהם דלוקה ובשמות קבצים קצרים. הבדיקות של בקשות מיזוג בונות גם את `extended-paxx12`.

## בקשות מיזוג ממאגר המקור ששולבו {#integrated-upstream-pull-requests}

בקשות המיזוג האלה ממאגר המקור שולבו במזלג `develop`. ההחלה של כל טלאי Klipper,‏ `fluidd.cfg` ו־Moonraker אומתה בהרצת ניסיון מול קובצי המקור של `2.2.0`. לפני שימוש שוטף עדיין נדרשת בדיקה במדפסת.

| בקשת מיזוג | כותרת | הערות |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | ב־[`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID מנסה שוב להירשם ל־Moonraker בעת ההפעלה. |
| `#827` | `Remote screen: proxy /screen/stream` | ראו [גישה מרחוק למסך](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | השוואת שמות מארחים ללא יציאות ב־`topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | כולל בדיקות יחידה. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | אישורי פעולה נשמרים ברענון ופעולות קריאה תקועות פוקעות. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | הורחב ל־`printer_v2.cfg`‏ (`gd32h757`), עם בדיקות יחידה. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | ראו [שילוב Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | שיפור הטיפול בשגיאות HTTP ושחזור ערוצים בחיבור מחדש של Spoolman. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | מחליף את המיקום בטעינה ומנקה רק את `<printer> T<n>` בפריקה. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | שולבו רק הקומיטים לקודי תת־סוג 9–18 ולברירת המחדל לתת־סוג לא מוכר ב־OpenRFID, וכן `2.2.0`‏ `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | ערך `SKU` יציב ושונה מאפס, כדי ש־`print_task_config` לא יתעלם מהחלפות OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | מיפוי מחזיקים, נעילת תצוגת ההחלפה המקדימה ודיווח על כשלי הפעלה מחדש. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`. המהירות שלפני שינוי קנה המידה נשמרת בין החלפות ראש. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | הועבר ל־`11-patch-klipper` כ־`11_purifier_startup_detection.patch`. התקלה עדיין קיימת ב־`2.2.0` המקורי. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | טלאי Moonraker בלבד, ללא השינוי `toolchange_guard.cfg` ב־Klipper. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | מעדכן גם את טלאי התמונות הממוזערות `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | מפתחות `root` ומפתח המארח נשמרים ב־`/oem/dropbear/` (הועברו מ־`/oem/printer_data/dropbear/`). מפתחות `lava` נשארים ב־`/oem/printer_data/dropbear/`. ראו [גישת SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | הותאם מחדש להקשר של `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), שגם משבית בדיקות תקופתיות של מחברי DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | ראו [תמיכה במצלמות](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | ראו [בנייה מקוד המקור](development.md). |
| `#1010` | `Update multiACE to v2.01` | ראו [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | הותאם מחדש ל־`2.2.0` ‏`fluidd.cfg` המקורי. `INNER_PAUSE` עובר מעל פריטים גבוהים יותר שהודפסו, ו־`INNER_RESUME` מזיז תחילה את `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | ראו [תיקון סטייה מזווית ישרה](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. שלוש ההגדרות חסומות במהלך הדפסה. ראו [שלבים בתחילת הדפסה](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | שכבת overlay חדשה `43-feature-switch-print-extruder`. הקומיט של ה־PR שמקבע את Pushraker הושמט (ה־fork כבר כולל את `0.4.10`). ראו [החלפת ראש הדפסה במהלך הדפסה](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | שכבת overlay חדשה `44-feature-backup-toolhead`, כבויה כברירת מחדל. ה־fork מתעלם מההשהיה של `SWITCH_PRINT_EXTRUDER` ומאבטח את קובץ השחזור. ראו [ראש הדפסה חלופי](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, מותאם לבסיס של טלאי מעבר הצבע `05`. |

## תיקונים המיועדים למאגר המקור (`wave-3`) {#upstream-targeted-fixes-wave-3}

הענפים האלה מבוססים ישירות על `upstream/develop`‏ (`7a94b56a`) ומשולבים במזלג `develop`:

| תקלה או ענף | תקציר | הערות שילוב |
|---|---|---|
| `chore/helixscreen-1.1.4` | עדכון HelixScreen הכלול מ־`1.1.3` ל־`1.1.4` | סכום SHA-256 ומבנה הארכיון אומתו ב־`69-app-helixscreen` ‏`extended-pkg/helixscreen` (קשור ל־`#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | הגדלת מגבלת ה־cgroup של OctoEverywhere ל־`128M` ופיקוח באמצעות `fake-service --retry 5` | מגן על סבב היומנים, מסיר את מסנן ההתאמה התקול `-u lava` ב־`S99cloud` ומתקן טיפול ב־`$DIR`/`$STATE_DIR` ב־`octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | תמיכה ב־`enable-ssh.txt` ובמנגנון הפעלת USB‏ `enable-ssh.txt.txt` ב־`S49extended-config` | מפעיל שוב את `[remote_access] ssh = true` לפני הפעלת `S50dropbear` ומתעד את תהליך השחזור ב[הגדרות הקושחה](firmware_config.md) וב[גישת SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | הוספת `POST /server/spoollink/assign` (`server.spoollink.assign`) ו־`status: "clear"` ל־Klipper | עוקף את תור ה־G-code ממנהל הפילמנט (חוזר ל־`SET_SPOOL_ID` רק ב־`-32601`). אינו מריץ `FLOW_RESET_K` בעת ניקוי. |

תוקן ב־`wave-4`: ‏SpoolLink תומך כעת בערכים המיוחדים `-` ו־`none` בשדה `variant` של Spoolman לציון מפורש של תת־סוג ריק. ברירת המחדל של Snapmaker‏ `Basic` נשמרת אם הטופס משאיר את `variant` ריק או אם הערך הוא `'""'`.

## הקשחה, תיקונים ומתגים בהגדרות הקושחה מסבב 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **הגדרות קושחה**: ‏`extended-config.py` משתמש במנתח שסובל שגיאות קלט, בנעילת קבצים ובכתיבות אטומיות. שרת האינטרנט מוסיף בדיקת מקור זהה למניעת CSRF, הגבלה לפעולה אחת בכל פעם (`409`), חסימה בעת הדפסה פעילה, קלטים אופציונליים וגיבוי ושחזור הגדרות כ־`.tar.gz`. פעולות רצות ב־cgroup ייעודי וממשיכות גם אם הלקוח מתנתק. `S49extended-config` כבר לא נכנס ללולאת אתחול עם כונן USB לקריאה בלבד, וקובצי כוונון מגרסה 1 מוסרים ב־`gd32h757`.
- **זמן ריצה ואבחון**: `fake-service` מפעיל שירותים מחדש עם השהיה שגדלה מעריכית ומאפס אותה אחרי 60 שניות של פעולה יציבה. הוא מפקח על שירותי VPN, ענן, מסך מרוחק ומייצא המדדים ל־Prometheus. הוא מוסיף את הארכיון `extended-diag` עם נתונים חסויים שהושחרו ולוח מצב לזיכרון ול־cgroup, מבצע את `extended-pkg` באופן אטומי עם הגבלת זמן להורדות ודוחה מאגרי מפתחות SSH בקישורים סמליים.
- **Moonraker, עדכונים דרך הרשת ומצלמות**: תיקון מצב התחרות בין `notify_klippy_ready` ל־`_klippy_started` וחיפוש התמונות הממוזערות בתיקיות משנה (גם עבור `extended-afc`). נוספו `fork-firmware-upgrade.py` (הפצות ב־GitHub עם אימות SHA-256), מצב הזרמה של המצלמה הפנימית וקישורים לבקרת המצלמה.
- **SpoolLink ו־RFID**: מגביל את הצבעים ל־5, מעביר את `SKU` של התג, משקף מיקומים בזה אחר זה בכל ערוץ וחוזר על הפעולה בחיבור מחדש. הוא כבר אינו חוסם את הפעלת Moonraker. נוספו הגנה מפני UID כפול (`#694`), מעברי צבע ושקיפות (`#818`), אבחון השמטת מזהי סלילים (`#1003`), ערכים מיוחדים ל־`variant` (`#897`) ושימור `CARD_UID` (`#847`). כולל את מייצא הנתונים דרך שקע Unix מבקשת המיזוג `#45` של OpenRFID. מנהל הפילמנט מנקה ארגומנטים של G-code ומשהה בדיקות תקופתיות בלשוניות מוסתרות.
- **בטיחות ב־Klipper**: מאפשר להגדיר השהיה בטוחה בהדפסה לפי פריטים, מוסיף פונקציות מחזור חיים עם בידוד שגיאות (`print_hooks.py`), מריץ את `_CANCEL_PRINT_` אחרי `TURN_OFF_HEATERS` ומסיר הגדרות דרייברים של TMC שאינן בשימוש מתוך `tmc_autotune.cfg`.
- **אינטגרציה רציפה ובנייה**: מתקן התאמת תגים ליומן שינויים, הערות לגרסאות מתגלגלות ומפתחות מטמון. מסמן תגובות בבקשות מיזוג כפתורות לפי SHA של הקומיט, מריץ בדיקות יחידה נוספות בבקשות מיזוג, מקבע את `AFC-Klipper-Add-On` ומוסיף את `scripts/check_patches.sh` ואת `upstream_sync_check.yaml`.

### דפים ומתגים חדשים בהגדרות הקושחה {#new-firmware-config-pages-and-toggles}

| אזור | מפתח או מזהה | פקד | ברירת מחדל |
|---|---|---|---|
| אינטרנט | `protect_active_print` | הגנה על הדפסות פעילות (`true` / `false`) | `true` |
| אינטרנט | `config_restore` | שחזור מורחב של הגדרות (`true` / `false`) | `true` |
| שחזור (פעולה) | `export-extended-config` | ייצוא גיבוי הגדרות מורחב (`tarfile`) | — |
| מצלמה | `camera-internal-stream-mode` | מצב הזרמה של המצלמה הפנימית (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| מצלמה (קישורים) | `internal-camera-controls`,‏ `usb-camera-controls` | `/webcam/control`,‏ `/webcam2/control` | — |
| שירותים (פעולה) | `restart-cameras` | הפעלה מחדש של שידורי המצלמה | — |
| שילובים | `fork-firmware-upgrade` | עדכוני קושחה מהמאגר של המזלג ב־GitHub‏ (`none` / `stable` / `rolling`) | `none` |
| שדרוגים (פעולות) | `fork-firmware-upgrade-check`,‏ `fork-firmware-upgrade-install` | בדיקה והתקנה של עדכון מ־GitHub Releases | — |
| שילובים | `spoolman_mirror_location` | שיקוף מיקום ב־Spoolman (מוצג כעת, `PRINTER_NAME` אופציונלי) | `disabled` |
| שילובים | `spoolman_duplicate_uid_guard` | הגנה מפני UID כפול (`#694`) | `true` |
| שילובים | `spoolman_extended_colors` | מטא־נתוני צבע מורחבים (`#818`) | `true` |
| שילובים | `spoolman_drop_logging` | אבחון השמטת מזהי סלילים (`#1003`) | `false` |
| רכיבי Snapmaker | `openrfid_transport` | אמצעי התקשורת של OpenRFID עם Moonraker‏ (`socket` / `http`) | `socket` |
| העדפות הדפסה | `pbo_safe_pause` | השהיה בטוחה בהדפסה לפי פריטים (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| כוונונים | `klipper_hooks` | פונקציות מחזור חיים של Klipper‏ (`enabled` / `disabled`) | `enabled` |
| כוונונים | `wlan_powersave_disable` | השבתת חיסכון בחשמל ב־Wi-Fi‏ (`true` / `false`) | `true` |
| ניטור וניפוי שגיאות | `service_supervisor` | פיקוח והפעלה אוטומטית מחדש של שירותים (`true` / `false`) | `true` |
| ניטור וניפוי שגיאות | `memory_status` | לוח מצב זיכרון מורחב (`true` / `false`) | `true` |
| מצב | `memory` | לוח זיכרון ו־cgroups‏ (`ext/*`,‏ `oom_kill`,‏ `memory.peak`) | — |
| פתרון בעיות (פעולה) | `collect-extended-diag` | איסוף נתוני אבחון מורחבים (ארכיון עם פרטים רגישים מושחרים) | — |

## חוזי `u1control`, זיהוי בבינה מלאכותית ללא תלות במסך וממשקי API מודולריים מסבב 7 {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

עיינו ב[ממשקי API וחוזים של ForgeU1](u1_apis.md) לסכמות של בקשות ותשובות ולאובייקטי מצב של Klipper. כל התוספות בסבב 7 נמצאות תחת נתיבי `04-modular-updates`‏ (`U1_layer_*.tar.gz`).

- **חוזים**: ‏`auth_request` ב־nginx עם `X-Api-Key`,‏ JWT, עוגייה או אסימון חד־פעמי. `block_while_printing: true` בכל הגדרה ופעולה שמפעילה מחדש את Klipper או מאתחלת את המדפסת. מצב הפליטה של המטהר, מצב SpoolLink ו־`GET /firmware-config/api/capabilities`.
- **ממשקי API**: ‏RFID עם קריאה בלבד של תגי NTAG213, תזמון הדפסות, סיכומי כיול וקובצי פלט, טלמטריית תקינות, בקרת מצלמה ובדיקות מקדימות להדפסה.
- **אובייקטים וכוונונים ב־Klipper**: ‏`CHAMBER_SOAK`,‏ `u1_pause_at_layer`,‏ `U1_QUIET_MODE`,‏ `u1_toolchange_stats` וכן `phase_stepping_unlocked` ו־`adaptive_pa_coil`, שדורשים הפעלה מפורשת.
- **זיהוי פגמים באמצעות בינה מלאכותית**: פועל עם כל אחד משני המסכים (`25-ai-detection-guard.sh`,‏ `17_defect_detection_webhooks_reply.patch`).

## תיקונים מגרסאות Snapmaker‏ `u1-klipper` ו־`u1-moonraker` שהותאמו לאחור {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| בקשת מיזוג במאגר המקור | טלאי | תקציר |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | שינוי `max(1.0, duty + 0.05)` ל־`min(1.0, duty + 0.05)` כדי שניסיונות חוזרים בשלב טעינה 3 יעלו את `0.85` בהדרגה עד `1.0` בלי לקפוץ ל־`1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | שמירה ב־`FLOW_CALIBRATE` של טמפרטורת הדיזה שאומתה מתוך קובץ ה־G-code, גם אם שדה מהירות אחר נדחה. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | דיווח על `max_z_velocity` ועל `max_z_accel` במצב של `toolhead` כשהם מוגדרים ב־`self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | הרמה בציר Z לפני תנועת XY הראשונה אחרי יציאה מפריט שדולג (מוחל מעל `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | שמירת מקדם הזרימה שנמדד כשאותו פילמנט מוזן מחדש במהלך השהיה בגלל חוסר בפילמנט. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | העתקת `result.get("print_stats", {})` עם `dict(...)` כדי שאירועי השהיה וביטול יופעלו גם כשאין לקוח WebSocket מחובר. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | הוספת חמש פונקציות הדמה החסרות ל־`BaseSlicer` במנתח של U1 כדי שתוכנות פריסה שאינן Orca, כגון Cura, לא יגרמו ל־`AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | הוספת `X-Request-Id` ל־`Access-Control-Allow-Headers` בתשובות CORS של Moonraker. |

שינויים ממאגר Snapmaker שלא שולבו: `u1-fluidd` (`1.36.2`, ישן מ־`v1.39.0` של ForgeU1),‏ `u1-moonraker#12` (מתנגש עם `extended-afc`. ‏`01_fix_unescaped_quotes.patch` כבר מסיר את המרכאות),‏ `u1-moonraker#11` (כבר קיים ב־`2.2.0` המקורי),‏ `u1-klipper#19` ו־`u1-moonraker#16` (מסומנים לסקירה בלבד),‏ `u1-klipper#26` (בקשת מיזוג מרוכזת של 198 קבצים) ו־`u1-klipper#16` (ניסיון חניה חוזר עם איפוס מיקום XY שלא נבדק).

דפים סטטיים במנהל הפילמנט אינם משתמשים ב־`auth_request` של nginx, כי בעת טעינת דף לא נשלח אסימון Bearer והשרת יחזיר `401` עם `force_logins`. הנתונים עדיין עוברים דרך WebSocket מאומת של Moonraker.

## עדכוני יישומים והכנה להפצה בסבב 5 {#wave-5-application-updates-and-release-readiness}

| רכיב | גרסה קודמת | גרסה מעודכנת | הערות |
|---|---|---|---|
| Fluidd‏ (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` מקבל את `allowlist` החדש לניווט ברמת השורש בלבד. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | גרסת קדם עם תיקון דחוף מקומיט `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | מגדיר את `GOTOOLCHAIN=auto`, כי `go.mod` זקוק ל־`go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | תואם ל־`v1.0.3` ול־`v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | בקשת מיזוג `#992` לתיעוד בלבד. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) פועל בתגובה לתגי גרסה סמנטיים או להפעלה ידנית. הוא בונה את `extended`,‏ `extended-afc` ו־`extended-multiace`, מצרף את השכבות המודולריות ומניפסט היישומים, וכותב הערות הפצה מתוך [CHANGELOG.md](../CHANGELOG.md) בצירוף סכומי אימות.
- `extended-config.py` שומר את קובצי הנעילה שלו כקבצים ששמם מתחיל בנקודה, ולכן הם מוסתרים ב־Fluidd.
- `extended-diag` משחיר גם מפתחות `auth` ופרטי הזדהות בתוך כתובות URL.
- `S99cloud` מפסיק בכוח את ה־cgroup של OctoEverywhere אם הוא אינו נסגר בתוך 10 שניות.
- `01-check-ssh-config.patch` דוחה תיקיות `.ssh` שהן קישורים סמליים.

נושאים נוספים שטופלו: `#981` (אזילת זיכרון בהגדרות הקושחה: מאגר קריאה, מגבלת cgroup של `64M` ו־`fake-service`),‏ `#883` (`02-subscription-cache-exclusions.patch`),‏ `#835` (קודי תת־סוג `#999`) ו־`#792` (מתג **הזנת מתח לקורא RFID בחריצים 3 ו־4**).

## שינויים ממאגר המקור, תיקונים ומתגים בהגדרות הקושחה מסבב 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **בנייה ותיעוד**: בניית `rsync 3.2.7` מקוד המקור מול OpenSSL 3‏ (`#970`,‏ `#632`), הוספת בדיקות לשורות shebang, לסיומות שורה ולסביבת הבנייה, ושמירת הורדות במטמון באופן אטומי (`#801`). נוסף תיעוד ל־AllMyPrinters‏ (`#1011`), לקובצי שחזור (`#926`) ולתאימות Wi-Fi‏ (`#877`).
- **Klipper**: נעילת פקודות פיצוי לחץ לפי מכבש (`#745`), רוחבי קו באחוזים בכיול זרימה ובמשימות הדפסה (`#824`), הגבלת זמן אתחול המטהר (`#989`), נעילה ידנית ומהירות מינימלית למאוורר הפליטה (`#851`,‏ `#895`), המתנה אופציונלית לקירור של Panda Breath‏ (`#708`,‏ `#552`) וכוונונים מ־`#842`,‏ `#766`,‏ `#735` ו־`#913`. ‏`14_resonance_tester_debug_shapers.patch` מתקן `TEST_RESONANCES`‏ `TypeError`. כיול הזרימה החכם (`#906`,‏ `#556`) עבר שינוי ומשתף את `[save_variables]` עם `multiACE`.
- **Moonraker, אימות ומצלמות**: תמיכה במטא־נתונים של `#824`, כינוי מארח ב־mDNS‏ (`#975`), ואתחול וכיבוי של המארח מ־Fluidd דרך שכבת התאימות `sudo` של Desterly‏ (`#783`). הפעולות נדחות עם `409` במהלך הדפסה. OctoEverywhere עובד עם אימות בממשק האינטרנט (`#752`). שידורי מצלמה יכולים לדרוש התחברות (`#653`). ‏RTSP ב־`:8554` וב־`:8555` נשאר פתוח.
- **SpoolLink ו־RFID**: תיקון התנגשות `SET_SPOOL_ID` ב־`extended-afc` והסרת רווחים מיותרים משמות חומרים ויצרנים (`#617`). רענון כרטיסים מהמטמון לפי Spoolman‏ (`#902`), שמירת תת־הסוג שבתג (`#366`), שיוך הסליל שנבחר ב־Fluidd‏ (`#617`) ותיעוד של `SPOOLMAN_CORS_ORIGIN` (`#703`). ב־OpenRFID נוספו מעברי צבע של OpenSpool‏ (`#818`), חומרי תמיכה של Bambu‏ (`#762`) וניקוי אופציונלי של סליל ללא תג (`#999`). כותב אופציונלי מטפל בתגי OpenSpool מסוג NTAG215 ו־NTAG216‏ (`#1030`).
- **מערכת**: שם מארח של ההתקן (`#979`), דילוג על צריבה בבקרים שכבר מעודכנים (`#1024`), שרת בקרה מותאם אישית ל־Tailscale, כגון Headscale‏ (`#517`), ויומן אבחון SSH בכונן USB‏ (`#1031`).
- **שפות מסך המגע**: פולנית, איטלקית ופורטוגזית אירופית (`#1007`,‏ `#917`). הקובץ הבינארי המקורי `gui` נשאר כפי שהוא.

### הגדרות קושחה חדשות מסבב 6 {#new-wave-6-firmware-config-settings}

| אזור | מפתח או מזהה | פקד | ברירת מחדל |
|---|---|---|---|
| אינטרנט | `host_power_actions` | אתחול וכיבוי המארח מתוך Fluidd‏ (`true` / `false`) | `true` |
| גישה מרחוק | `protect_cameras` | הגנה על שידורי מצלמה (`true` / `false`) | `false` |
| גישה מרחוק | `vpn_login_server` | כתובת אופציונלית לשרת הבקרה של Tailscale‏ (`LOGIN_SERVER`) | — |
| רשת | `hostname_mode` / `hostname` | שם מארח (`stock` / `auto` / `override`) | `stock` |
| רשת | `mdns_hostname_alias` | כינוי לשם המארח ב־mDNS‏ (`true` / `false`) | `true` |
| זיהוי פילמנט | `rfid_tag_writer` | כתיבה לתגי RFID‏ (`true` / `false`) | `false` |
| זיהוי פילמנט | `rfid_clear_stale` | ניקוי סליל ללא תג (`true` / `false`) | `false` |
| רכיבי Snapmaker | `gui_language` | שפת מסך המגע (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| שילובים | `skip_current_mcu_flash` | דילוג על צריבה של בקר מעודכן (`true` / `false`) | `false` |
| שילובים | `spoolman_cache_reconcile` | ניקוי מטמון הכרטיסים של Spoolman‏ (`true` / `false`) | `true` |
| שילובים | `spoolman_keep_tag_subtype` | שמירת תת־הסוג שבתג (`true` / `false`) | `true` |
| שילובים | `spoolman_fluidd_assign` | שיוך הסליל שנבחר ב־Fluidd‏ (`true` / `false`) | `false` |
| שילובים | `panda_wait_cooldown` | המתנה לקירור של Panda Breath‏ (`enabled` / `disabled`) | `enabled` |
| העדפות הדפסה | `smart_flow_calibration` | כיול זרימה חכם (`disabled` / `enabled`) | `disabled` |
| העדפות הדפסה | `exhaust_manual_lock` | נעילה ידנית של מאוורר הפליטה (`disabled` / `enabled`) | `disabled` |
| העדפות הדפסה | `exhaust_min_speed` | מהירות מינימלית של מאוורר הפליטה (`0` / `10` / `20` / `30`) | `0` |
| כוונונים | `host_temperature_sensor` | חיישן הטמפרטורה בלוח הראשי (`disabled` / `enabled`) | `disabled` |
| כוונונים | `z_accel` | תאוצה בציר Z‏ (`stock` / `300` / `200` / `100`) | `stock` |
| כוונונים | `idle_timeout` | מגבלת זמן בחוסר פעילות (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| כוונונים | `gcode_arcs` | רזולוציית קשתות (`stock` / `fine`) | `stock` |
| כוונונים | `shaper_graphs` | תרשימי Input Shaper‏ (`disabled` / `enabled`) | `disabled` |

### תיקונים מסבב 6.1 ואימות מול `2.2.0.262` המקורי {#wave-61-polish-and-stock-220262-verification}

- **הגנה מפני כיבוי (`08-guard-power-during-print.patch`)**: ‏`/machine/reboot` ו־`/machine/shutdown` מחזירים `409` בזמן ש־`systemUpgrade.sh` או `rk_ota` פועלים, גם אם Klipper אינו נגיש או אם `protect_active_print` כבוי.
- **כינוי mDNS‏ (`07-mdns-hostname-alias.patch`)**: במצב שם מארח `stock` אין רישום של `U1.local`, כדי למנוע התנגשות בין מדפסות. במצבים האחרים `U1` המקורי מצביע לשם המארח של המערכת. ערכי `mdns_hostname` מותאמים אישית תמיד נרשמים.
- **כיול זרימה חכם (`15_flow_calibrator_end_result.patch`)**: מדלג על הכיול רק אם למכבש היעד יש `current_k`, ומתעד את הערך שהוחל.
- **ניתוח NDEF‏ (`12-add-ntag-raw-tag-access.patch`)**: הפענוח מחמיר רק כאשר `[components] rfid_tag_writer` מופעל, כדי שהמערכת תוכל להמשיך לקרוא תגים ישנים ומשוכפלים כשהוא כבוי.
- **אומת מול מערכת הקבצים הראשית של `2.2.0.262` המקורי (ב־Docker, ללא מדפסת)**: קובצי שם מארח, `matplotlib 3.8.2`,‏ `systemUpgrade.sh`,‏ `nginx -t` עם הגנה על כל ארבעת נתיבי המצלמה, הבנייה של `rsync 3.2.7` עם הטוען המקורי וטלאי `41-feature-generic-purifier` על `printer.cfg` ועל `printer_v2.cfg`.

## סנכרון עם מאגר המקור (`5f58921a`) ועדכון היישומים הכלולים {#upstream-sync-5f58921a-and-bundled-app-updates}

- **מוזג `upstream/develop`‏ (`5f58921a`)**: כולל את `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen‏ `1.1.6`** (אחרי `1.1.5`): כולל תיקונים לסיום פילמנט ב־U1, לבורר ראש ההדפסה במסך הבית, למיפוי ממושך של המשטח ולניסיונות חיבור חוזרים.
- **`prometheus-klipper-exporter` ‏`v0.18.0`** (`61658f12`): כולל את המודול האופציונלי `snapmaker_purifier` למדדי המכסה העליון.
- **Mainsail‏ `v2.20.0`‏ (`#1039`)**: משלב את הקומיט `1f26f66b`.
- **DragonBreath‏ `v1.1.22`**: מחזיר את עקומת הטמפרטורה המקורית של NTC (מתקן סטייה של כ־2°C) ומסנן קפיצות בודדות ב־ADC של PTC באמצעות חציון של שלוש דגימות.
- **דיווח בכותב תגי RFID‏ (`#1030`)**: משלב את הקומיט `01f49801`. ‏`FILAMENT_TAG_PEEK` מדווח על תג חסר ועל כשלי קריאה במסוף, בלי להציג חריגות במסך ה־U1. ‏`FILAMENT_TAG_WRITE` ממתין עד `30 s` לבדיקת התג.
- **תמיכה בקריאת NTAG213‏ (`#1033`)**: ‏`13-read-ntag213.patch` נעצר בעמוד 45, אלא אם התג מזדהה כ־NTAG215 או NTAG216. ראו [תמיכה ב־RFID](design/rfid.md).
- **ניקוי ב־SpoolLink כשאין תג (`#1034`)**: ‏**ניקוי סליל כשאין תג** (`[spoolman] clear_missing_card`, ברירת המחדל היא `true`).
- **תיעוד שחזור צריבה (`#1037`)**: משלב את הקומיט `37437566` ב[מדריך ההתקנה](install.md).
- **מפתחות מארח ל־SSH‏ (`30-feature-ssh`)**: דוחה מפתח מארח Ed25519 שמוגדר כקישור סמלי ואוכף את `root:root` ואת `0600`.
- **עדכוני קושחה מהמזלג בלבד**: הבנייה ותהליך האתחול דוחים מראות ממאגר המקור. ברירת המחדל של `fork_upgrade` היא `auto`. ראו [שדרוג קושחה](firmware_upgrade.md).
- **עדכוני קושחה מודולריים מפוצלים (`04-modular-updates`)**: עיגון שכבות לקריאה בלבד על `BASE_VERSION` זהה, החלפת יישומים במחיצת הנתונים בלבד, חזרה לגרסה קודמת לאחר שני אתחולים ללא אישור וניקוי בעת שחזור מ־USB. ראו [עדכוני קושחה מודולריים מפוצלים](modular_updates.md).

## ממשק Snapmaker U1 Studio, תיעוד ללא חיבור לרשת וערכות נושא ל־Fluidd ול־Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [הגדרות הקושחה](firmware_config.md) עוצבו מחדש עם ערכות נושא כהה ובהירה של U1 Studio, סרגל ניווט שמותאם לגודל התצוגה, תפריט פקודות (`/` או `Ctrl+K`/`⌘K`), כרטיסי טלמטריה (מערכת, רשת, שחיקת eMMC וזיכרון), סינון לפי שינויים ולפי קטגוריה, תרשים להחלפת מחזיקי RFID ב־`T0–T3` וחלונית הרצה עם קוצב זמן ויומן חי.
- נוסף תיעוד לשימוש ללא חיבור לרשת. `scripts/build_docs_bundle.py` אורז אותו לתוך `docs-bundle.json` (תיעוד למפעילים ומפתח נושאים מלא) ו־`docs-reference.json` (מסמכי פיתוח ועיצוב, הנטענים לפי הצורך). מעבד Markdown שמשתמש רק ב־DOM ומוגן מפני XSS מציג אותו בדף **עזרה ותיעוד** ובחלונית עזרה לפי הקשר.
- נוספו ערכות נושא של U1 Studio ל־Fluidd ול־Mainsail‏ (`[web] theme`: ‏`u1-dark`,‏ `u1-light` או `stock`. ברירת המחדל `u1-dark`). כפתור עצירת החירום נשאר אדום כהה עם ניגודיות גבוהה. התאמות משתמש ב־`.theme/` וב־`.fluidd-theme/` ממשיכות לחול, ובשני היישומים מופיע הלוגו `u1.svg` עם ארבעה ראשי הדפסה.

## בעיות מוכרות ב־`2.2.0` ממאגר המקור {#known-220-upstream-issues}

- **ניתוק של HelixScreen‏ (`#1012`,‏ `#1021`)**: בעיות פתוחות במאגר המקור מתארות ניתוקים של HelixScreen‏ (`disconnected`) או כשל בחיבור ובעדכון בבניות מתגלגלות של `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`,‏ `v2.2.0-paxx12-develop-12cdc9c`). סבב 4 מוסיף את `03-fix-klippy-ready-state.patch` ב־`12-patch-moonraker` כדי לתקן מצב תחרות בין `notify_klippy_ready` ל־`_klippy_started` שחשף את `startup` בעת הודעות מוכנות. בדקו את HelixScreen במדפסת לפני הפעלת `gui: helixscreen`.
- **ניתוקים לסירוגין מהרשת (דיווחים ב־`#973`)**: כמה משתמשים דיווחו על ניתוקי Wi-Fi או רשת כל 2–3 דקות ועל קפיצות בזמן התגובה של ping מעבר ל־`3000 ms` בבניות `2.2.0.262`. משתמשים אחרים דיווחו על חיבור תקין. בדקו את יציבות החיבור במדפסת היעד לפני הדפסות ממושכות.
- **כוונוני TMC מול פיצוי על רעידות המנוע (טרם נבדק)**: ‏`32-feature-klipper-tweaks` (`tmc_autotune.cfg` ו־`tmc_current.cfg`) דורס פרמטרים של דרייברי TMC2240 ו־TMC2209 בלוחות עם TMC (מוסתר בלוחות `gd32h757`. ראו [כוונוני Klipper](tweaks.md) ו[גרסאות המדפסת](design/printer_versions.md)). השילוב בין הערכים החלופיים לפיצוי הרעידות של `2.2.0` טרם אומת על חומרה.
- **זיהוי הצטברות חומר עם `[camera] internal: paxx12` (טרם נבדק)**: כאשר `[camera] internal` הוא `paxx12`,‏ `60-app-camera` מפעיל את `lmd` עם `libv4l2-imposter.so` (`1920x1080`‏ NV12 דרך `/tmp/capture-mipi-raw.sock` ו־`/dev/video11`). זיהוי הצטברות החומר של `2.2.0` המקורי טרם אומת עם שירות הדמיית המצלמה `paxx12`.

## רשימת בדיקות בטיחות למדפסת {#printer-safety-verification-checklist}

השלימו את הבדיקות האלה במדפסת בדיקה לפני שימוש שוטף בבנייה של המזלג.

### בדיקות פתוחות לגרסה 1.2.0 {#pending-120-checks}

- יש לבדוק את העברת מפתחות SSH ואת ההתחברות לאחר הפעלה מחדש. לפני חזרה לגרסה `1.1.0` יש להכין דרך התחברות חלופית כי גרסה זו מחפשת את המפתחות במיקום הישן.
- יש למדוד את קצב הפריימים של המצלמה הפנימית. לאחר שמירת הגדרות ה־Wi-Fi יש לוודא שרק ל־`root` יש גישה אל `/oem/.hook-tmp` ושחיבור ה־Wi-Fi מתחדש לאחר הפעלה מחדש.

### בדיקות פתוחות לגרסה 1.1.0 {#pending-110-checks}

בדיקות אלה דורשות אישור מפעיל ומדפסת פיזית. בדיקות מקומיות ואמולציה אינן מספיקות לאימותן.

- בדקו התחברות ל־Fluidd, מצלמות מוגנות, את המסך המרוחק ואת הגדרות הקושחה עם Moonraker פועל ומושבת. ודאו ששחזור HTTPS ואימות לקוחות עובדים.
- התקינו עדכון מודולרי מעל גרסת בסיס ישנה יותר. בדקו אישור עדכון, חזרה לגרסה הקודמת לאחר כשל באתחול, שחזור מ־USB, התחברות מחדש ל־Wi-Fi והרשאות להתקני USB.
- השוו זמני החלפת ראש לאחר החלפה שנכשלה. בדקו הזרמת חומר להכנה, טמפרטורה לאיפוס מדויק בציר Z, ניגוב דיזה, פליטת חומר, כיול זרימה חכם ושחזור מצב המאוורר אחרי סיום וביטול.
- בדקו קירור דרייברים בלוחות נתמכים, חשיפה ידנית של המצלמה, זיהוי הצטברות חומר בדיזה, שפות מסך המגע וחיבור מחדש של HelixScreen.
- תעדו שיאי צריכת זיכרון בזמן מנוחה ובזמן הדפסה בעת העברות Syncthing. השוו את צריכת הזיכרון במדפסת כשהתכונה ״שאלה לבינה מלאכותית״ מופעלת וכשהיא כבויה. מדדו בנפרד את צריכת הזיכרון בדפדפן.

### צריבת בקרים {#mcu-flashing}

- ודאו שפרופיל היעד נבנה בלי טלאים שהוחלו בהתאמה חלקית ובלי טלאים שנדחו (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` וכן כל פרופיל תוסף רלוונטי).
- שמרו תמונה תקינה של קושחת המקור או של גרסת `.bin` קודמת בכונן USB בפורמט FAT32 לצורך שחזור.
- לאחר עדכון מקומי מ־USB, ודאו ש־`mcu0` וכל הבקרים של ראשי ההדפסה המחוברים (`head0`–`head3`) מדווחים על הגרסאות הצפויות וש־Klipper מגיע ל־`ready` ללא כשלי `check-restore` באתחול.

### תנועה {#motion}

- בדקו איפוס מיקום ב־`G28` ועגינה ויציאה מהעגינה בכל ארבעת ראשי ההדפסה. בדקו שאין תקלות שווא בחיישני החניה (`#938`).
- בדקו השהיה והמשך כשמדלגים על פריט (`#869`). בדקו גם שיש מרווח תנועה מספיק בעת השהיה והמשך של הדפסה לפי פריטים, לאחר שכבר הודפס פריט גבוה (`#763`).
- בלוחות עם TMC שמופעל בהם `tmc_autotune.cfg` או `tmc_current.cfg`, הריצו הדפסות קצרות ובדקו דילוג צעדים, הסטת שכבות, רעש חריג או התחממות חריגה של המנועים עם פיצוי הרעידות של `2.2.0`. ודאו שלוחות `gd32h757` אינם טוענים הגדרות TMC.

### טמפרטורה ומאווררים {#thermal-and-fans}

- ודאו שקריאות הטמפרטורה של המשטח ושל הראש החם מדויקות בטמפרטורת החדר ובטמפרטורת היעד, וש־`Heated Bed Type` (`Stock` או `R3men Graphite Bed`) מתאים לחומרה המותקנת.
- בדקו את המעברים בין מהירויות המאוורר לקירור החלק ואת תזמון `M106` ו־`M107` בהחלפות ראש (`#787`).
- בדקו את `[fan_generic exhaust_fan]` ואת `[fan_generic circulation_fan]` (`#963`), ואת זיהוי נוכחות המכסה העליון לאורך הפעלות מחדש של Klipper‏ (`#989`).

### בדיקות לפני התחלת הדפסה {#print-start-gating}

- העלו קובצי G-code בתיקיות משנה, כולל קבצים עם מרכאות במטא־נתוני הפילמנט של תוכנת הפריסה ועם תמונות ממוזערות של UFP. ודאו שהמערכת מפענחת את התמונות ואת הפרמטרים לתחילת ההדפסה בלי שגיאות (`#750`,‏ `#960`,‏ `#971`).
- ודאו שהבדיקות לשילובי דיזות (`#929`) וההיתר לשימוש ב־PCTG עם `0.2 mm` (`#930`) תואמים למיפוי הצפוי של ראשי ההדפסה.
- ודאו שאי אפשר להפעיל את `afc-lite` ואת תוסף `afc` המלא יחד (`#962`) וש[פונקציות ההדפסה של Klipper](klipper_hooks.md) מופעלות ב־`PRINT_START`, ב־`PRINT_END` וב־`CANCEL_PRINT`.

### מניעת אובדן גישת SSH {#ssh-lockout}

- ודאו שהתחברות SSH קיימת כ־root פועלת ושהמפתחות הציבוריים נשמרים גם אחרי אתחול לפני המעבר למצב `pubkey_only`‏ (`#937`).
- בדקו התחברות עם מפתח בחלון מסוף חדש לפני שתסגרו חיבור פעיל כ־root.
- ודאו שאפשר להגיע ל[הגדרות הקושחה](firmware_config.md) דרך HTTP למקרה שתצטרכו את `Reset Extended to Defaults`.

### תצוגה {#display}

- תנו למסך המגע המקורי להיכנס למצב שינה ולהתעורר כמה פעמים. ודאו שתצוגת ה־LCD הפיזית חוזרת לפעול ללא שגיאות DRM או IOMMU שגורמות למסך שחור (`#896`).
- ודאו ש[גישה מרחוק למסך](remote_screen.md) (`/screen/stream`,‏ `#827`) מציגה ומעדכנת את התמונה גם כשהתאורה האחורית הפיזית דולקת וגם כשהיא כבויה.
- אם אתם בודקים את HelixScreen, עקבו אחר החיבור ל־Moonraker ול־Klipper בהפעלות מחדש ובזמני חוסר פעילות (`#1012`,‏ `#1021`). השאירו את `[camera] internal` על `paxx12` או `snapmaker` כדי ש־`lmd` יופעל.

### זיהוי פילמנט {#filament-identity}

- ודאו שכל ארבעת חריצי ההזנה מזהים תגי Snapmaker מקוריים ותגי OpenRFID אחרי אתחול והפעלה מחדש של Klipper‏ (`#1025`), ובדקו את סדר המחזיקים הפיזיים ואת התנהגות ההחלפה (`#942`).
- בדקו פענוח תת־סוגי Snapmaker (קודי `#999`‏ 9–18, ‏`Gradient` = 19 וברירת המחדל `Basic` לתת־סוג לא מוכר).
- אם אתם משתמשים ב־Spoolman, בדקו שתוקף הכרטיסים במטמון פג לאחר 14 ימים (`#1013`), שהחיבור מתאושש לאחר הפעלה מחדש של Spoolman‏ (`#748`) ושמיקום הסליל הטעון משוקף (`#987`).
