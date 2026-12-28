---
title: "Формат OpenSpool"
---

# Формат OpenSpool {#openspool-format-design}

Дополнения для U1 к формату NDEF JSON [OpenSpool](https://openspool.io/rfid.html) для меток филамента. Данные записываются на метки NTAG215/216 как запись NDEF с типом MIME `application/json`.

## Примеры данных {#payload-examples}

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

Нестандартное поле OpenSpool `subtype` позволяет указать подтип материала:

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

## Справочник полей {#field-reference}

**Обязательные поля:**
- `protocol` — должно быть «openspool»
- `version` — версия спецификации, например «1.0»
- `type` — тип материала (PLA, PETG, ABS, TPU и т. д.)
- `color_hex` — цвет в шестнадцатеричном формате (#RRGGBB)

**Необязательные стандартные поля:**
- `brand` — название производителя
- `min_temp` / `max_temp` — диапазон температуры сопла в °C

**Необязательные расширенные поля для U1:**
- `bed_min_temp` / `bed_max_temp` — диапазон температуры стола в °C
- `subtype` — вариант материала (Basic, Rapid, HF, Silk и т. д.)
- `alpha` — прозрачность цвета (шестнадцатеричное значение от 00 до FF, по умолчанию FF)
- `additional_color_hexes` — дополнительные цвета многоцветной катушки (до 4)
- `color_type` — способ перехода между цветами многоцветной катушки, заданный значениями `filament_colour_type` из OrcaSlicer: `0` — градиент, `1` — стандартный режим (один цвет или сегменты). Если поле отсутствует, используется `1`
- `weight` — масса катушки в граммах
- `diameter` — диаметр филамента в мм, например 1.75

## Именование в Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca требует следующий шаблон имён филамента: `<brand> <type> <subtype>`

Примеры: `Generic PLA Basic`, `Elegoo PETG Rapid`
