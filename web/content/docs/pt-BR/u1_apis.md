---
title: "APIs e contratos ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# APIs e contratos estendidos U1 {#u1-extended-apis-and-contracts}

O ForgeU1 oferece contratos HTTP, WebSocket, de estado do Klipper e G-code compatíveis com versões anteriores para [`u1control`](plugins.md) e outros clientes Moonraker. Todos os arquivos da onda 7 ficam em caminhos `04-modular-updates` e são distribuídos em `U1_layer_<profile>_<version>.tar.gz` sem regravar a base `.bin` em impressoras com `f374c821` ou mais recente.

## Negociação de capacidades {#capabilities-handshake}

`GET /firmware-config/api/capabilities` retorna metadados de descoberta versionados em uma solicitação:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifica o firmware.
- `"fork": "bloodf"` e `"codename": "bloodf"` permanecem inalterados para compatibilidade com `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` ou `"force_logins"`
- `screen_gui`: `"snapmaker"` ou `"helixscreen"`
- `remote_screen_view_only`: booleano correspondente a `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: lista de identificadores de recursos ativos
- `endpoints`: mapa de caminhos de rotas Moonraker
- `spoollink_status` e `spoollink_assign` são listados em `features` e `endpoints` somente quando `[spoolman] host` está definido em `extended2.cfg`
- `cameras`: array que descreve `/webcam/` (`internal`) e `/webcam2/` (`usb` quando `[camera] usb: paxx12`)

## Autenticação {#authentication}

As verificações internas de autenticação do Nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) validam com `proxy_method GET` contra `http://apiserver/server/info` (extraindo `?token=` de `$request_uri` porque `$args` está vazio dentro de subsolicitações `auth_request`) e encaminham:

- `Authorization` (o cabeçalho tem prioridade sobre o cookie `moonraker_token`)
- `X-Api-Key`
- tokens de uso único `?token=` na consulta

Solicitações anônimas retornam `401` quando `force_logins: true` está ativado. `[authorization]` em `authorization.cfg` define `enable_api_key: true`. Quando o Moonraker está inacessível (`502`/`504`), `/firmware-config/api/` permanece acessível (`200`) para clientes confiáveis de LAN/VPN (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) se a autenticação web estiver desativada (`/oem/printer_data/config/extended/moonraker/authorization.cfg` ausente), e retorna `401` se a autenticação web estiver ativada ou o endereço do cliente estiver fora dessas faixas.

## Metadados de proteção de impressão {#print-protection-metadata}

Todas as configurações e ações do Firmware Config que reiniciam `S60klipper`, reiniciam `S61moonraker` ou executam `reboot` definem `block_while_printing: true`. `GET /firmware-config/api/settings` sempre inclui o booleano `block_while_printing` em cada configuração e opção.

## Estado do purificador e do SpoolLink {#purifier-and-spoollink-status}

- O estado `purifier` do Klipper adiciona `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool) e `exhaust_min_speed` (float).
- `GET /server/spoollink/status` do Moonraker retorna `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` ou `"native"`) e `assign_supported`.
- `POST /server/spoollink/assign` do Moonraker (`channel` `0`-`3`, `spool_id`, `card_uid` opcional) atribui uma bobina sem G-code; `spool_id: 0` a limpa. Consulte [Endpoint de atribuição](spoolman.md#assign-endpoint).
- Ambas as rotas SpoolLink retornam `404` quando `[spoolman] host` não está definido, pois o componente não está carregado.

## API RFID {#rfid-api}

`rfid_api` encapsula os webhooks `filament_tag_writer` do Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) e informa conteúdos NTAG213 decodificados em consultas somente de leitura:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, campos OpenSpool opcionais e `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (inclui `channels` de `filament_detect` e `print_task_config`)

As respostas retornam JSON estruturado com `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` e `message`.

## Agendador persistente de impressão {#persistent-print-scheduler}

