---
title: "OpenSpool 형식 설계"
---

# OpenSpool 형식 설계 {#openspool-format-design}

필라멘트 태그용 [OpenSpool](https://openspool.io/rfid.html) NDEF JSON 형식의 U1 전용 확장입니다. MIME 유형이 `application/json`인 NDEF 레코드로 NTAG215/216 태그에 기록합니다.

## 페이로드 예제 {#payload-examples}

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

비표준 OpenSpool 필드 `subtype`으로 소재의 세부 유형을 지정할 수 있습니다.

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

## 필드 참조 {#field-reference}

**필수 필드:**
- `protocol` - 반드시 "openspool"
- `version` - 사양 버전(예: "1.0")
- `type` - 소재 유형(PLA, PETG, ABS, TPU 등)
- `color_hex` - 16진수 색상(#RRGGBB)

**선택 표준 필드:**
- `brand` - 제조사 이름
- `min_temp` / `max_temp` - 노즐 온도 범위(°C)

**선택 확장 필드(U1 전용):**
- `bed_min_temp` / `bed_max_temp` - 베드 온도 범위(°C)
- `subtype` - 소재 세부 유형(Basic, Rapid, HF, Silk 등)
- `alpha` - 색상 투명도(16진수 00-FF, 기본값 FF)
- `additional_color_hexes` - 다색 스풀의 추가 색상(최대 4개)
- `color_type` - 다색 스풀에서 색상이 이어지는 방식입니다. OrcaSlicer의 `filament_colour_type` 값인 `0`(그라데이션)과 `1`(기본값, 단색 또는 구간)를 사용합니다. 생략하면 `1`를 사용합니다.
- `weight` - 스풀 무게(g)
- `diameter` - 필라멘트 지름(mm, 예: 1.75)

## Snapmaker Orca 이름 규칙 {#snapmaker-orca-naming-convention}

Snapmaker Orca에서 필라멘트 이름은 `<brand> <type> <subtype>` 형식을 따라야 합니다.

예: `Generic PLA Basic`, `Elegoo PETG Rapid`
