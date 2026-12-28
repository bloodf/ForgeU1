---
title: ForgeU1 APIs and contracts
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 extended APIs and contracts

ForgeU1 provides backward-compatible HTTP, WebSocket, Klipper status, and G-code contracts for [`u1control`](plugins.md) and other Moonraker clients. All Wave 7 files sit inside `04-modular-updates` paths and ship in `U1_layer_<profile>_<version>.tar.gz` without reflashing the base `.bin` on printers running `f374c821` or newer.

## Capabilities handshake

`GET /firmware-config/api/capabilities` returns versioned discovery metadata in one request:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifies the firmware.
- `"fork": "bloodf"` and `"codename": "bloodf"` stay unchanged for compatibility with `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` or `"force_logins"`
- `screen_gui`: `"snapmaker"` or `"helixscreen"`
- `remote_screen_view_only`: boolean matching `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: list of active feature identifiers
- `endpoints`: map of Moonraker route paths
- `spoollink_status` and `spoollink_assign` are listed in `features` and `endpoints` only when `[spoolman] host` is set in `extended2.cfg`
- `cameras`: array describing `/webcam/` (`internal`) and `/webcam2/` (`usb` when `[camera] usb: paxx12`)

## Authentication

Nginx internal auth checks (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) validate with `proxy_method GET` against `http://apiserver/server/info` (extracting `?token=` from `$request_uri` because `$args` is empty inside `auth_request` subrequests) and forward:

- `Authorization` (header wins over `moonraker_token` cookie)
- `X-Api-Key`
- query `?token=` oneshot tokens

Anonymous requests return `401` when `force_logins: true` is enabled. `[authorization]` in `authorization.cfg` sets `enable_api_key: true`. When Moonraker is unreachable (`502`/`504`), `/firmware-config/api/` stays accessible (`200`) for trusted LAN/VPN clients (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) if Web Authentication is off (`/oem/printer_data/config/extended/moonraker/authorization.cfg` is absent), and returns `401` if Web Authentication is on or the client address is outside those ranges.

## Print-protection metadata

All Firmware Config settings and actions that restart `S60klipper`, restart `S61moonraker`, or run `reboot` set `block_while_printing: true`. `GET /firmware-config/api/settings` always includes boolean `block_while_printing` on every setting and every option.

## Purifier and SpoolLink status