`print_schedule` armazena a tarefa ativa atomicamente em `/oem/printer_data/config/extended/print_schedule.json` e a reativa em `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, `preheat_lead_s` opcional, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Notificações emitem `notify_print_schedule_changed` (`print_schedule:changed`). Tarefas atrasadas há mais de `300 s` passam para `missed_schedule_window`. Tarefas recusam o início quando `print_stats.state` é `printing` ou `paused` (`printer_busy`). `POST /server/print_schedule/set` retorna `404` quando `file_manager` está disponível e `filename` está ausente. Um `cancel` recebido durante um início em andamento aguarda sua conclusão e informa `started` ou `failed` sem interromper a impressão. Quando uma tarefa que já iniciou o pré-aquecimento é cancelada, substituída ou fica atrasada (`missed_schedule_window`), `print_schedule` envia `M140 S0` e `M141 S0` para aquecedores de pré-aquecimento ativos antes de restaurar `idle_timeout`, mas somente quando não há impressão ativa (`print_stats.state` não é `printing`, `paused` ou `unknown`). Antes do início, `extruder_map` é aplicado por `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` e `preferences` por `SET_PRINT_PREFERENCES` (somente chaves conhecidas são aceitas: `filament_entangle_sen` recebe `low`, `medium` ou `high`; `end_unload_filament` recebe um booleano ou `0`/`1` e se aplica aos quatro cabeçotes; chaves de alternância como `bed_leveling` / `auto_bed_leveling` são normalizadas para `BED_LEVEL` e recebem um booleano ou `0`/`1`).

## API de calibração {#calibration-api}

- `GET /server/calibration/summary`: retorna `smart_flow` (`current_k` de `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` ou `extruder*.pressure_advance` em tempo real; `lanes.e0..e3`), `input_shaper` (filtros e frequências de `snapmaker/input_shaper.json`, `input_shaper` em tempo real ou `configfile.settings.input_shaper`, além de `graphs_enabled` e `artifacts` descobertos), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) e `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: retorna artefatos de calibração PNG/CSV permitidos (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Ajustes opcionais do Klipper no Firmware Config (padrão `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: aumenta `[phase_stepping_calibrate] scan_max_frequency` para `750.0`.
- `adaptive_pa_coil`: adiciona `APA_COIL_RUN_ALL`, que seleciona `T{ext}`, aquece `extruder{ext}` e executa `FLOW_MEASURE_K TEMP={temp}` original.
- `RESULTAT_PHASE_STEPPING`: macro de estado somente de leitura sempre disponível.

## Telemetria de saúde {#health-telemetry}

- `GET /server/u1_health`: retorna `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, cgroups `ext/*` e `oom_kills`), `thermal` (`cpu_c` lido diretamente de `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` do sensor opcional de temperatura do host `temperature_sensor Mainboard` do Klipper, desativado por padrão e `null` até ser ativado no Firmware Config, `cavity_c` de `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (de `u1_toolchange_stats` e `extruder_switch_recorder`) e `alerts`.
- O evento WebSocket `notify_u1_health_alert` (`u1_health:alert`) é emitido quando aparece um novo código de alerta.

## API de controles de câmera {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` e `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` e `/webcam2/api/controls`

Suporta `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), `controls` bruto, `preset` (`"light_on"`, `"light_off"`, `"default"`) e `save_preset` (`"light_on"`, `"light_off"`). Predefinições persistem em `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` mantém `03_usb_camera.cfg` sincronizado com `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), para que `/webcam2/` permaneça registrado em `/server/webcams/list`.

## Detecção de defeitos por IA independente da tela {#screen-independent-ai-defect-detection}

A detecção de defeitos por IA (backend `defect_detection.py` + `lmd`) permanece ativa independentemente de `[components] gui` (`snapmaker` ou `helixscreen`). Tanto `/etc/hooks/lmd.d/25-ai-detection-guard.sh` quanto `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` preservam as configurações padrão `/home/lava/printer_data/config/snapmaker/defect_detection.json` e registram um aviso se `[camera] internal` for `none`, para que a inicialização e os avisos continuem quando `lmd` estiver parado.

- `GET /server/ai_detection/status` (`lmd_running` verifica `lmd.pid` com alternativa `/proc/[0-9]*/comm`)
- `POST /server/ai_detection/config` (subconjunto de `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` ou `"bed"`, verificação da mesa recusada durante impressão ou pausa)

O Firmware Config disponibiliza opções geral, spaghetti, objeto estranho na mesa e aglomeração no bico em **AI Defect Detection** por `/usr/local/share/firmware-config/bin/ai-detection-ctl` (encaminhando `Authorization` / `X-Api-Key` quando `force_logins: true` está ativo), sem reiniciar o Klipper.

## Verificação prévia independente, reimpressão rápida, modo noturno e controles em execução {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Binários de firmware de código fechado como `fluid-u1` não são incluídos porque não têm código-fonte lançado sob licença compatível com GPL-3.0. Recursos equivalentes são implementados de forma independente na camada modular com reversão segura:

- `GET /server/print_preflight?filename=<gcode>`: compara metadados do fatiador (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) com `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) e `extruder*.nozzle_diameter` por ferramenta, ignorando slots com `filament_weight <= 0` (`status: "unused"`), e retorna `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: retorna a última tarefa de `history` do Moonraker (recorrendo a `print_stats.filename`) junto com seu resultado atual de verificação prévia.
- `POST /server/print_preflight/reprint`: aceita `filename`, `force` (padrão `false`) e `run_bed_check` (padrão `false`) opcionais. Retorna `409` durante `printing`/`paused` ou quando a verificação prévia falha com `force=false`; executa opcionalmente `DEFECT_DETECTION_DETECT_BED` antes de `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` e `CHAMBER_SOAK_CANCEL` com objeto de estado Klipper `u1_chamber_soak` (chama `SET_PURIFIER_MODE` com `DESIRE_TEMP`, usando `MODE=2` durante o aquecimento, `MODE=3` durante a manutenção e `MODE=0` no cancelamento ou limite de tempo).
- Objeto de estado Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) alinhado ao `SET_PAUSE_AT_LAYER` original.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` com objeto de estado Klipper `u1_quiet_mode` (limites em execução sem reiniciar o Klipper, restaurados ao desativar). Limites de movimento devem ser finitos e estar dentro dos limites originais (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` e `POST /server/night_mode/toggle`: modo silencioso/noturno agendado persistente (`HH:MM` durante a noite ou intervalo no mesmo dia) armazenado em `/oem/printer_data/config/extended/night_mode.json` com redução opcional da iluminação da tela sensível ao toque (`/sys/class/backlight/backlight/brightness`, `bl_power=1` quando `backlight_pct=0`), `manual_override` que é limpo automaticamente no próximo limite do agendamento e evento WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` aceita dois booleanos opcionais: `enable` liga ou desliga o modo noturno como substituição manual (sem ele, o estado atual é invertido), e `clear_override: true` remove a substituição, retorna ao agendamento e ignora `enable`. Limites de movimento rejeitam valores não finitos ou fora do intervalo (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: retorna `{"view_only":true|false}` baseado em `/run/remote-screen-view-only` e `[web] remote_screen_view_only`. Quando `true`, `POST /screen/touch` retorna `403` enquanto `/screen/snapshot` e `/screen/stream` permanecem ativos.
- Objeto de estado Klipper `u1_toolchange_stats` combinando tempos de troca por ferramenta (`last_duration_s`, `avg_duration_s`, `max_duration_s`) e exceções de estacionamento com `extruder_switch_recorder`. As durações medem cada troca bem-sucedida desde `toolhead.set_grab_complete(False)` (após movimentos enfileirados e qualquer homing da troca terminarem, enquanto `activating_move` está definido) até `extruder:activate_extruder` confirmar a retirada, atribuindo a amostra à ferramenta retirada. Estacionamento, retirada, verificações de sensores e espera da ventoinha estão incluídos; impressão, aquecimento, purga e limpeza após a troca, tentativas malsucedidas e `ACTIVATE_EXTRUDER` são excluídos; amostras são zeradas ao reiniciar o Klipper.

## Purga inteligente na troca de ferramenta {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` purga a ferramenta montada na calha de purga. Execute-o após a troca de ferramenta durante uma impressão. Impressões que omitem o comando usam a sequência de troca existente.

