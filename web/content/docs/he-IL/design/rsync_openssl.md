---
title: "rsync ו־OpenSSL"
---

# rsync ו־OpenSSL {#rsync-and-openssl}

הסיבה ש־ForgeU1 בונה את rsync מקוד המקור, והתנאים שהבנייה חייבת לקיים.

## מיקום הקבצים {#where-it-lives}

- מתקין: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (בונה את rsync 3.2.9 מארכיון קוד המקור של הפרויקט ומתקין את הקובץ הבינארי ב־`/usr/local/bin/rsync`).
- הערות על השכבה: `overlays/firmware-extended/01-system-utils/README.md`.
- בדיקה: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (בדיקת קישור ספריות מול מערכת הקבצים הראשית של קושחת המקור והרצת `qemu-aarch64`, ללא מדפסת).

## התקלה (‎#632) {#the-bug-632}

הקושחה מספקת את OpenSSL 3.2.1. מערכת הקבצים הראשית שלה כוללת רק את `libcrypto.so.3`. אין `libcrypto.so.1.1` בשום מקום במערכת הקבצים המקורית (נבדק בחילוץ הקושחה המקורית `U1_2.1.2.159` באמצעות `scripts/extract_squashfs.sh`).

קובץ ה־rsync הבינארי שהשכבה התקינה בעבר הגיע מארכיון CentOS 8 aarch64 שהוכן מראש ב־`download.samba.org` (`rsync-3.2.7.tar.gz`,‏ SHA-256‏ `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). ‏CentOS 8 כולל את OpenSSL 1.1, ולכן הקובץ הבינארי הודר מול OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

ונשמרת בו דרישת הגרסה `OPENSSL_1_1_0`. במדפסת הוא נכשל בדיוק כפי שדווח ב־‎#632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

ואחרי יצירת קישור סמלי מ־`libcrypto.so` ל־`libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

קישור סמלי אינו פותר את התקלה, כי הסמלים בגרסאות שנדרשות לקובץ אינם קיימים ב־OpenSSL 3. ב־`download.samba.org` אין קובץ rsync מוכן ל־aarch64 שנבנה מול OpenSSL 3. הבניות החדשות יותר שם הן רק ל־x86_64, ל־macOS ול־Cygwin. כדי לתקן את התקלה יש לבנות את הקובץ הבינארי.

## התנהגות לאחר התיקון {#behaviour-after-the-fix}

`rsync_install.sh` מוריד את ארכיון **קוד המקור** של הפרויקט (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`,‏ SHA-256‏ `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, תואם לסכום הביקורת שפרסם פרויקט המקור עבור ארכיון גרסה `v3.2.9`), שומר במטמון בתור `rsync-src-3.2.9.tar.gz` (רשומה נפרדת מרשומת הקובץ הבינארי הישן `rsync-3.2.7.tar.gz`) ומהדר ליעד באמצעות כלי ה־aarch64 של המאגר מול קובצי הפיתוח של OpenSSL 3 ל־arm64 מתמונת הבנייה (`libssl-dev:arm64`, שכבר מותקנים באמצעות `.github/dev/Dockerfile`).

שלוש דרישות שנאכפות על ידי הסקריפט או הבדיקה:

1. **הקובץ הבינארי מקושר ל־OpenSSL שמסופק בקושחה.** הקובץ
   שנבנה מציין את `NEEDED libcrypto.so.3` (ורק את `libc.so.6` בנוסף) ואת דרישת הגרסה `OPENSSL_3.0.0`, שהקובץ המקורי `libcrypto.so.3` (OpenSSL 3.2.1) מספק. המתקין מסרב להתקין קובץ שאינו מקושר ל־`libcrypto.so.3` או שעדיין מקושר ל־`libcrypto.so.1.1`. כך שינוי עתידי בסביבה יכשיל את הבנייה לפני הפצה של קובץ שאינו יכול לעלות.
2. **הבנייה אינה מקשרת ספריות נוספות ממחשב הבנייה.** כל
   ספרייה אופציונלית שאינה נכללת בקושחה (xxhash,‏ zstd,‏ lz4,‏ ACLs ו־xattrs) מושבתת במפורש בשלב ההגדרה. העותקים הכלולים של popt ו־zlib נבחרים באמצעות `--with-included-popt --with-included-zlib` כדי שהבנייה לא תקשר את הספריות הדינמיות `libpopt` או `libz` מהמארח. גם הקובץ הבינארי הקודם לא קושר אליהן, ולכן היכולות נשארות זהות. `rsync --version` מציג את `openssl-crypto` ואת רשימת סכומי הביקורת `md5 md4 sha1 none` כפי שהציג בעבר.
3. **הקובץ הבינארי נשאר קטן ומיועד לארכיטקטורת היעד בלבד.** סמלים מוסרים מהקובץ באמצעות
   כלי ההידור ליעד `strip` (לפי אותה מוסכמה של `01-v4l2-mpp.sh` ב־`60-app-camera`), ובדיקת מערכת הקבצים הסופית ב־`create_firmware.sh` דוחה קבצים בינאריים שאינם ל־ARM.

`libcrypto.so.3` של Debian עצמו זקוק ל־`libz` ול־`libzstd` בשלב הקישור, ולכן הבנייה מעבירה את `-Wl,-rpath-link,<multiarch-lib-dir>`. הדגל חל רק בשלב הקישור. הקובץ הבינארי אינו שומר rpath, ובזמן ריצה נטען `libcrypto.so.3` של הקושחה (מ־Buildroot), שדורש רק `libc.so.6`.

## אימות {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` פועל ללא מדפסת. הוא בודק את רשומות `NEEDED` ואת כל דרישות הגרסה של `GLIBC_*` ו־`OPENSSL_*` מול ספריות מערכת הקבצים הראשית המקורית. הוא מריץ את `rsync --version` תחת `qemu-aarch64` עם מערכת הקבצים המקורית כ־sysroot ועורך בדיקת סנכרון מעשית של `rsync -a --checksum` (תוכן, קישור סמלי והרצה חוזרת ללא שינויים). אם מעבירים את הקובץ הבינארי הישן כארגומנט שלישי, הבדיקה כוללת גם ביקורת שלילית. הקובץ הישן חייב להיכשל באותה סביבת בדיקה עם שגיאת `libcrypto.so.1.1` שתועדה ב־‎#632, כדי לוודא שהבדיקה מזהה את התקלה.
