---
title: "Projeto do formato OpenSpool"
---

# Projeto do formato OpenSpool {#openspool-format-design}

Extensões específicas da U1 para o formato JSON NDEF [OpenSpool](https://openspool.io/rfid.html) de etiquetas de filamento, gravado como registro NDEF com tipo MIME `application/json` em etiquetas NTAG215/216.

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

Usando o campo OpenSpool não padronizado `subtype`, é possível especificar um subtipo de material:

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

## Referência de campos {#field-reference}

**Campos obrigatórios:**
- `protocol` - Deve ser "openspool"
- `version` - Versão da especificação (por exemplo, "1.0")
- `type` - Tipo de material (PLA, PETG, ABS, TPU etc.)
- `color_hex` - Cor em formato hexadecimal (#RRGGBB)

**Campos padrão opcionais:**
- `brand` - Nome do fabricante
- `min_temp` / `max_temp` - Faixa de temperatura do bico em °C

**Campos estendidos opcionais (específicos da U1):**
- `bed_min_temp` / `bed_max_temp` - Faixa de temperatura da mesa em °C
- `subtype` - Variante do material (Basic, Rapid, HF, Silk etc.)
- `alpha` - Transparência da cor (hexadecimal 00-FF, padrão: FF)
- `additional_color_hexes` - Cores adicionais para bobinas multicoloridas (até 4)
- `color_type` - Como as cores de uma bobina multicolorida se distribuem, usando valores `filament_colour_type` do OrcaSlicer: `0` = gradiente, `1` = padrão (cor única ou segmentos). Usa `1` por padrão quando omitido
- `weight` - Peso da bobina em gramas
- `diameter` - Diâmetro do filamento em mm (por exemplo, 1.75)

## Convenção de nomes do Snapmaker Orca {#snapmaker-orca-naming-convention}

O Snapmaker Orca exige que filamentos sigam este padrão de nomes: `<brand> <type> <subtype>`

Exemplos: `Generic PLA Basic`, `Elegoo PETG Rapid`
