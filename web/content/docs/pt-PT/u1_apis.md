---
title: "APIs e contratos ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# APIs e contratos alargados da U1 {#u1-extended-apis-and-contracts}

O ForgeU1 fornece contratos HTTP, WebSocket, de estado do Klipper e G-code retrocompatíveis para [`u1control`](plugins.md) e outros clientes Moonraker. Todos os ficheiros da fase 7 estão em caminhos `04-modular-updates` e são distribuídos em `U1_layer_<profile>_<version>.tar.gz` sem voltar a gravar a base `.bin` em impressoras com `f374c821` ou posterior.

## Negociação de capacidades {#capabilities-handshake}

`GET /firmware-config/api/capabilities` devolve metadados de descoberta versionados num único pedido:

- `api_version`: `1`
- `"brand": "ForgeU1"` identifica o firmware.
- `"fork": "bloodf"` e `"codename": "bloodf"` permanecem inalterados para compatibilidade com `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` ou `"force_logins"`
- `screen_gui`: `"snapmaker"` ou `"helixscreen"`
- `remote_screen_view_only`: booleano correspondente a `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: lista de identificadores de funcionalidades ativas
- `endpoints`: mapa de caminhos de rotas Moonraker
- `spoollink_status` e `spoollink_assign` são listados em `features` e `endpoints` apenas quando `[spoolman] host` está definido em `extended2.cfg`
- `cameras`: array que descreve `/webcam/` (`internal`) e `/webcam2/` (`usb` quando `[camera] usb: paxx12`)

## Autenticação {#authentication}

As verificações internas de autenticação do nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) validam com `proxy_method GET` face a `http://apiserver/server/info` (extraindo `?token=` de `$request_uri` porque `$args` está vazio dentro de subpedidos `auth_request`) e encaminham:

- `Authorization` (o cabeçalho tem precedência sobre o cookie `moonraker_token`)
- `X-Api-Key`
- tokens de utilização única `?token=` da consulta

Os pedidos anónimos devolvem `401` quando `force_logins: true` está ativado. `[authorization]` em `authorization.cfg` define `enable_api_key: true`. Quando o Moonraker está inacessível (`502`/`504`), `/firmware-config/api/` continua acessível (`200`) a clientes LAN/VPN de confiança (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) se a autenticação Web estiver desativada (`/oem/printer_data/config/extended/moonraker/authorization.cfg` ausente), e devolve `401` se a autenticação Web estiver ativa ou o endereço do cliente estiver fora desses intervalos.

## Metadados de proteção da impressão {#print-protection-metadata}

Todas as definições e ações do Firmware Config que reiniciam `S60klipper`, reiniciam `S61moonraker` ou executam `reboot` definem `block_while_printing: true`. `GET /firmware-config/api/settings` inclui sempre o booleano `block_while_printing` em cada definição e opção.

## Estado do purificador e do SpoolLink {#purifier-and-spoollink-status}

- O estado Klipper `purifier` acrescenta `exhaust_manual_lock` (booleano), `exhaust_manual_override` (booleano) e `exhaust_min_speed` (vírgula flutuante).
- Moonraker `GET /server/spoollink/status` devolve `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` ou `"native"`) e `assign_supported`.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`-`3`, `spool_id`, `card_uid` opcional) atribui uma bobina sem G-code; `spool_id: 0` limpa-a. Consulte [Endpoint de atribuição](spoolman.md#assign-endpoint).
- Ambas as rotas SpoolLink devolvem `404` quando `[spoolman] host` não está definido, porque o componente não está carregado.

## API RFID {#rfid-api}

`rfid_api` envolve os webhooks `filament_tag_writer` do Klipper (`filament_tag_writer/peek`, `write`, `cancel`, `status`) e comunica conteúdos NTAG213 descodificados em consultas apenas de leitura:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, campos OpenSpool opcionais e `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (inclui `channels` de `filament_detect` e `print_task_config`)

As respostas devolvem JSON estruturado com `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` e `message`.

## Agendador de impressão persistente {#persistent-print-scheduler}

`print_schedule` guarda atomicamente o trabalho ativo em `/oem/printer_data/config/extended/print_schedule.json` e volta a ativá-lo em `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences` opcionais)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

As notificações emitem `notify_print_schedule_changed` (`print_schedule:changed`). Trabalhos atrasados há mais de `300 s` passam para `missed_schedule_window`. Os trabalhos recusam iniciar quando `print_stats.state` é `printing` ou `paused` (`printer_busy`). `POST /server/print_schedule/set` devolve `404` quando `file_manager` está disponível e `filename` está em falta. Um `cancel` recebido durante um arranque em curso espera que este termine e comunica `started` ou `failed` sem parar a impressão. Quando um trabalho que já iniciou o pré-aquecimento é cancelado, substituído ou fica atrasado (`missed_schedule_window`), `print_schedule` envia `M140 S0` e `M141 S0` para quaisquer aquecedores de pré-aquecimento ativos antes de repor `idle_timeout`, mas apenas quando não há impressão ativa (`print_stats.state` não é `printing`, `paused` nem `unknown`). Antes de iniciar, `extruder_map` aplica-se através de `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` e `preferences` através de `SET_PRINT_PREFERENCES` (só são aceites chaves conhecidas: `filament_entangle_sen` aceita `low`, `medium` ou `high`; `end_unload_filament` aceita um booleano ou `0`/`1` e aplica-se às quatro cabeças de ferramenta; chaves de alternância como `bed_leveling` / `auto_bed_leveling` são normalizadas para `BED_LEVEL` e aceitam um booleano ou `0`/`1`).

