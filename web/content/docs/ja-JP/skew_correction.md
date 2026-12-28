---
title: "スキュー補正"
---

# スキュー補正 {#skew-correction}

U1 向け Klipper ビルドには Klipper の `skew_correction` モジュールが含まれます（[Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper) の `klippy/extras/skew_correction.py`）。拡張ファームウェアでは `extended/klipper/` から有効にし、造形開始時に毎回[造形フック](klipper_hooks.md)で読み込めます。

## 測定 {#measure}

次の 1 行だけを含む `extended/klipper/skew_correction.cfg` を作成し、Klipper を再起動します。

```cfg
[skew_correction]
```

モジュールを補正なしで読み込み、スキュー補正用のコマンドを追加します。Klipper の[スキュー補正ガイド](https://www.klipper3d.org/Skew_Correction.html)に従い、補正用の正方形を造形して、対角線 `AC` と `BD` および辺 `AD` をノギスで測定します。測定値を mm 単位で指定して、次のコマンドをコンソールで実行します。

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

スキューがラジアンと度で表示されます。設定は変更されません。

## 設定手順 {#configure}

同じファイルに、ラジアン値を `xy_skew` に指定したプロファイルと、フックを追加します。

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

Klipper を再起動します。`PRINT_START` の終了時から `PRINT_END` または `CANCEL_PRINT` の開始時まで補正が有効になります。造形中に `GET_CURRENT_SKEW` を実行して確認できます。

## 注意事項 {#notes}

- フックでは `SET_SKEW XY=...` ではなく `SKEW_PROFILE LOAD` を使ってください。U1 のモジュールでは `SET_SKEW XY=...` が `gcode_move` の位置をリセットしないため、次の移動で `X` と `Y` の両方を指定しないと、ヘッドが X 方向にずれることがあります。`SKEW_PROFILE LOAD` と `SET_SKEW CLEAR=1` は位置をリセットします
- `extruder.py` のツール交換では `toolhead.manual_move` でヘッドを動かします。このコマンドは `gcode_move` の座標変換を経由しないため、これらの移動には補正がかかりません
- 造形エラー時は `[virtual_sdcard]` が `CANCEL_PRINT` を実行するため（`fluidd.cfg` の `on_error_gcode`）、キャンセルフックが補正を解除します。一時停止中は補正を保持します
- 再測定するには `_PRINT_START_SKEW` マクロを削除し、Klipper を再起動して正方形を造形します

## 関連項目 {#see-also}

- [Klipper と Moonraker のカスタム設定の読み込み](klipper_includes.md)
- [Klipper の造形フック](klipper_hooks.md)
