---
title: "תכנון השילוב עם Spoolman"
---

# תכנון השילוב עם Spoolman {#spoolman-integration-design}

# שדות מותאמים אישית ב־Spoolman {#spoolman-custom-fields}

| ישות | מפתח | תפקיד |
|--------|-----|---------|
| `spool` | `card_uids` | מזהי UID של NFC שמשויכים לסליל, בהקסדצימלי ובאותיות רישיות, מופרדים בפסיקים |
| `filament` | `variant` | תת־סוג או גרסת פילמנט, כגון "Silk" או "Matte" |

שני השדות משתמשים בקידוד כפול של מחרוזות ב־Spoolman. הערך הפנימי מקודד ל־JSON לפני השמירה, כך שמזהה UID יחיד `"AABBCCDD"` נשמר כ־`"\"AABBCCDD\""`. ‏`spoollink` מפענח את הערכים בקריאה ומקודד אותם מחדש בכתיבה.

## השדה המותאם אישית `card_uids` {#card_uids-custom-field}

מזהי UID של תגי NFC נשמרים בשדה מותאם אישית בשם `card_uids` בישות הסליל של Spoolman.

### הגדרת השדה (נוצרת בבדיקת החיבור הראשונה) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### תבנית ההעברה {#wire-format}

הערך `extra.card_uids` הוא **מחרוזת מקודדת ב־JSON**. הלקוח עוטף את המחרוזת עצמה במרכאות JSON לפני השליחה, ולכן היא מגיעה כמחרוזת JSON שמכילה מחרוזת JSON נוספת:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

לאחר הפענוח, המחרוזת הפנימית היא רשימה של מזהי UID בהקסדצימלי ובאותיות רישיות, מופרדים בפסיקים:

```
AABBCCDD,11223344
```

### כלל קידוד {#encoding-rule}

לפני הכתיבה יש לקודד ל־JSON את מחרוזת מזהי ה־UID המופרדים בפסיקים:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### כלל פענוח {#decoding-rule}

בקריאה, הסירו את המרכאות החיצוניות של JSON אם הן קיימות. יש לתמוך גם בערך מקודד וגם בערך גולמי:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### גוף בקשת PATCH ל־`card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## תבנית UID {#uid-format}

מזהי UID של תגי NFC מוצגים **בהקסדצימלי באותיות רישיות וללא מפרידים**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## לוגיקת הסנכרון (הוספה לסליל הנוכחי והסרה מהאחרים) {#sync-logic-add-to-current-remove-from-others}

כאשר תג NFC נסרק או משויך לסליל:

1. **אחזרו** את סליל היעד דרך `GET api/v1/spool/{id}`.
2. **הוסיפו** את ה־UID של התג ל־`extra.card_uids` אם הוא עדיין לא קיים.
3. **כתבו** את רשימת מזהי ה־UID המעודכנת דרך `PATCH api/v1/spool/{id}`.
4. **חפשו** סלילים פעילים אחרים שמכילים את אותו UID. אחזרו סלילים
   בדפים של 1,000 באמצעות `limit` ו־`offset`, וסננו לפי `card_uids`. דף קצר מסיים את החיפוש. מזהה סליל שחוזר פוסל את התוצאה.
5. **הסירו** את ה־UID מתוך `card_uids` של כל סליל אחר וכתבו את הערך בחזרה דרך `PATCH`.

התאמת המטמון משתמשת באותה תמונת מצב המחולקת לדפים, ומשאירה את המטמון כפי שהוא אם אחזור דף נכשל. גם מנהל הפילמנט עובר בין דפי הסלילים הפעילים ומציג כל מזהה סליל פעם אחת בלבד. כלי ההעברה כולל סלילים שהועברו לארכיון.

---

## השדה המותאם אישית `variant` (פילמנט) {#variant-custom-field-filament}

גרסת הפילמנט, כגון "Silk" או "Matte", נשמרת בשדה מותאם אישית בשם `variant` בישות הפילמנט של Spoolman.

### הגדרת השדה (נוצרת בבדיקת החיבור הראשונה) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

הערך משתמש באותה שיטת קידוד מחרוזות ב־JSON כמו `card_uids`:

```
extra.variant = "\"Silk\""
```

### גוף בקשה ליצירת פילמנט עם גרסת חומר {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# תגיות מובנות ב־Spoolman {#spoolman-native-tags}

ב־Spoolman v0.27.0 נוספו תגי NFC ו־RFID שמזוהים לפי UID החומרה ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). תג שייך לסליל אחד או לפריט פילמנט אחד בלבד. ה־UID מנורמל להקסדצימלי באותיות רישיות וללא מפרידים, באותה תבנית שבה משתמש `card_uids`.

