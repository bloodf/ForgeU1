---
title: "פורמט RFID ומבנה הקורא"
---

# פורמט RFID ומבנה הקורא {#rfid-format--reader-design}

‏Snapmaker U1 מזהה אוטומטית תכונות פילמנט באמצעות קריאת תגי RFID שעל הסלילים. התגים נקראים כשפילמנט נטען למזין, והנתונים נמחקים עם הסרת הפילמנט.

**תמיכה בקושחה:**
- **קושחת היצרן:** ‏Mifare Classic 1K בפורמט הקנייני של Snapmaker
- **קושחה מורחבת:** תמיכה בתגים מותאמים דרך OpenSpool, ‏OpenRFID או קוראים חיצוניים

לפורמט התוכן של OpenSpool ולפירוט השדות, ראו [מבנה הפורמט של OpenSpool](openspool.md).

## קוראים {#readers}

התגים שכל שיטת זיהוי או קורא חומרה יכולים לזהות.

| קורא | יוצר | חומרה | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | תמיכה |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (מובנה, ברירת מחדל) | [Snapmaker](https://github.com/Snapmaker) | פנימית | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | פנימית | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| חיצוני – wasikuss: ‏[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | חיצונית, ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| חיצוני – baze: ‏[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | חיצונית, ESP32-C3 + PN532. צריבה דרך הדפדפן, [מארז להדפסה](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | – | - | – | – | – | – | ✅ | — |

**הערות:**

- ‏**SpoolLink** מציין שהקורא מדווח למדפסת את ה־UID של התג גם אם
  אין באפשרותו לקרוא את התוכן (פורמט לא מוכר, תוכן מוצפן או תג ריק). כך אפשר לזהות את הסליל דרך שיוך UID ב־[SpoolLink](../spoolman.md#apps).
- ‏Bambu ו־Creality מצריכים מפתחות הצפנה (ראו
  [הגדרת סלילי Bambu ו־Creality](#enabling-openrfid) בהמשך).
- קוראים חיצוניים נמצאים מחוץ למדפסת, למשל על תיבת ייבוש,
  ושולחים את התגים ל־U1 דרך הרשת. לשימוש בקורא כזה, הגדירו את מערכת זיהוי ה־RFID ל־**חיצונית**. רישיונות: wasikuss ‏MIT, ‏baze ‏CC BY-NC 4.0.

## אפליקציות {#apps}

אפליקציות מהקהילה ליצירה ולכתיבה של תגי פילמנט. הדרך המהירה לכתוב תג היא PrintTag-Web: פתחו את האפליקציה ב־Chrome ב־Android, הזינו את פרטי הפילמנט והצמידו לטלפון תג NTAG215/216. אפשר להשתמש גם בכל אפליקציה שכותבת NDEF עם JSON (סוג MIME ‏`application/json`).

| אפליקציה | יוצר | פלטפורמה | קריאה | כתיבה | תגי יצרן | קוד מקור | תמיכה |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ‏([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, כולל כל השדות המורחבים של U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (קוד מקור) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, ‏Snapmaker, ‏QIDI, ‏Anycubic, ‏Elegoo, ‏Creality | [GitHub](https://github.com/ni4223/SpoolPainter) ‏(GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![ארה״ב](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![האיחוד האירופי](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![עולמי](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>קוד הפניה של Snapmaker: ‏`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ‏([בטא ב־TestFlight](https://testflight.apple.com/join/Y4BmejQk) או בנייה מקוד המקור) | OpenSpool, ‏OpenTag3D, ‏ELEGOO, ‏Anycubic ACE. ‏UID בלבד עבור Mifare Classic ותגים לא מוכרים | OpenSpool, ‏OpenTag3D, ‏ELEGOO, ‏Anycubic ACE | ELEGOO, ‏OpenTag3D, ‏Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) ‏(AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![תמיכה](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [אפליקציית OpenSpool](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, ‏iOS | OpenSpool (שדות בסיסיים) | OpenSpool (שדות בסיסיים) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (קוד מקור) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android ‏(Chrome, ‏Web NFC) | OpenSpool, ‏OpenPrintTag | OpenSpool, ‏OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (קוד מקור) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), ‏iOS ‏([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, כל NDEF | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, כל NDEF | – | קוד סגור | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, ‏macOS, ‏Linux (מחשב שולחני. מומלץ קורא NFC בחיבור USB מדגם ACR122U) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) ‏(MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), ‏iOS ‏([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | קוד סגור | — |
| [SpoolSense ל־iOS](https://spoolsense.org/) | SpoolSense | iOS ‏([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, ‏TigerTag | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, ‏TigerTag | - | קוד סגור | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ‏([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, ‏TigerTag, ‏Anycubic ACE | OpenPrintTag, ‏OpenTag3D, ‏OpenSpool, ‏TigerTag, ‏Anycubic ACE | - | קוד סגור | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ‏([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), ‏Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, ‏OpenPrintTag, ‏OpenTag3D | OpenSpool (כולל `spool_id` ו־`subtype`) | – | קוד סגור | — |

**הערות:**

- קושחת ForgeU1 (או הקושחה המורחבת של פרויקט המקור) נדרשת כדי ש־U1 יקרא תגים מותאמים.
- ‏PrintTag-Web דורש Chrome ב־Android (ממשק Web NFC). הוא אינו יכול לקרוא או
  לכתוב תגים ב־iOS, ב־Chrome למחשב או בדפדפנים אחרים.
- השתמשו ב־**NFC Tools** כדי לבדוק את הסוג ואת רשומות ה־NDEF של תג קיים.
- אפליקציות שגם מקשרות תגים לסלילים ב־Spoolman מופיעות ב
  [שילוב Spoolman](../spoolman.md#apps).

## הפעלת OpenRFID {#enabling-openrfid}

מערכת הזיהוי OpenRFID היא חלופה לזיהוי תגי הפילמנט המובנה של Snapmaker, ומבוססת על פרויקט [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). היא מוסיפה תמיכה בסלילים מתויגים של כמה יצרנים.

להפעלה, פתחו את [ממשק הגדרות קושחה](../firmware_config.md), עברו אל **רכיבי Snapmaker ← זיהוי פילמנט** ובחרו **OpenRFID** או **OpenRFID (יצרן כללי תמיד)**.

- **OpenRFID** – הפילמנט מזוהה לפי יצרן וסוג. סלילים שאינם מוכרים ל־Snapmaker Orca מוסתרים בו.
- **OpenRFID (יצרן כללי תמיד)** – פועל כמו OpenRFID, אך מסמן את הסלילים בתור Generic כדי שיופיעו תמיד ב־Snapmaker Orca.
- **חיצונית** – משביתה את הקוראים המובנים כדי לאפשר שימוש ב[קוראים חיצוניים](#readers).

| מערכת | מופעלת כברירת מחדל | הערות |
|--------|-------------------|---------|
| Bambu | לא | נדרשת הגדרה נוספת (ראו בהמשך) |
| Creality | לא | נדרשת הגדרה נוספת (ראו בהמשך) |
| Anycubic | כן | - |
| Snapmaker | כן | - |
| Elegoo | לא | קריאת סלילים של Elegoo עם תג RFID אינה אמינה |
| [OpenSpool](https://openspool.io/) | כן | - |
| [OpenTag3D](https://opentag3d.info/) | כן | - |
| TigerTag | כן | פועל ללא חיבור לרשת |
| Qidi | כן | - |
| [SpoolEase](https://spoolease.io/) | לא | תגי NTAG NDEF. יש להפעיל את רכיב עיבוד התגים כדי להשתמש בהם |

**הגדרת סלילי Bambu ו־Creality**

לסלילים מתויגים של Bambu ו־Creality נדרשים מפתחות אימות. הוסיפו אותם לקובץ תצורת המשתמש של OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

לסלילי **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

סלילי "Support" של Bambu נטענים עם חומר הבסיס שמצוין בתג (`PETG`, ‏`ABS`, ‏`PA` או `PLA`) ועם סוג המשנה `Support`. אם לא מצוין שם החומר, משתמשים ב־`PLA`.

לסלילי **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

אתחלו את המדפסת אחרי העריכה.

**הפעלת מערכות תגים המושבתות כברירת מחדל**

פורמטים מסוימים של תגים מושבתים כברירת מחדל, למשל אם הקריאה שלהם אינה אמינה. כדי להפעיל אותם ב־`/oem/printer_data/config/extended/openrfid_user.cfg`, הסירו את התחילית `#` מרכיב עיבוד התגים:

```
# [elegoo_tag_processor]
```

גם תגי [SpoolEase](https://spoolease.io/) ‏(NTAG NDEF) נתמכים, אך אינם מופעלים כברירת מחדל. הוסיפו את רכיב העיבוד לאותו קובץ כדי להשתמש בהם:

```ini
[spoolease_tag_processor]
```

## מיפוי מחזיקי RFID {#rfid-holder-mapping}

תחת **זיהוי פילמנט**, ארבע המשבצות מציגות את תושבות הסליל הפיזיות במבט מלפנים (מצד מסך המגע) ואת ראשי ההדפסה המשויכים להן. בחרו שתי תושבות כדי לראות את השיוכים החדשים לפני ההחלה, ואז בחרו **החלת החלפה**. כל ראש הדפסה משויך לתושבת אחת בדיוק. הפקדים נשארים מושבתים עד שהדף קורא שוב את מפת השיוכים. אם ביומן כתוב שההגדרה נשמרה אך שירות לא הופעל מחדש, רעננו את הדף ואתחלו את המדפסת לפני הדפסה. החלפה חוזרת תבטל את ההחלפה הקודמת.

המפה נשמרת ב־`extended2.cfg` ואינה תלויה בספק הזיהוי שנבחר או במצב multiACE.

- **Snapmaker:** בקשה עבור ראש הדפסה קוראת את התושבת הפיזית המשויכת אליו,
  והתוצאה נשמרת תחת אותו ראש הדפסה.
- **OpenRFID:** הגדרות שנוצרות עבור חריצי הקורא מנתבות את האנטנה הפיזית
  שנבחרה לראש ההדפסה המשויך. הן נטענות אחרי `openrfid_user.cfg`, ולכן המיפוי בהגדרות קושחה גובר על מקטעים מותאמים של `slot_0_reader` עד `slot_3_reader` בקובץ הזה. שאר אפשרויות OpenRFID, כגון מפתחות לעיבוד תגים, נשארות בתוקף.
- **חיצונית:** האפשרות **ערוצי הקורא החיצוני** מופיעה רק כשנבחר זיהוי
  חיצוני. קוראים חיצוניים שולחים בדרך כלל את ראש ההדפסה המיועד בשדה ה־API ‏`channel`, וברירת המחדל משמרת התנהגות זו. בחרו **תושבת פיזית (החלת מיפוי)** רק אם הקורא החיצוני שולח את אינדקס התושבת.

שינוי מיפוי שומר אותו ומפעיל מחדש את Klipper. ‏OpenRFID מופעל מחדש גם הוא אם הוא פעיל. החילו שינויים רק כשלא מתבצעת הדפסה.

## עוצמת קורא RFID {#rfid-reader-power}

לבחירת ההגדרה המתאימה, ראו את [ההנחיות](../firmware_config.md#rfid-reader-power-slots-3-and-4).

תושבות 3 ו־4 חולקות שבב קורא אחד, וכך גם תושבות 1 ו־2. רק בחירת הסליל של האנטנה משתנה. כשתושבת 3 נבחרת, האנטנה של תושבת 4 עדיין עלולה לעורר את התג בתושבת 4. התג הזה עלול להתנגש עם התג הנכון או לענות במקומו. ב־[#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) תושבת 3 הושפעה מסליל מתויג בתושבת 4 עם תגי NTAG, ‏Mifare Classic ‏(Bambu Lab) ו־Snapmaker. הכיוון ההפוך לא נצפה כשהתג היה בצד מרכז הסליל, אבל עם סליל Snapmaker בתושבת 3, הפחתת העוצמה בתושבת 3 בלבד הפסיקה את הקריאה בתושבת 4. לכן מפחיתים את העוצמה בשתי התושבות יחד. הדיווח התייחס רק לתושבות 3 ו־4.

`reduced` מגדיר את אפשרות היצרן `rf_power` בתושבות 3 ו־4 ל־`low` (כרבע מהעוצמה המרבית: CWGsP 0x10 ו־CWGsN 0x4, ערכים שלפי הדיווח פעלו בחומרה). `stock` משאיר את הערכים כפי שהיו. ההגדרה חלה על זיהוי Snapmaker ו־OpenRFID ונשמרת ב־`extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

ערך חסר או לא תקין שקול ל־`stock` (אזהרה נרשמת ביומן). בכל פעם ש־Klipper עולה, `extended/klipper/rfid_slot34_reduced.cfg` מקושר לתצורת העוצמה המופחתת שנשמרה (בזיהוי Snapmaker בלבד) או מוסר. כשהעוצמה מופחתת, OpenRFID מחיל את ההגדרות על ראשי ההדפסה המשויכים לתושבות הפיזיות 3 ו־4, גם לאחר החלפה בין הצדדים. הוא טוען את ההגדרות לפני `openrfid_user.cfg`, כדי שערכי עוצמה מותאמים עדיין יקבלו עדיפות.

מאז גרסת קושחה 2.2.0, ההגדרה `[fm175xx_reader]` של Klipper כוללת אפשרויות `rf_power` לכל ערוץ (`max`, ‏`high`, ‏`medium`, ‏`low`). ‏`reduced` מגדירה את `soc_ch_2_rf_power` (תושבת 3) ואת `soc_ch_1_rf_power` (תושבת 4) ל־`low`. תצורות היצרן מגדירות את כל הערוצים ל־`max`, למעט `printer_v2.cfg`, שמגדירה את תושבת 3 ל־`medium`. לכן בלוחות האלה `stock` פירושה `medium` בתושבת 3 עם זיהוי Snapmaker. קורא OpenRFID אינו קורא אפשרויות אלה ומשתמש בעוצמה מלאה עבור `stock`.

שימוש מתקדם: בזיהוי Snapmaker, קובץ משלכם ב־`extended/klipper/` ששמו ממוין אחרי `rfid_slot34_reduced.cfg` יכול לעקוף ערכים בודדים, למשל `soc_ch_2_rf_power: medium` תחת `[fm175xx_reader]`. ב־OpenRFID הגדירו `cw_gsp` או `cw_gsn` על `[gpio_enabled_rfid_reader slot_N_reader]` בתוך `openrfid_user.cfg`.

## פקודות ידניות {#manual-commands}

- קריאת תג: ‏`FILAMENT_DT_UPDATE CHANNEL=<n>`
- ניקוי נתוני תג: ‏`FILAMENT_DT_CLEAR CHANNEL=<n>`
- בדיקת התג הנוכחי: ‏`FILAMENT_DT_QUERY CHANNEL=<n>`
- זיהוי או כתיבה של תג: ראו [כתיבת תגים](#writing-tags)

## ניקוי שיוך של סליל ללא תג {#clearing-a-spool-without-a-tag}

כאשר פילמנט נטען ולא נמצא תג, התושבת שומרת על הסליל ששויך לה מתג קודם או מ־Spoolman. כדי לרוקן את התושבת במקרה זה, הגדירו את **ניקוי סליל ללא תג** ל־**מופעל** תחת **רכיבי Snapmaker ← זיהוי פילמנט**. ההגדרה היא `rfid_clear_stale` תחת `[components]` בקובץ `extended2.cfg`, ומושבתת כברירת מחדל.

- ההגדרה חלה בזיהוי Snapmaker, בעת טעינת פילמנט ובכל הפעלה של
  Klipper. לכן סליל ללא תג ששויך דרך Spoolman מוסר בכל הפעלה של Klipper
- תג שמגיב אך אינו קריא לא מרוקן את התושבת
- פילמנט שהוגדר על ידי המשתמש נשמר

## כתיבת תגים {#writing-tags}

הפקודות שלהלן מושבתות כברירת מחדל. הגדירו את **כתיבת תגי RFID** ל־**מופעל** ב[הגדרות קושחה](../firmware_config.md) תחת **רכיבי Snapmaker ← זיהוי פילמנט**. ‏Klipper יופעל מחדש. ההגדרה היא `rfid_tag_writer` תחת `[components]` בקובץ `extended2.cfg`.

בזיהוי Snapmaker, המדפסת כותבת תגי OpenSpool ל־NTAG215 ול־NTAG216 דרך הקורא שלה. הכתיבה אינה זמינה בזיהוי OpenRFID או בזיהוי חיצוני, שבהם קורא Klipper מושבת. הפקודות מחזירות אז `built-in RFID reader is disabled`. הטווח של `CHANNEL` הוא `0` עד `3`, כמו הערוץ של `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` מדווחת את `UID` של התג, את סוגו, את
  תוכנו (`empty`, ‏`OpenSpool <brand> <type> <subtype> #<colour>` או `other data`) ואם אפשר לכתוב אליו. הקורא עוצר את הפעולה לאחר 60 שניות. כשאין תג בערוץ, הפקודה מחזירה `channel <n>: no tag`. היעדר תג, כשל בקריאה והגעה למגבלת הזמן מדווחים במסוף בלי להחזיר שגיאת פקודה, כי שגיאת פקודה גורמת לחריגת מכונה במסך של U1. שגיאת פקודה מוחזרת רק כשהפקודה נדחית, למשל אם הקורא עסוק או אם מתבצעת הדפסה
- ‏`FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` כותבת
  רשומת OpenSpool אחת. שדות אופציונליים: ‏`BRAND` (ברירת מחדל `Generic`), ‏`SUBTYPE`, ‏`MIN_TEMP`, ‏`MAX_TEMP`, ‏`BED_MIN_TEMP`, ‏`BED_MAX_TEMP`, ‏`ALPHA` ‏(0 עד 255), ‏`WEIGHT` (גרם), ‏`DIAMETER` (מ״מ), ‏`ADDITIONAL_COLORS` (עד 4, ערכי `RRGGBB` מופרדים בפסיקים), ‏`OVERWRITE=1`. ‏`UID` והצבעים מקבלים ספרות הקסדצימליות בלבד. לצבעים אפשר להוסיף `#`, וב־`UID` אפשר להשתמש במפרידי `:`. הפקודה חוזרת עם `writing tag <UID> (<n> pages)` לאחר שהתג עובר את הבדיקות וכתיבת הדפים מתחילה, או עם הודעת דחייה. בסיום מופיעה תוצאה אחת במסוף. אם הבדיקות נמשכות יותר מ־30 שניות, הפקודה חוזרת עם `checking tag <UID>` והתוצאה מופיעה באותו אופן. אחרי 120 שניות הקורא עוצר את הכתיבה בשלב הבא שלה ומדווח על כשל. אם הדף האחרון כבר נכתב, הפעולה מסתיימת ככתיבה מוצלחת. בדיקה או כתיבה שנעצרה עקב מגבלת הזמן מסתיימת ב־`state` ‏`failed`
- `FILAMENT_TAG_CANCEL` עוצרת כתיבה פעילה לפני הדף הבא. אי אפשר לבטל
  בדיקת תג, והיא מחזיקה את תור ה־G-code עד לסיומה

פקודה חדשה נדחית עד שהקורא מסיים את הפעולה הקודמת, גם לאחר פסק זמן.

ההתקדמות מופיעה באובייקט המדפסת `filament_tag_writer`: ‏`state` ‏(`idle`, ‏`peek`, ‏`writing`, ‏`done`, ‏`failed`, ‏`cancelled`), ‏`channel`, ‏`uid`, ‏`progress`, ‏`total` ו־`message`.

התג שנכתב אינו נטען לתושבת הפילמנט. הריצו את `FILAMENT_DT_UPDATE CHANNEL=<n>` כדי לקרוא אותו כמו תג רגיל.

כללים:

- פקודות נדחות אלא אם `print_stats` מדווח על `standby`, ‏`complete`,
  `cancelled` או `error`. המצב, מגבלת הזמן ו־`FILAMENT_TAG_CANCEL` נבדקים בזמן הרצת הפקודה, לפני כל בחירת תג וכל קריאת בדיקה, ומיד לפני כל כתיבת דף. הבדיקות נעשות במידת האפשר ואין נעילה על התחלת הדפסה. אם הדפסה מתחילה במהלך כתיבת דף, היא תזוהה לפני הדף הבא, כך שכתיבת דף אחד, לרבות הכתיבה האחרונה של דף 4, יכולה לחפוף לתחילת ההדפסה
- ‏`UID` חייב להיות הערך שדווח על ידי `FILAMENT_TAG_PEEK`. רק פעולת השכמה שמסתיימת לפי
  הטיימר של שבב הקורא ללא תשובה או שגיאה נחשבת להיעדר תג. התנגשות, גם אם דווחה יחד עם פקיעת הטיימר, השכמה שמסתיימת לפי מגבלת הזמן של המארח, פסק זמן לאחר שהתג כבר הגיב להשכמה או כל שגיאה אחרת מפסיקים את הפעולה ללא ניסיון חוזר
- כתיבת דף או קריאת האימות שלו מתבצעת שוב במקרה של NAK, היעדר תשובה
  או נתונים שגויים בקריאה החוזרת. התנגשות או כל שגיאה אחרת בשלב הזה מפסיקות את הפעולה ללא ניסיון חוזר ומשאירות את התג במצב המתואר בהמשך
- הערוצים `0` ו־`1` חולקים שבב קורא, וכך גם `2` ו־`3`. הערוץ השני
  בזוג חייב להישאר ללא תשובה או להחזיר `UID` של תג אחר. אותו תג, התנגשות או שגיאה בערוץ זה גורמים לדחיית הפעולה
- אפשר לכתוב רק לתגי NTAG215 ו־NTAG216. הערך `GET_VERSION` חייב להיות
  `0004040201001103` או `0004040201001303`, ומכל היכולות חייב להיות `E1 10 3E 00` או `E1 10 6D 00`. הפעולה דוחה NTAG213, תגים אחרים דמויי NTAG, ‏MIFARE Classic, תגים עם סיביות נעילה מוגדרות, הגנת סיסמה שמתחילה בתוך אזור הנתונים של מכל היכולות (לפני דף 128 ב־NTAG215 או לפני דף 222 ב־NTAG216), שיקוף UID או מונה מופעל, דפי תצורה שאינם קריאים, או `UID` שמתחיל ב־`E1`
- בניסיון כתיבה חוזר התג נבחר מחדש, הערוץ האחר נבדק
  שוב, ו־`GET_VERSION`, דפים 0 עד 3, דפי הנעילה ודפי התצורה חייבים להתאים לבדיקה הראשונה. אזור הנתונים חייב להכיל את הנתונים שנבדקו יחד עם הדפים שנכתבו עד כה, והדף שמנסים לכתוב שוב חייב להכיל את הנתונים הישנים או החדשים שלו. כל הבדל אחר מזוהה כתג אחר
- רק דפים 4 עד 127 נכתבים, ולכן גודל הרשומה מוגבל ל־496 בתים בשני
  הסוגים. לעולם לא כותבים לדפים 0 עד 3, לבתי הנעילה, לדפי התצורה או לדפי הסיסמה
- תג שכבר מכיל נתונים נדחה ללא `OVERWRITE=1`. תג נחשב ריק
  אם ה־TLV עד סמן הסיום הם רק מסוג NULL, מסוג בקרת נעילה וזיכרון עם שדה אורך בן בית אחד שערכו 3, או מסוג הודעת NDEF ריקה, ואם התג אינו נקרא כ־OpenSpool. הבדיקה קוראת את כל אזור הנתונים המוגדר במכל היכולות, 496 בתים ב־NTAG215 ו־872 ב־NTAG216, אף שרק דפים 4 עד 127 נכתבים
- לפני הכתיבה הראשונה, הרשומה החדשה מנותחת יחד עם
  דפים 0 עד 3 של התג והנתונים שאחריה. תחילה מרוקנים את דף 4, אחר כך כותבים מדף 5 ואילך, ולבסוף את דף 4. עבור כל כתיבת דף בתוכנית, כל שילוב של הבתים הישנים והחדשים בדף מנותח כמו בסריקה רגילה (דפים 0 עד 134), וחייב להחזיר את התוכן הישן, תוכן ריק או את הרשומה החדשה. משתמשים באפשרות הראשונה שעוברת את הבדיקה: ריקון דף 4 עם `03 00 FE 00`, אחר כך `FE 00 00 00` ואז `FE FE FE FE`, או השארתו כפי שהוא עד הסוף. אם אי אפשר לקרוא את הרשומה החדשה או שאף אפשרות לריקון אינה עוברת את הבדיקה, הפעולה נעצרת בלי לשנות את התג
- כל דף נקרא לאימות לאחר הכתיבה, ובסיום הרשומה כולה
  נקראת ומנותחת. כתיבה שנעצרת באמצע, גם כשדף נכתב רק בחלקו, משאירה תג שנקרא כבעבר, כריק או כרשומה החדשה. ‏`filament_protocol_ndef` קורא את מכל היכולות בדף 3 בעותק מלא של התג, ולכן מדלג על בתי `UID` שנראים כמכל יכולות. הוא נעצר בסוג TLV שמור או ב־TLV לבקרת נעילה או זיכרון שאורכו אינו 3, ודוחה הודעת NDEF שחורגת מאזור הנתונים המוגדר במכל היכולות. הודעת NDEF שנמצאת באזור זה אך חורגת מהנתונים שנקראו, כלומר מעבר ל־520 בתים ב־NTAG216 בסריקה רגילה, מחזירה את הרשומות השלמות שלה
- מסגרת WRITE ממתינה 25 אלפיות השנייה לתשובת התג. זה יותר מ־10 אלפיות השנייה שכתיבה ל־EEPROM של NTAG
  עשויה להימשך
- הגישה לתג מתבצעת בתהליכון של הקורא בין קריאות רגילות. היא אינה
  משנה את תושבת הפילמנט או את `CARD_EVENT_TIME`

## פתרון תקלות {#troubleshooting}

**התג לא זוהה:**
- ודאו שהתג הוא NTAG213/215/216 או Mifare Classic 1K. תגי ISO15693
  ‏(OpenPrintTag) אינם נתמכים בחומרה של U1
- מקמו את התג במרחק 1 עד 3 ס״מ מאנטנת הקורא
- ודאו שהתג נמצא בצד הסליל שפונה לגוף ה־U1. הצד הזה תלוי בצד המדפסת שבו טוענים את הסליל
- תג יצרן, למשל תג פילמנט של Bambu Lab, יפריע בדרך כלל לקריאת תג שהוספתם. אפשר לכסות את תג היצרן בסרט דביק מתכתי
- לקריאה ידנית של תג, הריצו את `FILAMENT_DT_UPDATE CHANNEL=<n>` ואז את `FILAMENT_DT_QUERY CHANNEL=<n>`
- במקרה של בעיה ב־OpenRFID, פתחו את **Logs** ב־Fluidd והורידו את `openrfid.log`

**תגי NTAG אינם נקראים:**
- תמיכה ב־NTAG213/215/216 מחייבת ForgeU1. קושחת היצרן תומכת
  רק ב־Mifare Classic 1K בפורמט הקנייני של Snapmaker
- ל־NTAG213 יש אזור נתונים של 144 בתים. אם אין בו רשומה שהמדפסת
  יכולה לקרוא, התג עדיין מדווח את `CARD_UID` שלו
