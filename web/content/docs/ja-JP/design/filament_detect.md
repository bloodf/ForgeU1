---
title: "外部 RFID のサポート"
---

# 外部 RFID のサポート {#external-rfid-support}

この文書は、ForgeU1 の外部 RFID 連携のインターフェイス仕様を定めます。ビルドとオーバーレイの作業手順については、[ソースからビルドする](../development.md)を参照してください。

## `filament_detect` のフィールド {#filament_detect-fields}

`filament_detect` オブジェクトは各チャンネルのフィラメントの状態を `FILAMENT_INFO_STRUCT` に保持します。同じフィールド名が以下で使われます。

- `GET /printer/objects/query?filament_detect` が `result.status.filament_detect.info[channel]` で返す値
- `POST /printer/filament_detect/set` が `info` オブジェクトで受け付ける値（書き込み可能なフィールドのみ。不明なキーは拒否）

書き込み可能なフィールド

| フィールド | 型 | 許容値 / 形式 | 備考 |
|---|---|---|---|
| `VENDOR` | `string` | 任意の文字列 | |
| `MAIN_TYPE` | `string` | `PLA`、`PETG`、`ABS`、`TPU`、`PVA`、`ASA`、`PA`、`PA-CF`、`PA-GF`、`PC`、`PETG-CF`、`PLA-CF`、`PEBA`、`TPE`、`PAHT-CF`、`PA6-CF`、`PA6-GF`、`ASA-CF` | ほかの値も受け付けますが、RFID プロトコルにはマッピングされません。 |
| `SUB_TYPE` | `string` | `Basic`、`Matte`、`SnapSpeed`、`Silk`、`Support`、`HF`、`95A`、`95A HF` | ほかの値も受け付けますが、RFID プロトコルにはマッピングされません。 |
| `RGB_1` | `int` | RGB の整数値 | |
| `RGB_2` | `int` | RGB の整数値 | 読み取りには `COLOR_NUMS` >= 2 が必要 |
| `RGB_3` | `int` | RGB の整数値 | 読み取りには `COLOR_NUMS` >= 3 が必要 |
| `RGB_4` | `int` | RGB の整数値 | 読み取りには `COLOR_NUMS` >= 4 が必要 |
| `RGB_5` | `int` | RGB の整数値 | 読み取りには `COLOR_NUMS` >= 5 が必要 |
| `MULTI_MODE` | `int` | `0` = セグメント、`1` = グラデーション | 複数色の表示モード（Snapmaker の値）。`filament_color_multi[channel].mode` として報告されます。 |
| `ALPHA` | `int` | 0〜255 の整数 | |
| `HOTEND_MIN_TEMP` | `int` | 整数 | |
| `HOTEND_MAX_TEMP` | `int` | 整数 | |
| `BED_TEMP` | `int` | 整数 | |
| `CARD_UID` | `list[int]` | バイト値を表す整数の配列 | タグが実際に存在することを示します。フィラメントのデータとは独立しています。 |
| `CARD_TYPE` | `string` | `NTAG`、`M1` | タグのハードウェアの種類。フィラメントのデータとは独立しています。 |
| `SKU` | `int` | 整数 | |

読み取り専用のフィールド（照会時には返されますが、`set` では受け付けません）

