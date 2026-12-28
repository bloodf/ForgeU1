---
title: "ForgeU1 API 和契约"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 扩展 API 和契约 {#u1-extended-apis-and-contracts}

ForgeU1 为 [`u1control`](plugins.md) 和其他 Moonraker 客户端提供向后兼容的 HTTP、WebSocket、Klipper 状态和 G-code 契约。所有第 7 阶段文件均位于 `04-modular-updates` 路径中，并通过 `U1_layer_<profile>_<version>.tar.gz` 发布，在运行 `f374c821` 或更高版本的打印机上无需重新刷写基础 `.bin`。

## 能力握手 {#capabilities-handshake}

`GET /firmware-config/api/capabilities` 在一次请求中返回带版本的发现元数据：

- `api_version`: `1`
- `"brand": "ForgeU1"` 标识固件。
- `"fork": "bloodf"` 和 `"codename": "bloodf"` 保持不变，以兼容 `u1control`。
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`：`"none"` 或 `"force_logins"`
- `screen_gui`：`"snapmaker"` 或 `"helixscreen"`
- `remote_screen_view_only`：与 `[web] remote_screen_view_only` 匹配的布尔值
- `block_while_printing_complete`: `true`
- `features`：活动功能标识符列表
- `endpoints`：Moonraker 路由路径映射
- 仅当 `extended2.cfg` 中设置了 `[spoolman] host` 时，`spoollink_status` 和 `spoollink_assign` 才会列在 `features` 和 `endpoints` 中
- `cameras`：描述 `/webcam/`（`internal`）和 `/webcam2/`（`[camera] usb: paxx12` 时为 `usb`）的数组

## 身份验证 {#authentication}

Nginx 内部身份验证检查（`/firmware-config/auth_check`、`/auth_check`、`/webcam_auth_check`）使用 `proxy_method GET` 针对 `http://apiserver/server/info` 进行验证（从 `$request_uri` 提取 `?token=`，因为 `$args` 在 `auth_request` 子请求中为空），并转发：

- `Authorization`（请求头优先于 `moonraker_token` cookie）
- `X-Api-Key`
- 查询参数 `?token=` 中的一次性令牌

启用 `force_logins: true` 时，匿名请求返回 `401`。`authorization.cfg` 中的 `[authorization]` 设置 `enable_api_key: true`。当 Moonraker 不可达（`502`/`504`）时，如果 Web 身份验证关闭（不存在 `/oem/printer_data/config/extended/moonraker/authorization.cfg`），受信任的局域网或 VPN 客户端（`10.0.0.0/8`、`127.0.0.0/8`、`169.254.0.0/16`、`172.16.0.0/12`、`192.168.0.0/16`、`100.64.0.0/10`、`fe80::/10`、`::1`）仍可访问 `/firmware-config/api/`（`200`）；如果 Web 身份验证开启或客户端地址不在这些范围内，则返回 `401`。

## 打印保护元数据 {#print-protection-metadata}

所有会重启 `S60klipper`、重启 `S61moonraker` 或运行 `reboot` 的固件配置设置和操作都会设置 `block_while_printing: true`。`GET /firmware-config/api/settings` 始终在每个设置和选项上包含布尔值 `block_while_printing`。

## 净化器和 SpoolLink 状态 {#purifier-and-spoollink-status}

- Klipper `purifier` 状态添加 `exhaust_manual_lock`（布尔值）、`exhaust_manual_override`（布尔值）和 `exhaust_min_speed`（浮点数）。
- Moonraker `GET /server/spoollink/status` 返回 `enabled`、`spoolman_connected`、`mirror_location`、`printer_name`、`tag_store`（`"card_uids"` 或 `"native"`）和 `assign_supported`。
- Moonraker `POST /server/spoollink/assign`（`channel` `0`-`3`、`spool_id`、可选 `card_uid`）不使用 G-code 分配线轴；`spool_id: 0` 将其清除。参见[分配端点](spoolman.md#assign-endpoint)。
- 未设置 `[spoolman] host` 时，两个 SpoolLink 路由均返回 `404`，因为组件未加载。

## RFID API {#rfid-api}

`rfid_api` 封装 Klipper 的 `filament_tag_writer` webhook（`filament_tag_writer/peek`、`write`、`cancel`、`status`），并在只读查看时报告解码后的 NTAG213 负载：

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write`（`channel`、`uid`、`type`、`color_hex`、可选 OpenSpool 字段和 `overwrite`）
- `POST /server/rfid/cancel`
- `GET /server/rfid/status`（包含来自 `filament_detect` 和 `print_task_config` 的 `channels`）

响应返回结构化 JSON，包含 `writer_enabled`、`channel`、`state`、`uid`、`chip`、`writable`、`free_bytes`、`current_openspool`、`progress`、`total`、`error_code` 和 `message`。

## 持久化打印调度器 {#persistent-print-scheduler}

`print_schedule` 将活动任务原子地存储在 `/oem/printer_data/config/extended/print_schedule.json`，并在 `server:klippy_ready` 时重新启用：

- `POST /server/print_schedule/set`（`filename`、`start_at`、可选 `preheat_lead_s`、`preheat_bed_temp`、`preheat_chamber_temp`、`extruder_map`、`preferences`）
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

通知发出 `notify_print_schedule_changed`（`print_schedule:changed`）。逾期超过 `300 s` 的任务转为 `missed_schedule_window`。当 `print_stats.state` 为 `printing` 或 `paused`（`printer_busy`）时，任务拒绝启动。当 `file_manager` 可用且缺少 `filename` 时，`POST /server/print_schedule/set` 返回 `404`。启动进行中收到的 `cancel` 会等待启动完成，并报告 `started` 或 `failed`，但不会停止打印。当已开始预热的任务被取消、替换或逾期（`missed_schedule_window`）时，`print_schedule` 在恢复 `idle_timeout` 之前向所有活动预热加热器发送 `M140 S0` 和 `M141 S0`，但仅在没有活动打印时（`print_stats.state` 不是 `printing`、`paused` 或 `unknown`）。启动前，通过 `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` 应用 `extruder_map`，通过 `SET_PRINT_PREFERENCES` 应用 `preferences`（仅接受已知键：`filament_entangle_sen` 接受 `low`、`medium` 或 `high`；`end_unload_filament` 接受布尔值或 `0`/`1`，并应用于全部四个工具头；`bed_leveling` / `auto_bed_leveling` 等开关键规范化为 `BED_LEVEL`，接受布尔值或 `0`/`1`）。

## 校准 API {#calibration-api}

- `GET /server/calibration/summary`：返回 `smart_flow`（来自 `flow_calibrator.current_k`、`snapmaker/flow_calibrator.json` 或实时 `extruder*.pressure_advance` 的 `current_k`；`lanes.e0..e3`）、`input_shaper`（来自 `snapmaker/input_shaper.json`、实时 `input_shaper` 或 `configfile.settings.input_shaper` 的滤波器和频率，以及 `graphs_enabled` 和发现的 `artifacts`）、`phase_stepping`（`state`、`error`、`auto_enable`、`calibration_valid`、`unlocked_enabled`、`result_macro`）和 `wave7_flows`。
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`：返回白名单中的 PNG/CSV 校准产物（`calibration_data_*`、`resonances_*`、`shaper_type_*`、`shaper_calibrate_*`）。

固件配置中需主动启用的 Klipper 调整（默认 `disabled`、`block_while_printing: true`）：

- `phase_stepping_unlocked`：将 `[phase_stepping_calibrate] scan_max_frequency` 提高到 `750.0`。
- `adaptive_pa_coil`：添加 `APA_COIL_RUN_ALL`，它选择 `T{ext}`、加热 `extruder{ext}` 并运行原厂 `FLOW_MEASURE_K TEMP={temp}`。
- `RESULTAT_PHASE_STEPPING`：始终可用的只读状态宏。

## 健康遥测 {#health-telemetry}

- `GET /server/u1_health`：返回 `emmc`（`pre_eol`、`pre_eol_label`、`life_time_a`、`life_time_b`、`life_time_a_pct`、`life_time_b_pct`）、`memory`（RAM、交换空间、`ext/*` cgroup 和 `oom_kills`）、`thermal`（`cpu_c` 直接从 `/sys/class/thermal/thermal_zone0/temp` 读取；`mainboard_c` 来自可选的 Klipper `temperature_sensor Mainboard` 主机温度传感器，该传感器默认关闭，在固件配置中启用前为 `null`；`cavity_c` 来自 `temperature_sensor cavity`；`tmc2240`）、`modular_layer`（`active`、`previous`、`pending_confirmation`、`rolled_back`、`base_version`、`profile`）、`toolchanger`（来自 `u1_toolchange_stats` 和 `extruder_switch_recorder`）和 `alerts`。
- 新警报代码出现时发出 WebSocket 事件 `notify_u1_health_alert`（`u1_health:alert`）。

## 摄像头控制 API {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` 和 `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` 和 `/webcam2/api/controls`

支持 `exposure`、`gain`、`brightness`、`contrast`、`white_balance`、`flip`（`horizontal`、`vertical`）、原始 `controls`、`preset`（`"light_on"`、`"light_off"`、`"default"`）和 `save_preset`（`"light_on"`、`"light_off"`）。预设持久保存在 `/oem/printer_data/config/extended/camera/` 下。

`/etc/hooks/moonraker.d/15-usb-camera.sh` 将 `03_usb_camera.cfg` 与 `[camera] usb` 和 `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）保持同步，使 `/webcam2/` 保持在 `/server/webcams/list` 中注册。

## 独立于屏幕的 AI 缺陷检测 {#screen-independent-ai-defect-detection}

AI 缺陷检测（`defect_detection.py` + `lmd` 后端）不受 `[components] gui`（`snapmaker` 或 `helixscreen`）影响，始终保持活动。`/etc/hooks/lmd.d/25-ai-detection-guard.sh` 和 `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` 均保留默认 `/home/lava/printer_data/config/snapmaker/defect_detection.json` 设置，并在 `[camera] internal` 为 `none` 时记录警告，因此 `lmd` 停止时引导和警告仍会运行。

- `GET /server/ai_detection/status`（`lmd_running` 检查 `lmd.pid`，回退到 `/proc/[0-9]*/comm`）
- `POST /server/ai_detection/config`（`main_enable`、`sensitivity`、`clean_bed_*`、`noodle_*`、`wraphead_*` 的子集）
- `POST /server/ai_detection/trigger`（`type`：`"noodle"` 或 `"bed"`，打印或暂停时拒绝热床检查）

固件配置通过 `/usr/local/share/firmware-config/bin/ai-detection-ctl` 在 **AI Defect Detection** 下提供总开关、拉丝、构建板异物和喷嘴结团开关（`force_logins: true` 活动时转发 `Authorization` / `X-Api-Key`），无需重启 Klipper。

## 独立开发的打印前预检、快速重打、夜间模式和运行时控制 {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

不捆绑 `fluid-u1` 等闭源固件二进制文件，因为它们没有兼容 GPL-3.0 的源码发布。等效功能在支持回滚的模块化层中独立开发实现：

- `GET /server/print_preflight?filename=<gcode>`：将切片软件元数据（`filament_type`、`filament_colour`、`filament_weight`、`nozzle_diameter_list` / `nozzle_diameter`）与 `print_task_config`（`filament_exist`、`filament_type`、`filament_color_rgba`、`extruder_map_table`）及各工具的 `extruder*.nozzle_diameter` 进行比较，跳过带有 `filament_weight <= 0`（`status: "unused"`）的槽位，并返回 `clean_bed_check`（`ai_master_enabled`、`enabled`、`trigger_endpoint`）。
- `GET /server/print_preflight/last_job`：返回 Moonraker `history` 中的上一任务（回退到 `print_stats.filename`）及其实时预检结果。
- `POST /server/print_preflight/reprint`：接受可选的 `filename`、`force`（默认 `false`）和 `run_bed_check`（默认 `false`）。在 `printing`/`paused` 期间或预检以 `force=false` 失败时返回 `409`；可选择在 `start_print` 之前运行 `DEFECT_DETECTION_DETECT_BED`。
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` 和 `CHAMBER_SOAK_CANCEL`，带 Klipper 状态对象 `u1_chamber_soak`（以 `DESIRE_TEMP` 调用 `SET_PURIFIER_MODE`，加热时使用 `MODE=2`，保持时使用 `MODE=3`，取消或超时时使用 `MODE=0`）。
- `u1_pause_at_layer` Klipper 状态对象（`enabled`、`target_layer`、`current_layer`、`total_layer`、`pause_next_layer`、`macro`），与原厂 `SET_PAUSE_AT_LAYER` 一致。
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]`，带 Klipper 状态对象 `u1_quiet_mode`（无需重启 Klipper 的运行时上限，禁用时恢复）。运动限制必须为有限值并在原厂范围内（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /server/night_mode/status`、`POST /server/night_mode/config` 和 `POST /server/night_mode/toggle`：持久化的定时安静或夜间模式（`HH:MM` 跨夜或当天时间窗口），存储于 `/oem/printer_data/config/extended/night_mode.json`，可选触摸屏背光调暗（`/sys/class/backlight/backlight/brightness`、`backlight_pct=0` 时为 `bl_power=1`）、在下一个计划边界自动清除的 `manual_override`，以及 `notify_night_mode_changed`（`night_mode:changed`）WebSocket 事件。`toggle` 接受两个可选布尔值：`enable` 作为手动覆盖开启或关闭夜间模式（不提供时切换当前状态），`clear_override: true` 清除覆盖、返回计划并忽略 `enable`。运动限制拒绝非有限值或超出范围的值（`velocity <= 500`、`accel <= 20000`、`z_accel <= 500`）。
- `GET /screen/mode`：返回由 `/run/remote-screen-view-only` 和 `[web] remote_screen_view_only` 支持的 `{"view_only":true|false}`。当 `true` 时，`POST /screen/touch` 返回 `403`，而 `/screen/snapshot` 和 `/screen/stream` 保持活动。
- `u1_toolchange_stats` Klipper 状态对象将各工具切换耗时（`last_duration_s`、`avg_duration_s`、`max_duration_s`）及停靠异常与 `extruder_switch_recorder` 组合。耗时从 `toolhead.set_grab_complete(False)`（排队移动和任何切换归零完成后，此时设置了 `activating_move`）开始，到 `extruder:activate_extruder` 确认拾取为止，按拾取的工具归属样本。包括停靠、拾取、传感器检查和风扇等待；不包括打印、加热、切换后排料或擦拭、失败尝试和 `ACTIVATE_EXTRUDER`；Klipper 重启时重置样本。

## 智能换工具预挤出 {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` 在排料槽中对已装载工具进行预挤出。打印期间换工具后调用它。未包含该命令的打印任务使用现有换工具流程。

| 参数 | 含义 |
| --- | --- |
| `TOOL` | 必需的逻辑工具索引。打印任务的挤出机映射必须将其解析为已装载工具。 |
| `PREV` | 上一个逻辑工具索引。未知时使用 `-1`。停靠时间按映射后的实体工具跟踪。 |
| `FIRST` | 设为 `1`，可在线轴首次使用前已完成预挤出时跳过额外预挤出。 |
| `RESTORE` | 在排料槽中恢复的换工具回抽量，单位为毫米。仅对切片软件下一次恢复挤出时将省略的回抽量设置此值。 |
| `MIN`、`MAX` | 挤出长度，单位为毫米。预挤出量从 `SKIP` 时的 `MIN` 线性增加到 `IDLE` 时的 `MAX`。 |
| `IDLE`、`SKIP` | 停靠时间阈值，单位为秒。已知停靠时间短于 `SKIP` 时跳过额外预挤出。要求 `0 <= SKIP < IDLE` 和 `0 <= MIN <= MAX`。 |
| `SPEED` | 挤出进给速率，单位为 mm/min，受原厂挤出限制和当前进给倍率约束。 |
| `TEMP` | 活动喷嘴温度，单位为 °C。设为 `0` 可使用当前温度而不等待。喷嘴必须足够热才能挤出。 |

停靠时间未知或工具停靠后发生暂停时使用 `MAX`。两个索引映射到同一实体工具时，仅应用 `RESTORE`。该命令使用原厂切断、擦拭和排料槽退出路径。

对于在拾取新工具前等待温度的 OrcaSlicer U1 预设，请在工具选择和现有首次使用 `SM_PRINT_PREEXTRUDE_FILAMENT` 调用之后添加命令。保留预设的工具头避让移动和加热器命令。使用配置为在排料槽排料的配置文件，并设置 `RESTORE` 以匹配其回抽行为。此示例将恢复挤出留给切片软件处理。

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
