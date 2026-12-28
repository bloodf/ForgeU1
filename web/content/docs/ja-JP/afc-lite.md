---
title: "AFC-Lite のスタブ実装"
---

# AFC-Lite のスタブ実装 {#afc-lite-stub-implementation}

**実験的機能**: この機能は実験段階にあり、予告なく削除されることがあります。

## 概要 {#overview}

[ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) を模倣し、Fluidd または Mainsail で AFC パネルを使えるようにする小規模な互換レイヤーです。このスタブは状態だけを報告し、実際の AFC ハードウェアを制御しません。

## 目的 {#why-this-exists}

`Fluidd/Mainsail` の画面から U1 のエクストルーダーを管理できるようにします。

## 主な機能 {#what-it-provides}

**状態の表示:**

- Fluidd と Mainsail の UI 向けの AFC 互換の状態エンドポイントを提供
- U1 の 4 つのエクストルーダーを AFC レーン（E0～E3）に対応付け
- `print_task_config` のフィラメント情報を表示
- Fluidd の造形開始ダイアログでツールごとにレーンを選択可能（Moonraker が
  `filament_weights` と `filament_colors` のメタデータを報告します。更新前にアップロードしたファイルはメタデータを再スキャンしてください）

**マクロ:**

- `CHANGE_TOOL` - `AUTO_FEEDING` を包むマクロ
- `LANE_UNLOAD` - `AUTO_FEEDING UNLOAD=1` を包むマクロ
- `SET_COLOR` - `SET_PRINT_FILAMENT_CONFIG` を包むマクロ
- `SET_MATERIAL` - `SET_PRINT_FILAMENT_CONFIG` を包むマクロ
- `SET_MAP` - `SET_PRINT_EXTRUDER_MAP` を包むマクロ

## 制限事項 {#limitations}

**非対応:**

- Spoolman 連携（今後のリリースで対応予定）
- フィラメントの追跡とデータベース
- フィラメント切れのレーン設定
- 1 つのエクストルーダーを複数の論理ツールに割り当てること
- AFC ハードウェア（ハブ、バッファー、物理デバイス）

**技術上の制約:**

- AFC.cfg の設定は AFC-Lite には一切適用されません
- RFID で読み込んだフィラメントの色や素材などを AFC から変更することはできません。変更するとエラーになります
- 重量は変更できず、1000 g に固定されています
- フィラメント切れのレーンは変更できません
- フィラメントの操作にはすべて U1 純正の `AUTO_FEEDING` を使います
- 状態のみを報告し、実際の AFC 制御は行いません

## 有効化と無効化 {#enablingdisabling}

> **AFC Lite と完全版の AFC-Klipper-Add-On は
> 同時に有効にできません。** 完全版を有効にすると、先に AFC Lite が無効になります。
> 完全版が有効な間は AFC Lite を有効にできません。
> 先に完全版を無効にしてください。

Fluidd または Mainsail の設定で **連携 > Fluidd/Mainsail の AFC Lite** を選んで有効にするか、手動で設定します。

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

無効にするには:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## 例 {#examples}

**Snapmaker Orca との同期:**

![AFC と Snapmaker Orca の同期](images/afc_snpamaker_orca.gif)

**ツールの再割り当て:**

![AFC のツール再割り当て](images/afc_tools.gif)

## 関連項目 {#see-also}

- [Spoolman 連携](spoolman.md) — SpoolLink によるスプールの自動検索、カード UID の紐付け、使用中のスプールの追跡
