---
title: "OpenSpool 格式設計"
---

# OpenSpool 格式設計 {#openspool-format-design}

[OpenSpool](https://openspool.io/rfid.html) NDEF JSON 線材標籤格式的 U1 專用擴充，以 MIME 類型 `application/json` 的 NDEF 紀錄寫入 NTAG215/216 標籤。

## 負載範例 {#payload-examples}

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

使用非標準 OpenSpool `subtype` 欄位可指定材料子類型：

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

## 欄位參考 {#field-reference}

**必要欄位：**
- `protocol` - 必須為「openspool」
- `version` - 規格版本（例如「1.0」）
- `type` - 材料類型（PLA、PETG、ABS、TPU 等）
- `color_hex` - 十六進位格式的顏色（#RRGGBB）

**選用標準欄位：**
- `brand` - 製造商名稱
- `min_temp` / `max_temp` - 噴嘴溫度範圍，單位為 °C

**選用延伸欄位（U1 專用）：**
- `bed_min_temp` / `bed_max_temp` - 熱床溫度範圍，單位為 °C
- `subtype` - 材料變體（Basic、Rapid、HF、Silk 等）
- `alpha` - 顏色透明度（十六進位 00-FF，預設：FF）
- `additional_color_hexes` - 多色線軸的額外顏色（最多 4 種）
- `color_type` - 多色線軸的顏色排列方式，使用 OrcaSlicer 的 `filament_colour_type` 值：`0` = 漸層、`1` = 預設（單色或色段）。省略時預設為 `1`
- `weight` - 線軸重量，單位為公克
- `diameter` - 線材直徑，單位為毫米（例如 1.75）

## Snapmaker Orca 命名慣例 {#snapmaker-orca-naming-convention}

Snapmaker Orca 要求線材遵循此命名模式：`<brand> <type> <subtype>`

範例：`Generic PLA Basic`、`Elegoo PETG Rapid`
