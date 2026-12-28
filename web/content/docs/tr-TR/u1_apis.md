---
title: "ForgeU1 API'leri ve sözleşmeleri"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# U1 genişletilmiş API'leri ve sözleşmeleri {#u1-extended-apis-and-contracts}

ForgeU1, [`u1control`](plugins.md) ve diğer Moonraker istemcileri için geriye dönük uyumlu HTTP, WebSocket, Klipper durum ve G-code sözleşmeleri sağlar. Tüm 7. dalga dosyaları `04-modular-updates` yollarında yer alır ve `f374c821` veya daha yeni sürümleri çalıştıran yazıcılarda temel `.bin` yeniden yüklenmeden `U1_layer_<profile>_<version>.tar.gz` içinde dağıtılır.

## Özellik keşfi {#capabilities-handshake}

`GET /firmware-config/api/capabilities` tek bir istekte sürümlendirilmiş keşif üst verilerini döndürür:

- `api_version`: `1`
- `"brand": "ForgeU1"`, aygıt yazılımını tanımlar.
- `"fork": "bloodf"` ve `"codename": "bloodf"`, `u1control` ile uyumluluk için değişmez.
- `version`, `base_version`, `active_layer`, `profile`, `source_url`
- `auth_mode`: `"none"` veya `"force_logins"`
- `screen_gui`: `"snapmaker"` veya `"helixscreen"`
- `remote_screen_view_only`: `[web] remote_screen_view_only` ile eşleşen mantıksal değer
- `block_while_printing_complete`: `true`
- `features`: Etkin özellik tanımlayıcılarının listesi
- `endpoints`: Moonraker uç nokta yollarının eşlemesi
- `spoollink_status` ve `spoollink_assign`, yalnızca `extended2.cfg` içinde `[spoolman] host` ayarlıysa `features` ve `endpoints` içinde listelenir
- `cameras`: `/webcam/` (`internal`) ve `/webcam2/` (`[camera] usb: paxx12` olduğunda `usb`) tanımlarını içeren dizi

## Kimlik doğrulama {#authentication}

Nginx'in dahili kimlik doğrulama denetimleri (`/firmware-config/auth_check`, `/auth_check`, `/webcam_auth_check`), `proxy_method GET` kullanarak `http://apiserver/server/info` üzerinden doğrulama yapar. `auth_request` alt isteklerinde `$args` boş olduğu için `?token=` değeri `$request_uri` içinden çıkarılır. Şunlar iletilir:

- `Authorization` (başlık, `moonraker_token` çerezine göre önceliklidir)
- `X-Api-Key`
- Sorgudaki tek kullanımlık `?token=` belirteçleri

`force_logins: true` etkinleştirildiğinde anonim istekler `401` döndürür. `authorization.cfg` içindeki `[authorization]`, `enable_api_key: true` değerini ayarlar. Moonraker'a ulaşılamadığında (`502`/`504`), Web Kimlik Doğrulaması kapalıysa (`/oem/printer_data/config/extended/moonraker/authorization.cfg` yoksa) güvenilen LAN/VPN istemcileri (`10.0.0.0/8`, `127.0.0.0/8`, `169.254.0.0/16`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`, `fe80::/10`, `::1`) `/firmware-config/api/` uç noktasına erişebilir (`200`). Web Kimlik Doğrulaması açık olduğunda veya istemcinin adresi bu aralıkların dışındaysa uç nokta `401` döndürür.

## Baskı koruması üst verileri {#print-protection-metadata}

`S60klipper` veya `S61moonraker` bileşenini yeniden başlatan ya da `reboot` çalıştıran tüm Aygıt Yazılımı Yapılandırması ayarları ve işlemleri `block_while_printing: true` değerini ayarlar. `GET /firmware-config/api/settings`, her ayar ve seçenek için `block_while_printing` mantıksal değerini içerir.

## Arıtıcı ve SpoolLink durumu {#purifier-and-spoollink-status}

