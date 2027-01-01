---
title: "בנייה מקוד המקור"
---

# בנייה מקוד המקור {#building-from-source}

## שכבות שינוי {#understanding-overlays}

ForgeU1 משנה את קושחת Snapmaker המקורית באמצעות שכבות שינוי. כל שכבה יכולה לבצע אחת או יותר מהפעולות הבאות.

- להחיל טלאים המשנים קובצי קושחה קיימים
- להעתיק קבצים נוספים למערכת הקבצים הראשית של הקושחה
- להריץ סקריפטים שמתקינים רכיבים בזמן הבנייה
- להפעיל תכונות בלי לשנות את קוד המקור של קושחת הבסיס

כל שכבה עומדת בפני עצמה וממוספרת כדי לקבוע את סדר ההחלה שלה. המבנה המודולרי מקל על הפעולות הבאות:
- להפעיל או להשבית תכונות באמצעות הוספה או השמטה של שכבות
- להוסיף שינויים מותאמים אישית בלי התנגשויות

לרכיבים חיצוניים, עיינו ב[שילובים עם צד שלישי](design/third_party.md).

לפרטים על ממשק ה־API של RFID חיצוני ועל המיפוי, עיינו ב[תמיכה ב־RFID חיצוני](design/filament_detect.md).

לתכונות התלויות בלוח הראשי, עיינו ב[גרסאות המדפסת](design/printer_versions.md).

## דרישות מוקדמות {#prerequisites}

- Git עם תמיכה בתת־מודולים
- Docker כשהשירות שלו פועל

הסקריפט `./dev.sh` בונה ומפעיל קונטיינר Debian Trixie עם כלי הבנייה המקומיים והמהדרים ל־ARM64 שמשמשים לבניית הקושחה. הוא אינו מריץ מערכת Debian על ARM64.

ב־Windows השתמשו ב־WSL2 עם שילוב Docker Desktop ושמרו את העותק של המאגר במערכת הקבצים של Linux בתוך WSL, למשל ב־`~/src`. המפעיל `./dev.sh` בודק את סוג מערכת הקבצים של העותק ועוצר לפני הפעלת Docker אם WSL משתמש במערכת קבצים שמחוברת מ־Windows‏ (`drvfs` או `9p`). העבירו את המאגר למערכת הקבצים של Linux בתוך WSL והריצו שוב את הפקודה. Git שומר את קובצי הטקסט עם סיומות שורה מסוג LF, כולל סקריפטים ללא סיומת קובץ. לפני יצירת תמונת squashfs, הבנייה נעצרת אם שורת ה־shebang בסקריפט שהוכן לבנייה מסתיימת ב־CRLF, או אם אי אפשר לסיים את סריקת מערכת הקבצים.

## מאגר קוד המקור {#source-repository}

