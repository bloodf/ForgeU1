---
title: "Projekt formatu OpenSpool"
---

# Projekt formatu OpenSpool {#openspool-format-design}

Rozszerzenia formatu NDEF JSON [OpenSpool](https://openspool.io/rfid.html) przeznaczone do tagów filamentu U1. Dane są zapisywane na tagach NTAG215/216 jako rekord NDEF typu MIME `application/json`.

## Przykładowe dane {#payload-examples}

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

Niestandardowe pole OpenSpool `subtype` pozwala określić podtyp materiału:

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

## Opis pól {#field-reference}

**Pola wymagane:**
- `protocol` – musi mieć wartość „openspool”
- `version` – wersja specyfikacji (np. „1.0”)
- `type` – typ materiału (PLA, PETG, ABS, TPU itp.)
- `color_hex` – kolor w zapisie szesnastkowym (#RRGGBB)

**Opcjonalne pola standardowe:**
- `brand` – nazwa producenta
- `min_temp` / `max_temp` – zakres temperatury dyszy w °C

**Opcjonalne pola rozszerzone (dla U1):**
- `bed_min_temp` / `bed_max_temp` – zakres temperatury stołu w °C
- `subtype` – wariant materiału (Basic, Rapid, HF, Silk itp.)
- `alpha` – przezroczystość koloru (szesnastkowo 00–FF, domyślnie FF)
- `additional_color_hexes` – dodatkowe kolory szpuli wielokolorowej (maksymalnie 4)
- `color_type` – układ kolorów na szpuli wielokolorowej według wartości `filament_colour_type` OrcaSlicer: `0` oznacza gradient, a `1` to wartość domyślna (jeden kolor lub segmenty). Po pominięciu przyjmuje `1`
- `weight` – masa szpuli w gramach
- `diameter` – średnica filamentu w mm (np. 1,75)

## Konwencja nazewnictwa Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca wymaga nazw filamentów zgodnych ze wzorcem `<brand> <type> <subtype>`

Przykłady: `Generic PLA Basic`, `Elegoo PETG Rapid`