- Klipper `purifier` durumuna `exhaust_manual_lock` (mantıksal), `exhaust_manual_override` (mantıksal) ve `exhaust_min_speed` (kayan noktalı sayı) eklenir.
- Moonraker `GET /server/spoollink/status`, `enabled`, `spoolman_connected`, `mirror_location`, `printer_name`, `tag_store` (`"card_uids"` veya `"native"`) ve `assign_supported` değerlerini döndürür.
- Moonraker `POST /server/spoollink/assign` (`channel` `0`-`3`, `spool_id`, isteğe bağlı `card_uid`), G-code kullanmadan makara atar. `spool_id: 0` atamayı temizler. Bkz. [Atama uç noktası](spoolman.md#assign-endpoint).
- `[spoolman] host` ayarlanmamışsa bileşen yüklenmez ve iki SpoolLink uç noktası da `404` döndürür.

## RFID API'si {#rfid-api}

`rfid_api`, Klipper'ın `filament_tag_writer` web kancalarını (`filament_tag_writer/peek`, `write`, `cancel`, `status`) sarmalar ve salt okunur incelemelerde çözümlenen NTAG213 yük verisini bildirir:

- `POST /server/rfid/peek` (`channel`)
- `POST /server/rfid/write` (`channel`, `uid`, `type`, `color_hex`, isteğe bağlı OpenSpool alanları ve `overwrite`)
- `POST /server/rfid/cancel`
- `GET /server/rfid/status` (`filament_detect` ve `print_task_config` kaynaklı `channels` değerini içerir)

Yanıtlar `writer_enabled`, `channel`, `state`, `uid`, `chip`, `writable`, `free_bytes`, `current_openspool`, `progress`, `total`, `error_code` ve `message` alanlarını yapılandırılmış JSON olarak döndürür.

## Kalıcı baskı zamanlayıcısı {#persistent-print-scheduler}

`print_schedule`, etkin işi atomik olarak `/oem/printer_data/config/extended/print_schedule.json` konumuna kaydeder ve `server:klippy_ready` sırasında zamanlayıcıyı yeniden kurar:

- `POST /server/print_schedule/set` (`filename`, `start_at`, isteğe bağlı `preheat_lead_s`, `preheat_bed_temp`, `preheat_chamber_temp`, `extruder_map`, `preferences`)
- `GET /server/print_schedule/status`
- `POST /server/print_schedule/cancel`

Bildirimler `notify_print_schedule_changed` (`print_schedule:changed`) olayını yayımlar. Planlanan saatin üzerinden `300 s` süreden fazla geçen işler `missed_schedule_window` durumuna geçer. `print_stats.state` değeri `printing` veya `paused` olduğunda işler başlamaz (`printer_busy`). `file_manager` kullanılabilirken `filename` eksikse `POST /server/print_schedule/set`, `404` döndürür. Başlatma işlemi sürerken gelen `cancel`, işlemin bitmesini bekler ve baskıyı durdurmadan `started` veya `failed` bildirir. Ön ısıtması başlamış bir iş iptal edildiğinde, değiştirildiğinde veya süresi geçtiğinde (`missed_schedule_window`), `print_schedule`, `idle_timeout` değerini geri yüklemeden önce etkin ön ısıtma ısıtıcıları için `M140 S0` ve `M141 S0` gönderir. Bunu yalnızca etkin baskı yokken yapar (`print_stats.state` değeri `printing`, `paused` veya `unknown` değildir). Başlatmadan önce `extruder_map`, `SET_PRINT_EXTRUDER_MAP CONFIG_EXTRUDER=<i> MAP_EXTRUDER=<v>` üzerinden ve `preferences`, `SET_PRINT_PREFERENCES` üzerinden uygulanır. Yalnızca bilinen anahtarlar kabul edilir: `filament_entangle_sen`, `low`, `medium` veya `high` alır. `end_unload_filament`, mantıksal değer veya `0`/`1` alır ve dört baskı kafasına da uygulanır. `bed_leveling` / `auto_bed_leveling` gibi açma kapama anahtarları `BED_LEVEL` biçimine dönüştürülür ve mantıksal değer veya `0`/`1` alır.

## Kalibrasyon API'si {#calibration-api}

- `GET /server/calibration/summary`: `smart_flow` (`flow_calibrator.current_k`, `snapmaker/flow_calibrator.json` veya canlı `extruder*.pressure_advance` kaynağından `current_k` ve `lanes.e0..e3`), `input_shaper` (`snapmaker/input_shaper.json`, canlı `input_shaper` veya `configfile.settings.input_shaper` kaynaklı filtreler ve frekanslar, ayrıca `graphs_enabled` ve keşfedilen `artifacts`), `phase_stepping` (`state`, `error`, `auto_enable`, `calibration_valid`, `unlocked_enabled`, `result_macro`) ve `wave7_flows` döndürür.
- `GET /server/calibration/artifact?name=<file>[&format=base64|text]`: İzin listesindeki PNG/CSV kalibrasyon çıktılarını döndürür (`calibration_data_*`, `resonances_*`, `shaper_type_*`, `shaper_calibrate_*`).

Aygıt Yazılımı Yapılandırması'nda isteğe bağlı Klipper ince ayarları (varsayılan `disabled`, `block_while_printing: true`):

- `phase_stepping_unlocked`: `[phase_stepping_calibrate] scan_max_frequency` değerini `750.0` değerine yükseltir.
- `adaptive_pa_coil`: `T{ext}` seçen, `extruder{ext}` ısıtan ve stok `FLOW_MEASURE_K TEMP={temp}` çalıştıran `APA_COIL_RUN_ALL` öğesini ekler.
- `RESULTAT_PHASE_STEPPING`: Her zaman kullanılabilen, salt okunur durum makrosu.

## Sistem sağlığı telemetrisi {#health-telemetry}

- `GET /server/u1_health`: `emmc` (`pre_eol`, `pre_eol_label`, `life_time_a`, `life_time_b`, `life_time_a_pct`, `life_time_b_pct`), `memory` (RAM, takas alanı, `ext/*` cgroup'ları ve `oom_kills`), `thermal` (doğrudan `/sys/class/thermal/thermal_zone0/temp` üzerinden okunan `cpu_c`, varsayılan olarak kapalı ve Aygıt Yazılımı Yapılandırması'nda etkinleştirilene kadar `null` olan isteğe bağlı Klipper `temperature_sensor Mainboard` ana bilgisayar sıcaklık sensöründen `mainboard_c`, `temperature_sensor cavity` kaynağından `cavity_c` ve `tmc2240`), `modular_layer` (`active`, `previous`, `pending_confirmation`, `rolled_back`, `base_version`, `profile`), `toolchanger` (`u1_toolchange_stats` ve `extruder_switch_recorder` kaynaklı) ve `alerts` döndürür.
- Yeni bir uyarı kodu belirdiğinde `notify_u1_health_alert` (`u1_health:alert`) WebSocket olayı yayımlanır.

## Kamera denetimleri API'si {#camera-controls-api}

- `GET /server/camera_controls`
- `GET`/`POST /server/camera_controls/internal` ve `/webcam/api/controls`
- `GET`/`POST /server/camera_controls/usb` ve `/webcam2/api/controls`

`exposure`, `gain`, `brightness`, `contrast`, `white_balance`, `flip` (`horizontal`, `vertical`), ham `controls`, `preset` (`"light_on"`, `"light_off"`, `"default"`) ve `save_preset` (`"light_on"`, `"light_off"`) desteklenir. Ön ayarlar `/oem/printer_data/config/extended/camera/` altında kalıcı olarak saklanır.

`/etc/hooks/moonraker.d/15-usb-camera.sh`, `03_usb_camera.cfg` değerini `[camera] usb` ve `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) ile eşitler. Böylece `/webcam2/`, `/server/webcams/list` içinde kayıtlı kalır.

## Ekrandan bağımsız yapay zekâyla kusur algılama {#screen-independent-ai-defect-detection}

Yapay zekâyla kusur algılama (`defect_detection.py` + `lmd` arka ucu), `[components] gui` (`snapmaker` veya `helixscreen`) ne olursa olsun etkin kalır. `/etc/hooks/lmd.d/25-ai-detection-guard.sh` ve `/etc/hooks/moonraker.d/25-ai-detection-guard.sh`, varsayılan `/home/lava/printer_data/config/snapmaker/defect_detection.json` ayarlarını korur ve `[camera] internal` değeri `none` ise günlüğe uyarı yazar. Böylece `lmd` durdurulsa bile ilk kurulum ve uyarılar çalışır.

- `GET /server/ai_detection/status` (`lmd_running`, `lmd.pid` değerini denetler ve gerekirse `/proc/[0-9]*/comm` kullanır)
- `POST /server/ai_detection/config` (`main_enable`, `sensitivity`, `clean_bed_*`, `noodle_*`, `wraphead_*` alt kümesi)
- `POST /server/ai_detection/trigger` (`type`: `"noodle"` veya `"bed"`. Baskı devam ederken veya duraklatıldığında tabla kontrolü reddedilir)

Aygıt Yazılımı Yapılandırması, **Yapay zekâyla kusur algılama** altında genel etkinleştirme, spagetti, tablada yabancı cisim ve nozül topaklanması ayarlarını `/usr/local/share/firmware-config/bin/ai-detection-ctl` üzerinden sunar. `force_logins: true` etkinken `Authorization` / `X-Api-Key` iletilir. Klipper'ın yeniden başlatılması gerekmez.

## Bağımsız geliştirilen baskı ön kontrolleri, hızlı yeniden baskı, gece modu ve çalışma zamanı denetimleri {#clean-room-pre-print-preflight-quick-reprint-night-mode-and-runtime-controls}

`fluid-u1` gibi kapalı kaynak aygıt yazılımı ikilileri, GPL-3.0 uyumlu kaynak kodları yayımlanmadığı için pakete dahil edilmez. Eşdeğer işlevler, önceki sürüme güvenle dönülebilen modüler katman içinde bağımsız olarak geliştirilmiştir:

- `GET /server/print_preflight?filename=<gcode>`: Dilimleyici üst verilerini (`filament_type`, `filament_colour`, `filament_weight`, `nozzle_diameter_list` / `nozzle_diameter`), `print_task_config` (`filament_exist`, `filament_type`, `filament_color_rgba`, `extruder_map_table`) ve takım başına `extruder*.nozzle_diameter` ile karşılaştırır. `filament_weight <= 0` (`status: "unused"`) bulunan yuvaları atlar ve `clean_bed_check` (`ai_master_enabled`, `enabled`, `trigger_endpoint`) döndürür.
- `GET /server/print_preflight/last_job`: Moonraker `history` kaynağındaki son işi (gerekirse `print_stats.filename` kaynağından) güncel ön kontrol sonucuyla birlikte döndürür.
- `POST /server/print_preflight/reprint`: İsteğe bağlı `filename`, `force` (varsayılan `false`) ve `run_bed_check` (varsayılan `false`) değerlerini kabul eder. `printing`/`paused` sırasında veya ön kontrol `force=false` ile başarısız olursa `409` döndürür. İsteğe bağlı olarak `start_print` öncesinde `DEFECT_DETECTION_DETECT_BED` çalıştırır.
- `CHAMBER_SOAK TARGET=<25..65> [HOLD=600] [BED_TEMP=100] [HEATER_TEMP=<target>] [INNER_FAN=0.5] [TIMEOUT=3600]` ve `CHAMBER_SOAK_CANCEL`, `u1_chamber_soak` Klipper durum nesnesiyle çalışır. `SET_PURIFIER_MODE`, `DESIRE_TEMP` ile çağrılır. Isınırken `MODE=2`, sıcaklığı korurken `MODE=3`, iptal veya zaman aşımında `MODE=0` kullanılır.
- Stok `SET_PAUSE_AT_LAYER` ile uyumlu `u1_pause_at_layer` Klipper durum nesnesi (`enabled`, `target_layer`, `current_layer`, `total_layer`, `pause_next_layer`, `macro`).
- `U1_QUIET_MODE ENABLE=1|0 [VELOCITY=200] [ACCEL=4000] [Z_ACCEL=150] [CAVITY_FAN_CAP=0.5] [LED=0.2]`, `u1_quiet_mode` Klipper durum nesnesini kullanır. Çalışma zamanı sınırları Klipper yeniden başlatılmadan uygulanır ve özellik kapatılırsa eski sınırlar geri yüklenir. Hareket sınırları sonlu olmalı ve stok sınırlar içinde kalmalıdır (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /server/night_mode/status`, `POST /server/night_mode/config` ve `POST /server/night_mode/toggle`: `/oem/printer_data/config/extended/night_mode.json` konumunda saklanan kalıcı, zamanlanmış sessiz/gece modu (`HH:MM`, gece yarısını aşan veya aynı gün içindeki aralık). İsteğe bağlı dokunmatik ekran karartması (`/sys/class/backlight/backlight/brightness`, `backlight_pct=0` iken `bl_power=1`), sonraki program sınırında kendiliğinden temizlenen `manual_override` ve `notify_night_mode_changed` (`night_mode:changed`) WebSocket olayı içerir. `toggle`, iki isteğe bağlı mantıksal değer alır: `enable`, gece modunu geçici olarak elle açar veya kapatır (verilmezse mevcut durum tersine döner). `clear_override: true`, elle yapılan değişikliği kaldırır, programa döner ve `enable` değerini dikkate almaz. Hareket sınırlarında sonlu olmayan veya aralık dışındaki değerler reddedilir (`velocity <= 500`, `accel <= 20000`, `z_accel <= 500`).
- `GET /screen/mode`: `/run/remote-screen-view-only` ve `[web] remote_screen_view_only` tarafından sağlanan `{"view_only":true|false}` değerini döndürür. `true` olduğunda `POST /screen/touch`, `403` döndürür. `/screen/snapshot` ve `/screen/stream` etkin kalır.
- `u1_toolchange_stats` Klipper durum nesnesi, takım başına değiştirme sürelerini (`last_duration_s`, `avg_duration_s`, `max_duration_s`) ve park istisnalarını `extruder_switch_recorder` ile birleştirir. Başarılı her değişim `toolhead.set_grab_complete(False)` anından (kuyruktaki hareketler ve varsa değişim için referanslama tamamlandıktan sonra, `activating_move` ayarlıyken) `extruder:activate_extruder` takımı almayı onaylayana kadar ölçülür. Ölçüm alınan takıma yazılır. Park etme, takımı alma, sensör denetimleri ve fan beklemesi dahildir. Baskı, ısıtma, değişim sonrası filament boşaltma ve nozül silme, başarısız denemeler ve `ACTIVATE_EXTRUDER` hariçtir. Klipper yeniden başlatılınca ölçümler sıfırlanır.

## Akıllı takım değiştirme ön beslemesi {#smart-toolchange-prime}

`SMART_TOOLCHANGE_PRIME TOOL=<index> [PREV=-1] [FIRST=0] [RESTORE=0] [MIN=10] [MAX=20] [IDLE=30] [SKIP=0] [SPEED=360] [TEMP=0]` takılı takıma filament ön beslemesini boşaltma oluğunda yapar. Baskı sırasında takım değişiminden sonra çağırın. Komutu içermeyen baskılar mevcut takım değiştirme sırasını kullanır.

| Parametre | Anlamı |
| --- | --- |
| `TOOL` | Zorunlu mantıksal takım indeksi. Baskının ekstrüder eşlemesi bu indeksi takılı takıma çözümlemelidir. |
| `PREV` | Önceki mantıksal takım indeksi. Bilinmiyorsa `-1` kullanın. Park süreleri eşlenen fiziksel takım başına izlenir. |
| `FIRST` | Takıma ilk kullanımından önce ön besleme yapıldıysa ek ön beslemeyi atlamak için `1` olarak ayarlayın. |
| `RESTORE` | Takım değişiminde geri çekilen filamentin olukta geri verilecek uzunluğu, milimetre cinsinden. Yalnızca dilimleyicinin sonraki geri beslemede atlayacağı geri çekilmeyi ayarlayın. |
| `MIN`, `MAX` | Milimetre cinsinden ekstrüzyon uzunlukları. Ön besleme, `SKIP` anındaki `MIN` değerinden `IDLE` anındaki `MAX` değerine doğrusal olarak artar. |
| `IDLE`, `SKIP` | Saniye cinsinden park süresi eşikleri. Park süresi biliniyorsa ve `SKIP` değerinden kısaysa ek ön besleme atlanır. `0 <= SKIP < IDLE` ve `0 <= MIN <= MAX` koşulları gerekir. |
| `SPEED` | mm/dak cinsinden ekstrüzyon besleme hızı. Stok ekstrüzyon sınırları ve etkin besleme hızı çarpanı uygulanır. |
| `TEMP` | °C cinsinden etkin nozül sıcaklığı. Beklemeden mevcut sıcaklığı kullanmak için `0` olarak ayarlayın. Nozül filament çıkarabilecek kadar sıcak olmalıdır. |

Park süresi bilinmiyorsa veya takım park ettikten sonra baskı duraklatıldıysa `MAX` kullanılır. İki indeks de aynı fiziksel takıma eşlenirse yalnızca `RESTORE` uygulanır. Komut stok kesme, silme ve oluktan çıkış yolunu kullanır.

Yeni takım alınmadan önce sıcaklığı bekleyen bir OrcaSlicer U1 ön ayarında, komutu takım seçiminden ve mevcut ilk kullanım `SM_PRINT_PREEXTRUDE_FILAMENT` çağrısından sonra ekleyin. Ön ayarın kafa boşluğu hareketlerini ve ısıtıcı komutlarını koruyun. Filamenti oluğa boşaltacak şekilde yapılandırılmış bir profil kullanın ve `RESTORE` değerini profilin geri çekme davranışına göre ayarlayın. Bu örnekte geri çekilen filamenti yeniden besleme işini dilimleyici yapar.

```gcode
{if previous_extruder >= 0 and previous_extruder != next_extruder}
SMART_TOOLCHANGE_PRIME TOOL=[next_extruder] PREV=[previous_extruder] RESTORE=0 MIN=10 MAX=20 SKIP=5 IDLE=30
{endif}
```
