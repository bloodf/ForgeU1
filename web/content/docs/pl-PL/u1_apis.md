---
title: "API i kontrakty ForgeU1"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Rozszerzone API i kontrakty U1 {#u1-extended-apis-and-contracts}

ForgeU1 udostępnia zgodne wstecznie kontrakty HTTP, WebSocket, stanu Klippera i G-code dla [`u1control`](plugins.md) oraz innych klientów Moonrakera. Wszystkie pliki etapu 7 mieszczą się w ścieżkach `04-modular-updates` i są dostarczane w `U1_layer_<profile>_<version>.tar.gz`. Na drukarkach z `f374c821` lub nowszą wersją nie trzeba ponownie wgrywać bazowego `.bin`.

## Uzgadnianie dostępnych funkcji {#capabilities-handshake}

`GET /firmware-config/api/capabilities` zwraca wersjonowane metadane wykrywania funkcji w jednym żądaniu:

- `api_version`: `1`
- `"brand": "ForgeU1"` identyfikuje oprogramowanie układowe.
- `"fork": "bloodf"` i `"codename": "bloodf"` zachowują dotychczasową postać dla zgodności z `u1control`.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` lub `"force_logins"`
- `screen_gui`: `"snapmaker"` lub `"helixscreen"`
- `remote_screen_view_only`: wartość logiczna odpowiadająca `[web] remote_screen_view_only`
- `block_while_printing_complete`: `true`
- `features`: lista identyfikatorów aktywnych funkcji
- `endpoints`: mapa ścieżek Moonrakera
- `spoollink_status` i `spoollink_assign` są wymienione w `features` i `endpoints` tylko po ustawieniu `[spoolman] host` w `extended2.cfg`
- `cameras`: tablica opisująca `/webcam/` (`internal`) i `/webcam2/` (`usb`, gdy `[camera] usb: paxx12`)

## Uwierzytelnianie {#authentication}

Wewnętrzne kontrole uwierzytelniania nginx (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`) sprawdzają dostęp przez `proxy_method GET` względem `http://apiserver/server/info`. Pobierają `?token=` z `$request_uri`, ponieważ `$args` jest puste w podżądaniach `auth_request`, i przekazują:

- `Authorization` (nagłówek ma pierwszeństwo przed ciasteczkiem `moonraker_token`)
- `X-Api-Key`
- jednorazowe tokeny w parametrze zapytania `?token=`

