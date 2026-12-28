---
title: "Conceção do formato OpenSpool"
---

# Conceção do formato OpenSpool {#openspool-format-design}

Extensões específicas da U1 ao formato JSON NDEF [OpenSpool](https://openspool.io/rfid.html) para etiquetas de filamento, escritas como registo NDEF com tipo MIME `application/json` em etiquetas NTAG215/216.

## Exemplos de conteúdo {#payload-examples}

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

Com o campo OpenSpool não padronizado `subtype` é possível indicar um subtipo de material:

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

## Referência dos campos {#field-reference}

**Campos obrigatórios:**
- `protocol` - Tem de ser "openspool"
- `version` - Versão da especificação (por exemplo, "1.0")
- `type` - Tipo de material (PLA, PETG, ABS, TPU, etc.)
- `color_hex` - Cor em formato hexadecimal (#RRGGBB)

**Campos normalizados opcionais:**
- `brand` - Nome do fabricante
- `min_temp` / `max_temp` - Intervalo de temperatura do bico em °C

**Campos alargados opcionais (específicos da U1):**
- `bed_min_temp` / `bed_max_temp` - Intervalo de temperatura da mesa em °C
- `subtype` - Variante do material (Basic, Rapid, HF, Silk, etc.)
- `alpha` - Transparência da cor (hexadecimal 00-FF, predefinição: FF)
- `additional_color_hexes` - Cores adicionais para bobinas multicolor (até 4)
- `color_type` - Como se distribuem as cores de uma bobina multicolor, utilizando os valores `filament_colour_type` do OrcaSlicer: `0` = gradiente, `1` = predefinição (uma cor ou segmentos). Utiliza `1` por predefinição quando omitido
- `weight` - Peso da bobina em gramas
- `diameter` - Diâmetro do filamento em mm (por exemplo, 1.75)

## Convenção de nomes do Snapmaker Orca {#snapmaker-orca-naming-convention}

O Snapmaker Orca exige que os filamentos sigam este padrão de nome: `<brand> <type> <subtype>`

Exemplos: `Generic PLA Basic`, `Elegoo PETG Rapid`