| Parâmetro | Significado |
| --- | --- |
| `TOOL` | Índice lógico obrigatório da ferramenta. O mapa de extrusoras da impressão deve resolvê-lo para a ferramenta montada. |
| `PREV` | Índice lógico da ferramenta anterior. Use `-1` se desconhecido. Os tempos de estacionamento são acompanhados por ferramenta física mapeada. |
| `FIRST` | Defina como `1` para ignorar a purga extra quando a ferramenta já tiver sido purgada para o primeiro uso. |
| `RESTORE` | Milímetros de retração da troca de ferramenta a restaurar na calha. Defina apenas para a retração que o fatiador omitirá na próxima desretração. |
| `MIN`, `MAX` | Comprimentos de extrusão em milímetros. A purga aumenta linearmente de `MIN` em `SKIP` até `MAX` em `IDLE`. |
| `IDLE`, `SKIP` | Limites de tempo de estacionamento em segundos. Um estacionamento conhecido menor que `SKIP` ignora a purga extra. Exige `0 <= SKIP < IDLE` e `0 <= MIN <= MAX`. |
| `SPEED` | Taxa de alimentação de extrusão em mm/min, sujeita aos limites originais de extrusão e à substituição de alimentação ativa. |
| `TEMP` | Temperatura ativa do bico em °C. Defina como `0` para usar a temperatura atual sem esperar. O bico deve estar quente o suficiente para extrudar. |

Um tempo de estacionamento desconhecido ou uma pausa desde que a ferramenta foi estacionada usa `MAX`. Quando ambos os índices correspondem à mesma ferramenta física, apenas `RESTORE` se aplica. O comando usa o percurso original de corte, limpeza e saída da calha.

Para uma predefinição U1 do OrcaSlicer com espera de temperatura antes de retirar a nova ferramenta, adicione o comando após a seleção da ferramenta e a chamada `SM_PRINT_PREEXTRUDE_FILAMENT` existente para o primeiro uso. Mantenha os movimentos de afastamento do cabeçote e os comandos do aquecedor da predefinição. Use um perfil configurado para purgar na calha e defina `RESTORE` conforme seu comportamento de retração. Este exemplo deixa a desretração para o fatiador.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