| פעולה | בקשה |
|-----------|---------|
| חיפוש | `GET api/v1/spool?tag={uid}` |
| שיוך | `POST api/v1/spool/{id}/tag` עם `{"uid": "{uid}"}`. ‏`409` עם `spool_id` אם התג משויך לסליל אחר |
| ביטול שיוך | `DELETE api/v1/spool/{id}/tag/{uid}` |

התשובות על סלילים כוללות את התגים המשויכים בתור `tags: [{"uid": ...}]`.

## בחירת מנגנון האחסון {#choosing-the-store}

SpoolLink ומנהל הפילמנט משתמשים במנגנון אחסון אחד בלבד, שנקבע באמצעות `tag_store` במקטע `[spoolman]` של `extended2.cfg` ונכתב למקטע `[spoollink]` ב־Moonraker:

- `card_uids` (ברירת המחדל) – השדה המותאם אישית `card_uids`, בכל גרסה של Spoolman.
- `native` (ניסיוני) – תגיות מובנות. SpoolLink בודק את `GET api/v1/info` בהפעלה ולפני כל
  זיהוי כרטיס עד שמדווחת גרסה `0.27.0` ומעלה. בשרת ישן יותר זיהוי כרטיסים מחזיר שגיאה ללא חזרה למנגנון הקודם.

## מעבר והעברת נתונים {#switching-and-migration}

ההגדרה **אחסון תגיות ב־Spoolman** בהגדרות הקושחה מחליפה את מנגנון האחסון. היא עוצרת את Moonraker, מריצה את `spoollink_migrate.py --host {url} {store}`, מגדירה את `tag_store` רק אם ההעברה הצליחה, ואז מפעילה את Moonraker מחדש. הסקריפט אוסף את כל הסלילים (`limit=1000&offset=...&allow_archived=true`, בכל דפי התוצאות) ומעביר כל שיוך למנגנון הנבחר.

למעבר אל `native`, עבור כל רשומת `card_uids`:

- הסקריפט משייך אותה כתגית מובנית ואז מסיר אותה מ־`card_uids`.
- הוא מסיר אותה מ־`card_uids` ללא שיוך אם התג כבר משויך לסליל אחר
  (`409`), כי התג מייצג את השיוך החדש יותר.
- הוא משאיר אותה ב־`card_uids` ומדווח עליה אם אותו UID מופיע בכמה סלילים, או אם
  השיוך נכשל.

במעבר אל `card_uids`, הסקריפט מוסיף כל תג סליל ל־`card_uids` (ויוצר את השדה אם הוא חסר), מסיר את ה־UID מהשדה `card_uids` של כל סליל אחר, ואז מבטל את שיוך התג. בגרסאות Spoolman שלפני `0.27.0` אין תגיות, ולכן אין מה להעביר.

הפעולה **ניסיון חוזר להעברת תגיות Spoolman** (בפתרון בעיות בהגדרות הקושחה) מריצה שוב את הסקריפט עם מנגנון האחסון הנוכחי ומנסה להעביר את השיוכים שנותרו.

# רצף הפעולות של הרכיב `spoollink` {#spoollink-component-flow}

`spoollink` הוא רכיב Moonraker‏ (`moonraker/components/spoollink.py`) שנטען כשיש מקטע `[spoollink]` בהגדרות Moonraker. הוא פועל בלולאת האירועים של Moonraker ומשתמש ישירות ברכיבים המובנים `http_client`,‏ `klippy_apis` ו־`spoolman`, ולכן אין לו חיבור WebSocket משלו.

1. בעת יצירת הרכיב, `spoollink` קורא ל־`server.register_remote_method("spoollink_resolve_spool", ...)`.
   Moonraker רושם אותו מחדש ב־Klipper בכל `ready` של Klippy, ולכן הקישור נשמר גם כאשר Klipper מופעל מחדש.
