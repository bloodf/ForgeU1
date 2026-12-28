---
title: "フィラメントフィーダー"
---

# フィラメントフィーダー {#filament-feeders}

U1 が使用するフィラメントフィーダーの構成を選びます。構成による主な違いは **プリロード長** です。これはフィラメントを挿入したとき、フィーダーがツールヘッドに向けて送り出す長さです。純正値の 950 mm は U1 内蔵のフィーダーに適しています。フィーダーをツールヘッドから離して設置する場合は、プリロード長を延ばさないとフィラメントがツールヘッドに届きません。

経路が長い場合に対応するため、`klippy/extras/filament_feed.py` の `preload_length` の上限を 1500 mm から 2500 mm に引き上げます。これは常に適用されます。純正の既定値 950 mm は変わらないため、より長い値を設定するまで動作には影響しません。

## 設定 {#configuration}

ファームウェア設定の Web 画面で **Snapmaker コンポーネント → フィラメントフィーダー** を開き、構成を選びます。

| 選択肢 | プリロード長 | 対象 |
|---|---|---|
| 既定 | 950 mm（純正） | U1 の内蔵フィーダーの配置 |
| BIQU PopStation mini | 2000 mm | [BIQU PopStation mini](#biqu-popstation-mini) に取り付けたフィーダー |

**初期設定** 以外を選ぶと、`[filament_feed left]` と `[filament_feed right]` の両方で `preload_length` を上書きする設定ファイルを `extended/klipper/` にリンクし、Klipper を再起動します。`printer.cfg` は変更しません。この機能がないファームウェアに戻すと、次回の起動時にリンクが自動で削除されます。

> **既定以外の項目は、対応するハードウェアを取り付けた場合のみ選んでください。**
> 純正のフィーダー配置でプリロード長を延ばすと、フィラメントが
> ツールヘッドに強く押し込まれるおそれがあります。

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) は U1 の下に置くフィラメント保管・供給装置で、U1 のフィーダーを装置の引き出し内に移設します。

BIQU の設定ガイドでは、SSH で接続し、`touch /oem/.debug`、`filament_feed.py` の上限を 2500 に引き上げ、`printer.cfg` に `preload_length: 2000` を設定するよう案内しています。純正ファームウェアの更新でこれらの編集は上書きされます。ForgeU1 ではこれらの手順を省き、**Snapmaker コンポーネント → フィラメントフィーダー → BIQU PopStation mini** を選ぶだけで設定できます。

## プリロード長を個別に設定する {#custom-preload-length}

どの設定もフィラメント経路に合わない場合は、**フィラメントフィーダー** を **初期設定** のままにし、Fluidd または Mainsail から `extended/klipper/` に独自のファイルを作成します（[Klipper のカスタム設定の読み込み](klipper_includes.md)を参照）。

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

設定できる値は 600～2500 です。保存後に Klipper を再起動します。

## トラブルシューティング {#troubleshooting}

**フィラメントがツールヘッドに届く前に止まる:** **フィラメントフィーダー** の設定がハードウェアに合っているか確認してください。独自のファイルを使う場合は、`extended/klipper/` にあり、拡張子が `.cfg` であることを確認してください。

**`preload_length` エラーで Klipper が起動しない:** 値が 600～2500 mm の範囲外です。
