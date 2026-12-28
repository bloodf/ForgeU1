---
title: "OpenSpool biçim tasarımı"
---

# OpenSpool biçim tasarımı {#openspool-format-design}

Filament etiketleri için [OpenSpool](https://openspool.io/rfid.html) NDEF JSON biçiminin U1'e özgü uzantıları. NTAG215/216 etiketlerine `application/json` MIME türünde bir NDEF kaydı olarak yazılır.

## Yük örnekleri {#payload-examples}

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

OpenSpool'un standart dışı `subtype` alanıyla malzeme alt türü belirtilebilir:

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

## Alan başvurusu {#field-reference}

**Zorunlu alanlar:**
- `protocol` - "openspool" olmalıdır
- `version` - Belirtim sürümü (ör. "1.0")
- `type` - Malzeme türü (PLA, PETG, ABS, TPU vb.)
- `color_hex` - Onaltılık biçimde renk (#RRGGBB)

**İsteğe bağlı standart alanlar:**
- `brand` - Üretici adı
- `min_temp` / `max_temp` - °C cinsinden nozül sıcaklık aralığı

**İsteğe bağlı genişletilmiş alanlar (U1'e özgü):**
- `bed_min_temp` / `bed_max_temp` - °C cinsinden tabla sıcaklık aralığı
- `subtype` - Malzeme çeşidi (Basic, Rapid, HF, Silk vb.)
- `alpha` - Renk saydamlığı (onaltılık 00-FF, varsayılan FF)
- `additional_color_hexes` - Çok renkli makaralar için ek renkler (en fazla 4)
- `color_type` - Çok renkli makarada renklerin dizilimi. OrcaSlicer'ın `filament_colour_type` değerlerini kullanır: `0` = renk geçişi, `1` = varsayılan (tek renk veya bölümler). Alan verilmezse `1` kullanılır
- `weight` - Gram cinsinden makara ağırlığı
- `diameter` - mm cinsinden filament çapı (ör. 1.75)

## Snapmaker Orca adlandırma kuralı {#snapmaker-orca-naming-convention}

Snapmaker Orca, filamentlerin şu biçimde adlandırılmasını gerektirir: `<brand> <type> <subtype>`

Örnekler: `Generic PLA Basic`, `Elegoo PETG Rapid`