Żądania anonimowe otrzymują `401`, gdy `force_logins: true` jest włączone. `[authorization]` w `authorization.cfg` ustawia `enable_api_key: true`. Gdy Moonraker jest niedostępny (`502`/`504`), `/firmware-config/api/` pozostaje dostępne (`200`) dla zaufanych klientów LAN i VPN (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`), jeśli uwierzytelnianie WWW jest wyłączone (brakuje `/oem/printer_data/config/extended/moonraker/authorization.cfg`). Gdy uwierzytelnianie WWW jest włączone lub adres klienta jest poza tymi zakresami, zwraca `401`.

## Metadane ochrony wydruku {#print-protection-metadata}

Wszystkie ustawienia i operacje Konfiguracji oprogramowania układowego, które restartują `S60klipper` lub `S61moonraker` albo wykonują `reboot`, ustawiają `block_while_printing: true`. `GET /firmware-config/api/settings` zawsze zwraca wartość logiczną `block_while_printing` dla każdego ustawienia i każdej opcji.

## Stan oczyszczacza i SpoolLink {#purifier-and-spoollink-status}

- Stan `purifier` w Klipperze zawiera dodatkowo `exhaust_manual_lock` (bool), `exhaust_manual_override` (bool) i `exhaust_min_speed` (float).
- `GET /server/spoollink/status` w Moonrakerze zwraca `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` lub `"native"`) oraz `assign_supported`.
- `POST /server/spoollink/assign` w Moonrakerze (`channel` `0`–`3`, `spool_id`, opcjonalnie `card_uid`) przypisuje szpulę bez G-code. `spool_id: 0` usuwa przypisanie. Zobacz [Punkt końcowy przypisywania](spoolman.md#assign-endpoint).
- Obie ścieżki SpoolLink zwracają `404`, gdy `[spoolman] host` nie jest ustawione, ponieważ składnik nie jest załadowany.

## API RFID {#rfid-api}

`rfid_api` udostępnia webhooki Klippera `filament_tag_writer` (`filament_tag_writer/peek`, `write`, `cancel`, `status`) i zwraca zdekodowane dane NTAG213 przy podglądzie tylko do odczytu:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, opcjonalne pola OpenSpool i `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (zawiera `channels` z `filament_detect` i `print_task_config`)

Odpowiedzi zwracają ustrukturyzowany JSON z `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` i `message`.

## Trwały harmonogram wydruków {#persistent-print-scheduler}

`print_schedule` atomowo zapisuje aktywne zadanie w `/oem/printer_data/config/extended/print_schedule.json` i ponownie je uzbraja przy `server:klippy_ready`:

- `POST /server/print_schedule/set` (`filename`, `start_at`, opcjonalnie `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Powiadomienia emitują `notify_print_schedule_changed` (`print_schedule:changed`). Zadania opóźnione o więcej niż `300 s` przechodzą w stan `missed_schedule_window`. Zadanie odmawia rozpoczęcia, gdy `print_stats.state` ma wartość `printing` lub `paused` (`printer_busy`). `POST /server/print_schedule/set` zwraca `404`, gdy `file_manager` jest dostępne, ale brakuje `filename`. Żądanie `cancel` odebrane podczas uruchamiania czeka na jego zakończenie i zgłasza `started` lub `failed`, bez zatrzymywania wydruku. Gdy zadanie rozpoczęło już wstępne nagrzewanie i zostanie anulowane, zastąpione lub przekroczy termin (`missed_schedule_window`), `print_schedule` wysyła `M140 S0` i `M141 S0` dla wszystkich aktywnych grzałek przed przywróceniem `idle_timeout`. Robi to tylko wtedy, gdy nie trwa wydruk (`print_stats.state` nie ma wartości `printing`, `paused` ani `unknown`). Przed startem `extruder_map` jest stosowane przez `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>`, a `preferences` przez `SET_PRINT_PREFERENCES`. Akceptowane są tylko znane klucze: `filament_entangle_sen` przyjmuje `low`, `medium` lub `high`, `end_unload_filament` przyjmuje wartość logiczną lub `0`/`1` i dotyczy wszystkich czterech głowic, a klucze przełączników takie jak `bed_leveling` / `auto_bed_leveling` są normalizowane do `BED_LEVEL` i przyjmują wartość logiczną lub `0`/`1`.

## API kalibracji {#calibration-api}

- `GET /server/calibration/summary`: zwraca `smart_flow` (`current_k` z `flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` lub bieżącego `extruder*.pressure_advance`, oraz `lanes.e0..e3`), `input_shaper` (filtry i częstotliwości z `snapmaker/input_shaper.json`, bieżącego `input_shaper` lub `configfile.settings.input_shaper`, dodatkowo `graphs_enabled` i wykryte `artifacts`), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) oraz `wave7_flows`.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: zwraca dozwolone pliki kalibracji PNG i CSV (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Opcjonalne dostosowania Klippera w Konfiguracji oprogramowania układowego (domyślnie `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: podnosi `[phase_stepping_calibrate] scan_max_frequency` do `750.0`.
- `adaptive_pa_coil`: dodaje `APA_COIL_RUN_ALL`, które wybiera `T{ext}`, nagrzewa `extruder{ext}` i uruchamia fabryczne `FLOW_MEASURE_K TEMP={temp}`.
- `RESULTAT_PHASE_STEPPING`: zawsze dostępne makro stanu tylko do odczytu.

## Dane o stanie drukarki {#health-telemetry}

- `GET /server/u1_health`: zwraca `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, swap, cgroup `ext/*` i `oom_kills`), `thermal` (`cpu_c` odczytywane bezpośrednio z `/sys/class/thermal/thermal_zone0/temp`, `mainboard_c` z opcjonalnego czujnika temperatury hosta `temperature_sensor Mainboard` w Klipperze, domyślnie wyłączonego i zwracającego `null` do czasu włączenia w Konfiguracji oprogramowania układowego, `cavity_c` z `temperature_sensor cavity`, `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (z `u1_toolchange_stats` i `extruder_switch_recorder`) oraz `alerts`.
- Zdarzenie WebSocket `notify_u1_health_alert` (`u1_health:alert`) jest emitowane po pojawieniu się nowego kodu alertu.

## API sterowania kamerą {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` i `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` i `/webcam2/api/controls`

Obsługuje `exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), nieprzetworzone `controls`, `preset` (`"light_on"`, `"light_off"`, `"default"`) oraz `save_preset` (`"light_on"`, `"light_off"`). Zestawy ustawień są zapisywane w `/oem/printer_data/config/extended/camera/`.

`/etc/hooks/moonraker.d/15-usb-camera.sh` synchronizuje `03_usb_camera.cfg` z `[camera] usb` i `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), dzięki czemu `/webcam2/` pozostaje zarejestrowane w `/server/webcams/list`.

## Wykrywanie wad przez AI niezależne od ekranu {#screen-independent-ai-defect-detection}

Wykrywanie wad przez AI (`defect_detection.py` i zaplecze `lmd`) pozostaje aktywne niezależnie od `[components] gui` (`snapmaker` lub `helixscreen`). Zarówno `/etc/hooks/lmd.d/25-ai-detection-guard.sh`, jak i `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` zachowują domyślne ustawienia `/home/lava/printer_data/config/snapmaker/defect_detection.json` i zapisują ostrzeżenie, jeśli `[camera] internal` ma wartość `none`. Dzięki temu inicjalizacja i ostrzeżenia działają nadal po zatrzymaniu `lmd`.

- `GET /server/ai_detection/status` (`lmd_running` sprawdza `lmd.pid` i awaryjnie używa `/proc/[0-9]*/comm`)
- `POST /server/ai_detection/config` (podzbiór `main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*`)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` lub `"bed"`, sprawdzanie stołu jest odrzucane podczas druku lub pauzy)

W sekcji **Wykrywanie wad przez AI** Konfiguracja oprogramowania układowego udostępnia przełącznik główny i przełączniki wykrywania splątanego filamentu, obcych przedmiotów na stole i filamentu nagromadzonego wokół dyszy. Działają przez `/usr/local/share/firmware-config/bin/ai-detection-ctl` (przekazuje `Authorization` / `X-Api-Key`, gdy `force_logins: true` jest aktywne) bez restartowania Klippera.

## Niezależna implementacja kontroli przed drukiem, szybkiego ponownego wydruku, trybu nocnego i sterowania w trakcie pracy {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

Projekt nie dołącza zamkniętych plików binarnych oprogramowania układowego, takich jak `fluid-u1`, ponieważ ich źródeł nie wydano na licencji zgodnej z GPL-3.0. Równoważne funkcje opracowano niezależnie w warstwie modułowej obsługującej wycofanie.

- `GET /server/print_preflight?filename=<gcode>`: porównuje metadane slicera (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`) z `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) i `extruder*.nozzle_diameter` każdej głowicy, pomijając gniazda z `filament_weight <= 0` (`status: "unused"`), i zwraca `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`).
- `GET /server/print_preflight/last_job`: zwraca ostatnie zadanie z `history` Moonrakera (awaryjnie z `print_stats.filename`) razem z bieżącym wynikiem kontroli przed drukiem.
- `POST /server/print_preflight/reprint`: przyjmuje opcjonalne `filename`, `force` (domyślnie `false`) i `run_bed_check` (domyślnie `false`). Zwraca `409` w czasie `printing`/`paused` lub gdy kontrola przed drukiem kończy się błędem `force=false`. Opcjonalnie uruchamia `DEFECT_DETECTION_DETECT_BED` przed `start_print`.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` i `CHAMBER_SOAK_CANCEL` z obiektem stanu Klippera `u1_chamber_soak` (wywołuje `SET_PURIFIER_MODE` z `DESIRE_TEMP`, używając `MODE=2` podczas nagrzewania, `MODE=3` podczas utrzymywania temperatury i `MODE=0` przy anulowaniu lub przekroczeniu limitu czasu).
- Obiekt stanu Klippera `u1_pause_at_layer` (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`) zgodny z fabrycznym `SET_PAUSE_AT_LAYER`.
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]` z obiektem stanu Klippera `u1_quiet_mode` pozwala ograniczać parametry w trakcie pracy, bez ponownego uruchamiania Klippera. Po wyłączeniu przywraca poprzednie wartości. Ograniczenia ruchu muszą być skończone i mieścić się w fabrycznych granicach (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` i `POST /server/night_mode/toggle`: zapisują w `/oem/printer_data/config/extended/night_mode.json` trwały harmonogram trybu cichego lub nocnego (przedział `HH:MM` w obrębie dnia lub przez północ). Obsługują opcjonalne przyciemnienie podświetlenia ekranu dotykowego (`/sys/class/backlight/backlight/brightness`, `bl_power=1`, gdy `backlight_pct=0`), `manual_override` automatycznie wygasające przy następnym przejściu harmonogramu i zdarzenie WebSocket `notify_night_mode_changed` (`night_mode:changed`). `toggle` przyjmuje dwie opcjonalne wartości logiczne: `enable` ręcznie włącza lub wyłącza tryb nocny (w razie pominięcia przełącza bieżący stan), natomiast `clear_override: true` usuwa nadpisanie, powraca do harmonogramu i ignoruje `enable`. Ograniczenia ruchu odrzucają wartości nieskończone i spoza zakresu (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: zwraca `{"view_only":true|false}` na podstawie `/run/remote-screen-view-only` i `[web] remote_screen_view_only`. Gdy `true`, `POST /screen/touch` zwraca `403`, a `/screen/snapshot` i `/screen/stream` pozostają aktywne.
- Obiekt stanu Klippera `u1_toolchange_stats` łączy czasy zmiany poszczególnych głowic (`last_duration_s`, `avg_duration_s`, `max_duration_s`) i wyjątki parkowania z `extruder_switch_recorder`. Czas każdej udanej zmiany jest mierzony od `toolhead.set_grab_complete(False)` (po zakończeniu ruchów z kolejki i ewentualnego bazowania przy zmianie, gdy ustawione jest `activating_move`) do potwierdzenia pobrania przez `extruder:activate_extruder`. Próbka jest przypisywana pobranej głowicy. Obejmuje parkowanie, pobieranie, sprawdzanie czujników i oczekiwanie na wentylator. Pomiar pomija drukowanie, nagrzewanie, przepłukiwanie i wycieranie po zmianie, nieudane próby oraz `ACTIVATE_EXTRUDER`. Ponowne uruchomienie Klippera zeruje próbki.

## Inteligentne przygotowanie dyszy przy zmianie głowicy {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` przygotowuje dyszę zamontowanej głowicy w zsypie na odpady. Wywołaj polecenie po zmianie głowicy podczas druku. Wydruki bez tego polecenia korzystają z dotychczasowej sekwencji zmiany głowicy.

| Parametr | Znaczenie |
| --- | --- |
| `TOOL` | Wymagany logiczny indeks głowicy. Mapa ekstruderów wydruku musi przypisywać go do zamontowanej głowicy. |
| `PREV` | Poprzedni logiczny indeks głowicy. Jeśli jest nieznany, użyj `-1`. Czas parkowania jest mierzony osobno dla każdej przypisanej fizycznej głowicy. |
| `FIRST` | Ustaw `1`, aby pominąć dodatkowe przygotowanie dyszy, jeśli wykonano je już przed pierwszym użyciem głowicy. |
| `RESTORE` | Długość retrakcji przy zmianie głowicy, którą należy cofnąć w zsypie, w milimetrach. Ustaw tylko tę część retrakcji, której slicer nie cofnie przy następnym wysunięciu filamentu. |
| `MIN`, `MAX` | Długości ekstruzji w milimetrach. Ilość filamentu do przygotowania dyszy rośnie liniowo od `MIN` przy `SKIP` do `MAX` przy `IDLE`. |
| `IDLE`, `SKIP` | Progi czasu parkowania w sekundach. Jeśli zmierzony czas jest krótszy niż `SKIP`, dodatkowe przygotowanie dyszy zostaje pominięte. Wymaga `0 <= SKIP < IDLE` i `0 <= MIN <= MAX`. |
| `SPEED` | Prędkość podawania filamentu w mm/min. Obowiązują fabryczne ograniczenia ekstruzji i bieżący mnożnik prędkości posuwu. |
| `TEMP` | Temperatura aktywnej dyszy w °C. Ustaw `0`, aby użyć bieżącej temperatury bez oczekiwania. Dysza musi być dostatecznie nagrzana do ekstruzji. |

Gdy czas parkowania jest nieznany lub od zaparkowania głowicy wystąpiła pauza, polecenie używa `MAX`. Jeśli oba indeksy wskazują tę samą fizyczną głowicę, stosowane jest tylko `RESTORE`. Polecenie używa fabrycznej sekwencji odcięcia filamentu, wycierania i wyjazdu ze zsypu.

Jeśli profil U1 w OrcaSlicer czeka na temperaturę przed pobraniem nowej głowicy, dodaj polecenie po wyborze głowicy i istniejącym wywołaniu `SM_PRINT_PREEXTRUDE_FILAMENT` przed pierwszym użyciem. Zachowaj ruchy zapewniające prześwit głowicy i polecenia grzałek z profilu. Użyj profilu skonfigurowanego do przepłukiwania w zsypie i ustaw `RESTORE` zgodnie z jego retrakcją. W tym przykładzie cofanie retrakcji wykonuje slicer.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