בנו מתוך [המאגר של ForgeU1](https://github.com/bloodf/ForgeU1). אתר Next.js שמיועד ל־Vercel משתמש ב־`web/` ונפרס ל־[forgeu1.vercel.app](https://forgeu1.vercel.app). חבילות **עזרה ותיעוד** לשימוש במדפסת ללא חיבור לרשת מגיעות מ־`docs/` דרך `scripts/build_docs_bundle.py`.

### שימוש במראה של Codeberg {#using-codeberg-mirror}

כדי להוריד מ־[Codeberg](https://codeberg.org/paxx12-snapmaker-u1) את התלויות החיצוניות של `paxx12` למצלמה ולמסך, הגדירו ב־Git שכתוב של קידומת הכתובת `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

ההגדרה הגלובלית הזאת חלה על כל המאגרים שמשתמשים בקידומת שהוגדרה.

## התחלה מהירה {#quick-start}

בנו את הכלים והורידו את הקושחה:

```bash
./dev.sh make tools
./dev.sh make firmware
```

הבנייה מאמתת הורדות מול ערכי SHA256 קבועים מראש. היא מחליפה הורדה ששמורה במטמון רק אחרי שהקובץ החדש עובר אימות.

בנו את פרופיל ForgeU1 מסוג `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

תהליכי ההפצה מגדירים את `FIRMWARE_SOURCE_URL` לכתובת המאגר שבו הם פועלים, ותמונת הקושחה שומרת אותה ב־`/etc/FIRMWARE_SOURCE_URL`. הקובץ הזה חסר בבניות אחרות.

פתחו מעטפת בסביבת הפיתוח:

```bash
./dev.sh bash
```

## בדיקות {#tests}

הריצו את בדיקות ההורדה והמטמון בלי להוריד את הקושחה המקורית:

```bash
./dev.sh make test-downloads
```

הריצו את כל הבדיקות:

```bash
./dev.sh make test
```

היעד המלא מריץ בדיקות נסיגה להורדה, למטמון ולהגנות הבנייה. הוא בונה את כלי הקושחה ומוודא שתמונת הקושחה המקורית שנקבעה נשארת זהה ברמת הבתים לאחר חילוץ ואריזה מחדש. הוא מוריד את תמונת המקור אם היא עדיין לא במטמון. בדיקות הגנות הבנייה מכסות דחייה של מערכת קבצים ב־WSL וזיהוי שורת shebang עם CRLF בסקריפטים שהוכנו לבנייה.

ה־CI של בקשות המיזוג מריץ את הבדיקות האלה לפני בניית הפרופילים העדכניים של גרסת הפיתוח. ריצה חדשה של אותה בקשת מיזוג מבטלת את הריצה הקודמת. בקשות שונות נבדקות בנפרד.

## תוספים {#mods}

הארגומנט `PROFILE` מפוענח בתבנית `<firmware>[-<mod>]*`. הוא כולל שם קושחה אחד חובה ואחריו אפס שמות תוספים או יותר, וביניהם `-`. שם הקושחה בוחר שכבות מתוך `overlays/firmware-<firmware>/`, וכל שם תוסף מוסיף שכבות מתוך `overlays/mods/<mod>/`. אפשר לשלב תוספים, למשל `extended-devel`,‏ `extended-qemu` או `extended-devel-qemu`.

הריצו את `make mods` כדי להציג את רשימת הקושחות והתוספים הזמינים כעת.

עיינו ב[תוספים](mods.md) לכללי בחירת שמות ותרומת תוסף משלכם.

## שכבות שינוי {#overlays}

שכבות השינוי מחולקות לקטגוריות לפי תחום הפעולה שלהן והתוספים בבנייה. המספר של כל שכבה קובע את סדר החלתה בקטגוריה שלה.

### קטגוריות של שכבות שינוי {#overlay-categories}

- **common/** – שינויים בסיסיים בכל בניות הקושחה
- **firmware-\<name\>/** – שינויים הספציפיים לקושחה מסוימת, למשל `firmware-extended/`
- **mods/\<name\>/** – שכבות אופציונליות שאפשר לשלב. מפעילים אותן בהוספת `-<name>` ל־`PROFILE`, למשל `mods/devel/`

## אפשרויות בנייה {#build-options}

- `extended-devel` – הוספת שכבות התוסף `devel` מתוך `overlays/mods/devel/`
  - לדוגמה `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` – הוספת שכבות התוסף `qemu` מתוך `overlays/mods/qemu/` (תמיכה בחיבור eth0 בזמן פעולה ומיפוי virtio-touch ב־hwdb לסביבת הפיתוח ב־QEMU)
  - לדוגמה `./dev.sh make build PROFILE=extended-qemu`
  - פרופילי QEMU משתמשים ב־gzip עבור SquashFS כי ליבת האמולטור שנקבעה אינה יכולה לעגן תמונות Zstandard. פרופילי המדפסת ממשיכים להשתמש ב־Zstandard.
  - כדי שהדפדפן יקבל הפעלות חדשות לאחר הכניסה, QEMU שומר על שעת המחשב המארח שמתקבלת מהשעון הווירטואלי.
- `extended-afc` – **ניסיוני. כלול בהפצות ForgeU1.** הוספת שכבות התוסף `afc` מתוך `overlays/mods/afc/`. התוסף משלב את [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) המלא עבור חומרת AFC פיזית, כולל רכזות, מאגרים ובקרת נתיבים דרך אפיק CAN. ראו [תוסף AFC ניסיוני](#experimental-afc-mod) בהמשך.
  - לדוגמה `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` – **ניסיוני. כלול בהפצות ForgeU1.** הוספת התוסף המתוחזק `multiace` מתוך `overlays/mods/multiace/` לתמיכה ב־Anycubic ACE. זהו פרופיל נפרד מ־`extended-afc`.
  - לדוגמה `./dev.sh make build PROFILE=extended-multiace`

### תכונות תוסף הפיתוח {#devel-mod-features}

קושחה שנבנתה עם התוסף `devel` כוללת כלי פיתוח נוספים:

**מנהל החבילות Entware**

> Entware נחשב לרכיב שאי אפשר לתת בו אמון רב,
> וייתכן שיוסר בכל שלב בעתיד ללא הודעה מוקדמת.

תוסף הפיתוח כולל תמיכה ב־Entware להתקנת חבילות נוספות. לאחר אתחול קושחת הפיתוח, אתחלו את Entware:

```bash
entware-ctrl init
```

פעולה זו מגדירה את סביבת Entware ב־`/userdata/extended/entware` ומתקינה את חבילות האתחול.

פקודות נוספות של entware-ctrl:

- `entware-ctrl start` – הפעלת Entware (עיגון ‎/opt)
- `entware-ctrl stop` – השבתת Entware (ביטול העיגון של ‎/opt)
- `entware-ctrl nuke` – הסרה מלאה של התקנת Entware

לאחר האתחול, השתמשו ב־`opkg` כדי להתקין חבילות ממאגר Entware.

### תוסף AFC ניסיוני {#experimental-afc-mod}

> **ניסיוני**: ForgeU1 אינו מתחזק את התוסף `afc` (ראו
> [תוספים](mods.md#rules)), ולכן הוא עלול להפסיק לעבוד או להימחק בכל שלב ללא
> הודעה מוקדמת. הוא מופץ עם ForgeU1 כפרופיל אופציונלי ונשאר
> מושבת בהגדרות הקושחה עד שמפעילים אותו במפורש.

[תחליף AFC Lite](afc-lite.md) נכלל בבנייה הרגילה `extended` ומספק שכבת תאימות לדיווח מצב בלבד. התוסף `afc` מוסיף את [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) **המלא** למדפסות עם רכיבי AFC פיזיים, כולל רכזות, מאגרים ובקרת נתיבים, המחוברים דרך אפיק CAN. הוא מבצע את הפעולות הבאות:

- משכפל את `AFC-Klipper-Add-On` ממאגר המקור בזמן הבנייה אל
  `/home/lava/AFC-Klipper-Add-On`.
- מוסיף כללי udev שמפעילים את שבב אפיק ה־CAN המובנה במהירות 1 Mbps כדי לאפשר תקשורת עם
  בקרי AFC חיצוניים. עיינו ב־[`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) להוראות חיווט וצריבת הבקרים.
- מחיל טלאים על מנתח המטא־נתונים של קובצי G-code ב־Moonraker ועל מנגנון הטיפול של Klipper במכבשים
  כדי לתמוך במכבשים הווירטואליים של נתיבי AFC.
- מוסיף את המתג **הפעלת התוסף AFC-Klipper-Add-On** תחת
  **שילובים** בהגדרות הקושחה דרך Fluidd או Mainsail. המתג מפעיל את תוכנית ההתקנה של AFC-Klipper-Add-On כדי לשלב אותו ב־Klipper. הוא כבוי כברירת מחדל גם בבניות `extended-afc`. אפשר להפעיל רק אחד מבין AFC Lite והתוסף המלא. הפעלת התוסף המלא מסירה את הגדרות AFC Lite. כדי להפעיל את AFC Lite כשהתוסף המלא פעיל, יש להשבית תחילה את התוסף המלא.

### מבנה התיקיות {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### מבנה שכבת שינוי {#overlay-structure}

כל תיקיית שכבה יכולה להכיל:

- `patches/` – קובצי טלאים שמוחלים על הקושחה שחולצה
- `root/` – קבצים שמועתקים למערכת הקבצים הראשית של הקושחה
- `scripts/` – סקריפטים שרצים במהלך בניית הקושחה
- `pre-scripts/` – סקריפטים שרצים לפני תהליך הבנייה הראשי

### סדר ההחלה {#application-order}

השכבות מוחלות בסדר הזה:

1. כל השכבות מתוך `common/` (לפי סדר מספרי)
1. שכבות ספציפיות לקושחה מתוך `firmware-${firmware}/` (לפי סדר מספרי)
1. לכל `-${mod}` ב־`PROFILE`, לפי הסדר שניתן, שכבות התוסף מתוך `mods/${mod}/` (לפי סדר מספרי)

### פונקציות של Firmware Config {#firmware-config-functions}

שכבות מוסיפות רשומות לדף Firmware Config באמצעות קובצי YAML בתיקייה `/usr/local/share/firmware-config/functions/`. בכל טעינת דף מוערכים `get_cmd` ו־`if` של כל רשומה, ו־Firmware Config פועל תחת מגבלת זיכרון של 96 MB, ולכן עדיפות צורות שאינן מפעילות תהליך:

- `get_cmd` שהוא בדיוק `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` נקרא בתוך התהליך עצמו (אותו מפענח ואותן ברירות מחדל כמו בסקריפט).
- `if` שמשתמש ב־`config` משווה ערך מתוך `extended2.cfg` בלי להריץ פקודה.

מקטעי סטטוס, הגדרות, פעולות, פעולות מהירות וקישורים מוצגים רק כאשר ה־`if` האופציונלי שלהם מתקיים. תנאי הוא אחד מאלה:

```yaml
# פקודת shell, אמת כאשר היא מסתיימת בקוד 0
if: test -e /var/run/printer-v1

# ערך הגדרה. `default` חל כאשר המפתח אינו מוגדר (ריק אם הושמט),
# `file` קורא קובץ הגדרות אחר מ־extended2.cfg וחייב להיות נתיב מוחלט
if: {config: [components, upgrade], default: none, is: stable}

# `is` מתאים לכל ערך מרשימה, `not` לאף אחד מהם
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: כל התנאים ברשימה מתקיימים. `all:` זהה לרשימה רגילה
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: לפחות תנאי אחד מתקיים. אפשר לקנן `any` ו־`all`
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` ו־`all` עוצרים בתנאי הראשון שקובע את התוצאה, ולכן שימו בדיקות הגדרה לפני פקודות. רשימה רגילה מותרת רק ברמה העליונה; בתוך `any` או `all` השתמשו ב־`all:`.

ערכים מושווים כטקסט. ערכים בוליאניים של YAML הופכים ל־`true` ול־`false`, לכן הקיפו במירכאות את `yes`, `no`, `on` ו־`off` כאשר קובץ ההגדרות מכיל מילים אלה.

רשומה מוסתרת, והסיבה נרשמת ביומן, כאשר התנאי שלה אינו תקין או שאי אפשר להעריך אותו, למשל בגלל מפתח לא מוכר, רשימה ריקה, פקודה שנמשכת יותר מ־5 שניות או קובץ הגדרות שלא ניתן לפענח. מקטע סטטוס עם `if` מוסתר גם כל עוד לאף אחד מהפריטים שלו אין ערך.

התנאי נבדק שוב לפני הרצה של הגדרה או פעולה, כך שדף פתוח אינו יכול להריץ רשומה שכבר אינה זמינה. `if` מחליף את `if_cmd`, את `if_config` ואת ה־`condition` של קישורים. רשומה שעדיין מכילה אחד מהמפתחות האלה מוסתרת ונרשמת ביומן.

### שילוב טלאים ממאגר המקור של Klipper {#integrating-upstream-klipper-patches}

השכבה `11-patch-klipper` תחת `firmware-extended/` מעבירה שינויים חדשים ממאגר Klipper לגרסה שבקושחה. כדי להוסיף טלאים:

1. **הורידו את הקומיט כטלאי מ־GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   הוסיפו `.patch` לכתובת של קומיט ב־GitHub כדי להוריד אותו כטלאי.

2. **השתמשו בשם עם קידומת סדר ומזהה הקומיט:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **שמרו בנתיב היעד בתוך השכבה:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   התיקייה `patches/` ממופה לשורש הקושחה, ולכן `patches/home/lava/klipper/` מחילה טלאים על `/home/lava/klipper/`, שם מותקן Klipper.

4. **ערכו את הטלאי והסירו מקטעים שאינם רלוונטיים:**
   קומיטים ממאגר המקור כוללים לעיתים קרובות שינויים ב־`docs/` ובהגדרות שאינם חלים כאן. הסירו את המקטעים האלה והשאירו רק את השינויים בקוד Python ב־`klippy/`.

5. **תעדו בקובץ README של השכבה:**
   עדכנו את `11-patch-klipper/README.md` עם קישורים לקומיטים ממאגר המקור.

## מבנה הפרויקט {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## תצורה {#configuration}

ערכו את `vars.mk` כדי להגדיר את קושחת הבסיס ואת הליבה.

## חילוץ קושחה {#extract-firmware}

כדי לחלץ ולבדוק את קושחת הבסיס:

```bash
./dev.sh make extract
```

פלט: `tmp/extracted-<version>/` (ה־`FIRMWARE_VERSION` מתוך `vars.mk`)

## שדרוג קושחה {#upgrade-firmware}

כדי לבנות ולפרוס קושחה ישירות למדפסת מחוברת:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

לדוגמה:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

כברירת מחדל, הסקריפט משתמש ב־`snapmaker` כסיסמת SSH. כדי להשתמש בסיסמה אחרת:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## תהליך ההפצה {#release-process}

הפרויקט משתמש ב־GitHub Actions ובמספור גרסאות סמנטי (`vMAJOR.MINOR.PATCH`) להפצות:

1. הוסיפו סעיף לגרסה ב־[CHANGELOG.md](../CHANGELOG.md), או אפשרו ל־`scripts/generate_changelog.py` למיין את הקומיטים מאז התג הסמנטי הקודם
2. דחפו תג גרסה כמו `v1.0.0` על `main`, או הפעילו ידנית את `.github/workflows/release.yaml`
3. פרופילי ForgeU1‏ (`extended`,‏ `extended-afc`,‏ `extended-multiace`), השכבות המודולריות ומניפסט היישומים נבנים
4. הערות גרסה ממוינות וסכומי אימות נוצרים ומתפרסמים ב־GitHub Releases

## כלים {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` – כלי לחבילות קושחה של Android
- `img_maker` – יצירת תמונות Rockchip
- `img_unpack` – חילוץ תמונות Rockchip
- `mkkrnlimg` – יצירת תמונות ליבה

### upfile {#upfile}

כלי לחילוץ קושחה מקובצי עדכון של Snapmaker.
