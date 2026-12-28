---
title: "Aufbau des OpenSpool-Formats"
---

# Aufbau des OpenSpool-Formats {#openspool-format-design}

U1-spezifische Erweiterungen des NDEF-JSON-Formats von [OpenSpool](https://openspool.io/rfid.html) für Filament-Tags. Sie werden als NDEF-Eintrag mit MIME-Typ `application/json` auf NTAG215- und NTAG216-Tags geschrieben.

## Beispiele für Nutzdaten {#payload-examples}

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

Mit dem zusätzlichen OpenSpool-Feld `subtype` kannst du einen Materialuntertyp angeben:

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

## Feldübersicht {#field-reference}

**Pflichtfelder:**
- `protocol` – Muss „openspool“ lauten
- `version` – Version der Spezifikation (z. B. „1.0“)
- `type` – Materialtyp (PLA, PETG, ABS, TPU usw.)
- `color_hex` – Farbe im Hexadezimalformat (#RRGGBB)

**Optionale Standardfelder:**
- `brand` – Herstellername
- `min_temp` / `max_temp` – Düsentemperaturbereich in °C

**Optionale erweiterte Felder (U1-spezifisch):**
- `bed_min_temp` / `bed_max_temp` – Druckbetttemperaturbereich in °C
- `subtype` – Materialvariante (Basic, Rapid, HF, Silk usw.)
- `alpha` – Farbtransparenz (hexadezimal 00–FF, Standard: FF)
- `additional_color_hexes` – Zusätzliche Farben bei mehrfarbigen Spulen (bis zu 4)
- `color_type` – Anordnung der Farben bei einer mehrfarbigen Spule anhand der `filament_colour_type`-Werte von OrcaSlicer: `0` = Verlauf, `1` = Standard (einzelne Farbe oder Segmente). Ohne Angabe gilt `1`
- `weight` – Spulengewicht in Gramm
- `diameter` – Filamentdurchmesser in mm (z. B. 1,75)

## Namensschema in Snapmaker Orca {#snapmaker-orca-naming-convention}

In Snapmaker Orca müssen Filamentnamen diesem Schema folgen: `<brand> <type> <subtype>`

Beispiele: `Generic PLA Basic`, `Elegoo PETG Rapid`
