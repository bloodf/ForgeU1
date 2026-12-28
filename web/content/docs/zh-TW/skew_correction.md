---
title: "歪斜校正"
---

# 歪斜校正 {#skew-correction}

U1 Klipper 組建包含 Klipper 的 `skew_correction` 模組（[Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper) 中的 `klippy/extras/skew_correction.py`）。使用擴充韌體時，可從 `extended/klipper/` 啟用，並在每次列印開始時透過[列印掛鉤](klipper_hooks.md)載入。

## 測量 {#measure}

建立僅含以下一行的 `extended/klipper/skew_correction.cfg`，並重新啟動 Klipper：

```cfg
[skew_correction]
```

這會載入模組但不套用校正，並新增歪斜命令。列印歪斜校準方塊，然後依 Klipper [歪斜校正指南](https://www.klipper3d.org/Skew_Correction.html)所述，使用游標卡尺測量對角線 `AC`、`BD` 及邊長 `AD`。接著在主控台執行以下命令，填入以 mm 為單位的測量值：

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

此命令以弧度和角度顯示歪斜量，不會變更任何設定。

## 設定 {#configure}

在同一檔案中新增設定檔，於 `xy_skew` 填入弧度值，並加入掛鉤：

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

重新啟動 Klipper。校正從 `PRINT_START` 結尾啟用，直到 `PRINT_END` 或 `CANCEL_PRINT` 開始時停止。列印期間執行 `GET_CURRENT_SKEW` 可檢查狀態。

## 注意事項 {#notes}

- 在掛鉤中使用 `SKEW_PROFILE LOAD`，不要使用 `SET_SKEW XY=...`。U1 模組中的 `SET_SKEW XY=...` 不會重設 `gcode_move` 位置，因此下一個未同時指定 `X` 和 `Y` 的移動可能使工具頭沿 X 軸偏移。`SKEW_PROFILE LOAD` 和 `SET_SKEW CLEAR=1` 則會重設該位置
- `extruder.py` 中的工具切換使用 `toolhead.manual_move` 移動工具頭，會略過 `gcode_move` 轉換，因此這些移動不受校正
- 列印錯誤時，`[virtual_sdcard]` 會執行 `CANCEL_PRINT`（`fluidd.cfg` 中的 `on_error_gcode`），因此取消掛鉤會清除校正。暫停的列印會保留校正
- 若要重新測量，請移除 `_PRINT_START_SKEW` 巨集、重新啟動 Klipper，然後列印方塊

## 另請參閱 {#see-also}

- [Klipper 和 Moonraker 自訂包含檔](klipper_includes.md)
- [Klipper 列印掛鉤](klipper_hooks.md)
