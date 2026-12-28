---
title: "ForgeU1 API 與合約"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 延伸 API 與合約 {#u1-extended-apis-and-contracts}

ForgeU1 為 [`u1control`](plugins.md) 及其他 Moonraker 用戶端提供向下相容的 HTTP、WebSocket、Klipper 狀態及 G-code 合約。所有 Wave 7 檔案都位於 `04-modular-updates` 路徑內，並包含於 `U1_layer_<profile>_<version>.tar.gz`，執行 `f374c821` 或更新版本的印表機無須重新燒錄基礎 `.bin`。

## 功能交握 {#capabilities-handshake}

`GET /firmware-config/api/capabilities` 在單一請求中回傳具版本資訊的探索中繼資料：

- `api_version`: `1`
- `"brand": "ForgeU1"` 識別韌體。
- `"fork": "bloodf"` 和 `"codename": "bloodf"` 保持不變，以相容 `u1control`。
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`：`"none"` 或 `"force_logins"`
- `screen_gui`：`"snapmaker"` 或 `"helixscreen"`
- `remote_screen_view_only`：符合 `[web] remote_screen_view_only` 的布林值
- `block_while_printing_complete`: `true`
- `features`：作用中的功能識別碼清單
- `endpoints`：Moonraker 路由路徑對應表
- 只有在 `extended2.cfg` 中設定 `[spoolman] host` 時，`spoollink_status` 和 `spoollink_assign` 才會列在 `features` 和 `endpoints`
- `cameras`：描述 `/webcam/`（`internal`）及 `/webcam2/`（`[camera] usb: paxx12` 時為 `usb`）的陣列

## 驗證 {#authentication}

Nginx 內部驗證檢查（`/firmware-config/auth_check`、`/auth_check`、`/webcam_auth_check`）使用 `proxy_method GET` 對 `http://apiserver/server/info` 驗證（從 `$request_uri` 擷取 `?token=`，因為在 `auth_request` 子請求中 `$args` 為空），並轉送：

- `Authorization`（標頭優先於 `moonraker_token` cookie）
- `X-Api-Key`
- 查詢字串中的 `?token=` 一次性 token

啟用 `force_logins: true` 時，匿名請求會回傳 `401`。`authorization.cfg` 中的 `[authorization]` 設定 `enable_api_key: true`。Moonraker 無法連線時（`502`/`504`），如果 Web Authentication 關閉（沒有 `/oem/printer_data/config/extended/moonraker/authorization.cfg`），可信任的 LAN/VPN 用戶端（`10.0.0.0/8`、`127.0.0.0/8`、`169.254.0.0/16`、`172.16.0.0/12`、`192.168.0.0/16`、`100.64.0.0/10`、`fe80::/10`、`::1`）仍可存取 `/firmware-config/api/`（`200`）；若 Web Authentication 開啟或用戶端位址不在這些範圍內，則回傳 `401`。

## 列印保護中繼資料 {#print-protection-metadata}

所有會重新啟動 `S60klipper`、重新啟動 `S61moonraker` 或執行 `reboot` 的 Firmware Config 設定與動作都會設定 `block_while_printing: true`。`GET /firmware-config/api/settings` 一律在每個設定及選項中包含布林值 `block_while_printing`。

## 淨化器與 SpoolLink 狀態 {#purifier-and-spoollink-status}

- Klipper `purifier` 狀態新增 `exhaust_manual_lock`（布林值）、`exhaust_manual_override`（布林值）及 `exhaust_min_speed`（浮點數）。
- Moonraker `GET /server/spoollink/status` 回傳 `enabled`、`spoolman_connected`、`mirror_location`、`printer_name`、`tag_store`（`"card_uids"` 或 `"native"`）及 `assign_supported`。
- Moonraker `POST /server/spoollink/assign`（`channel` `0`-`3`、`spool_id`、選用 `card_uid`）不使用 G-code 即可指派線軸；`spool_id: 0` 會清除線軸。請參閱[指派端點](spoolman.md#assign-endpoint)。
- 未設定 `[spoolman] host` 時，兩個 SpoolLink 路由都會回傳 `404`，因為元件未載入。

## RFID API {#rfid-api}

`rfid_api` 封裝 Klipper 的 `filament_tag_writer` webhook（`filament_tag_writer/peek`、`write`、`cancel`、`status`），並在唯讀查看時回報解碼後的 NTAG213 資料：

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write`（`channel`、`uid`、`type`、`color_hex`、選用 OpenSpool 欄位及 `overwrite`）
- `POST /server/rfid/cancel`
- `GET /server/rfid/status`（包括來自 `filament_detect` 和 `print_task_config` 的 `channels`）

回應會回傳結構化 JSON，包含 `writer_enabled`、`channel`、`state`、`uid`、`chip`、`writable`、`free_bytes`、`current_openspool`、`progress`、`total`、`error_code` 和 `message`。

## 持續保存的列印排程器 {#persistent-print-scheduler}

`print_schedule` 會以原子方式將作用中的工作儲存在 `/oem/printer_data/config/extended/print_schedule.json`，並在 `server:klippy_ready` 時重新排程：

- `POST /server/print_schedule/set`（`filename`、`start_at`、選用 `preheat_lead_s`、`preheat_bed_temp`、`preheat_chamber_temp`、`extruder_map`、`preferences`）
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

通知會發出 `notify_print_schedule_changed`（`print_schedule:changed`）。逾期超過 `300 s` 的工作會轉為 `missed_schedule_window`。當 `print_stats.state` 為 `printing` 或 `paused`（`printer_busy`）時，工作會拒絕啟動。`file_manager` 可用且缺少 `filename` 時，`POST /server/print_schedule/set` 回傳 `404`。啟動進行中收到的 `cancel` 會等待啟動完成，並回報 `started` 或 `failed`，不會停止列印。已開始預熱的工作遭取消、取代或逾期（`missed_schedule_window`）時，`print_schedule` 會先對任何作用中的預熱加熱器傳送 `M140 S0` 和 `M141 S0`，再還原 `idle_timeout`，但僅限沒有進行中的列印時（`print_stats.state` 不是 `printing`、`paused` 或 `unknown`）。啟動前，`extruder_map` 透過 `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` 套用，`preferences` 透過 `SET_PRINT_PREFERENCES` 套用（只接受已知鍵：`filament_entangle_sen` 接受 `low`、`medium` 或 `high`；`end_unload_filament` 接受布林值或 `0`/`1`，並套用至四個工具頭；`bed_leveling` / `auto_bed_leveling` 等切換鍵會正規化為 `BED_LEVEL`，並接受布林值或 `0`/`1`）。

## 校正 API {#calibration-api}

- `GET /server/calibration/summary`：回傳 `smart_flow`（`flow_calibrator.current_k`、`snapmaker/flow_calibrator.json` 或即時 `extruder*.pressure_advance` 中的 `current_k`；`lanes.e0..e3`）、`input_shaper`（來自 `snapmaker/input_shaper.json`、即時 `input_shaper` 或 `configfile.settings.input_shaper` 的篩選器與頻率，另加 `graphs_enabled` 和找到的 `artifacts`）、`phase_stepping`（`state`、`error`、`auto_enable`、`calibration_valid`、`unlocked_enabled`、`result_macro`）及 `wave7_flows`。
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`：回傳允許清單中的 PNG/CSV 校正產物（`calibration_data_*`、`resonances_*`、`shaper_type_*`、`shaper_calibrate_*`）。

Firmware Config 中選擇啟用的 Klipper 微調（預設 `disabled`、`block_while_printing: true`）：

- `phase_stepping_unlocked`：將 `[phase_stepping_calibrate] scan_max_frequency` 提高至 `750.0`。
- `adaptive_pa_coil`：新增 `APA_COIL_RUN_ALL`，用來選擇 `T{ext}`、加熱 `extruder{ext}` 並執行原廠 `FLOW_MEASURE_K TEMP={temp}`。
- `RESULTAT_PHASE_STEPPING`：始終可用的唯讀狀態巨集。

## 健康遙測 {#health-telemetry}

- `GET /server/u1_health`：回傳 `emmc`（`pre_eol`、`pre_eol_label`、`life_time_a`、`life_time_b`、`life_time_a_pct`、`life_time_b_pct`）、`memory`（RAM、swap、`ext/*` cgroup 與 `oom_kills`）、`thermal`（直接從 `/sys/class/thermal/thermal_zone0/temp` 讀取的 `cpu_c`；選用 Klipper `temperature_sensor Mainboard` 主機溫度感測器提供的 `mainboard_c`，該感測器預設關閉且在 Firmware Config 啟用前為 `null`；來自 `temperature_sensor cavity` 的 `cavity_c`；`tmc2240`）、`modular_layer`（`active`、`previous`、`pending_confirmation`、`rolled_back`、`base_version`、`profile`）、`toolchanger`（來自 `u1_toolchange_stats` 和 `extruder_switch_recorder`）及 `alerts`。
- 出現新的警示代碼時，會發出 WebSocket 事件 `notify_u1_health_alert`（`u1_health:alert`）。

## 相機控制 API {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` 和 `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` 和 `/webcam2/api/controls`

支援 `exposure`、`gain`、`brightness`、`contrast`、`white_balance`、`flip`（`horizontal`、`vertical`）、原始 `controls`、`preset`（`"light_on"`、`"light_off"`、`"default"`）及 `save_preset`（`"light_on"`、`"light_off"`）。預設值持續保存在 `/oem/printer_data/config/extended/camera/` 下。

`/etc/hooks/moonraker.d/15-usb-camera.sh` 讓 `03_usb_camera.cfg` 與 `[camera] usb` 及 `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）保持同步，使 `/webcam2/` 保持註冊於 `/server/webcams/list`。

## 不依賴螢幕的 AI 瑕疵偵測 {#screen-independent-ai-defect-detection}

無論 `[components] gui` 為何（`snapmaker` 或 `helixscreen`），AI 瑕疵偵測（`defect_detection.py` + `lmd` 後端）都會保持運作。`/etc/hooks/lmd.d/25-ai-detection-guard.sh` 和 `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` 都會保留預設 `/home/lava/printer_data/config/snapmaker/defect_detection.json` 設定，並在 `[camera] internal` 為 `none` 時記錄警告，因此 `lmd` 停止時初始化與警告仍會執行。

- `GET /server/ai_detection/status`（`lmd_running` 檢查 `lmd.pid`，回退至 `/proc/[0-9]*/comm`）
- `POST /server/ai_detection/config`（`main_enable`、`sensitivity`、`clean_bed_*`、`noodle_*`、`wraphead_*` 的子集）
- `POST /server/ai_detection/trigger`（`type`：`"noodle"` 或 `"bed"`，列印／暫停時拒絕熱床檢查）

Firmware Config 在 **AI Defect Detection** 下透過 `/usr/local/share/firmware-config/bin/ai-detection-ctl` 提供偵測總開關、義大利麵條、列印板異物及噴嘴結塊切換選項（`force_logins: true` 作用時轉送 `Authorization` / `X-Api-Key`），無須重新啟動 Klipper。

## 淨室實作的列印前預檢、快速重印、夜間模式與執行控制 {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

`fluid-u1` 等閉源韌體二進位檔因沒有相容 GPL-3.0 的原始碼發行版而未包含。等效功能以淨室方式在可安全回復的模組層中實作：

- `GET /server/print_preflight?filename=<gcode>`：將切片軟體中繼資料（`filament_type`、`filament_colour`、`filament_weight`、`nozzle_diameter_list` / `nozzle_diameter`）與 `print_task_config`（`filament_exist`、`filament_type`、`filament_color_rgba`、`extruder_map_table`）及各工具的 `extruder*.nozzle_diameter` 比較，略過具有 `filament_weight <= 0`（`status: "unused"`）的槽位，並回傳 `clean_bed_check`（`ai_master_enabled`、`enabled`、`trigger_endpoint`）。
- `GET /server/print_preflight/last_job`：回傳 Moonraker `history` 的上一個工作（回退至 `print_stats.filename`）及其即時預檢結果。
- `POST /server/print_preflight/reprint`：接受選用的 `filename`、`force`（預設 `false`）及 `run_bed_check`（預設 `false`）。在 `printing`/`paused` 期間或預檢以 `force=false` 失敗時回傳 `409`；可選擇在 `start_print` 前執行 `DEFECT_DETECTION_DETECT_BED`。
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` 和 `CHAMBER_SOAK_CANCEL` 搭配 Klipper 狀態物件 `u1_chamber_soak`（使用 `DESIRE_TEMP` 呼叫 `SET_PURIFIER_MODE`，加熱時使用 `MODE=2`、保溫時使用 `MODE=3`，取消／逾時時使用 `MODE=0`）。
- 與原廠 `SET_PAUSE_AT_LAYER` 一致的 `u1_pause_at_layer` Klipper 狀態物件（`enabled`、`target_layer`、`current_layer`、`total_layer`、`pause_next_layer`、`macro`）。
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` 搭配 Klipper 狀態物件 `u1_quiet_mode`（無須重新啟動 Klipper 即可限制執行時參數，停用時還原）。運動限制必須為有限值且在原廠範圍內（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /server/night_mode/status`、`POST /server/night_mode/config` 和 `POST /server/night_mode/toggle`：持續保存的排程安靜／夜間模式（`HH:MM` 跨夜或當日時間區間），儲存在 `/oem/printer_data/config/extended/night_mode.json`，可選擇調暗觸控螢幕背光（`/sys/class/backlight/backlight/brightness`，`backlight_pct=0` 時為 `bl_power=1`）；在下一個排程邊界自動清除的 `manual_override`；以及 `notify_night_mode_changed`（`night_mode:changed`）WebSocket 事件。`toggle` 接受兩個選用布林值：`enable` 手動覆寫開啟或關閉夜間模式（未提供時切換目前狀態）；`clear_override: true` 清除覆寫、返回排程並忽略 `enable`。運動限制會拒絕非有限值或超出範圍的值（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /screen/mode`：回傳以 `/run/remote-screen-view-only` 和 `[web] remote_screen_view_only` 為後端的 `{"view_only":true|false}`。`true` 時，`POST /screen/touch` 回傳 `403`，而 `/screen/snapshot` 和 `/screen/stream` 保持作用中。
- `u1_toolchange_stats` Klipper 狀態物件，將各工具切換時間（`last_duration_s`、`avg_duration_s`、`max_duration_s`）及停放例外與 `extruder_switch_recorder` 結合。每次成功切換的時間從 `toolhead.set_grab_complete(False)`（佇列中的移動及任何切換歸零完成後，`activating_move` 設定期間）計至 `extruder:activate_extruder` 確認取用，並將樣本歸屬於取用的工具。包含停放、取用、感測器檢查及風扇等待；不包含列印、加熱、切換後清料／擦拭、失敗嘗試及 `ACTIVATE_EXTRUDER`；Klipper 重新啟動時樣本重設。

## 智慧工具切換預擠料 {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` 在清料槽中對已安裝的工具預擠料。列印期間請在工具切換後呼叫。未包含此指令的列印會使用現有工具切換順序。

| 參數 | 意義 |
| --- | --- |
| `TOOL` | 必要的邏輯工具索引。列印的擠出機對應必須將它解析為已安裝的工具。 |
| `PREV` | 前一個邏輯工具索引。未知時使用 `-1`。停放時間依對應的實體工具追蹤。 |
| `FIRST` | 若工具已為首次使用預擠料，設為 `1` 可略過額外預擠料。 |
| `RESTORE` | 要在清料槽恢復的工具切換回抽量，單位為毫米。僅為切片軟體下次取消回抽時會省略的回抽量設定此值。 |
| `MIN`、`MAX` | 擠出長度，單位為毫米。預擠料從 `SKIP` 時的 `MIN` 線性增加至 `IDLE` 時的 `MAX`。 |
| `IDLE`、`SKIP` | 停放時間門檻，單位為秒。已知停放時間短於 `SKIP` 時會略過額外預擠料。必須符合 `0 <= SKIP < IDLE` 和 `0 <= MIN <= MAX`。 |
| `SPEED` | 擠出進料速率，單位為 mm/min，受原廠擠出限制及作用中的進料倍率影響。 |
| `TEMP` | 作用中的噴嘴溫度，單位為 °C。設為 `0` 可使用目前溫度而不等待。噴嘴必須夠熱才能擠出。 |

停放時間未知或工具停放後曾暫停時，使用 `MAX`。兩個索引對應至相同實體工具時，僅套用 `RESTORE`。此指令使用原廠切斷、擦拭及離開清料槽路徑。

對於在取用新工具前等待溫度的 OrcaSlicer U1 預設，請在工具選擇及現有首次使用 `SM_PRINT_PREEXTRUDE_FILAMENT` 呼叫後加入此指令。保留預設的工具頭淨空移動與加熱器指令。使用設定為在清料槽清料的設定檔，並設定 `RESTORE` 以符合其回抽行為。此範例由切片軟體處理取消回抽。

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
