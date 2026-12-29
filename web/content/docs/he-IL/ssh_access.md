---
title: "גישת SSH"
---

# גישת SSH {#ssh-access}

החל מ־v1.2.0, ממשק המדפסת תומך בגישת SSH באופן מובנה.

עברו לפי הסדר `Settings` > `Maintenance` > `Root Access` > Agree (גללו מטה כדי לאשר) > `Open`.

שנו את מצב SSH מממשק האינטרנט של המדפסת:

1. פתחו את `http://<printer-ip>/firmware-config/` בדפדפן.
2. גללו לאזור גישת SSH ובחרו אחת מהאפשרויות:
   - `Enabled` – התחברות בסיסמה ובמפתח ציבורי
   - `Enabled (Public key only)` – התחברות במפתח ציבורי בלבד, התחברות בסיסמה מושבתת
   - `Disabled`

## הפעלת SSH באמצעות USB {#enabling-ssh-via-usb}

אם אי אפשר להשלים את ההגדרה הראשונית או לגשת למסך המגע או לממשק האינטרנט, למשל לאחר שימוש ב־`extended-recover.txt` או ב־`full-recover.txt`, ששניהם מאפסים את `[remote_access]` ‏`ssh` ל־`false`, תוכלו להפעיל SSH באתחול עם כונן USB בתבנית FAT32:

1. צרו בכונן USB בתבנית FAT32 קובץ ריק בשם `enable-ssh.txt`
   (גם `enable-ssh.txt.txt` מזוהה ב־Windows כאשר סיומות הקבצים מוסתרות).
2. חברו את כונן ה־USB למדפסת והפעילו אותה מחדש.
3. במהלך האתחול, `S49extended-config` מגדיר את `[remote_access]` ‏`ssh` ל־`true` בקובץ
   `extended2.cfg`, מוחק את קובץ ההפעלה רק אם קריאה חוזרת של `[remote_access]` ‏`ssh` מחזירה `true`, כותב יומן אבחון אל `enable-ssh-log.txt` בכונן ה־USB (חותמת זמן UTC, תוצאת הפעלת SSH וכתובות IPv4 ב־`eth0` וב־`wlan0`), ומסנכרן את הכונן. אם `extended2.cfg` אינו ניתן לפענוח או אם בקריאה חוזרת `ssh` אינו מחזיר `true`, ‏`enable-ssh.txt` נשאר בכונן ה־USB ו־`enable-ssh-log.txt` מתעד את השגיאה ומציע את `extended-recover.txt`.
4. המדפסת ממתינה ברקע עד 90 שניות לתשובה מ־Dropbear ולהקצאת כתובת IPv4. ביומן, `dropbear` מציין אם השירות מגיב ו־`ssh_enable` מציין אם ההגדרה הוחלה. המתינו 2 דקות מלאות לפני שתסירו את כונן ה־USB.
5. הסירו את כונן ה־USB ובדקו את `enable-ssh-log.txt` אם עליכם לאמת
   את התוצאה או למצוא את כתובת ה־IP של המדפסת.

`enable-ssh.txt` תמיד מגדיר את `ssh` ל־`true`. אם `ssh` הוגדר ל־`pubkey_only`, קובץ ההפעלה דורס את ההגדרה וניתן שוב להתחבר בסיסמה עד שתגדירו שוב את `Enabled (Public key only)` בממשק האינטרנט.