## API de calibração {#calibration-api}

- `GET /server/calibration/summary`: devolve `smart_flow` (`current_k` de `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` ou `extruder*.pressure_advance` em direto; `lanes.e0..e3`), `input_shaper` (filtros e frequências de `snapmaker/input_shaper.json`, `input_shaper` em direto ou `configfile.settings.input_shaper`, mais `graphs_enabled` e `artifacts` descoberto), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) e `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: devolve artefactos de calibração PNG/CSV autorizados (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Ajustes Klipper opcionais no Firmware Config (predefinição `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: aumenta `[phase_stepping_calibrate] scan_max_frequency` para `750.0`.
- `adaptive_pa_coil`: adiciona `APA_COIL_RUN_ALL` que seleciona `T{ext}`, aquece `extruder{ext}` e executa o `FLOW_MEASURE_K TEMP={temp}` original.
- `RESULTAT_PHASE_STEPPING`: macro de estado apenas de leitura sempre disponível.

## Telemetria de saúde {#health-telemetry}

- `GET /server/u1_health`: devolve `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, cgroups `ext/*` e `oom_kills`), `thermal` (`cpu_c` lido diretamente de `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` do sensor opcional de temperatura do anfitrião Klipper `temperature_sensor Mainboard`, desativado por predefinição e `null` até ser ativado no Firmware Config, `cavity_c` de `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (de `u1_toolchange_stats` e `extruder_switch_recorder`) e `alerts`.
- O evento WebSocket `notify_u1_health_alert` (`u1_health:alert`) é emitido quando surge um novo código de alerta.

## API de controlo da câmara {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` e `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` e `/webcam2/api/controls`

Suporta `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), `controls` em bruto, `preset` (`"light_on"`, `"light_off"`, `"default"`) e `save_preset` (`"light_on"`, `"light_off"`). As predefinições persistem em `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` mantém `03_usb_camera.cfg` sincronizado com `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) para que `/webcam2/` permaneça registado em `/server/webcams/list`.

## Deteção de defeitos por IA independente do ecrã {#screen-independent-ai-defect-detection}

A deteção de defeitos por IA (backend `defect_detection.py` + `lmd`) permanece ativa independentemente de `[components] gui` (`snapmaker` ou `helixscreen`). Tanto `/etc/hooks/lmd.d/25-ai-detection-guard.sh` como `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` preservam as definições predefinidas de `/home/lava/printer_data/config/snapmaker/defect_detection.json` e registam um aviso se `[camera] internal` for `none`, para que a inicialização e os avisos continuem a funcionar quando `lmd` está parado.

- `GET /server/ai_detection/status` (`lmd_running` verifica `lmd.pid` com `/proc/[0-9]*/comm` como alternativa)
- `POST /server/ai_detection/config` (subconjunto de `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` ou `"bed"`, verificação da mesa recusada durante impressão ou pausa)

O Firmware Config disponibiliza opções geral, spaghetti, objeto estranho na placa de impressão e aglomerados no bico em **Deteção de defeitos por IA** através de `/usr/local/share/firmware-config/bin/ai-detection-ctl` (encaminhando `Authorization` / `X-Api-Key` quando `force_logins: true` está ativo), sem reiniciar o Klipper.

## Verificação prévia independente, reimpressão rápida, modo noturno e controlos em execução {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Os binários de firmware de código fechado como `fluid-u1` não são incluídos porque não têm uma versão de código-fonte compatível com GPL-3.0. As capacidades equivalentes são implementadas de forma independente na camada modular com reversão segura:

- `GET /server/print_preflight?filename=<gcode>`: compara metadados do slicer (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) com `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) e `extruder*.nozzle_diameter` por ferramenta, ignorando posições com `filament_weight <= 0` (`status: "unused"`), e devolve `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: devolve o último trabalho de Moonraker `history` (recorrendo a `print_stats.filename` como alternativa) juntamente com o resultado da respetiva verificação prévia em direto.
- `POST /server/print_preflight/reprint`: aceita `filename`, `force` (predefinição `false`) e `run_bed_check` (predefinição `false`) opcionais. Devolve `409` durante `printing`/`paused` ou quando a verificação prévia falha com `force=false`; executa opcionalmente `DEFECT_DETECTION_DETECT_BED` antes de `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` e `CHAMBER_SOAK_CANCEL` com objeto de estado Klipper `u1_chamber_soak` (chama `SET_PURIFIER_MODE` com `DESIRE_TEMP`, utilizando `MODE=2` durante o aquecimento, `MODE=3` durante a manutenção e `MODE=0` em caso de cancelamento ou tempo limite).
- Objeto de estado Klipper `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) alinhado com o `SET_PAUSE_AT_LAYER` original.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` com objeto de estado Klipper `u1_quiet_mode` (limites em execução sem reiniciar o Klipper, repostos ao desativar). Os limites de movimento têm de ser finitos e estar dentro dos limites originais (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` e `POST /server/night_mode/toggle`: modo silencioso/noturno agendado e persistente (intervalo `HH:MM` durante a noite ou no mesmo dia), guardado em `/oem/printer_data/config/extended/night_mode.json` com redução opcional da retroiluminação do ecrã tátil (`/sys/class/backlight/backlight/brightness`, `bl_power=1` quando `backlight_pct=0`), `manual_override` que é limpo automaticamente no próximo limite do agendamento e evento WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` aceita dois booleanos opcionais: `enable` liga ou desliga o modo noturno como substituição manual (sem este, o estado atual é invertido), e `clear_override: true` remove a substituição, regressa ao agendamento e ignora `enable`. Os limites de movimento rejeitam valores não finitos ou fora dos limites (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: devolve `{"view_only":true|false}` suportado por `/run/remote-screen-view-only` e `[web] remote_screen_view_only`. Quando `true`, `POST /screen/touch` devolve `403` enquanto `/screen/snapshot` e `/screen/stream` permanecem ativos.
- Objeto de estado Klipper `u1_toolchange_stats` que combina tempos de troca por ferramenta (`last_duration_s`, `avg_duration_s`, `max_duration_s`) e exceções de estacionamento com `extruder_switch_recorder`. As durações medem cada troca bem-sucedida desde `toolhead.set_grab_complete(False)` (após terminarem os movimentos em fila e qualquer posicionamento inicial da troca, enquanto `activating_move` está definido) até `extruder:activate_extruder` confirmar a recolha, atribuindo a amostra à ferramenta recolhida. Inclui estacionamento, recolha, verificações de sensores e espera pela ventoinha; exclui impressão, aquecimento, purga/limpeza após a troca, tentativas falhadas e `ACTIVATE_EXTRUDER`; as amostras são repostas ao reiniciar o Klipper.

## Avanço inteligente na mudança de ferramenta {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` avança filamento na ferramenta montada, na calha de purga. Chame-o após a mudança de ferramenta durante uma impressão. As impressões que omitem o comando utilizam a sequência de mudança existente.