- Klipper `purifier` status adds `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool), and `exhaust_min_speed` (float).
- Moonraker `GET /server/spoollink/status` returns `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` or `"native"`), and `assign_supported`.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`-`3`, `spool_id`, optional `card_uid`) assigns a spool without G-code; `spool_id: 0` clears it. See [Assign Endpoint](spoolman.md#assign-endpoint).
- Both SpoolLink routes return `404` when `[spoolman] host` is not set, because the component is not loaded.

## RFID API

`rfid_api` wraps Klipper's `filament_tag_writer` webhooks (`filament_tag_writer/peek`, `write`, `cancel`, `status`) and reports decoded NTAG213 payloads on read-only peeks:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, optional OpenSpool fields and `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (includes `channels` from `filament_detect` and `print_task_config`)

Responses return structured JSON with `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code`, and `message`.

## Persistent print scheduler

`print_schedule` stores the active job atomically at `/oem/printer_data/config/extended/print_schedule.json` and re-arms on `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, optional `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Notifications emit `notify_print_schedule_changed` (`print_schedule:changed`). Overdue jobs older than `300 s` transition to `missed_schedule_window`. Jobs refuse to start when `print_stats.state` is `printing` or `paused` (`printer_busy`). `POST /server/print_schedule/set` returns `404` when `file_manager` is available and `filename` is missing. A `cancel` arriving during an in-flight start waits for the start to finish and reports `started` or `failed` without stopping the print. When a job that already started preheating is cancelled, replaced, or becomes overdue (`missed_schedule_window`), `print_schedule` sends `M140 S0` and `M141 S0` for any active preheat heaters before restoring `idle_timeout`, but only when no print is active (`print_stats.state` is not `printing`, `paused`, or `unknown`). Before starting, `extruder_map` applies via `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>`, and `preferences` applies via `SET_PRINT_PREFERENCES` (only known keys are accepted: `filament_entangle_sen` takes `low`, `medium`, or `high`; `end_unload_filament` takes a boolean or `0`/`1` and applies to all four toolheads; toggle keys such as `bed_leveling` / `auto_bed_leveling` normalize to `BED_LEVEL` and take a boolean or `0`/`1`).

## Calibration API

- `GET /server/calibration/summary`: returns `smart_flow` (`current_k` from `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json`, or live `extruder*.pressure_advance`; `lanes.e0..e3`), `input_shaper` (filters and frequencies from `snapmaker/input_shaper.json`, live `input_shaper`, or `configfile.settings.input_shaper`, plus `graphs_enabled` and discovered `artifacts`), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`), and `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: returns whitelisted PNG/CSV calibration artifacts (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Opt-in Klipper tweaks in Firmware Config (default `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: raises `[phase_stepping_calibrate] scan_max_frequency` to `750.0`.
- `adaptive_pa_coil`: adds `APA_COIL_RUN_ALL` which selects `T{ext}`, heats `extruder{ext}`, and runs stock `FLOW_MEASURE_K TEMP={temp}`.
- `RESULTAT_PHASE_STEPPING`: always available read-only status macro.

## Health telemetry

- `GET /server/u1_health`: returns `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, `ext/*` cgroups and `oom_kills`), `thermal` (`cpu_c` read directly from `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` from the optional Klipper `temperature_sensor Mainboard` host temperature sensor which is off by default and `null` until enabled in Firmware Config, `cavity_c` from `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (from `u1_toolchange_stats` and `extruder_switch_recorder`), and `alerts`.
- WebSocket event `notify_u1_health_alert` (`u1_health:alert`) emits when a new alert code appears.

## Camera controls API

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` and `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` and `/webcam2/api/controls`

Supports `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), raw `controls`, `preset` (`"light_on"`, `"light_off"`, `"default"`), and `save_preset` (`"light_on"`, `"light_off"`). Presets persist under `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` keeps `03_usb_camera.cfg` synced to `[camera] usb` and `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) so `/webcam2/` stays registered in `/server/webcams/list`.

## Screen-independent AI defect detection

AI defect detection (`defect_detection.py` + `lmd` backend) stays active regardless of `[components] gui` (`snapmaker` or `helixscreen`). Both `/etc/hooks/lmd.d/25-ai-detection-guard.sh` and `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` preserve default `/home/lava/printer_data/config/snapmaker/defect_detection.json` settings and log a warning if `[camera] internal` is `none`, so bootstrap and warnings still run when `lmd` is stopped.

- `GET /server/ai_detection/status` (`lmd_running` checks `lmd.pid` with `/proc/[0-9]*/comm` fallback)
- `POST /server/ai_detection/config` (subset of `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` or `"bed"`, bed check refused while printing/paused)

Firmware Config exposes master, spaghetti, build plate foreign-object, and nozzle clumping toggles under **AI Defect Detection** via `/usr/local/share/firmware-config/bin/ai-detection-ctl` (forwarding `Authorization` / `X-Api-Key` when `force_logins: true` is active) without restarting Klipper.

## Clean-room pre-print preflight, quick reprint, night mode, and runtime controls

Closed-source firmware binaries such as `fluid-u1` are not bundled because they lack a GPL-3.0-compatible source release. Equivalent capabilities are implemented clean-room inside the rollback-safe modular layer:

- `GET /server/print_preflight?filename=<gcode>`: compares slicer metadata (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) against `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) and per-tool `extruder*.nozzle_diameter`, skipping slots with `filament_weight <= 0` (`status: "unused"`), and returns `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: returns the last job from Moonraker `history` (falling back to `print_stats.filename`) along with its live preflight result.
- `POST /server/print_preflight/reprint`: accepts optional `filename`, `force` (default `false`), and `run_bed_check` (default `false`). Returns `409` while `printing`/`paused` or when preflight fails with `force=false`; optionally runs `DEFECT_DETECTION_DETECT_BED` before `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` and `CHAMBER_SOAK_CANCEL` with Klipper status object `u1_chamber_soak` (calls `SET_PURIFIER_MODE` with `DESIRE_TEMP`, using `MODE=2` while heating, `MODE=3` while holding, and `MODE=0` on cancel/timeout).
- `u1_pause_at_layer` Klipper status object (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) aligned with stock `SET_PAUSE_AT_LAYER`.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` with Klipper status object `u1_quiet_mode` (runtime caps without Klipper restart, restored on disable). Motion limits must be finite and within stock bounds (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config`, and `POST /server/night_mode/toggle`: persistent scheduled quiet/night mode (`HH:MM` overnight or same-day window) stored at `/oem/printer_data/config/extended/night_mode.json` with optional touchscreen backlight dimming (`/sys/class/backlight/backlight/brightness`, `bl_power=1` when `backlight_pct=0`), `manual_override` that auto-clears at the next schedule boundary, and `notify_night_mode_changed` (`night_mode:changed`) WebSocket event. `toggle` takes two optional booleans: `enable` turns night mode on or off as a manual override (without it, the current state flips), and `clear_override: true` drops the override, returns to the schedule, and ignores `enable`. Motion limits reject non-finite or out-of-range values (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: returns `{"view_only":true|false}` backed by `/run/remote-screen-view-only` and `[web] remote_screen_view_only`. When `true`, `POST /screen/touch` returns `403` while `/screen/snapshot` and `/screen/stream` stay active.
- `u1_toolchange_stats` Klipper status object combining per-tool switch timings (`last_duration_s`, `avg_duration_s`, `max_duration_s`) and park exceptions with `extruder_switch_recorder`. Durations time each successful switch from `toolhead.set_grab_complete(False)` (after queued moves and any switch homing finish, while `activating_move` is set) until `extruder:activate_extruder` confirms the pick, attributing the sample to the picked tool. Park, pick, sensor checks, and fan wait are included; printing, heating, post-switch purge/wipe, failed attempts, and `ACTIVATE_EXTRUDER` are excluded; samples reset on Klipper restart.

## Smart toolchange prime

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` primes the mounted tool in the purge chute. Call it after the tool change during a print. Prints that omit the command use their existing toolchange sequence.

| Parameter | Meaning |
| --- | --- |
| `TOOL` | Required logical tool index. The print's extruder map must resolve it to the mounted tool. |
| `PREV` | Previous logical tool index. Use `-1` if unknown. Park times are tracked per mapped physical tool. |
| `FIRST` | Set to `1` to skip the extra prime when the tool was already primed for its first use. |
| `RESTORE` | Millimeters of toolchange retraction to restore in the chute. Set this only for retraction the slicer will omit from its next unretract. |
| `MIN`, `MAX` | Extrusion lengths in millimeters. The prime increases linearly from `MIN` at `SKIP` to `MAX` at `IDLE`. |
| `IDLE`, `SKIP` | Park time thresholds in seconds. A known park shorter than `SKIP` skips the extra prime. Require `0 <= SKIP < IDLE` and `0 <= MIN <= MAX`. |
| `SPEED` | Extrusion feed rate in mm/min, subject to the stock extrusion limits and active feed override. |
| `TEMP` | Active nozzle temperature in °C. Set to `0` to use the current temperature without waiting. The nozzle must be hot enough to extrude. |

An unknown park time or a pause since the tool parked uses `MAX`. When both indices map to the same physical tool, only `RESTORE` applies. The command uses the stock cutoff, wipe and chute exit path.

For an OrcaSlicer U1 preset with a temperature wait before picking the new tool, add the command after its tool selection and existing first-use `SM_PRINT_PREEXTRUDE_FILAMENT` call. Keep the preset's head clearance moves and heater commands. Use a profile configured to purge in the chute and set `RESTORE` to match its retraction behavior. This example leaves unretraction with the slicer.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
