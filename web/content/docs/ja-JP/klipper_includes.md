---
title: "Klipper と Moonraker のカスタム設定の読み込み"
---

# Klipper と Moonraker のカスタム設定の読み込み {#klipper-and-moonraker-custom-includes}


Fluidd または Mainsail の Web 画面から Klipper と Moonraker の独自設定ファイルを追加できます。

次の場所から設定ファイルを自動で読み込みます。
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## 使い方 {#usage}

1. Fluidd または Mainsail（`http://<printer-ip>`）を開きます
2. **設定** タブを開きます
3. **extended/klipper/** または **extended/moonraker/** フォルダーを開きます
4. 独自設定を記述した `.cfg` ファイルを作成します
5. 変更後、該当するサービスを再起動します

### 例: 独自の Klipper マクロ {#example-custom-klipper-macro}

`extended/klipper/custom-macros.cfg` を作成します。

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

カメラの設定例は[カメラ対応](camera_support.md#configuration)を参照してください。

## 注意事項 {#important-notes}

- `extended/klipper/` と `extended/moonraker/` にあるすべての `.cfg` ファイルが自動で読み込まれます
- 再起動後も設定ファイルは保持されます
- プレースホルダーの `00_keep.cfg` ファイルを変更または削除しないでください
- 設定が無効だと Klipper や Moonraker が起動しません
- 造形する前に、変更後の動作を慎重に確認してください

## 設定の復旧 {#configuration-recovery}

無効な設定で Moonraker に問題が発生した場合（プリンターが Wi-Fi に接続できない場合）は、[ファームウェア設定の復旧とリセット](firmware_config.md#recovery--reset)の手順に従ってください。

## 関連項目 {#see-also}

- [Klipper の造形フック](klipper_hooks.md) - 独自設定から `PRINT_START`、`PRINT_END`、`CANCEL_PRINT` イベントに応答します
