---
title: "Diseño del formato OpenSpool"
---

# Diseño del formato OpenSpool {#openspool-format-design}

Extensiones específicas de U1 al formato JSON NDEF de [OpenSpool](https://openspool.io/rfid.html) para etiquetas de filamento, escritas como registro NDEF con tipo MIME `application/json` en etiquetas NTAG215/216.

## Ejemplos de datos {#payload-examples}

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

Mediante el campo no estándar `subtype` de OpenSpool se puede especificar un subtipo de material:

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

## Referencia de campos {#field-reference}

**Campos obligatorios:**
- `protocol` - Debe ser "openspool"
- `version` - Versión de la especificación (por ejemplo, "1.0")
- `type` - Tipo de material (PLA, PETG, ABS, TPU, etc.)
- `color_hex` - Color en formato hexadecimal (#RRGGBB)

**Campos estándar opcionales:**
- `brand` - Nombre del fabricante
- `min_temp` / `max_temp` - Intervalo de temperatura de boquilla en °C

**Campos extendidos opcionales (específicos de U1):**
- `bed_min_temp` / `bed_max_temp` - Intervalo de temperatura de cama en °C
- `subtype` - Variante de material (Basic, Rapid, HF, Silk, etc.)
- `alpha` - Transparencia de color (00-FF hexadecimal, predeterminado: FF)
- `additional_color_hexes` - Colores adicionales para bobinas multicolor (hasta 4)
- `color_type` - Cómo se distribuyen los colores de una bobina multicolor, usando valores `filament_colour_type` de OrcaSlicer: `0` = degradado, `1` = predeterminado (un solo color o segmentos). Por defecto `1` cuando se omite
- `weight` - Peso de la bobina en gramos
- `diameter` - Diámetro del filamento en mm (por ejemplo, 1,75)

## Convención de nombres de Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca requiere que los filamentos sigan este patrón de nombres: `<brand> <type> <subtype>`

Ejemplos: `Generic PLA Basic`, `Elegoo PETG Rapid`