אפשר לשים את `enable-ssh.txt` לצד `extended-recover.txt` באותו כונן USB כדי לאפס את התצורה בלי לאבד גישת SSH. לפרטים ראו [הפעלה מחדש של SSH באמצעות USB](firmware_config.md#re-enabling-ssh-via-usb).

## פרטי התחברות {#credentials}

- משתמש: `root` / סיסמה: `snapmaker`
- משתמש: `lava` / סיסמה: `snapmaker`

במצב `Enabled (Public key only)` הסיסמאות האלה אינן מתקבלות. התחברו עם מפתח.

## הגדרת התחברות באמצעות מפתח ציבורי {#setting-up-public-key-login}

כדי להעלות את המפתח הציבורי נדרשת התחברות בסיסמה, לכן עשו זאת לפני המעבר ל־`Enabled (Public key only)`:

1. הגדירו את SSH ל־`Enabled` בממשק האינטרנט.
2. העתיקו את המפתח הציבורי למדפסת עבור כל משתמש שצריך גישה, באמצעות הסיסמה שלעיל:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` מוסיף את המפתח אל `~/.ssh/authorized_keys` במדפסת. הקובץ הזה מקשר לקובץ באחסון הקבוע (ראו [מפתחות מורשים](#authorized-keys)).
3. התחברו עם המפתח כדי לוודא שהוא פועל:

   ```bash
   ssh root@<printer-ip>
   ```

4. הגדירו את SSH ל־`Enabled (Public key only)` בממשק האינטרנט.

אם תעברו ל־`Enabled (Public key only)` לפני העלאת מפתח, לא תוכלו עוד להתחבר דרך SSH. השתמשו בממשק האינטרנט כדי להחזיר את SSH ל־`Enabled` והעלו מפתח.

## התחברות {#connecting}

```bash
ssh root@<printer-ip>
```

החליפו את `<printer-ip>` בכתובת ה־IP של המדפסת.

## מפתחות מורשים {#authorized-keys}

המפתחות הציבוריים מאוחסנים בתיקייה נפרדת לכל משתמש:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

רק `root` יכול לפתוח את `/oem/dropbear/`. הקושחה המקורית מעבירה בכל אתחול את הבעלות על כל מה שבתוך `/oem/printer_data/` אל `lava`, ולכן מפתחות `root` נשמרים מחוץ לה.

בהפעלה הראשונה של SSH, ‏`~/.ssh/authorized_keys` של כל משתמש נוצר כקישור סמלי לקובץ המתאים שלעיל, כך שמפתחות שנוספים שם נשמרים לאחר הפעלה מחדש. אם `~/.ssh/authorized_keys` כבר קיים כקובץ רגיל, הוא נשאר כפי שהוא ואינו מועבר ל־`/oem`.

גרסאות קודמות שמרו את מפתחות `root` בקובץ `authorized_keys_root` בתוך `/oem/printer_data/dropbear/`. בהפעלה הראשונה של SSH לאחר העדכון הקובץ מועבר אל `/oem/dropbear/`, וקישור סמלי `/root/.ssh/authorized_keys` אל הנתיב הישן מוחלף בקישור אל הנתיב החדש. ההעברה מתבצעת פעם אחת. `lava` יכל לכתוב לקובץ הישן, ולכן ודאו ש־`/oem/dropbear/authorized_keys_root` מכיל רק מפתחות שאתם מזהים.

הגדרת SSH מדלגת על קובץ מפתחות או תיקייה שהם קישור סמלי, ורושמת את הנתיב ביומן.

## מפתח מארח {#host-key}

מפתח המארח ed25519 שמור ב־`/oem/dropbear/dropbear_ed25519_host_key`, ורק `root` יכול לקרוא אותו. אם הוא לא קיים, הוא נוצר באמצעות `dropbearkey`. מפתח `dropbear_ed25519_host_key` שנשמר בעבר ב־`/oem/printer_data/dropbear/` מועבר לשם פעם אחת, בהפעלה הראשונה של SSH לאחר העדכון. אם אין כזה, מועבר במקומו המפתח שב־`/etc/dropbear/dropbear_ed25519_host_key`. בשני המקרים המדפסת שומרת על אותו מפתח מארח ולקוחות SSH אינם מציגים אזהרה על שינוי מפתח.

בשדרוג מגרסאות קודמות, מפתח המארח שהועבר נשמר קודם לכן ב־`/oem/printer_data/dropbear/`, ושם `lava` יכל לקרוא אותו. כדי ליצור מפתח חדש, מחקו את `/oem/dropbear/dropbear_ed25519_host_key`, ואת `/etc/dropbear/dropbear_ed25519_host_key` אם הוא קיים, והפעילו מחדש את SSH. לאחר מכן לקוחות SSH יציגו אזהרה על שינוי מפתח.

## שינוי סיסמאות {#changing-passwords}

כדי ששינויי סיסמה יישמרו לאחר הפעלה מחדש, הפעילו שמירת נתונים בין הפעלות. ראו [שמירת נתונים בין הפעלות](data_persistence.md).

## שיקולי אבטחה {#security-considerations}

- SSH מעניק גישה מלאה למערכת המדפסת
- הפעילו SSH רק ברשתות מהימנות
- כדאי להשבית את SSH כאשר אין בו צורך
- שנו את פרטי ההתחברות המוגדרים כברירת מחדל לאחר ההתחברות הראשונה או השתמשו באימות באמצעות מפתח ציבורי
