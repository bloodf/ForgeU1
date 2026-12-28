---
title: "Progettazione del formato OpenSpool"
---

# Progettazione del formato OpenSpool {#openspool-format-design}

Estensioni specifiche U1 al formato JSON NDEF [OpenSpool](https://openspool.io/rfid.html) per tag filamento, scritte come record NDEF con tipo MIME `application/json` su tag NTAG215/216.

## Esempi di dati {#payload-examples}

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

Usando il campo OpenSpool non standard `subtype` è possibile specificare un sottotipo di materiale:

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

## Riferimento dei campi {#field-reference}

**Campi obbligatori:**
- `protocol` - deve essere "openspool"
- `version` - versione della specifica (per esempio "1.0")
- `type` - tipo di materiale (PLA, PETG, ABS, TPU, ecc.)
- `color_hex` - colore in formato esadecimale (#RRGGBB)

**Campi standard facoltativi:**
- `brand` - nome del produttore
- `min_temp` / `max_temp` - intervallo di temperatura dell'ugello in °C

**Campi estesi facoltativi (specifici U1):**
- `bed_min_temp` / `bed_max_temp` - intervallo di temperatura del piano in °C
- `subtype` - variante del materiale (Basic, Rapid, HF, Silk, ecc.)
- `alpha` - trasparenza del colore (esadecimale 00-FF, predefinito: FF)
- `additional_color_hexes` - colori aggiuntivi per bobine multicolore (fino a 4)
- `color_type` - andamento dei colori di una bobina multicolore, usando i valori `filament_colour_type` di OrcaSlicer: `0` = gradiente, `1` = predefinito (colore singolo o segmenti). Se omesso, il valore predefinito è `1`
- `weight` - peso della bobina in grammi
- `diameter` - diametro del filamento in mm (per esempio 1,75)

## Convenzione dei nomi Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca richiede che i filamenti seguano questo schema di nomi: `<brand> <type> <subtype>`

Esempi: `Generic PLA Basic`, `Elegoo PETG Rapid`