| フィールド | 備考 |
|---|---|
| `ARGB_COLOR` | 派生値：`(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `info` に `CARD_UID` 以外のフィラメントのフィールドが 1 つ以上ある場合に `true` |
| `CARD_EVENT_TIME` | このチャンネルのレコードを `filament_detect/set` または M1/NTAG ハードウェアからの直接読み取りで最後に書き込んだ時点の `float`、`self.reactor.monotonic()` |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | 派生値：指定された `RGB_x` フィールドの数（最小 1） |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## API 仕様：`filament_detect/set` {#api-contract-filament_detectset}

エンドポイント

- `POST /printer/filament_detect/set`

リクエストの形式

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| フィールド | 必須 | 型 | 許容値 |
|---|---|---|---|
| `channel` | はい | `int` | `0..3` |
| `info` | いいえ | `object` | 下記の設定時の挙動を参照 |
| `clear` | いいえ | `int` または `bool` | `0`（既定値）または `1`。`1` を指定し、フィラメントのフィールドがない場合は `print_task_config` のスロットも空にします。 |

レスポンス

- 成功：`{"state": "success"}`
- エラー：`{"state": "error", "message": "..."}`

### 設定時の挙動 {#set-semantics}

エンドポイントには 4 つのモードがあり、`info` 内のフィラメントのフィールドによって決まります。`CARD_UID` はモードと独立して指定でき、タグにフィラメントデータがない場合も、物理タグの存在を記録できます。

| モード | `info` の内容 | `OFFICIAL` | 更新方法 |
|---|---|---|---|
| 完全更新 | フィラメントのフィールドが 1 つ以上（`CARD_UID` は任意） | `true` | `_filament_info_update` を呼び出し、`print_task_config` に同期 |
| タグはあるがデータなし | `CARD_UID` のみ | `false` | 直接代入。`print_task_config` は変更なし |
| フィラメントデータなし | 空（`{}`） | `false` | 直接代入。フィラメントのフィールドを `FILAMENT_INFO_STRUCT` の既定値に戻す。`print_task_config` は変更なし |
| タグを読み取れない | 省略 | 変更なし、または `false` | スロットにゼロ以外の `CARD_UID` がある間は `state` だけを待機状態に設定し、レコードを保持します。それ以外は `info` が空の場合と同じです。 |

`clear: 1` は最後の 3 モードの動作を変更します。`print_task_config` でスロットが純正扱いの場合は `_filament_info_update` を呼び出し、そちらでもスロットを空にします。ユーザーが設定したフィラメントは純正扱いにならず、削除されません。`clear: 1` を指定して `info` を省略した場合は、レコードに `CARD_UID` があっても消去します。

スロットを空にする場合、リーダーは `clear: 1` を送信する必要があります。

```json
{"channel": 0, "info": {}, "clear": 1}
```

タグが見つからない場合は、リーダーが `info` を省略します。読み取りに 1 回失敗しただけでは、以前読み取ったカードは削除されません。フィラメントを取り外したとき、`FILAMENT_DT_CLEAR` を指定したとき、または空の `info` や `clear: 1` で呼び出したときに、レコードが消去されます。

`CARD_UID` と `CARD_TYPE` はいずれも `has_params` を計算する前に取り除くため、`OFFICIAL` に含まれません。`CARD_TYPE` はハードウェアによる読み取り時に自動で入力されます（`NTAG` は `filament_protocol_ndef` 経由、`M1` は `filament_protocol` 経由）。

`channel` は通常、割り当て先のツールヘッドを示します。外部リーダーで任意の RFID ホルダー割り当てを有効にした場合は、代わりに物理ホルダーを示します。フィラメントの状態を更新する前に、設定済みのツールヘッドに変換されます。外部リーダーの既定モードでは、既存の API クライアントをそのまま使えます。

## OpenRFID 連携 {#openrfid-integration}

OpenRFID は Moonraker 経由で `filament_detect/set` を呼び出します。通信方法は `extended2.cfg` の `[components]
openrfid_transport`、または[ファームウェア設定](../firmware_config.md)の **OpenRFID から Moonraker への通信方式**で選びます。

| 値 | エクスポーター | 設定ファイル | Moonraker の `force_logins` 使用時 |
|---|---|---|---|
| `socket`（既定） | `moonraker_socket_exporter`、`/oem/printer_data/comms/moonraker.sock` 上の JSON-RPC `printer.filament_detect.set` | `openrfid_u1_socket.cfg`、`openrfid_u1_{vendor,generic}_socket.cfg` | 動作します。ソケットにログインは不要です。 |
| `http`（従来方式） | `webhook_exporter`、`POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`、`openrfid_u1_{vendor,generic}_http.cfg` | 401 で拒否されます。 |

どちらも同じデータを送信します。`openrfid_user.cfg` 内のエクスポーター設定で上記セクションの一部のキーだけを上書きする場合は、`[moonraker_socket_exporter success_exporter]` など、選択した通信方法に対応するセクション名を指定します。

エクスポーター

| エクスポーター | イベント | ペイロード | 効果 |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | UID のみ設定します。タグのペイロードをデコードできない場合もハードウェア UID を取得します。 |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | タグを読み取れません。検出を終了し、スロットに登録済みのカードを保持します。 |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | タグのフィラメントデータで完全更新します。 |

要求に応じて読み取るモードでは、UID が空の場合もタグが見つからなかった場合と同じく、試行回数を 1 回消費します。残りの試行回数が 0 になると、OpenRFID は `TAG_NOT_PRESENT` を送信します。

プロセッサーが `color_mode` `gradient` を報告すると、`success_exporter` は `MULTI_MODE` `1` を送信します。それ以外は `0` を送信します。パッチ `05-openspool-gradient-color-mode.patch` は OpenRFID の OpenSpool プロセッサーに `color_mode` と、`color_type` および `additional_color_hexes` の読み取りを追加します。パッチ `19-snapmaker-color-mode.patch` は Snapmaker プロセッサーに `color_mode` を追加します。Snapmaker M1 タグの `MULTI_MODE` が `0` の場合は `segment`、それ以外の値の場合は `gradient` になります。ほかのプロセッサーは `0` を報告します。

## OpenSpool U1 拡張形式の入力 {#openspool-u1-extended-format-input}

このファームウェアでは **OpenSpool U1 Extended Format** という OpenSpool の拡張形式を使います。

最小のペイロード

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

拡張ペイロード

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

OpenSpool U1 拡張形式のマッピングプロファイル

| OpenSpool のフィールド | `filament_detect/set.info` | `print_task_config` の対象フィールド | 規則 |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | 文字列をそのまま渡す |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | 大文字を推奨 |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | 文字列をそのまま渡す |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | `RRGGBB` に正規化し、整数に変換。アルファ値は後で追加 |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | 整数をそのまま渡し、`RGB_1` と組み合わせて `RRGGBBAA` にする |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | `filament_detect` のみに保存 |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | `filament_detect` のみに保存 |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | ベッド温度 1 つにまとめる |
| `protocol` | `N/A` | `N/A` | パーサーの検証だけに使用 |
| `version` | `N/A` | `N/A` | 対応するエンドポイントのフィールドなし |
| `additional_color_hexes` | `RGB_2`〜`RGB_N` | `N/A` | `RGB_2`〜`RGB_5` にマッピング。`COLOR_NUMS` は色の総数から算出 |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer の値から Snapmaker の値へ変換。`0`（グラデーション）は `1` に、`1` または指定なし（既定）は `0` に変換 |
| `diameter` | `N/A` | `N/A` | 対応するエンドポイントのフィールドなし |
| `weight` | `N/A` | `N/A` | 対応するエンドポイントのフィールドなし |

### 例 {#example}

変換元の OpenSpool U1 拡張ペイロード

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

呼び出し 1（外部ブリッジまたはクライアントで変換して書き込み）

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

呼び出し 1 の応答

```json
{
  "state": "success"
}
```

呼び出し 2（`filament_detect` の読み取り）

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

呼び出し 2 の応答（該当部分）

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

呼び出し 3（`print_task_config` の読み取り）

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

呼び出し 3 の応答（該当部分）

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

この例の変換結果

| 変換元 | 変換後の値 | 対象フィールド |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| 派生値 | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` の規則 | 空でない `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| 同期された識別情報 | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## 参照 {#references}

リポジトリのオーバーレイ

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper のソースコード

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