| Parâmetro | Significado |
| --- | --- |
| `TOOL` | Índice lógico obrigatório da ferramenta. O mapa de extrusoras da impressão tem de o resolver para a ferramenta montada. |
| `PREV` | Índice lógico da ferramenta anterior. Utilize `-1` se desconhecido. Os tempos de estacionamento são registados por ferramenta física mapeada. |
| `FIRST` | Defina como `1` para ignorar o avanço adicional quando a ferramenta já tiver recebido filamento para a primeira utilização. |
| `RESTORE` | Milímetros de retração na mudança de ferramenta a repor na calha. Defina apenas para retrações que o slicer omitirá na próxima reposição. |
| `MIN`, `MAX` | Comprimentos de extrusão em milímetros. O avanço aumenta linearmente de `MIN` em `SKIP` até `MAX` em `IDLE`. |
| `IDLE`, `SKIP` | Limiares de tempo de estacionamento em segundos. Um estacionamento conhecido inferior a `SKIP` ignora o avanço adicional. Requer `0 <= SKIP < IDLE` e `0 <= MIN <= MAX`. |
| `SPEED` | Velocidade de alimentação da extrusão em mm/min, sujeita aos limites de extrusão originais e à sobreposição de velocidade ativa. |
| `TEMP` | Temperatura do bico ativo em °C. Defina como `0` para utilizar a temperatura atual sem esperar. O bico tem de estar suficientemente quente para extrudir. |

Um tempo de estacionamento desconhecido ou uma pausa desde que a ferramenta estacionou utiliza `MAX`. Quando ambos os índices correspondem à mesma ferramenta física, aplica-se apenas `RESTORE`. O comando utiliza o percurso original de corte, limpeza e saída da calha.

Para uma predefinição OrcaSlicer U1 com espera pela temperatura antes de recolher a nova ferramenta, adicione o comando após a seleção da ferramenta e a chamada `SM_PRINT_PREEXTRUDE_FILAMENT` existente para a primeira utilização. Mantenha os movimentos de afastamento da cabeça e os comandos de aquecimento da predefinição. Utilize um perfil configurado para purgar na calha e defina `RESTORE` de acordo com o respetivo comportamento de retração. Este exemplo deixa a reposição da retração a cargo do slicer.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
