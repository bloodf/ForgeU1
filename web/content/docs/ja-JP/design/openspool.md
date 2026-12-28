---
title: "OpenSpool 形式の設計"
---

# OpenSpool 形式の設計 {#openspool-format-design}

フィラメントタグ向けの [OpenSpool](https://openspool.io/rfid.html) NDEF JSON 形式に対する U1 固有の拡張です。NTAG215/216 タグには MIME タイプ `application/json` の NDEF レコードとして書き込みます。

## ペイロードの例 {#payload-examples}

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

OpenSpool の非標準フィールド `subtype` で、素材のサブタイプを指定できます。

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

## フィールドリファレンス {#field-reference}

**必須フィールド**
- `protocol`："openspool" を指定
- `version`：仕様バージョン（例："1.0"）
- `type`：素材の種類（PLA、PETG、ABS、TPU など）
- `color_hex`：16 進数の色（#RRGGBB）

**任意の標準フィールド**
- `brand`：メーカー名
- `min_temp` / `max_temp`：ノズル温度の範囲（°C）

**任意の拡張フィールド（U1 固有）**
- `bed_min_temp` / `bed_max_temp`：ベッド温度の範囲（°C）
- `subtype`：素材のバリエーション（Basic、Rapid、HF、Silk など）
- `alpha`：色の透明度（16 進数の 00〜FF、既定値は FF）
- `additional_color_hexes`：複数色スプールの追加色（最大 4 色）
- `color_type`：複数色スプールの色の移り変わり。OrcaSlicer の `filament_colour_type` の値を使います。`0` はグラデーション、`1` は標準（単色またはセグメント）です。省略時は `1` を使います。
- `weight`：スプールの重量（g）
- `diameter`：フィラメントの直径（mm、例：1.75）

## Snapmaker Orca の命名規則 {#snapmaker-orca-naming-convention}

Snapmaker Orca に登録するフィラメントは次の命名規則に従う必要があります。`<brand> <type> <subtype>`

例：`Generic PLA Basic`、`Elegoo PETG Rapid`