2. בהפעלה (`component_init`), ‏`spoollink` מבצע שתי קריאות: `GET api/v1/field/spool`
   וגם `GET api/v1/field/filament`, כדי לוודא שהשדות המותאמים אישית `card_uids` ו־`variant` קיימים. אם הם חסרים, הוא יוצר אותם דרך `POST api/v1/field/{entity}/{key}` (`card_uids` רק אם הוא משמש [לאחסון מזהי כרטיסים](#choosing-the-store)). עם `tag_store: native` הוא בודק תחילה ב־`GET api/v1/info` אם יש תמיכה בתגיות מובנות.
3. Klipper או AFC קוראים ל־`spoollink_resolve_spool` עם אחד או יותר מהערכים `channel`,‏ `spool_id` ו־`card_uid`.
   `POST /server/spoollink/assign` מריץ את אותו שלב ישירות, ללא G-code. עם `spool_id: 0` הוא קורא במקום זאת ל־`spoollink/set` עם `status: "clear"` ומבטל את שיוך הכרטיס.
4. `spoollink` מאתר את הסליל ב־Spoolman:
   - לפי מזהה: `GET api/v1/spool/{id}`
   - לפי UID של הכרטיס: `GET api/v1/spool?tag={uid}` עם תגיות מובנות. אחרת הוא משתמש ב־
     `GET api/v1/spool?limit=1000` ומסנן בצד הלקוח לפי `extra.card_uids`
     (מזהי UID בהקסדצימלי באותיות רישיות, מופרדים בפסיקים ומקודדים ב־JSON).
5. אם ניתנו גם `spool_id` וגם `card_uid`, המערכת קודם מסירה את אותו
   UID מכל סליל אחר, כי UID יכול להשתייך לסליל אחד בלבד בכל עת. אם הכרטיס עדיין אינו משויך לסליל, `spoollink` משייך אותו דרך `POST api/v1/spool/{id}/tag` עם תגיות מובנות, או דרך `PATCH api/v1/spool/{id}` עם `{"extra": {"card_uids": "\"UID1,UID2\""}}` במנגנון האחר (מחרוזת מקודדת ב־JSON כנדרש בממשק ה־API של Spoolman לשדות מותאמים אישית).
6. לאחר הצלחה, `spoollink` מעביר ל־Klipper את פרטי הפילמנט שנמצאו בקריאה לנקודת הקצה
   `spoollink/set` (שרושם הנתב `[spoollink]` של Klipper). נקודת הקצה ממזגת את הנתונים לתוך `filament_protocol.FILAMENT_INFO_STRUCT` ומחילה אותם על `print_task_config`.
7. אם `force_generic_vendor` של SpoolLink מופעל, המטא־נתונים לפילמנט שאינו של Snapmaker
   נשלחים ל־Klipper עם `Generic` בתור היצרן ועם גרסת חומר ריקה. הפעולה שומרת על אובייקט Spoolman שנמצא, מזהה הסליל, מזהה ה־UID של הכרטיס, המטמון, המעקב אחר הסליל הפעיל ודיווח הצריכה.
8. Klipper שומר את המטא־נתונים ב־`print_task_config` ומודיע למנויים.
   `AFC_lane.get_status()` מציג את `spool_id` ל־Fluidd ול־Mainsail.
9. כאשר `clear_missing_card` פועל (ברירת המחדל), עדכון `filament_detect`
   עם `CARD_EVENT_TIME` חדש יותר, ללא `CARD_UID` וללא `CARD_TYPE`, ועם `OFFICIAL` בערך שקר, מציין קריאה שלא מצאה כרטיס. אם `spoollink` שייך את הסליל לערוץ בעקבות קריאת כרטיס ו־`print_task_config` עדיין מכיל את מזהה הסליל הזה, `spoollink` מנקה את הערוץ דרך `spoollink/set` עם נתונים ריקים (בסדר שמוכתב על ידי נעילת הערוץ), כמו Klipper המקורי בהוצאת פילמנט. הסליל ב־Spoolman והשיוך לכרטיס נשמרים, כך שהקריאה הבאה של הכרטיס תטען אותו שוב. המערכת אינה מנקה דבר אם הסליל שויך ללא כרטיס (`SET_SPOOL_ID` בערוץ ריק), אם התג ענה אך לא ניתן היה לקרוא אותו (`CARD_TYPE` מוגדר), אחרי שסליל הערוץ שונה במקום אחר, אחרי ניקוי ישיר דרך `/server/spoollink/assign` או בקריאה הראשונה לאחר הפעלה מחדש של Klipper. פרטי הכרטיס ששייך את הסליל נשמרים רק בזיכרון של Moonraker.


# בדיקות {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` מריץ את `spoolman_test.py` מול קונטיינר `ghcr.io/donkie/spoolman` חדש לכל גרסה (`0.27.0` ו־`0.26.1` כברירת מחדל, או הגרסאות שנמסרו). הבדיקה טוענת את רכיב `spoollink` האמיתי עם רכיבי דמה של Moonraker, ומריצה את `spoollink_migrate.py` ואת פקודות הגדרות הקושחה מול `extended2.cfg` זמני. היא מכסה את שני מנגנוני האחסון למזהי כרטיסים, העברה בשני הכיוונים ודחיית תגיות מובנות בגרסאות Spoolman ישנות. היא דורשת Docker ו־Python 3, וכן PyYAML לבדיקות הגדרות הקושחה.

`spoollink_assign_test.py` באותה תיקייה בודק את `/server/spoollink/assign` ואת פעולת הניקוי של `spoollink/set` ללא Docker, מול מימוש Spoolman בזיכרון.
