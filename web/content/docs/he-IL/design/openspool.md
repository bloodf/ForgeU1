---
title: "תכנון תבנית OpenSpool"
---

# תכנון תבנית OpenSpool {#openspool-format-design}

הרחבות ל־U1 בתבנית NDEF JSON של [OpenSpool](https://openspool.io/rfid.html) לתגי פילמנט. הנתונים נכתבים לתגי NTAG215 ו־NTAG216 כרשומת NDEF מסוג MIME‏ `application/json`.

## דוגמאות לתוכן תג {#payload-examples}

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "color_hex": "#FF0000",
  "min_temp": 190,
  "max_temp": 220,
  "bed_min_temp": 50,
  "bed_max_temp": 60
}
```

בשדה `subtype` הלא תקני של OpenSpool אפשר לציין תת־סוג של חומר:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "type": "PETG",
  "subtype": "Rapid",
  "color_hex": "AFAFAF",
  "additional_color_hexes": ["EEFFEE","FF00FF"],
  "color_type": 0,
  "alpha": "FF",
  "brand": "Elegoo",
  "min_temp": "230",
  "max_temp": "260"
}
```

## פירוט שדות {#field-reference}

**שדות חובה:**
- `protocol` – חייב להיות "openspool"
- `version` – גרסת המפרט (למשל "1.0")
- `type` – סוג החומר (PLA,‏ PETG,‏ ABS,‏ TPU וכדומה)
- `color_hex` – צבע בתבנית הקסדצימלית (‎#RRGGBB)

**שדות תקניים אופציונליים:**
- `brand` – שם היצרן
- `min_temp` / `max_temp` – טווח טמפרטורות הדיזה ב־°C

**שדות מורחבים אופציונליים ל־U1:**
- `bed_min_temp` / `bed_max_temp` – טווח טמפרטורות המשטח ב־°C
- `subtype` – גרסת החומר (Basic,‏ Rapid,‏ HF,‏ Silk וכדומה)
- `alpha` – שקיפות צבע (‎00-FF בהקסדצימלי, ברירת המחדל FF)
- `additional_color_hexes` – צבעים נוספים בסלילים רב־צבעיים (עד 4)
- `color_type` – סדר הצבעים בסליל רב־צבעי לפי ערכי `filament_colour_type` של OrcaSlicer: ‏`0` = מעבר צבע, `1` = ברירת מחדל (צבע יחיד או מקטעים). כשחסר, ברירת המחדל היא `1`
- `weight` – משקל הסליל בגרמים
- `diameter` – קוטר הפילמנט במ״מ (למשל 1.75)

## כללי שמות ב־Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca דורש לתת לפילמנטים שמות לפי התבנית `<brand> <type> <subtype>`

לדוגמה: `Generic PLA Basic`,‏ `Elegoo PETG Rapid`
