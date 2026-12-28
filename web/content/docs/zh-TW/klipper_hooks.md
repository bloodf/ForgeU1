---
title: "Klipper 列印掛鉤"
---

# Klipper 列印掛鉤 {#klipper-print-hooks}

ForgeU1 修補 `fluidd.cfg`，為 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 新增掛鉤系統。功能及自訂巨集可回應列印生命週期事件，無須修改任何原廠巨集。

## 運作方式 {#how-it-works}

在 `PRINT_START` 結尾、`PRINT_END` 及 `CANCEL_PRINT` 中，載入 `print_hooks` 時，修補過的巨集會呼叫 `RUN_PRINT_HOOKS`（由 `klippy/extras/print_hooks.py` 提供）。每個符合的 `gcode_macro` 都獨立執行：失敗的掛鉤會記錄錯誤並顯示主控台訊息，但不會中止後續掛鉤、`TURN_OFF_HEATERS` 或 `CANCEL_PRINT_BASE`。

| 事件 | 掛鉤前綴 | 呼叫時機 |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | 原始動作**之後** |
| `PRINT_END` | `_PRINT_END_` | 原始動作**之前** |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | `CANCEL_PRINT_BASE`、`M400` 和 `TURN_OFF_HEATERS` **之後** |

`_PRINT_END_` 在停放和關閉加熱器之前執行，使清理掛鉤能在關閉前完成。`_CANCEL_PRINT_` 在 `CANCEL_PRINT_BASE`、`M400` 和 `TURN_OFF_HEATERS` 之後執行，因此取消掛鉤執行時加熱器已關閉。

可在韌體設定的**調整 > Klipper 生命週期掛鉤**中啟用或停用此功能（`extended/klipper/01_print_hooks.cfg` 中的 `[print_hooks] enabled`）。

## 註冊掛鉤 {#registering-a-hook}

在 Klipper 載入的任意 `.cfg` 檔案中，建立具有相符前綴的 `gcode_macro`。建議放在 `extended/klipper/` 中。

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

不需要修改既有巨集。掛鉤會在執行時從目前設定中探索。

## 掛鉤順序 {#hook-ordering}

掛鉤透過 `printer.lookup_objects('gcode_macro')` 探索，並依巨集名稱的字母順序執行。如果掛鉤之間的順序很重要，請在巨集名稱中使用數字前綴（例如 `_PRINT_END_10_SPOOLMAN`、`_PRINT_END_20_NOTIFY`）。

## 傳遞參數 {#passing-parameters}

掛鉤不接收參數。若掛鉤需要切片軟體提供的值（例如熱床溫度），請從 `printer.configfile.settings` 或共用的 `gcode_macro` 變數讀取。

## 範例：腔體 LED {#example-cavity-led}

列印開始時開啟腔體 LED，結束或取消時關閉。

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
