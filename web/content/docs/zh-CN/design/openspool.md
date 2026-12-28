---
title: "OpenSpool 格式设计"
---

# OpenSpool 格式设计 {#openspool-format-design}

耗材标签的 [OpenSpool](https://openspool.io/rfid.html) NDEF JSON 格式的 U1 专用扩展，以 MIME 类型 `application/json` 的 NDEF 记录写入 NTAG215/216 标签。

## 负载示例 {#payload-examples}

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

使用非标准 OpenSpool `subtype` 字段可以指定材料子类型：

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

## 字段参考 {#field-reference}

**必需字段：**
- `protocol` - 必须为 "openspool"
- `version` - 规范版本（例如 "1.0"）
- `type` - 材料类型（PLA、PETG、ABS、TPU 等）
- `color_hex` - 十六进制颜色（#RRGGBB）

**可选标准字段：**
- `brand` - 制造商名称
- `min_temp` / `max_temp` - 喷嘴温度范围，单位为 °C

**可选扩展字段（U1 专用）：**
- `bed_min_temp` / `bed_max_temp` - 热床温度范围，单位为 °C
- `subtype` - 材料变体（Basic、Rapid、HF、Silk 等）
- `alpha` - 颜色透明度（00-FF 十六进制，默认：FF）
- `additional_color_hexes` - 多色线轴的其他颜色（最多 4 种）
- `color_type` - 多色线轴的颜色排列方式，使用 OrcaSlicer 的 `filament_colour_type` 值：`0` = 渐变，`1` = 默认（单色或分段）。省略时默认为 `1`
- `weight` - 线轴重量，单位为克
- `diameter` - 耗材直径，单位为毫米（例如 1.75）

## Snapmaker Orca 命名约定 {#snapmaker-orca-naming-convention}

Snapmaker Orca 要求耗材遵循以下命名模式：`<brand> <type> <subtype>`

示例：`Generic PLA Basic`、`Elegoo PETG Rapid`
