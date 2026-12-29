---
title: "שילוב Spoolman"
---

# שילוב Spoolman {#spoolman-integration}

סנכרון אוטומטי של פרטי פילמנט ומעקב אחר סלילים דרך [Spoolman](https://github.com/Donkie/Spoolman).

> מגדירים זאת בפעם הראשונה? ראו את
> [המדריך להגדרת תגי NFC ו־Spoolman](nfc_spoolman_setup.md).

## מה השילוב מספק {#what-it-provides}

- מאתר סליל ב־Spoolman לפי מזהה הסליל או UID של כרטיס RFID ומחיל את
  פרטיו (יצרן, חומר, סוג משנה וצבע) על ערוץ מזין הפילמנט.
- משייך אוטומטית מזהי UID של כרטיסי RFID לסלילים. בעת סריקת
  כרטיס מוכר פרטי הפילמנט נטענים אוטומטית.
- מנקה סליל שנטען מכרטיס אם קריאה מאוחרת יותר של אותו ערוץ
  לא מוצאת תג, כך שהמסך והסליל הפעיל לא יזכרו סליל שכבר הוסר. סליל ששויך דרך `SET_SPOOL_ID` ללא כרטיס בערוץ נשאר משויך. כך גם סליל שהתג שלו הגיב אך לא היה אפשר לקרוא אותו. ההתנהגות נקבעת באמצעות **ניקוי סליל בהיעדר תג** (`clear_missing_card` תחת `[spoolman]` ב־`extended2.cfg`, מופעלת כברירת מחדל).
- עוקב אחר הסליל הפעיל ב־Moonraker כדי ש־Spoolman יוכל לעדכן את משקל
  הפילמנט שנותר במהלך ההדפסה.
- מתעד את צריכת הפילמנט במילימטרים לפי מזהה סליל בהיסטוריית המשימות של Moonraker (בשדה `spool_usage` בתוך `auxiliary_data`). ערוצים ללא סליל משויך אינם נכללים. הרישום אינו מפחית את כמות הפילמנט ב־Spoolman פעם נוספת.

## צילומי מסך {#screenshots}

**מנהל הפילמנט** ‏(`/filament/`) מרכז לכל ערוץ את נתוני התג הרשמי, הגדרת הפילמנט של המשתמש, הסליל הפעיל ב־Spoolman והנתונים הגולמיים של תג ה־RFID:

![מנהל הפילמנט](screenshots/filament-manager.png)

## הפעלה {#enabling}

הפעילו ב[ממשק האינטרנט של הגדרות קושחה](firmware_config.md) תחת **הגדרות ← שילובים ← שילוב Spoolman**, והזינו את כתובת Spoolman, כולל הפרוטוקול ומספר היציאה (לדוגמה, `http://192.168.1.100:7912`). להשבתה העבירו את אותו מתג ל־**מושבת**.

## יצירת סליל {#creating-a-spool}

הכרטיסייה **יצירה** בחלון **Spoolman** יוצרת סליל חדש לתג שזוהה ומשייכת אותו לערוץ. הכרטיסייה זמינה בכל ערוץ שאין בו סליל משויך ושהתג שלו מדווח UID. בערוץ שכבר יש בו סליל, השתמשו בשיוך. הטופס מתמלא בנתוני היצרן, החומר, הצבע ובפרטים נוספים כשהם זמינים בתג. עם תג ריק או תג צד שלישי, הטופס נפתח עם ערכי ברירת המחדל של הבוררים, ויש למלא אותו ידנית. לאחר מכן התג מקושר לסליל החדש לפי ה־UID שלו. שם הפילמנט וצפיפותו מתעדכנים לפי החומר, סוג המשנה והצבע שנבחרו, עד לעריכה ידנית. הטופס משתמש באותם בוררים כמו הכרטיסייה **משתמש**, והקוטר, הצפיפות והטמפרטורות נמצאים תחת **מתקדם**.

![כרטיסיית היצירה עם נתונים מהתג שזוהה](screenshots/filament-manager-spoolman-create-spool.png)

בעת שליחת הטופס נבדק שוב לאיזה סליל שייך ה־UID. אם התג כבר שייך לסליל, הוא משויך לערוץ במקום ליצור סליל כפול. עם [תגים מובנים](#card-uid-storage) התג מקושר לסליל החדש מיד לאחר יצירתו. אחרת השיוך נשמר ב־`card_uids`.

## שיוך סליל {#assigning-a-spool}

הכפתור **Spoolman** בכרטיס פותח את הכרטיסייה **שיוך**, שבה מוצגים מזהי ה־UID השמורים לכל סליל. בראש הרשימה מופיע הסליל שכבר משויך למזין. אחריו, תחת **סלילים מוצעים**, מופיעים סלילים שהפילמנט שלהם תואם לתג שזוהה לפי יצרן, חומר, סוג משנה וצבע. השתמשו בכרטיסייה כדי לשמור תג שני לסליל או לקשר תג ריק לסליל קיים. העברת הסמן מעל סמל Spoolman בכרטיס מציגה את מזהי ה־UID השמורים לסליל.

![כרטיסיית השיוך עם הסליל המוצע בראש הרשימה](screenshots/filament-manager-spoolman-suggested-spools.png)

## אחסון מזהי UID של כרטיסים {#card-uid-storage}

SpoolLink שומר את השיוך בין כרטיסי RFID לסלילים באחד משני מקומות אחסון. בחרו ביניהם תחת **אחסון תגי Spoolman** בהגדרות קושחה. ההגדרה מופיעה לאחר הפעלת שילוב Spoolman. התמיכה בתגים מובנים ניסיונית.

- **מזהי UID של כרטיסים** (ברירת מחדל) – השדה הנוסף `card_uids` בסליל. תואם לכל
  גרסת Spoolman ולכל אפליקציה ברשימה [בהמשך](#apps).
- **תגים מובנים של Spoolman** – תגי NFC/RFID של Spoolman, שמופיעים באזור
  **Tags** של הסליל. נדרשים Spoolman בגרסה v0.27.0 ואילך ואפליקציה שתומכת בתגים מובנים. [אפליקציות ללא תמיכה](#not-supported-apps) יפסיקו למצוא סלילים.

המעבר מעביר את כל השיוכים הקיימים למקום האחסון החדש ומוחק אותם מהישן. במהלך הפעולה Moonraker נעצר. כרטיס שרשום ביותר מסליל אחד או שלא היה אפשר להעבירו נשאר במקומו ומופיע בדיווח. תקנו את השיוך ב־Spoolman ואז הפעילו **ניסיון חוזר להעברת תגי Spoolman** תחת פתרון תקלות בהגדרות קושחה. במעבר לתגים מובנים תוסר רשומת `card_uids` של כרטיס שכבר מתויג בסליל אחר, כי התג המובנה הוא השיוך החדש יותר. מנהל הפילמנט משתמש באותו מקום אחסון.

ההגדרה נשמרת בתור `tag_store` (‏`card_uids` או `native`) במקטע `[spoolman]` בקובץ `extended2.cfg`. עריכה ידנית מחליפה את מקום האחסון בלי להעביר את השיוכים.

## מטמון כרטיסים {#card-cache}

SpoolLink שומר ב־`/oem/printer_data/config/extended/spoollink/<UID>.json` את הסליל האחרון שאותר לכל כרטיס שנסרק. המטמון משמש רק אם Spoolman אינו נגיש בזמן סריקת הכרטיס.

תוקף הרשומות פג כדי שכרטיסים שאינם בשימוש לא יישמרו ללא הגבלה. רשומה נמחקת אם לא נכתבה במשך 14 ימים.

**גיל הרשומות מחושב לפי שעון Spoolman.** שעון המדפסת עלול להיות שגוי או לא מסונכרן (שרת NTP לא נגיש או אין שעון מגובה סוללה), ואז הרשומות יימחקו מוקדם מדי או יישמרו ללא הגבלה. כל תשובה של Spoolman כוללת את השעה שלו בכותרת `Date`, ו־SpoolLink משתמש בשעה הזאת:

- כל סריקה מוצלחת דורסת את רשומת הכרטיס ומעדכנת את זמן השינוי
  של הקובץ (`mtime`) לשעה ש־Spoolman החזיר בתשובה. כתיבת הרשומה עצמה אינה תלויה בעדכון השעה. היא נכתבת גם אם עדכון השעה נכשל
- התשובה הראשונה של Spoolman ביום חדש (לפי לוח השנה של Spoolman, ב־UTC) מפעילה
  ניקוי של רשומות בנות יותר מ־14 ימים. כש־Klippy מוכן, SpoolLink מבקש את השעה מ־Spoolman ‏(`GET /api/v1/info`) כדי שהניקוי הראשון לא יצטרך לחכות לסריקה. לאחר מכן הסריקה הראשונה שמגיעה ל־Spoolman אחרי חצות מפעילה את הניקוי הבא. כך המטמון מתנקה גם כשהמדפסת נשארת פעילה במשך ימים
- ניקוי אינו ממתין ל־Spoolman או לסריקה, ואינו יכול להתבצע במקביל
  לכתיבת רשומה במטמון. כאשר Spoolman אינו נגיש, דבר אינו נמחק. אם Spoolman אינו פעיל כש־Klippy מוכן, הניקוי הראשון מתחיל בסריקה הראשונה שמגיעה אליו
- בניקוי הראשון לאחר עדכון מתבצע רק עדכון של `mtime` ברשומות הקיימות
  לשעה של Spoolman, ומאותו רגע נספרים 14 הימים שלהן. קובץ הסימון `.spoolman-time` בתיקיית המטמון מציין שהעדכון בוצע. אם אי אפשר לעדכן את `mtime` ברשומה מסוימת, היא מדולגת עם אזהרה והטיפול ברשומות האחרות נמשך
- אם אין בתשובות כותרת `Date` תקינה (למשל, בגלל שרת מתווך
  שמסיר אותה), תוקף הרשומות אינו פג והמטמון נשאר כפי שהוא

כאשר **ניקוי מטמון כרטיסי Spoolman** מופעל (ברירת המחדל), ‏SpoolLink גם משווה את המטמון ל־Spoolman בכל פעם ש־Klipper עובר למצב מוכן. רשומות שהסליל שלהן השתנה נכתבות מחדש. רשומות של כרטיסים שכבר אינם משויכים לסליל פעיל נמחקות, למשל אם הסליל הועבר לארכיון או אם התג הועבר. כך כרטיס כזה לא ישויך לסליל ישן כש־Spoolman אינו נגיש. כרטיס שמשויך לכמה סלילים נשאר כפי שהוא. דבר אינו משתנה אם אי אפשר לקרוא נתונים מ־Spoolman, או אם הוא מחזיר 1000 סלילים או יותר. ההגדרה היא `cache_reconcile` במקטע `[spoolman]` בקובץ `extended2.cfg`.

כרטיס שלא נסרק במשך 14 ימים אינו מופיע עוד במטמון. אם Spoolman אינו נגיש בסריקה הבאה, אי אפשר לאתר את הסליל שלו במצב לא מקוון.

## נתוני פילמנט {#filament-data}

SpoolLink מחיל את היצרן, החומר, סוג המשנה והצבעים של הפילמנט מ־Spoolman על ערוץ מזין הפילמנט.

### סוג משנה {#variant}

השדה הנוסף `variant` בפילמנט קובע את סוג המשנה. כשהוא ריק, סוג המשנה הוא `Basic` לפילמנטים של Snapmaker וריק לכל שאר היצרנים. הזינו `-` או `none` כדי להשאיר את סוג המשנה ריק גם בפילמנט של Snapmaker.

כאשר **שמירת סוג המשנה מהתג** מופעלת (ברירת המחדל), ‏`variant` ריק גורם לשימוש בסוג המשנה מהתג שנסרק, אם יש בו ערך כזה. ‏`variant`, ‏`-` ו־`none` עדיין קודמים לו. ההגדרה היא `keep_tag_subtype` במקטע `[spoolman]` בקובץ `extended2.cfg`.

### צבעים {#colors}

המדפסת שומרת עד 5 צבעים. צבעים נוספים של פילמנט מ־Spoolman אינם נכללים.

כאשר **שקיפות ומעברי צבע ב־Spoolman** מופעלת (ברירת המחדל), מוחלים שני ערכים נוספים:

- **שקיפות.** Spoolman שומר צבע בתור `RRGGBB` או `RRGGBBAA`, כאשר
  שתי הספרות האחרונות מייצגות את ערוץ האלפא. הערך מוחל בתור `ALPHA`. צבע בן 6 ספרות אטום (`0xFF`). למדפסת יש ערך אלפא אחד לכל פילמנט, ולכן בפילמנט רב־צבעי היא משתמשת בערך של הצבע הראשון.
- **כיוון ריבוי הצבעים.** הערך `multi_color_direction` ב־Spoolman קובע את
  `MULTI_MODE`: ‏`1` (מעבר הדרגתי) עבור `coaxial`, ‏`0` (מקטע) עבור `longitudinal` או אם לא הוגדר ערך.

כשהאפשרות מושבתת, ‏`ALPHA` הוא `0xFF` ו־`MULTI_MODE` הוא `0`. ההגדרה היא `extended_colors` במקטע `[spoolman]` בקובץ `extended2.cfg`.

## הגנה מזיהוי תג כפול {#duplicate-tag-guard}

קורא RFID עלול לקלוט את התג של הסליל בתושבת הסמוכה. כאשר **הגנה מזיהוי תג כפול ב־Spoolman** מופעלת (ברירת המחדל), ‏SpoolLink מתעלם מתג שכבר משויך לראש הדפסה אחר ורושם אזהרה, כדי שהסליל של הראש הראשון לא ישויך פעמיים. לאחר העברת סליל, התג מזוהה ברגע שהשיוך מראש ההדפסה הקודם מנוקה. שיוך סליל ידני לעולם אינו נחסם.

ההגנה חלה על מה ש־SpoolLink משייך. נתוני הפילמנט שנשמרו בתג עצמו מוחלים על ידי Klipper ואינם מסוננים.

השביתו את ההגנה כדי לשייך סליל אחד לכמה ראשי הדפסה באמצעות אותו תג. ההגדרה היא `duplicate_uid_guard` במקטע `[spoolman]` בקובץ `extended2.cfg`.

## בחירת סליל ב־Fluidd {#selecting-a-spool-in-fluidd}

בחירת סליל בלוח Spoolman של Fluidd או Mainsail קובעת את הסליל הפעיל ב־Moonraker. כברירת מחדל, SpoolLink מחזיר את הבחירה לסליל של ראש ההדפסה הפעיל.

כאשר **שיוך סליל שנבחר ב־Fluidd** מופעלת (כבויה כברירת מחדל), הסליל הנבחר משויך לראש ההדפסה הפעיל כמו ב־`SET_SPOOL_ID`: נתוני הפילמנט מוחלים והתג באותו ראש מקושר לסליל.

- סליל שכבר משויך לראש הדפסה אינו משויך לראש אחר
- ניקוי הסליל הפעיל אינו מנקה את השיוך מראש ההדפסה. השתמשו ב־
  `SET_SPOOL_ID SPOOL_ID=0` או במנהל הפילמנט
- אם אי אפשר לשייך את הסליל, הסליל הפעיל חוזר להיות הסליל של
  ראש ההדפסה, והשגיאה מופיעה ב־`moonraker.log`

ההגדרה היא `fluidd_assign` במקטע `[spoolman]` בקובץ `extended2.cfg`.

## שיקוף מיקום {#location-mirroring}

כאשר **שיקוף מיקום ב־Spoolman** מופעל (תחת **הגדרות ← שילובים**, כבוי כברירת מחדל), ‏SpoolLink מעדכן את מיקום הסליל ב־Spoolman לפי ראש ההדפסה שבו הוא טעון:

- טעינת סליל במזין `T<n>` מעדכנת את מיקומו ב־Spoolman ל־
  `<printer> T<n>` (כל מיקום קודם נדרס, גם אם הוגדר ידנית). עמודת המיקום ב־Spoolman ובכל אפליקציית Spoolman תציג את המיקום הפיזי של הסליל, גם אם OrcaSlicer סגור והתג נסרק ישירות במדפסת.
- פריקת סליל מנקה את מיקומו רק אם המיקום עדיין מציין
  את אותו ראש הדפסה (`<printer> T<n>`). מיקומים שנקבעו ידנית (למשל ״מגירה״, מדף או תושבת במדפסת אחרת) נשמרים בזמן הפריקה.
- `print_task_config.filament_spool_id` נשאר המקור הקובע
  כשבודקים איזה סליל משויך לאיזה ראש. השיקוף כותב רק לעמודת המיקום של Spoolman. פעולות הכתיבה ל־Spoolman מתבצעות במידת האפשר. כשלים נרשמים ביומן ולעולם אינם עוצרים שיוך.
- כשהחיבור ל־Spoolman מתחדש, המיקומים של הסלילים הטעונים
  נכתבים מחדש. סליל שנפרק בינתיים שומר על מיקומו הקודם.

כברירת מחדל, שם המדפסת הוא שם המארח שלה. הזינו שם אחר בזמן הפעלת ההגדרה או השאירו אותו ריק כדי לחזור לשם המארח. הוא נשמר בתור `printer_name` תחת `[spoolman]` בקובץ `extended2.cfg`. הפעולה רצה בתוך Moonraker במדפסת ולכן חלה על סריקות RFID, על `SET_SPOOL_ID` ועל שיוכים מ־OrcaSlicer. התוסף u1control ל־OrcaSlicer מציע אפשרות זהה ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), אך מפעיל אותה רק כאשר OrcaSlicer פתוח.

## אפליקציות {#apps}

לתוספי OrcaSlicer ולחומרה נלווית המשתלבת עם ForgeU1 ו־Spoolman ‏(`u1control`, ‏`spooler`, ‏`orca_print_calculator`, ‏`spoolancer`), ראו [תוספים וכלים משלימים](plugins.md).

האפליקציות הבאות של הקהילה תומכות ב־SpoolLink. כשפילמנט נטען והתג נסרק, הסליל שלו מזוהה אוטומטית. אפליקציות שאינן תומכות בתגים מובנים של Spoolman מופיעות בנפרד כ[אפליקציות ללא תמיכה](#not-supported-apps).

| אפליקציה | יוצר | פלטפורמה | פורמטים נתמכים לקריאה | תמיכה ב־SpoolLink | סלילים ישנים | תגי Spoolman | קוד מקור | תמיכה ביוצר |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([גרסאות](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) או בנייה מקוד המקור) | OpenSpool וכל תג לפי UID ‏(NTAG, ‏Mifare Classic) | מימוש הייחוס. מקשר תגים לסלילים לפי UID וממלא פרטים מתגי OpenSpool | ✅ (ראו הערות) | ✅ (ראו הערות) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) ‏(GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ‏(IPA מ[דף הגרסאות](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest). התקנה ידנית דרך AltStore או כלי דומה. לבנייה מהמקור נדרש חשבון Apple Developer בתשלום להרשאת NFC) | OpenSpool וכל תג לפי UID ‏(NTAG בלבד. אין תמיכה ב־Mifare Classic ב־iOS) | מימוש הייחוס. מקשר תגים לסלילים לפי UID וממלא פרטים מתגי OpenSpool | ✅ (ראו הערות) | ✅ (ראו הערות) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) ‏(GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool וכן Bambu Lab, ‏Snapmaker, ‏QIDI, ‏Anycubic, ‏Elegoo ו־Creality (פענוח תגי יצרן ומילוי פרטים. Bambu Lab ו־Creality מצריכים מפתח לכל מותג). כל תג לפי UID לצורך שיוך | מקשר תגים לסלילים, יוצר ומשייך סלילים, משייך מספר תגים ותומך בשיוך תגי יצרן | ✅ (ראו הערות) | ✅ (ראו הערות) | [GitHub](https://github.com/ni4223/SpoolPainter) ‏(GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![ארה״ב](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![האיחוד האירופי](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![עולמי](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>קוד הפניה של Snapmaker: ‏`ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ‏([בטא ב־TestFlight](https://testflight.apple.com/join/Y4BmejQk) או בנייה מקוד המקור) | OpenSpool, ‏OpenTag3D, ‏ELEGOO, ‏Anycubic ACE וכל תג אחר לפי UID (כולל Mifare Classic) | מקשר מזהי UID של תגים לסלילים, כולל שיוך לפי UID בלבד עבור Mifare Classic ותגים אחרים שאינו יכול לקרוא בדרך אחרת | – | ✅ (ראו הערות) | [GitHub](https://github.com/marko-p/SpoolKid) ‏(AGPL-3.0, ראו הערות) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ‏([גרסאות](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool, ‏Bambu Lab (עם מפתח שסיפק המשתמש), תגי Spool Studio ישנים (להמרה) וכל תג לפי UID | מקשר תגים לסלילים לפי UID של כרטיס NFC. כותב תגי OpenSpool תואמי Paxx12 ומציג את מצב ראש ההדפסה שעליו מדווחת המדפסת | ✅ (ראו הערות) | ✅ (ראו הערות) | [GitHub](https://github.com/GeorgHo/SpoolStudio) ‏(MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ‏([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), ‏Android ‏([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, ‏OpenPrintTag, ‏OpenTag3D | מקשר תגים לסלילים לפי UID בכתיבה ובקריאה. השיוך נשמר ב־`card_uids`, וב־Spoolman 0.27.0 ואילך גם כתגי Spoolman מובנים. כותב תגי OpenSpool תואמי Paxx12. תומך בכמה תגים לסליל. שימוש חוזר בתג לסליל אחר מעביר את ה־UID שלו | ✅ (ראו הערות) | ✅ לדברי היוצר (ראו הערות) | קוד סגור | — |

### אפליקציות ללא תמיכה בתגים מובנים {#not-supported-apps}

האפליקציות האלה אינן תומכות בתגים מובנים של Spoolman ושומרות שיוכים רק ב־`card_uids`. הן פועלות רק כאשר [אחסון מזהי UID של כרטיסים](#card-uid-storage) מוגדר ל־**מזהי UID של כרטיסים** (ברירת המחדל). הן מפסיקות למצוא סלילים אחרי מעבר ל־**תגים מובנים של Spoolman**.

| אפליקציה | יוצר | פלטפורמה | פורמטים נתמכים לקריאה | תמיכה ב־SpoolLink | סלילים ישנים | תגי Spoolman | קוד מקור | תמיכה ביוצר |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, ‏Linux (מחשב שולחני, קורא NFC בחיבור USB מדגם ACR122U. [גרסאות](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool ‏(NTAG) וכן Mifare Classic לפי UID בלבד | מקשר תגים לסלילים (עד שני תגים לסליל) | ✅ (ראו הערות) | **אין תמיכה**, ‏`card_uids` בלבד | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) ‏(MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | אירוח עצמי (Windows, [גרסאות](https://github.com/MKloberg/3dmrp/releases/latest)). גישה מהטלפון דרך Chrome ב־Android | כל תג לפי UID (סריקה לבחירה ב־Web NFC, ללא פענוח תוכן) | מנהל חוות הדפסה. מקשר תגים לסלילים ובוחר בסריקת NFC. כולל גם בקרת ערוצי AFC ושיקוף מסך המגע של U1 | – (ראו הערות) | **אין תמיכה**, ‏`card_uids` בלבד | [GitHub](https://github.com/MKloberg/3dmrp) (קוד מקור ללא רישיון) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### הערות לאפליקציות {#app-notes}

- **סלילים ישנים** פירושו שהאפליקציה ממירה תג ישן לשיוך ב־SpoolLink,
  כך שסלילים שתויגו עוד לפני SpoolLink ימשיכו להזדהות:
  - **אפליקציות SpoolLink** ‏(Android ו־iOS) – תג שנסרק ומכיל
    `spool_id` של OpenSpool משויך אוטומטית לסליל שלו.
  - **SpoolPainter** – תג שנסרק ומכיל `spool_id` של OpenSpool
    מזוהה לפי הסליל שלו, והאפליקציה מציעה לשייך אותו מחדש.
  - **SpoolTagger** – בעת ההפעלה מעביר את כל ספריית Spoolman בפעולה
    אחת.
  - **FilaSpool** – קוראת תגי OpenSpool, ‏OpenPrintTag ו־OpenTag3D. אם
    תג שנסרק מכיל `spool_id` השייך לאחד הסלילים שלה
    המקושרים ל־Spoolman, מזהה ה־UID שלו נרשם בסליל. כך אין צורך
    לכתוב מחדש תגים ישנים. תגים ללא `spool_id`
    (כולל OpenTag3D) נקראים לקבלת נתוני הפילמנט, אך אינם מקושרים.
  - **3DMRP** – כותבת לפי השיטה הנוכחית מגרסה v0.8.1. שיוכים ישנים
    מתעדכנים בסריקה החוזרת הבאה.
  - **Spool Studio** – גרסה v3 ממירה לאחר אישור תגים שנכתבו
    בפורמט מזהה הסליל הישן שלה, שקדם ל־SpoolLink. הגרסה היציבה v2 עדיין
    זמינה לקושחה ישנה מלפני SpoolLink.
- **תגי Spoolman** פירושו שהאפליקציה קוראת וכותבת את תגי ה־NFC/RFID המובנים
  של Spoolman ‏(v0.27.0 ואילך). לכן היא ממשיכה לפעול כאשר [אחסון מזהי UID של כרטיסים](#card-uid-storage) מוגדר ל־**תגים מובנים של Spoolman**. אלא אם צוין אחרת, הגדירו באפליקציה את אותו מקום אחסון כמו במדפסת. המדפסת קוראת ממקום אחד בלבד.
  - **אפליקציות SpoolLink** ‏(Android ו־iOS) – החל מ־v0.2.0, תחת **Settings → Tag
    Storage** בוחרים בין **Card UIDs** (ברירת המחדל) ל־**Spoolman native tags**.
    הקריאה והכתיבה מתבצעות רק במקום האחסון הנבחר.
  - **SpoolPainter** – החל מ־v2.5.0, תחת **Settings → Spoolman tag storage** בוחרים בין
    **Card UIDs** (ברירת המחדל) ל־**Spoolman native tags**. הקריאה והכתיבה מתבצעות
    רק במקום האחסון הנבחר. מעבר מעתיק את השיוכים למקום האחסון החדש
    ושומר גם את השיוכים הישנים.
  - **SpoolKid** – החל מ־v0.24 יש מתגים נפרדים לשני מקומות האחסון.
    בקריאה ניתנת עדיפות לתג מובנה, ואפשר להעתיק שיוכים בין מקומות האחסון דרך Settings.
    מ־v0.37 האפליקציה מפעילה את מקום האחסון שהמדפסת קוראת ממנו ומעתיקה אליו את השיוכים.
  - **Spool Studio** – החל מ־v3.1.0. מ־v3.1.3 יש הגדרה לכל שרת לבחירה
    בשני מקומות האחסון (ברירת המחדל, עם עדיפות לתג מובנה בקריאה), רק
    ב־`card_uids` או רק בתגים מובנים. דרך Settings אפשר גם להעתיק שיוכים מ־`card_uids`
    לתגים מובנים.
  - **FilaSpool** – עם Spoolman ‏v0.27.0 ואילך, האפליקציה כותבת לשני מקומות האחסון ולכן
    פועלת עם שתי הגדרות המדפסת. המידע נמסר על ידי
    היוצר. קוד האפליקציה סגור, ולכן לא היה אפשר לאמת אותו.
- **קוד מקור**: למעט FilaSpool, קוד המקור של הגרסה האחרונה של כל אפליקציה
  זמין לציבור.
  - **SpoolKid** – קוד פתוח ברישיון MIT עד v0.9, ולאחר מכן פותח באופן פרטי.
    הקוד שוב פתוח לציבור החל מ־v0.34 (נובמבר 2026), ברישיון AGPL-3.0.
  - **3DMRP** – המאגר פתוח לציבור אך אין בו קובץ רישיון.
- התמיכה של 3DMRP ב־Android היא דרך לקוח NFC לנייד המבוסס על Chrome ‏(ממשק
  Web NFC). שרת חוות ההדפסה עצמו פועל רק ב־Windows.
- אפליקציות שכותבות נתוני פילמנט (חומר, צבע וטמפרטורות) לתגים
  מופיעות ב[פורמט RFID ומבנה הקורא](design/rfid.md#apps).

## קוראים חיצוניים {#external-readers}

קוראי חומרה מהקהילה שולחים תגים שזוהו לאותה נקודת webhook ‏`filament_detect/set` שבה משתמשים הקוראים המובנים במדפסת. כדי לזהות סליל ב־Spoolman לפי UID של תג, הקורא חייב לדווח את ה־UID של כל תג שזוהה, גם אם אין אפשרות לקרוא את תוכנו. כך [OpenRFID](design/rfid.md#enabling-openrfid) מדווח UID בלבד כשאין אפשרות לפענח תג. קריאה ללא `info` משאירה את הכרטיס שכבר משויך לתושבת. כדי לנקות את השיוך, שלחו `info` ו־`"clear": 1` ריקים. ראו [כללי פעולת ההגדרה](design/filament_detect.md#set-semantics).

| פרויקט | יוצר | תמיכה ב־SpoolLink | קוד מקור | תמיכה ביוצר |
|---------|--------|--------------------|--------|---------------------|
| חיצוני – wasikuss: ‏[snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | חלקית. מדווח תג רק אם התוכן שלו תקין כ־JSON של OpenSpool. תגים שאינם קריאים, תגים ריקים או תגים בפורמט יצרן אינם מדווחים, ולכן אי אפשר לזהות את הסלילים שלהם לפי UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) ‏(MIT) | — |
| חיצוני – baze: ‏[snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | מלאה. מדווח כברירת מחדל את ה־UID של כל תג שזוהה (מצב UID בלבד). אפשר לעבור לקריאה מלאה ששולחת גם נתוני OpenSpool, אך אז הוא מדלג על תגים שאינם בפורמט OpenSpool תקין | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) ‏(CC BY-NC 4.0) | — |

פרטי החומרה וההגדרה של שני הקוראים מופיעים ב[פורמט RFID ומבנה הקורא](design/rfid.md#readers).

## פקודות G-code {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

שייכו סליל מ־Spoolman לערוץ של מזין פילמנט. הפקודה קוראת את ה־UID של כרטיס ה־RFID בערוץ, מקשרת אותו לסליל (כדי שסריקה עתידית תזהה אותו אוטומטית) ומחילה את נתוני הפילמנט על הערוץ:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| פרמטר | ברירת מחדל | תיאור |
|-----------|---------|-------------|
| `LANE` | — | שם ערוץ הזנה (למשל `E0`). מזוהה דרך [AFC-Lite](afc-lite.md) כשהוא מופעל, או ישירות מהשם |
| `CHANNEL` | — | אינדקס ערוץ המזין (`0`–`3`), משמש במקום `LANE` |
| `SPOOL_ID` | `0` | מזהה סליל ב־Spoolman. ‏`0` מנקה את השיוך ומנתק את הקישור של כרטיס הערוץ ב־Spoolman, כך שהסריקה הבאה לא תשייך אותו מחדש |

המאקרו מסופק על ידי שילוב Spoolman עצמו, ולכן הוא זמין בכל פעם ש־Spoolman מופעל, עם AFC-Lite או בלעדיו. הוא אינו נכלל כשמותקן AFC-Klipper-Add-On ‏(`AFC_utils.py` ב־`extras` של Klipper), שמספק `SET_SPOOL_ID` משלו.

כפקודת G-code, המאקרו ממתין לסיום פקודות שעדיין פועלות, כגון טעינת פילמנט. [נקודת הקצה לשיוך](#assign-endpoint) פועלת בלי להמתין.

## נקודת קצה לשיוך {#assign-endpoint}

`POST /server/spoollink/assign` ‏(JSON-RPC ‏`server.spoollink.assign`) עושה את מה ש־`SET_SPOOL_ID` עושה ללא G-code, ולכן פועלת גם בזמן טעינה במזין. מנהל הפילמנט משתמש בה.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| פרמטר | ברירת מחדל | תיאור |
|-----------|---------|-------------|
| `channel` | — | אינדקס ערוץ המזין (`0`–`3`) |
| `spool_id` | — | מזהה סליל ב־Spoolman. ‏`0` מנקה את השיוך ומנתק את קישור הכרטיס |
| `card_uid` | `""` | מזהה UID של כרטיס ה־RFID בהקסדצימלי. אם הוא ריק, משתמשים בכרטיס שבערוץ |

לאחר החלת הסליל הפעולה מחזירה את `channel`, את `spool_id` ואת `card_uid` ששימש אותה, או מחזירה שגיאה. בשונה מ־`SET_SPOOL_ID SPOOL_ID=0`, ניקוי השיוך אינו מאפס את כיול הזרימה של המזין.

הסליל חייב להתקיים. אם Spoolman אינו מחזיר את הסליל המבוקש, לא מוחל דבר, גם אם הכרטיס מקושר לסליל אחר.

## יומן הסרת שיוכי סלילים {#spool-drop-log}

כדי לברר מדוע ראש הדפסה מאבד את שיוך הסליל שלו, הפעילו את **רישום הסרת שיוכי סלילי Spoolman** ‏(`log_spool_drops` במקטע `[spoolman]` בקובץ `extended2.cfg`, כבוי כברירת מחדל). בכל פעם שמזהה הסליל של ראש הדפסה משתנה ל־`0`, גם לאחר הפעלה מחדש של Klipper, נכתבת שורה אחת ל־`moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` הוא הערוץ (`0`–`3`) ו־`spool_id` הוא הסליל שהיה משויך לו. שאר הערכים נרשמו ברגע הסרת השיוך.

## פתרון תקלות {#troubleshooting}

### עדכונים חיים מ־Spoolman אינם פועלים ב־Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

‏Fluidd מציג "Live updates from Spoolman aren't working", ו־Spoolman רושם `Refused a websocket handshake from an untrusted origin`. לצורך העדכונים הדפדפן מתחבר ישירות ל־Spoolman, ו־Spoolman מסרב לבקשות מדפים שמוגשים מכתובת אחרת.

הגדירו את `SPOOLMAN_CORS_ORIGIN` בסביבה של Spoolman לכתובת שבה אתם פותחים את Fluidd או את Mainsail, כולל `http://`, והפעילו מחדש את Spoolman. הפרידו בין כמה כתובות בפסיקים:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` מתיר כל כתובת, כך שכל אתר שתבקרו בו יוכל לקרוא ולשנות את נתוני Spoolman שלכם. השתמשו בהגדרה הזאת רק ברשת מהימנה. ראו [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## התנגשויות ידועות {#known-conflicts}

- **מאקרו Spoolman ישנים שנשארו מלפני SpoolLink.** אם Spoolman הוגדר בעבר
  ידנית לפני המעבר ל־SpoolLink (למשל, על ידי טעינת קובץ תצורה של Klipper מהקהילה בסגנון `spoolman_multi_tool`, עם `CHANGE_SPOOL` ומאקרו קשורים), הקובץ מתנגש עם השילוב ועלול למנוע מ־Klipper לעלות ולהציג שגיאה כמו:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  שנו את שם קובץ התצורה הישן (למשל, הוסיפו סיומת `.bak`) או הסירו אותו לפני הפעלת Spoolman כאן. ראו [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) למקרה שדווח ולפתרון.

## מגבלות {#limitations}

- ‏Spoolman חייב להיות נגיש מהמדפסת דרך HTTP.
- יצירת סלילים ושיוך תגי RFID דורשים את API ‏v1 הנוכחי של Spoolman.
- בדיקות שיוך UID מוגבלות ל־1000 סלילים מועמדים, כמו ב־SpoolLink.
- סריקת כרטיס שאינו מקושר לסליל מתועדת רק
  ב־`moonraker.log`, ואינה מוצגת במסוף Klipper.

לפורמט ההודעות, לשדות המותאמים ולזרימה בין הרכיבים, ראו [הערות תכנון](design/spoolman.md). למצב ערוצי AFC שמציג את `spool_id`, ראו [AFC-Lite](afc-lite.md).
