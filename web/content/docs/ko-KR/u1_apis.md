---
title: "ForgeU1 API와 계약"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 확장 API와 계약 {#u1-extended-apis-and-contracts}

ForgeU1은 [`u1control`](plugins.md) 및 기타 Moonraker 클라이언트에 하위 호환 HTTP, WebSocket, Klipper 상태, G-code 계약을 제공합니다. 7차 변경 파일은 모두 `04-modular-updates` 경로에 있으며 `U1_layer_<profile>_<version>.tar.gz`에 포함됩니다. `f374c821` 이상을 실행하는 프린터에서는 기본 `.bin`를 다시 플래시할 필요가 없습니다.

## 지원 기능 확인 {#capabilities-handshake}

`GET /firmware-config/api/capabilities`은 버전이 명시된 검색 메타데이터를 한 번의 요청으로 반환합니다.

- `api_version`: `1`
- `"brand": "ForgeU1"`은 펌웨어를 식별합니다.
- `u1control` 호환성을 위해 `"fork": "bloodf"`과 `"codename": "bloodf"`는 그대로 유지됩니다.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` 또는 `"force_logins"`
- `screen_gui`: `"snapmaker"` 또는 `"helixscreen"`
- `remote_screen_view_only`: `[web] remote_screen_view_only`과 일치하는 불리언 값
- `block_while_printing_complete`: `true`
- `features`: 활성 기능 식별자 목록
- `endpoints`: Moonraker 라우트 경로 맵
- `extended2.cfg`에 `[spoolman] host`을 설정한 경우에만 `spoollink_status`과 `spoollink_assign`가 `features` 및 `endpoints`에 표시됩니다.
- `cameras`: `/webcam/`(`internal`)와 `/webcam2/`(`[camera] usb: paxx12`일 때 `usb`)를 설명하는 배열

## 인증 {#authentication}

Nginx 내부 인증 검사(`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`)는 `http://apiserver/server/info`을 대상으로 `proxy_method GET`을 사용해 검증합니다. `auth_request` 하위 요청에서는 `$args`이 비어 있으므로 `$request_uri`에서 `?token=`을 추출합니다. 다음 항목을 전달합니다.

- `Authorization`(헤더가 `moonraker_token` 쿠키보다 우선함)
- `X-Api-Key`
- 쿼리의 일회용 `?token=` 토큰

`force_logins: true`가 활성화되어 있으면 익명 요청에 `401`을 반환합니다. `authorization.cfg`의 `[authorization]`은 `enable_api_key: true`를 설정합니다. Moonraker에 연결할 수 없을 때(`502`/`504`) 웹 인증이 꺼져 있으면(`/oem/printer_data/config/extended/moonraker/authorization.cfg`이 없음) 신뢰할 수 있는 LAN/VPN 클라이언트(`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`)는 `/firmware-config/api/`에 계속 접근할 수 있습니다(`200`). 웹 인증이 켜져 있거나 클라이언트 주소가 해당 범위를 벗어나면 `401`을 반환합니다.

## 출력 보호 메타데이터 {#print-protection-metadata}

`S60klipper`을 재시작하거나 `S61moonraker`를 재시작하거나 `reboot`을 실행하는 모든 펌웨어 설정 및 작업은 `block_while_printing: true`를 설정합니다. `GET /firmware-config/api/settings`에는 각 설정과 옵션의 불리언 `block_while_printing`이 항상 포함됩니다.

## 공기청정기 및 SpoolLink 상태 {#purifier-and-spoollink-status}

- Klipper `purifier` 상태에 `exhaust_manual_lock`(불리언), `exhaust_manual_override`(불리언), `exhaust_min_speed`(부동소수점)를 추가합니다.
- Moonraker `GET /server/spoollink/status`은 `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store`(`"card_uids"` 또는 `"native"`), `assign_supported`를 반환합니다.
- Moonraker `POST /server/spoollink/assign`(`channel` `0`–`3`, `spool_id`, 선택 사항 `card_uid`)은 G-code 없이 스풀을 할당하며 `spool_id: 0`은 할당을 지웁니다. [할당 엔드포인트](spoolman.md#assign-endpoint)를 참고하세요.
- `[spoolman] host`가 설정되지 않으면 구성 요소가 로드되지 않으므로 두 SpoolLink 라우트 모두 `404`을 반환합니다.

## RFID API {#rfid-api}

`rfid_api`은 Klipper의 `filament_tag_writer` 웹훅(`filament_tag_writer/peek`, `write`, `cancel`, `status`)을 감싸며 읽기 전용 조회에서 디코딩한 NTAG213 페이로드를 반환합니다.

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write`(`channel`, `uid`, `type`, `color_hex`, 선택적인 OpenSpool 필드 및 `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status`(`filament_detect` 및 `print_task_config`의 `channels` 포함)

응답은 `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code`, `message`을 포함하는 구조화된 JSON입니다.

## 예약을 유지하는 출력 스케줄러 {#persistent-print-scheduler}

`print_schedule`은 활성 작업을 `/oem/printer_data/config/extended/print_schedule.json`에 원자적으로 저장하고 `server:klippy_ready`에서 예약을 다시 활성화합니다.

- `POST /server/print_schedule/set`(`filename`, `start_at`, 선택 사항 `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

알림은 `notify_print_schedule_changed`(`print_schedule:changed`)을 보냅니다. 예약 시각을 `300 s` 넘긴 작업은 `missed_schedule_window`로 전환됩니다. `print_stats.state`가 `printing` 또는 `paused`이면 작업 시작을 거부합니다(`printer_busy`). `file_manager`을 사용할 수 있고 `filename`이 없으면 `POST /server/print_schedule/set`가 `404`을 반환합니다. 시작 처리 중에 `cancel`을 받으면 시작이 끝날 때까지 기다린 뒤 출력을 중지하지 않고 `started` 또는 `failed`을 보고합니다. 예열을 시작한 작업이 취소, 교체되거나 기한을 넘기면(`missed_schedule_window`), `print_schedule`은 `idle_timeout`을 복원하기 전에 활성 예열 히터에 `M140 S0` 및 `M141 S0`를 보냅니다. 이 동작은 진행 중인 출력이 없을 때만 적용됩니다(`print_stats.state`이 `printing`, `paused`, `unknown` 중 어느 것도 아님). 작업을 시작하기 전에 `extruder_map`는 `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>`을 통해, `preferences`은 `SET_PRINT_PREFERENCES`을 통해 적용됩니다. 알려진 키만 허용합니다. `filament_entangle_sen`는 `low`, `medium`, `high` 중 하나를 받습니다. `end_unload_filament`은 불리언 값 또는 `0`/`1`를 받으며 툴헤드 네 개에 모두 적용됩니다. `bed_leveling` / `auto_bed_leveling` 같은 토글 키는 `BED_LEVEL`로 정규화되며 불리언 값 또는 `0`/`1`를 받습니다.

## 보정 API {#calibration-api}

- `GET /server/calibration/summary`: `smart_flow`(`flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` 또는 실시간 `extruder*.pressure_advance`의 `current_k`, `lanes.e0..e3`), `input_shaper`(`snapmaker/input_shaper.json`, 실시간 `input_shaper` 또는 `configfile.settings.input_shaper`의 필터와 주파수 및 `graphs_enabled`와 검색된 `artifacts`), `phase_stepping`(`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`), `wave7_flows`을 반환합니다.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: 허용 목록에 있는 PNG/CSV 보정 결과물(`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`)을 반환합니다.

펌웨어 설정에서 직접 활성화하는 Klipper 조정 옵션(기본값 `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: `[phase_stepping_calibrate] scan_max_frequency`을 `750.0`으로 높입니다.
- `adaptive_pa_coil`: `T{ext}`을 선택하고 `extruder{ext}`를 가열한 다음 순정 `FLOW_MEASURE_K TEMP={temp}`을 실행하는 `APA_COIL_RUN_ALL`를 추가합니다.
- `RESULTAT_PHASE_STEPPING`: 항상 사용할 수 있는 읽기 전용 상태 매크로입니다.

## 상태 텔레메트리 {#health-telemetry}

- `GET /server/u1_health`: `emmc`(`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory`(RAM, 스왑, `ext/*` cgroup 및 `oom_kills`), `thermal`(`/sys/class/thermal/thermal_zone0/temp`에서 직접 읽는 `cpu_c`, 선택 사항인 Klipper `temperature_sensor Mainboard` 호스트 온도 센서에서 읽는 `mainboard_c`, `temperature_sensor cavity`에서 읽는 `cavity_c`, `tmc2240`), `modular_layer`(`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger`(`u1_toolchange_stats` 및 `extruder_switch_recorder`에서 읽음), `alerts`을 반환합니다. 호스트 온도 센서는 기본적으로 꺼져 있으며 펌웨어 설정에서 켜기 전에는 `null`입니다.
- 새 경고 코드가 나타나면 WebSocket 이벤트 `notify_u1_health_alert`(`u1_health:alert`)이 발생합니다.

## 카메라 제어 API {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` 및 `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` 및 `/webcam2/api/controls`

`exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip`(`horizontal`, `vertical`), 원시 `controls`, `preset`(`"light_on"`, `"light_off"`, `"default"`), `save_preset`(`"light_on"`, `"light_off"`)를 지원합니다. 프리셋은 `/oem/printer_data/config/extended/camera/` 아래에 저장됩니다.

`/etc/hooks/moonraker.d/15-usb-camera.sh`은 `03_usb_camera.cfg`를 `[camera] usb` 및 `[camera] usb_stream_mode`(`webrtc`, `h264`, `mjpeg`)와 동기화하여 `/webcam2/`이 `/server/webcams/list`에 계속 등록되게 합니다.

## 화면에 의존하지 않는 AI 결함 감지 {#screen-independent-ai-defect-detection}

AI 결함 감지(`defect_detection.py` + `lmd` 백엔드)는 `[components] gui`(`snapmaker` 또는 `helixscreen`)과 관계없이 작동합니다. `/etc/hooks/lmd.d/25-ai-detection-guard.sh`과 `/etc/hooks/moonraker.d/25-ai-detection-guard.sh`은 기본 `/home/lava/printer_data/config/snapmaker/defect_detection.json` 설정을 유지하고 `[camera] internal`이 `none`이면 경고를 기록합니다. `lmd`이 중지된 상태에서도 초기화와 경고 처리는 계속됩니다.

- `GET /server/ai_detection/status`(`lmd_running`가 `lmd.pid`을 확인하고, 사용할 수 없으면 `/proc/[0-9]*/comm` 사용)
- `POST /server/ai_detection/config`(`main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`의 일부)
- `POST /server/ai_detection/trigger`(`type`: `"noodle"` 또는 `"bed"`. 출력 중이거나 일시 중지 상태에서는 베드 검사 거부)

펌웨어 설정의 **AI 결함 감지**에서는 `/usr/local/share/firmware-config/bin/ai-detection-ctl`을 통해 전체 감지, 스파게티 감지, 빌드 플레이트 이물질 감지, 노즐 뭉침 감지를 켜거나 끌 수 있습니다. `force_logins: true`가 활성 상태이면 `Authorization` / `X-Api-Key`을 전달하며 Klipper는 재시작하지 않습니다.

## 독립 구현한 출력 전 점검, 빠른 재출력, 야간 모드 및 실행 중 제어 {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

`fluid-u1`과 같은 비공개 펌웨어 바이너리는 GPL-3.0과 호환되는 소스가 공개되지 않아 번들에 포함하지 않습니다. 같은 기능을 롤백 가능한 모듈 레이어 안에서 독립적으로 구현했습니다.

- `GET /server/print_preflight?filename=<gcode>`: 슬라이서 메타데이터(`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`)를 `print_task_config`(`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) 및 툴별 `extruder*.nozzle_diameter`과 비교합니다. `filament_weight <= 0`(`status: "unused"`)인 슬롯은 건너뛰고 `clean_bed_check`(`ai_master_enabled`, `enabled`, `trigger_endpoint`)를 반환합니다.
- `GET /server/print_preflight/last_job`: Moonraker `history`에서 마지막 작업을 가져와 현재 출력 전 점검 결과와 함께 반환합니다. 대체 경로는 `print_stats.filename`입니다.
- `POST /server/print_preflight/reprint`: 선택 매개변수 `filename`, `force`(기본값 `false`), `run_bed_check`(기본값 `false`)을 받습니다. `printing`/`paused` 상태이거나 출력 전 점검이 `force=false`으로 실패하면 `409`을 반환합니다. 선택적으로 `start_print` 전에 `DEFECT_DETECTION_DETECT_BED`을 실행합니다.
- Klipper 상태 객체 `u1_chamber_soak`을 사용하는 `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` 및 `CHAMBER_SOAK_CANCEL`. `DESIRE_TEMP`와 함께 `SET_PURIFIER_MODE`를 호출하며 가열 중에는 `MODE=2`, 온도를 유지하는 동안에는 `MODE=3`, 취소 또는 시간 초과 시에는 `MODE=0`을 사용합니다.
- 순정 `SET_PAUSE_AT_LAYER`과 일치하는 `u1_pause_at_layer` Klipper 상태 객체(`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`).
- Klipper 상태 객체 `u1_quiet_mode`를 사용하는 `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]`. Klipper를 재시작하지 않고 실행 중 한도를 설정할 수 있으며 비활성화하면 원래 한도로 복원합니다. 동작 제한에는 순정 범위(`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`) 안의 유한한 값을 사용해야 합니다.
- `GET /server/night_mode/status`, `POST /server/night_mode/config`, `POST /server/night_mode/toggle`: 저장되는 예약 저소음/야간 모드(`HH:MM`, 자정을 넘기거나 당일 안에 끝나는 시간대). `/oem/printer_data/config/extended/night_mode.json`에 저장하며 터치스크린 백라이트 밝기 조절 옵션(`/sys/class/backlight/backlight/brightness`, `backlight_pct=0`일 때 `bl_power=1`), 다음 예약 전환 시 자동 해제되는 `manual_override`, WebSocket 이벤트 `notify_night_mode_changed`(`night_mode:changed`)을 제공합니다. `toggle`는 선택적 불리언 값 두 개를 받습니다. `enable`은 야간 모드를 수동으로 켜거나 끄며, 생략하면 현재 상태를 반전합니다. `clear_override: true`는 수동 재정의를 해제하고 예약으로 돌아가며 `enable`은 무시합니다. 동작 제한에는 유한하지 않거나 범위를 벗어나는 값을 사용할 수 없습니다(`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: `/run/remote-screen-view-only`과 `[web] remote_screen_view_only`가 뒷받침하는 `{"view_only":true|false}`를 반환합니다. `true`일 때 `POST /screen/touch`은 `403`을 반환하고 `/screen/snapshot`과 `/screen/stream`는 계속 활성 상태입니다.
- `u1_toolchange_stats` Klipper 상태 객체는 툴별 전환 시간(`last_duration_s`, `avg_duration_s`, `max_duration_s`), 주차 예외, `extruder_switch_recorder`를 함께 제공합니다. 성공한 전환에서 `toolhead.set_grab_complete(False)`(대기 중인 이동과 전환 시 홈 복귀가 끝나고 `activating_move`이 설정된 상태)부터 `extruder:activate_extruder`이 장착을 확인할 때까지 측정하고, 장착한 툴에 측정값을 기록합니다. 주차, 장착, 센서 점검, 팬 대기 시간은 포함합니다. 출력, 가열, 전환 후 퍼지와 닦기, 실패한 시도, `ACTIVATE_EXTRUDER`는 제외합니다. Klipper를 재시작하면 측정값이 초기화됩니다.

## 스마트 툴 교체 프라이밍 {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]`은 장착된 툴을 퍼지 슈트에서 프라이밍합니다. 출력 중 툴을 교체한 뒤 호출하세요. 명령이 없는 출력은 기존 툴 교체 순서를 따릅니다.

| 매개변수 | 의미 |
| --- | --- |
| `TOOL` | 필수 논리 툴 인덱스입니다. 출력의 압출기 맵에서 이 인덱스가 장착된 툴을 가리켜야 합니다. |
| `PREV` | 이전 논리 툴 인덱스입니다. 알 수 없으면 `-1`를 사용합니다. 주차 시간은 매핑된 물리 툴별로 추적합니다. |
| `FIRST` | 툴을 처음 사용할 때 이미 프라이밍했다면 `1`로 설정해 추가 프라이밍을 건너뜁니다. |
| `RESTORE` | 툴 교체 시 리트랙션한 뒤 슈트에서 다시 밀어 넣을 길이(mm)입니다. 슬라이서가 다음 리트랙션 복원에서 제외할 길이에만 사용하세요. |
| `MIN`, `MAX` | 압출 길이(mm)입니다. 프라이밍 길이는 `SKIP`일 때 `MIN`에서 `IDLE`일 때 `MAX`까지 선형으로 증가합니다. |
| `IDLE`, `SKIP` | 주차 시간 임곗값(초)입니다. 주차 시간이 확인되고 `SKIP`보다 짧으면 추가 프라이밍을 건너뜁니다. `0 <= SKIP < IDLE`와 `0 <= MIN <= MAX` 조건을 충족해야 합니다. |
| `SPEED` | 압출 공급 속도(mm/min)입니다. 순정 압출 한도와 현재 공급 속도 재정의를 따릅니다. |
| `TEMP` | 활성 노즐 온도(°C)입니다. 기다리지 않고 현재 온도를 사용하려면 `0`으로 설정하세요. 노즐은 압출할 수 있을 만큼 뜨거워야 합니다. |

주차 시간이 확인되지 않거나 툴을 주차한 뒤 일시 중지한 경우에는 `MAX`을 사용합니다. 두 인덱스가 같은 물리 툴을 가리키면 `RESTORE`만 적용합니다. 이 명령은 순정 절단, 닦기, 슈트 이탈 경로를 사용합니다.

새 툴을 장착하기 전에 온도 도달을 기다리는 OrcaSlicer U1 프리셋에서는 툴을 선택하고 최초 사용 시 기존 `SM_PRINT_PREEXTRUDE_FILAMENT`을 호출한 뒤에 이 명령을 추가하세요. 프리셋의 헤드 간섭 방지 이동과 히터 명령을 유지하세요. 슈트에서 퍼지하도록 설정한 프로필을 사용하고 리트랙션 동작에 맞춰 `RESTORE`을 설정하세요. 이 예에서는 리트랙션 복원을 슬라이서가 처리합니다.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
