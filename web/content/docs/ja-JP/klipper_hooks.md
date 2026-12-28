---
title: "Klipper の造形フック"
---

# Klipper の造形フック {#klipper-print-hooks}

ForgeU1 は `fluidd.cfg` にパッチを当て、`PRINT_START`、`PRINT_END`、`CANCEL_PRINT` 用のフックを追加します。機能や独自マクロから、純正マクロを変更せずに造形の各段階のイベントに応答できます。

## 動作の仕組み {#how-it-works}

`PRINT_START` の最後、`PRINT_END` の内部、`CANCEL_PRINT` の内部で、パッチ適用済みのマクロは `print_hooks` が読み込まれていれば `RUN_PRINT_HOOKS`（`klippy/extras/print_hooks.py` が提供）を呼び出します。該当する各 `gcode_macro` は個別に実行されます。フックが失敗するとエラーをログとコンソールに出力し、後続のフックや `TURN_OFF_HEATERS`、`CANCEL_PRINT_BASE` は中断しません。

| イベント | フックの接頭辞 | 呼び出しのタイミング |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | 元の処理の**後** |
| `PRINT_END` | `_PRINT_END_` | 元の処理の**前** |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | `CANCEL_PRINT_BASE`、`M400`、`TURN_OFF_HEATERS` の**後** |

`_PRINT_END_` は退避とヒーター停止の前に実行され、終了処理のフックが停止前に完了できるようにします。`_CANCEL_PRINT_` は `CANCEL_PRINT_BASE`、`M400`、`TURN_OFF_HEATERS` の後に実行されるため、キャンセル時のフックが動く時点でヒーターは停止しています。

ファームウェア設定の **調整 > Klipper ライフサイクルフック** で機能を有効または無効にできます（`extended/klipper/01_print_hooks.cfg` 内の `[print_hooks] enabled`）。

## フックの登録 {#registering-a-hook}

Klipper が読み込む任意の `.cfg` ファイルに、対応する接頭辞を持つ `gcode_macro` を作成します。`extended/klipper/` に配置することを推奨します。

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

既存マクロを変更する必要はありません。実行時に有効な設定からフックを見つけます。

## フックの実行順序 {#hook-ordering}

`printer.lookup_objects('gcode_macro')` からフックを見つけ、マクロ名のアルファベット順に実行します。フックの順序を指定したい場合は、マクロ名の先頭に番号を付けます（例: `_PRINT_END_10_SPOOLMAN`、`_PRINT_END_20_NOTIFY`）。

## パラメーターの受け渡し {#passing-parameters}

フックにはパラメーターが渡されません。スライサーが指定した値（ベッド温度など）が必要なら、`printer.configfile.settings` または共有の `gcode_macro` 変数から読み取ってください。

## 例: チャンバー内 LED {#example-cavity-led}

造形開始時にチャンバー内 LED を点灯し、完了またはキャンセル時に消灯します。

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
