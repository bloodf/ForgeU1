---
title: "ForgeU1 の API とインターフェイス仕様"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 の拡張 API とインターフェイス仕様 {#u1-extended-apis-and-contracts}

ForgeU1 は [`u1control`](plugins.md) などの Moonraker クライアント向けに、後方互換性のある HTTP、WebSocket、Klipper の状態、G-code のインターフェイスを提供します。第 7 弾のファイルはすべて `04-modular-updates` のパス内にあり、`U1_layer_<profile>_<version>.tar.gz` で配布されます。`f374c821` 以降を実行しているプリンターでは、ベースの `.bin` を書き換える必要はありません。

## 対応機能のハンドシェイク {#capabilities-handshake}

`GET /firmware-config/api/capabilities` は、バージョン付きの機能検出メタデータを 1 回のリクエストで返します。

- `api_version`: `1`
- `"brand": "ForgeU1"` はファームウェアを識別します。
- `u1control` との互換性のため、`"fork": "bloodf"` と `"codename": "bloodf"` の仕様はそのままです。
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`：`"none"` または `"force_logins"`
- `screen_gui`：`"snapmaker"` または `"helixscreen"`
- `remote_screen_view_only`：`[web] remote_screen_view_only` に対応する真偽値
- `block_while_printing_complete`: `true`
- `features`：有効な機能の識別子一覧
- `endpoints`：Moonraker のルートパスのマッピング
- `spoollink_status` と `spoollink_assign` は、`extended2.cfg` で `[spoolman] host` が設定されている場合に限り `features` と `endpoints` に列挙されます。
- `cameras`：`/webcam/`（`internal`）と `/webcam2/`（`[camera] usb: paxx12` の場合に `usb`）を記述する配列

## 認証 {#authentication}

nginx の内部認証チェック（`/firmware-config/auth_check`、`/auth_check`、`/webcam_auth_check`）は `proxy_method GET` で `http://apiserver/server/info` に対して検証を行います。`auth_request` のサブリクエスト内では `$args` が空なので、`$request_uri` から `?token=` を抽出します。転送する項目は次のとおりです。

- `Authorization`（ヘッダーが `moonraker_token` Cookie より優先）
- `X-Api-Key`
- クエリ `?token=` のワンショットトークン

`force_logins: true` が有効な場合、匿名のリクエストには `401` を返します。`authorization.cfg` の `[authorization]` が `enable_api_key: true` を設定します。Moonraker に到達できない場合（`502`/`504`）、ウェブ認証がオフ（`/oem/printer_data/config/extended/moonraker/authorization.cfg` なし）なら、信頼済みの LAN または VPN クライアント（`10.0.0.0/8`、`127.0.0.0/8`、`169.254.0.0/16`、`172.16.0.0/12`、`192.168.0.0/16`、`100.64.0.0/10`、`fe80::/10`、`::1`）は `/firmware-config/api/` に引き続きアクセスできます（`200`）。ウェブ認証がオンの場合や、クライアントのアドレスがこれらの範囲外の場合は `401` を返します。

## 造形中の保護に関するメタデータ {#print-protection-metadata}

`S60klipper` や `S61moonraker` の再起動、または `reboot` の実行を伴うファームウェア設定の項目と操作は、すべて `block_while_printing: true` を設定します。`GET /firmware-config/api/settings` では、すべての設定と選択肢に真偽値 `block_while_printing` が必ず含まれます。

## 空気清浄機と SpoolLink の状態 {#purifier-and-spoollink-status}

- Klipper の `purifier` の状態に `exhaust_manual_lock`（真偽値）、`exhaust_manual_override`（真偽値）、`exhaust_min_speed`（浮動小数点数）が追加されます。
- Moonraker の `GET /server/spoollink/status` は `enabled`、`spoolman_connected`、`mirror_location`、`printer_name`、`tag_store`（`"card_uids"` または `"native"`）、`assign_supported` を返します。
- Moonraker の `POST /server/spoollink/assign`（`channel` `0`〜`3`、`spool_id`、任意の `card_uid`）は G-code を使わずにスプールを割り当てます。`spool_id: 0` で解除します。[割り当て用エンドポイント](spoolman.md#assign-endpoint)を参照してください。
- `[spoolman] host` が設定されていない場合はコンポーネントが読み込まれないため、SpoolLink の両ルートは `404` を返します。

## RFID API {#rfid-api}

`rfid_api` は Klipper の `filament_tag_writer` Webhook（`filament_tag_writer/peek`、`write`、`cancel`、`status`）をラップし、読み取り専用の参照ではデコードした NTAG213 のペイロードを報告します。

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write`（`channel`、`uid`、`type`、`color_hex`、任意の OpenSpool フィールドと `overwrite`）
- `POST /server/rfid/cancel`
- `GET /server/rfid/status`（`filament_detect` と `print_task_config` からの `channels` を含む）

応答は `writer_enabled`、`channel`、`state`、`uid`、`chip`、`writable`、`free_bytes`、`current_openspool`、`progress`、`total`、`error_code`、`message` を含む構造化 JSON です。

## 予約を保持する造形スケジューラー {#persistent-print-scheduler}

`print_schedule` は有効なジョブを `/oem/printer_data/config/extended/print_schedule.json` にアトミックに保存し、`server:klippy_ready` で再度予約を有効にします。

- `POST /server/print_schedule/set`（`filename`、`start_at`、任意の `preheat_lead_s`、`preheat_bed_temp`、`preheat_chamber_temp`、`extruder_map`、`preferences`）
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

通知は `notify_print_schedule_changed`（`print_schedule:changed`）を発行します。予定時刻を `300 s` より長く過ぎたジョブは `missed_schedule_window` になります。`print_stats.state` が `printing` または `paused` の場合、ジョブは開始されません（`printer_busy`）。`file_manager` が利用可能で `filename` がない場合、`POST /server/print_schedule/set` は `404` を返します。造形開始処理中に `cancel` が届くと、処理が終わるまで待ち、造形を停止せずに `started` または `failed` を報告します。予熱を始めたジョブがキャンセルされた場合、置き換えられた場合、または期限を過ぎた場合（`missed_schedule_window`）は、`print_schedule` が予熱中のヒーターに `M140 S0` と `M141 S0` を送り、その後 `idle_timeout` を復元します。これは造形中でない場合（`print_stats.state` が `printing`、`paused`、`unknown` のいずれでもない場合）に限ります。造形開始前に `extruder_map` を `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` 経由で、`preferences` を `SET_PRINT_PREFERENCES` 経由で適用します。既知のキーだけを受け付けます。`filament_entangle_sen` には `low`、`medium`、`high` を指定できます。`end_unload_filament` は真偽値または `0`/`1` を受け付け、4 つすべてのツールヘッドに適用します。`bed_leveling` / `auto_bed_leveling` などの切り替えキーは `BED_LEVEL` に正規化され、真偽値または `0`/`1` を受け付けます。

## キャリブレーション API {#calibration-api}

- `GET /server/calibration/summary`：`smart_flow`（`flow_calibrator.current_k`、`snapmaker/flow_calibrator.json`、または稼働中の `extruder*.pressure_advance` から得た `current_k`。`lanes.e0..e3`）、`input_shaper`（`snapmaker/input_shaper.json`、稼働中の `input_shaper`、または `configfile.settings.input_shaper` から得たフィルターと周波数、および `graphs_enabled` と検出した `artifacts`）、`phase_stepping`（`state`、`error`、`auto_enable`、`calibration_valid`、`unlocked_enabled`、`result_macro`）、`wave7_flows` を返します。
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`：許可リストに含まれるキャリブレーション成果物の PNG または CSV（`calibration_data_*`、`resonances_*`、`shaper_type_*`、`shaper_calibrate_*`）を返します。

ファームウェア設定で任意に有効にする Klipper の調整（既定値 `disabled`、`block_while_printing: true`）

- `phase_stepping_unlocked`：`[phase_stepping_calibrate] scan_max_frequency` を `750.0` に引き上げます。
- `adaptive_pa_coil`：`T{ext}` を選び、`extruder{ext}` を加熱して純正の `FLOW_MEASURE_K TEMP={temp}` を実行する `APA_COIL_RUN_ALL` を追加します。
- `RESULTAT_PHASE_STEPPING`：常に利用できる読み取り専用の状態マクロ。

## 稼働状況のテレメトリー {#health-telemetry}

- `GET /server/u1_health`：`emmc`（`pre_eol`、`pre_eol_label`、`life_time_a`、`life_time_b`、`life_time_a_pct`、`life_time_b_pct`）、`memory`（RAM、スワップ、`ext/*` の cgroup、`oom_kills`）、`thermal`（`/sys/class/thermal/thermal_zone0/temp` から直接読み取った `cpu_c`、オプションの Klipper ホスト温度センサー `temperature_sensor Mainboard` から読み取った `mainboard_c`、`temperature_sensor cavity` から読み取った `cavity_c`、`tmc2240`）、`modular_layer`（`active`、`previous`、`pending_confirmation`、`rolled_back`、`base_version`、`profile`）、`toolchanger`（`u1_toolchange_stats` と `extruder_switch_recorder` から取得）、`alerts` を返します。ホスト温度センサーは既定で無効で、ファームウェア設定で有効にするまでは `null` です。
- 新しい警告コードが現れると、WebSocket イベント `notify_u1_health_alert`（`u1_health:alert`）が発行されます。

## カメラ制御 API {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` と `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` と `/webcam2/api/controls`

`exposure`、`gain`、`brightness`、`contrast`、`white_balance`、`flip`（`horizontal`、`vertical`）、未加工の `controls`、`preset`（`"light_on"`、`"light_off"`、`"default"`）、`save_preset`（`"light_on"`、`"light_off"`）に対応します。プリセットは `/oem/printer_data/config/extended/camera/` に保持されます。

`/etc/hooks/moonraker.d/15-usb-camera.sh` は `03_usb_camera.cfg` を `[camera] usb` と `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）に同期し、`/webcam2/` が `/server/webcams/list` に登録された状態を保ちます。

## 画面に依存しない AI による造形不良検知 {#screen-independent-ai-defect-detection}

AI による造形不良検知（`defect_detection.py` と `lmd` のバックエンド）は、`[components] gui`（`snapmaker` または `helixscreen`）にかかわらず動作し続けます。`/etc/hooks/lmd.d/25-ai-detection-guard.sh` と `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` はどちらも `/home/lava/printer_data/config/snapmaker/defect_detection.json` の既定の設定を維持し、`[camera] internal` が `none` の場合に警告をログに記録します。`lmd` が停止中でも初期化と警告は動作します。

- `GET /server/ai_detection/status`（`lmd_running` は `lmd.pid` を調べ、必要に応じて `/proc/[0-9]*/comm` にフォールバック）
- `POST /server/ai_detection/config`（`main_enable`、`sensitivity`、`clean_bed_*`、`noodle_*`、`wraphead_*` のサブセット）
- `POST /server/ai_detection/trigger`（`type`：`"noodle"` または `"bed"`。造形中や一時停止中のベッド確認は拒否されます）

ファームウェア設定の **AI による造形不良検知** では、全体設定、スパゲッティ状の造形不良、造形プレートの異物、ノズルの樹脂の塊の検知を `/usr/local/share/firmware-config/bin/ai-detection-ctl` 経由で切り替えられます。`force_logins: true` が有効な場合は `Authorization` / `X-Api-Key` を転送します。Klipper の再起動は不要です。

## クリーンルーム実装の造形前チェック、すぐに再造形、夜間モード、実行時制御 {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

`fluid-u1` などのクローズドソースのファームウェアバイナリは、GPL-3.0 と互換性のあるライセンスでソースが公開されていないため同梱していません。同等の機能は、ロールバック可能なモジュールレイヤーでクリーンルーム実装しています。

- `GET /server/print_preflight?filename=<gcode>`：スライサーのメタデータ（`filament_type`、`filament_colour`、`filament_weight`、`nozzle_diameter_list` / `nozzle_diameter`）を `print_task_config`（`filament_exist`、`filament_type`、`filament_color_rgba`、`extruder_map_table`）およびツールごとの `extruder*.nozzle_diameter` と比較します。`filament_weight <= 0`（`status: "unused"`）のスロットを除外し、`clean_bed_check`（`ai_master_enabled`、`enabled`、`trigger_endpoint`）を返します。
- `GET /server/print_preflight/last_job`：Moonraker の `history` から前回のジョブを取得し（取得できない場合は `print_stats.filename`）、現在の造形前チェック結果とともに返します。
- `POST /server/print_preflight/reprint`：任意の `filename`、`force`（既定値 `false`）、`run_bed_check`（既定値 `false`）を受け付けます。`printing`/`paused` の間、または造形前チェックが `force=false` で失敗した場合は `409` を返します。必要に応じて `start_print` の前に `DEFECT_DETECTION_DETECT_BED` を実行します。
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` と `CHAMBER_SOAK_CANCEL` は Klipper の状態オブジェクト `u1_chamber_soak` を使用します。`SET_PURIFIER_MODE` に `DESIRE_TEMP` を渡して呼び出し、加熱中は `MODE=2`、保温中は `MODE=3`、キャンセルまたはタイムアウト時は `MODE=0` を使います。
- `u1_pause_at_layer` は、純正の `SET_PAUSE_AT_LAYER` に合わせた Klipper の状態オブジェクトです（`enabled`、`target_layer`、`current_layer`、`total_layer`、`pause_next_layer`、`macro`）。
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` は Klipper の状態オブジェクト `u1_quiet_mode` を使用します。Klipper を再起動せずに稼働中の上限を設定し、無効にすると元に戻します。動作の上限には純正の範囲内の有限値を指定してください（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /server/night_mode/status`、`POST /server/night_mode/config`、`POST /server/night_mode/toggle`：予約を保持する静音・夜間モード。`HH:MM` で指定する日をまたぐ、または当日内の時間帯を `/oem/printer_data/config/extended/night_mode.json` に保存します。オプションでタッチスクリーンのバックライトを暗くできます（`/sys/class/backlight/backlight/brightness`、`backlight_pct=0` の場合は `bl_power=1`）。`manual_override` は次の予約切り替え時刻に自動解除されます。WebSocket イベント `notify_night_mode_changed`（`night_mode:changed`）も使用します。`toggle` は任意の真偽値 2 つを受け付けます。`enable` は手動で夜間モードをオンまたはオフにし、省略すると現在の状態を反転します。`clear_override: true` は手動上書きを解除し、予約に戻して `enable` を無視します。動作の上限には有限かつ範囲内の値だけが使えます（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /screen/mode`：`/run/remote-screen-view-only` と `[web] remote_screen_view_only` に基づく `{"view_only":true|false}` を返します。`true` の場合、`POST /screen/touch` は `403` を返し、`/screen/snapshot` と `/screen/stream` は有効なままです。
- `u1_toolchange_stats` はツールごとの交換時間（`last_duration_s`、`avg_duration_s`、`max_duration_s`）と格納時の例外を `extruder_switch_recorder` とまとめた Klipper の状態オブジェクトです。交換に成功するたび、`toolhead.set_grab_complete(False)`（キュー内の移動と交換時の原点復帰が完了し、`activating_move` が設定中の状態）から、`extruder:activate_extruder` が装着を確認するまでの時間を計測します。計測値は新たに装着したツールに記録されます。格納、装着、センサー確認、ファンの待機は計測に含まれます。造形、加熱、交換後のパージやワイプ、失敗した試行、`ACTIVATE_EXTRUDER` は除外します。Klipper の再起動時に計測値がリセットされます。

## ツール交換時のスマートプライミング {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` は装着中のツールをパージシュート内でプライミングします。造形中にツールを交換した直後に呼び出してください。このコマンドを省略した場合は、従来のツール交換シーケンスで造形します。

| パラメーター | 意味 |
| --- | --- |
| `TOOL` | 必須。論理ツールインデックス。造形のエクストルーダーマップで、装着中のツールに対応している必要があります。 |
| `PREV` | 直前の論理ツールインデックス。不明なら `-1` を使います。格納時間は割り当て先の物理ツールごとに記録します。 |
| `FIRST` | 初回使用に備えてすでにプライミング済みのツールで、追加のプライミングを省略するには `1` を指定します。 |
| `RESTORE` | ツール交換時に引き戻したフィラメントをシュート内で戻す長さ（mm）。スライサーが次の戻し動作に含めない引き戻し量だけを指定します。 |
| `MIN`、`MAX` | 押し出し長さ（mm）。プライミング量は `SKIP` 時の `MIN` から `IDLE` 時の `MAX` まで直線的に増えます。 |
| `IDLE`、`SKIP` | 格納時間のしきい値（秒）。格納時間が判明していて `SKIP` 未満の場合は、追加のプライミングを省略します。`0 <= SKIP < IDLE` と `0 <= MIN <= MAX` を満たす必要があります。 |
| `SPEED` | 押し出し送り速度（mm/min）。純正の押し出し制限と、現在の送り速度倍率が適用されます。 |
| `TEMP` | 使用中のノズルの温度（°C）。待たずに現在の温度で実行するには `0` を指定します。ノズルは押し出し可能な温度まで加熱されている必要があります。 |

格納時間が不明な場合や、ツールの格納後に一時停止した場合は `MAX` を使います。両方のインデックスが同じ物理ツールを指す場合は、`RESTORE` だけが適用されます。コマンドは純正のカット、ワイプ、シュートからの退出経路を使います。

OrcaSlicer の U1 プリセットが新しいツールの装着前に温度到達を待つ場合は、ツール選択と既存の初回用 `SM_PRINT_PREEXTRUDE_FILAMENT` の後にコマンドを追加します。プリセットのヘッド退避動作とヒーターコマンドを保持してください。シュート内でパージするプロファイルを使い、引き戻し動作に合わせて `RESTORE` を設定してください。この例では引き戻したフィラメントを戻す処理をスライサーに任せます。

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
