---
title: "偏斜校正"
---

# 偏斜校正 {#skew-correction}

U1 Klipper 构建包含 Klipper 的 `skew_correction` 模块（[Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper) 中的 `klippy/extras/skew_correction.py`）。使用扩展固件时，可以从 `extended/klipper/` 启用它，并在每次打印开始时通过[打印钩子](klipper_hooks.md)加载。

## 测量 {#measure}

创建只含以下一行的 `extended/klipper/skew_correction.cfg`，然后重启 Klipper：

```cfg
[skew_correction]
```

这会加载模块但不启用校正，并添加偏斜命令。打印偏斜校准方块，按照 Klipper [偏斜校正指南](https://www.klipper3d.org/Skew_Correction.html)使用卡尺测量对角线 `AC`、`BD` 和边长 `AD`。然后在控制台中运行以下命令，填入以 mm 为单位的测量值：

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

该命令以弧度和角度输出偏斜值，不会更改任何设置。

## 配置 {#configure}

在同一文件中添加配置，将弧度值填入 `xy_skew`，并添加钩子：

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

重启 Klipper。校正从 `PRINT_START` 结束时开始，持续到 `PRINT_END` 或 `CANCEL_PRINT` 开始时。打印期间运行 `GET_CURRENT_SKEW` 可检查校正状态。

## 注意事项 {#notes}

- 在钩子中使用 `SKEW_PROFILE LOAD`，不要使用 `SET_SKEW XY=...`。在 U1 模块中，`SET_SKEW XY=...` 不会重置 `gcode_move` 位置，因此下一次未同时指定 `X` 和 `Y` 的移动可能使打印头沿 X 轴偏移。`SKEW_PROFILE LOAD` 和 `SET_SKEW CLEAR=1` 会重置该位置
- `extruder.py` 中的换工具操作使用 `toolhead.manual_move` 移动打印头，跳过 `gcode_move` 变换，因此这些移动不会被校正
- 打印出错时，`[virtual_sdcard]` 会运行 `CANCEL_PRINT`（`fluidd.cfg` 中的 `on_error_gcode`），因此取消钩子会清除校正。暂停的打印会保留校正
- 如需重新测量，删除 `_PRINT_START_SKEW` 宏，重启 Klipper 并打印方块

## 另请参阅 {#see-also}

- [Klipper 和 Moonraker 自定义包含文件](klipper_includes.md)
- [Klipper 打印钩子](klipper_hooks.md)
