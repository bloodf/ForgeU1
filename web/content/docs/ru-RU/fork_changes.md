---
title: "Изменения в форке"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Изменения в форке {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) — форк [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) под лицензией `GPL-3.0-or-later`. Он объединяет штатную прошивку Snapmaker U1 `2.2.0.262` с патчами сообщества и изменениями, перенесёнными из `Snapmaker/u1-klipper` и `Snapmaker/u1-moonraker`. ForgeU1 не связан со Snapmaker.

## Сведения о форке и настройки сборки {#fork-identity-and-build-configuration}

- **Репозиторий**: `bloodf/ForgeU1` (прежнее имя — `bloodf/SnapmakerU1-Extended-Firmware`, см. уведомления в [README.md](../README.md), [RELEASE.md](../RELEASE.md) и [RELEASE.dev.md](../RELEASE.dev.md)).
- **Базовая штатная прошивка**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, задаётся в [vars.mk](../vars.mk)).
- **Схема версий**: выпуски следуют семантическому версионированию (`vMAJOR.MINOR.PATCH`, начиная с `v1.0.0`, значение по умолчанию — в `FORGEU1_VERSION` в [vars.mk](../vars.mk)). Версии определяют [`scripts/next_version.sh`](../scripts/next_version.sh) и [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), которые пропускают старые теги `*-paxx12-*` основного репозитория. Для предварительных сборок с ручным запуском используется `v<next>-develop-<sha>`, а для запросов на слияние — `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` сохраняет `"fork": "bloodf"` и `"codename": "bloodf"` для совместимости с `u1control`.
- **Обновления OTA**: каждая сборка записывает `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` в [vars.mk](../vars.mk)) в `/etc/FIRMWARE_SOURCE_URL` и отклоняет зеркала обновлений `paxx12` основного проекта при сборке и загрузке. Принтеры с уже установленной `bloodf/SnapmakerU1-Extended-Firmware` по-прежнему могут скачивать файлы выпусков `bloodf/ForgeU1`. Параметр **Канал обновления прошивки** по умолчанию использует `auto` (`stable` для стабильных выпусков, `rolling` для текущих сборок), поддерживает `testing` и `none`, проверяет префикс репозитория, профиль сборки, размер и контрольную сумму SHA-256 перед прошивкой и использует `/usr/local/bin/curl` с перенаправлениями только по HTTPS. Локальное обновление с USB по-прежнему доступно. См. [Руководство по установке](install.md).
- **Ограничение Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) запускается только для `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`, поэтому отправка изменений в форк не запускает публикацию документации основного проекта.
- **Синхронизация с основным репозиторием**: изменения переносятся через `git merge upstream/develop`. Файлы, определяющие форк, и перенесённые ветки запросов на слияние накладываются поверх коммитов основного репозитория.

## ForgeU1 develop {#forgeu1-develop}

- В `64-app-openrfid` OpenRFID распознаёт код материала Creality `01004` как Hyper Stardust PLA. Для температуры и времени сушки он передаёт `0`, потому что в профиле не указаны данные о сушке.
- HelixScreen обновлён с `1.1.6` до `1.1.7`. Новая версия содержит исправления основного репозитория для экранов input shaper и винтов стола U1 и не даёт перемещать головку с экрана перемещения во время печати. Если HelixScreen уже установлен, после обновления прошивки выполните **Обновить HelixScreen** в Firmware Config. На реальном U1 не проверено.
- Pushraker `0.4.10` заменяет `0.4.9`, ограничивает память шаблонов уведомлений и отправляет уведомления и для файлов G-code с необычным временем, весом или именем.

## ForgeU1 1.3.0 {#forgeu1-130}

Чтобы обновить механизм чтения манифестов в `extended-module`, установите полный файл Base `.bin` для своего профиля. Эта версия ещё не проверена на реальном принтере U1.

- Экспериментальный профиль `extended-multiace` теперь использует multiACE `2.02`. Firmware Config и установщик игнорируют локальные настройки, указывающие на более ранние версии, например `2.01.1`. Обновите пакет отдельно, когда принтер простаивает. Принтер перезагрузится.
- В `64-app-openrfid` OpenRFID теперь распознаёт на 72 идентификатора брендов TigerTag больше (всего 210), а шаблон `vendor` показывает соответствующие названия. Для этих 72 ранее неизвестных брендов меняется `unique_id`, что важно для пользовательских экспортёров.
- Идентификатор материала TigerTag 10222 (MABS) теперь распознаётся и передаётся как `ABS`. Остальные сопоставления материалов не изменились. Температуры по-прежнему берутся из метки. Теперь значения `unique_id` у MABS и ABS различаются.
- В `64-app-openrfid` `headers` в `[webhook_exporter]` файла `openrfid_user.cfg` теперь принимает объект JSON с текстовыми именами и значениями, например `headers = {"X-Source": "OpenRFID"}`. Если заголовки не нужны, не указывайте этот параметр или используйте `{}`. Пустой параметр, `null` или другое недопустимое значение отменяет только этот webhook, а служба продолжает работать. Ошибки отправки записываются в лог без URL.
- В `64-app-openrfid` OpenRFID теперь сохраняет режим цвета (`MULTI_MODE`) меток Snapmaker M1, чтобы градиенты не отображались как сегментированные цвета.
- В `64-app-openrfid` OpenRFID теперь сообщает пустой подтип для меток Snapmaker M1 с кодом подтипа 0, как и стоковая прошивка, вместо `Reserved`. `unique_id` не меняется.
- В Firmware Config сохранённая настройка подтверждается, как только настройки перечитаны, без ожидания более медленных проверок состояния и обновлений.

## ForgeU1 1.2.0 {#forgeu1-120}

Чтобы обновить SSH, сценарии загрузки, исполняемые файлы камеры, экспортёр Prometheus, инструменты HTTPS и `rsync`, установите полный образ Base (`.bin`) для своего профиля. Эту версию ещё не проверяли на реальном принтере U1.

- `64-app-openrfid` включает `OpenRFID#40` (структура OpenTag3D 2.004, поэтому метки 2.004 больше не записывают в журнал предупреждение о более новой версии) и `OpenRFID#31` (обновление базы данных TigerTag, которое добавляет 17 материалов и 20 брендов).
- Хуки служб, работающие от root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`), и сохранение настроек Wi-Fi (`49-feature-wifi-persistence`) подготавливают временные файлы в доступном только root каталоге `/oem/.hook-tmp` (`0700`), вне каталогов, принадлежащих `lava`. Хуки камеры фиксируют существующую конфигурацию жёсткой ссылкой перед копированием резервных копий `.bak`.
- `S49extended-config` и `S49modular-layer` синхронизируют файлы по умолчанию с помощью `sync-extended-config`, пропуская пути, в которых `printer_data`, `config`, `extended` или вложенная папка являются символическими ссылками, а восстановление (recovery) пропускает любую существующую запись `extended.backup.N`, включая символические ссылки. Восстановление конфигурации в `firmware-config.py` подготавливает файлы в доступном только root каталоге `/oem/.firmware-config-restore` (`0700`), использует `lchown` и отклоняет символические ссылки на местах подготовки или подмены. При запуске от root `extended-config.py` отклоняет конфигурации, являющиеся символическими ссылками, и вызывает `fchown` только для файлов блокировки, которые сам создал в монопольном режиме. При чтении и блокировке он также отклоняет необычные файлы, например FIFO. CI для pull request запускает `test_extended_config_sync.py`.
- `67-app-monitoring` обновляет `prometheus-klipper-exporter` до `v0.19.0`, где сборщики U1 уже есть в апстриме, и сохраняет проверку шестнадцатеричного кода цвета филамента из ForgeU1. Остальные показания экструдера экспортируются, даже если `temperature` отсутствует или равно `null`; отсутствующие поля пропускаются, а переданные нули сохраняются.
- `60-app-camera` отбрасывает лишние кадры V4L2 перед кодированием, поэтому потоки внутренней камеры держат запрошенную частоту кадров.
- Init-скрипты удалённого экрана, OpenRFID, облака, VPN и экспортера Prometheus сообщают `FAIL`, если демон не удаётся запустить, а `extended-pkg` сообщает об ошибке, если не может удалить пакет.
- `30-feature-ssh` хранит `authorized_keys_root` и `dropbear_ed25519_host_key` в доступном только root каталоге `/oem/dropbear/` (`0700`), вне принадлежащего `lava` каталога `/oem/printer_data/`. Существующие файлы переносятся один раз, а старые символические ссылки `/root/.ssh/authorized_keys` перенаправляются. `authorized_keys_lava` остаётся в `/oem/printer_data/dropbear/`. Хранилища ключей, не являющиеся обычными файлами, например FIFO или каталоги, отклоняются, чтобы `S50dropbear` не зависал при загрузке. В разделе [Доступ по SSH](ssh_access.md) описано, как заново создать перенесённый ключ хоста.
- Хуки служб, выполняемые от root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` и `69-app-helixscreen`), проверяют пути `printer_data` на символические ссылки и атомарно записывают файлы конфигурации через временные файлы. Это исключает перезапись через символические ссылки и выход рекурсивного `chown` за пределы дерева.
- Прежний `18_firmware_upgrade.yaml` хранит состояние ожидающего обновления в доступном только root каталоге `/run/firmware-upgrade` (`0700`) вместо `/tmp`. `export-extended-config` создаёт резервные копии с помощью `tarfile` из Python, пропуская жёсткие ссылки между разными владельцами и символические ссылки, ведущие за пределы `extended/` и `/usr/local/share/`.
- CI для запросов на слияние запускает `test_init_launch.py`, `test_dropbear_keys.py` (в том числе со стоковым `S50dropbear`), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` и наборы тестов `#941` для миниатюр Moonraker в подкаталогах (`test_metadata_thumbnails_941.py` и `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` включает `OpenRFID#28`, исправление температуры стола из `OpenRFID#32` и улучшения обработки нескольких цветов из `OpenRFID#37`. Если `bed_temp` не задано, OpenTag3D использует `min_bed_temp` или `max_bed_temp`. TigerTag возвращает температуру стола, записанную в метке, вместо `0`. OpenSpool игнорирует значения `additional_color_hexes`, которые не являются списками, и учитывает все декодированные цвета при вычислении хеша для `unique_id`.
- CI для запросов на слияние запускает `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` и `test_multiace_config_sanitizer.sh`. Цикл проверки установленного пакета OpenRFID пропускает отдельный тест обёртки.
- `48-feature-https` обновляет `acme.sh` до `3.1.8` и `dnspython` до `2.9.2`. `forgeu1-https` запрашивает ключи `ec-384` и использует поэтапную замену ключа в `acme.sh` при `--issue`, чтобы плановые продления переводили существующие сертификаты `ec-256` без `--force`.
- `01-system-utils` собирает `rsync` `3.2.9` (3.2 LTS) из исходников с OpenSSL 3, включая исправления безопасности и сохранности данных из `3.2.8` и `3.2.9` при сохранении протокола 31.

- `octoeverywhered` читает ключ API Moonraker в собственном процессе. Ключ не попадает в аргументы запуска в формате JSON, переменные окружения, журнал запуска или `syslog`. Служба создаёт отсутствующий файл `octoeverywhere.conf` с правами `0600`, отклоняет символические ссылки и прерывает запуск при ошибке записи настроек вспомогательной службы. Если вы запускали OctoEverywhere с включённой аутентификацией Moonraker, после обновления замените ключ API Moonraker.
- `15_settings_security.yaml` передаёт новый пароль учётной записи `admin` в Moonraker программе `curl` через стандартный ввод (`--data-binary @-`) вместо командной строки. `extended-config.py` открывает файлы блокировки с флагом `O_NOFOLLOW` и закрывает дескриптор при ошибке. `S49extended-config` удаляет битые символические ссылки перед копированием стандартных файлов, поэтому `extended2.cfg` восстанавливается до начала восстановления доступа по SSH через USB.
- `30-helixscreen.sh` перед обращением к файлу проверяет, не являются ли `/oem/printer_data/gui/wpa_supplicant.conf` или родительские каталоги символическими ссылками. Скрипт задаёт права `0600` для сохранённых настроек Wi-Fi и не перезапускает `wpa_supplicant` при ошибке `chmod` или `chown`.
- `S99openrfid` передаёт путь `/var/run/openrfid.cfg` скрипту `openrfid.py`, который записывает объединённую конфигурацию с флагом `O_NOFOLLOW` и устанавливает права доступа `0600`. Скрипт открывает каталог журналов с флагами `O_DIRECTORY | O_NOFOLLOW`, проверяет `openrfid.log` с помощью `fstat` и пропускает символические ссылки при ротации в полночь и удалении старых копий. Если запись в файл запрещена, сообщения по-прежнему поступают в `syslog` и `stderr`.
- `OpenRFID#47` При пустом UID OpenRFID повторяет чтение в пределах прежнего лимита. Запросы, поступившие во время сканирования, сохраняют все попытки.
- `#725` SpoolLink записывает расход в миллиметрах по каждой катушке в историю заданий Moonraker (`spool_usage`). Для отслеживания этого поля истории Moonraker использует стратегию `basic`.
- `#1031` Диагностика SSH через USB в фоновом режиме ждёт до 90 секунд приветствия Dropbear и адреса IPv4 с глобальной областью действия на `eth0` или `wlan0` (по DHCP или статического).
- `#1023` `#981` Firmware Config проверяет `if_config` в собственном процессе и использует для чтения не более двух потоков.
- `stream-webrtc` включает `"iceServers": []` в предложения, чтобы Fluidd `v1.39.0` пересылал кандидатов ICE, поступивших позже.
- `#553` `#1029` Руководства описывают все пять отдельных пакетов, включая Syncthing `v2.2.0`. В них объясняется, как U1 снимает покадровое видео встроенной камерой и как `fix_timelapse` может восстановить сохранившиеся кадры.
- Все клиенты обновлений сохраняют каждый раздел `## Notice`. Старый клиент OTA проверяет URL источника прошивки перед загрузкой.
- Отдельный пакет OctoEverywhere обновлён с `5.4.1` до `5.5.2`.
- `OpenRFID#36` OpenRFID считывает второй и третий цвета с меток TigerTag.
- `OpenRFID#42` OpenRFID распознаёт все 18 штатных типов материалов Snapmaker, включая `PEBA` и `TPE`.
- `#1034` Тесты SpoolLink требуют строгого поиска компонентов и проверяют, что повторное чтение карты снова загружает катушку без компонента `spoolman` в Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 включает изменения из `upstream/develop` по коммит `cf0fc0d8` включительно. Сохранены HelixScreen `1.1.6` и собственный помощник вместо `#1026`.
- Образ Base `1.1.0` позволяет возобновлять поток RTSP отдельно для каждого клиента и добавляет метрики Prometheus для четырёх хотэндов, активного инструмента и каналов подачи филамента.
- Настройки прошивки и панель «Управление филаментом» используют общий язык в браузере. Веб-панели и сайт поддерживают 15 языков, включая иврит. [Руководства для чтения без сети](firmware_config.md) остаются на английском. [Пользовательские переводы сенсорного экрана](touchscreen_translations.md) следуют реализации из `#1032`.
- SpoolLink и панель «Управление филаментом» загружают результаты Spoolman постранично при количестве катушек свыше 1 000. OpenRFID считывает второй цвет двухцветных меток Bambu с правильным порядком байтов (`OpenRFID#50`).
- При неудачной смене инструмента таймер сбрасывается. [Умная подача филамента при смене инструмента](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), повышенные обороты вентилятора драйверов (`#932`) и ускоренное охлаждение сопла (`#903`) включаются вручную. Перед использованием проверьте поддержку платы и поведение при печати.
- [Правила для USB-устройств](data_persistence.md#usb-device-rules) включаются отдельно и используют ограниченный формат (`#1046`, `#1047`). Сохранённые сети Wi-Fi сохраняются после перезагрузки (`#592`). Диагностика скрывает значения `psk`. По умолчанию внутренняя камера использует автоматическую экспозицию (`#862`).
- Установите новый образ Base для [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) и Pushraker `0.4.9` (`#1048`). HTTPS и Syncthing по умолчанию выключены. Pushraker ограничивает расход памяти при чтении больших файлов печати.
- Для ручной экспозиции камеры, сохранения сетей Wi-Fi и работы Ask AI также нужен базовый образ `1.1.0`. На старых базовых образах собирайте диагностические данные через Firmware Config. В командной строке по-прежнему используется старый фильтр.
- [Спросить ИИ](assistant.md) — отдельная реализация с доступом только для чтения. Она использует локальные руководства и, по желанию, модель в браузере. На принтере модель не запускается. Код из `paxx12/ai-assistant` не используется.
- Упаковщик ресурсов на компьютере обрабатывает целые числа с установленным старшим битом и короткие имена файлов. При проверке запросов на слияние также собирается `extended-paxx12`.

## Перенесённые запросы на слияние {#integrated-upstream-pull-requests}

Следующие запросы на слияние из основного репозитория перенесены в форк `develop`. Все патчи Klipper, `fluidd.cfg` и Moonraker проверены пробным применением к штатным исходникам `2.2.0`. Перед повседневным использованием ещё нужна проверка на принтере.

| Запрос | Название | Примечания |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | В [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | При запуске OpenRFID повторяет попытку подписки на Moonraker. |
| `#827` | `Remote screen: proxy /screen/stream` | См. [Удалённый доступ к экрану](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Сравнивает имена хостов без портов в `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | С модульными тестами. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Сохраняет подтверждения действий при обновлении и прерывает зависшие операции чтения по тайм-ауту. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Расширено до `printer_v2.cfg` (`gd32h757`), с модульными тестами. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | См. [Интеграция со Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Улучшает обработку ошибок HTTP и восстановление канала после переподключения Spoolman. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Заменяет местоположение при загрузке и очищает только `<printer> T<n>` при выгрузке. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Перенесены только коды подтипов OpenRFID 9–18, обработка неизвестных подтипов и `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Постоянное ненулевое значение `SKU`, чтобы `print_task_config` не пропускал замены OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Сопоставление держателей, блокировка предпросмотра замены и сообщения о сбоях перезапуска. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`. Сохраняет исходную скорость без масштабирования при смене инструмента. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Перенесено в `11-patch-klipper` под именем `11_purifier_startup_detection.patch`. В штатной `2.2.0` ошибка сохраняется. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Только патч Moonraker, без изменения `toolchange_guard.cfg` в Klipper. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Также обновляет патч миниатюр `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Ключи `root` и ключ хоста хранятся в `/oem/dropbear/` (перенесены из `/oem/printer_data/dropbear/`); ключи `lava` остаются в `/oem/printer_data/dropbear/`. См. [Доступ по SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Перебазировано на контекст `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), также отключает опрос разъёмов DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | См. [Поддержка камер](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | См. [Сборка из исходников](development.md). |
| `#1010` | `Update multiACE to v2.01` | См. [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Адаптировано к штатной `2.2.0` `fluidd.cfg`: `INNER_PAUSE` обходит более высокие готовые объекты, а `INNER_RESUME` сначала перемещает `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | См. [Коррекция перекоса](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Эти три настройки заблокированы во время печати. См. [Этапы в начале печати](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Новый оверлей `43-feature-switch-print-extruder`. Коммит PR с фиксацией версии Pushraker не включён (в форке уже есть `0.4.10`). См. [Смена головки во время печати](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Новый оверлей `44-feature-backup-toolhead`, по умолчанию отключён. Форк игнорирует паузу команды `SWITCH_PRINT_EXTRUDER` и защищает файл восстановления. См. [Резервная головка](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, перебазировано поверх патча градиентов `05`. |

## Исправления для основного репозитория (`wave-3`) {#upstream-targeted-fixes-wave-3}

Эти ветки основаны непосредственно на `upstream/develop` (`7a94b56a`) и перенесены в форк `develop`:

| Задача или ветка | Краткое описание | Примечания к переносу |
|---|---|---|
| `chore/helixscreen-1.1.4` | Обновление встроенного HelixScreen с `1.1.3` до `1.1.4` | В `69-app-helixscreen` `extended-pkg/helixscreen` проверены SHA-256 архива и его структура (связано с `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Увеличение лимита cgroup OctoEverywhere до `128M` и контроль процесса через `fake-service --retry 5` | Добавляет защиту при ротации журнала, убирает неисправный фильтр `-u lava` в `S99cloud` и исправляет обработку `$DIR`/`$STATE_DIR` в `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Поддержка `enable-ssh.txt` и USB-триггера `enable-ssh.txt.txt` в `S49extended-config` | Снова включает `[remote_access] ssh = true` до запуска `S50dropbear`. Восстановление описано в [Настройках прошивки](firmware_config.md) и разделе [Доступ по SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Добавление `POST /server/spoollink/assign` (`server.spoollink.assign`) и `status: "clear"` в Klipper | Обходит очередь G-code при вызове из панели «Управление филаментом» (использует `SET_SPOOL_ID` только при `-32601`). При очистке не запускает `FLOW_RESET_K`. |

Исправлено в `wave-4`: SpoolLink распознаёт специальные значения `-` и `none` в поле `variant` Spoolman как явно пустой подтип. Резервное значение Snapmaker `Basic` сохраняется, если в форме оставить `variant` пустым или `'""'`.

## Повышение надёжности, исправления и переключатели настроек прошивки, этап 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Настройки прошивки**: `extended-config.py` использует парсер, допускающий отклонения в формате, блокирует файл и записывает его атомарно. Веб-сервер проверяет источник запросов для защиты от CSRF, допускает только одно действие за раз (`409`), блокирует действия во время печати, поддерживает необязательные параметры и резервное копирование и восстановление конфигурации в виде `.tar.gz`. Действия выполняются в отдельной cgroup и продолжаются при отключении клиента. `S49extended-config` больше не перезагружается циклически с USB-накопителем только для чтения, а файлы настроек v1 удаляются при `gd32h757`.
- **Службы и диагностика**: `fake-service` перезапускает службы с экспоненциальным увеличением задержки и сбрасывает задержку после 60 с стабильной работы. Под наблюдением находятся VPN, облако, удалённый экран и экспортёр Prometheus. Добавлены архив `extended-diag` с замаскированными данными и панель состояния памяти и cgroup. `extended-pkg` выполняется атомарно и использует тайм-ауты загрузки. Хранилища SSH-ключей по символическим ссылкам отклоняются.
- **Moonraker, OTA и камера**: устранены гонка между `notify_klippy_ready` и `_klippy_started` и ошибки поиска миниатюр во вложенных папках (в том числе для `extended-afc`), добавлены `fork-firmware-upgrade.py` (GitHub Releases с проверкой SHA-256), режим трансляции с внутренней камеры и ссылки на управление камерой.
- **SpoolLink и RFID**: ограничивает число цветов пятью, передаёт `SKU` метки, последовательно обновляет местоположение в каждом канале и повторяет обновления при переподключении. Запуск Moonraker больше не блокируется. Добавлены защита от повторяющихся UID (`#694`), градиенты и прозрачность (`#818`), диагностика сброса идентификатора катушки (`#1003`), специальные значения `variant` (`#897`) и сохранение `CARD_UID` (`#847`). Включён экспортёр через сокет Unix из запроса OpenRFID `#45`. Панель «Управление филаментом» проверяет и очищает аргументы G-code и приостанавливает опрос на скрытых вкладках.
- **Безопасность Klipper**: добавляет настройку безопасной паузы при пообъектной печати и обработчики событий, изолированные друг от друга при ошибках (`print_hooks.py`). Запускает `_CANCEL_PRINT_` после `TURN_OFF_HEATERS` и убирает неиспользуемые параметры драйверов TMC из `tmc_autotune.cfg`.
- **CI и сборка**: исправлено сопоставление тегов в списке изменений, формирование примечаний к текущим сборкам и ключи кэша. Комментарии к запросам на слияние закрываются по SHA коммита, при проверке запросов запускается больше модульных тестов, закреплена версия `AFC-Klipper-Add-On` и добавлены `scripts/check_patches.sh` и `upstream_sync_check.yaml`.

### Новые страницы и переключатели настроек прошивки {#new-firmware-config-pages-and-toggles}

| Раздел | Ключ или ID | Элемент управления | По умолчанию |
|---|---|---|---|
| Веб-интерфейс | `protect_active_print` | Защита активной печати (`true` / `false`) | `true` |
| Веб-интерфейс | `config_restore` | Восстановление расширенной конфигурации (`true` / `false`) | `true` |
| Восстановление (действие) | `export-extended-config` | Экспорт резервной копии расширенной конфигурации (`tarfile`) | — |
| Камера | `camera-internal-stream-mode` | Режим трансляции внутренней камеры (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Камера (ссылки) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Службы (действие) | `restart-cameras` | Перезапуск трансляций с камер | — |
| Интеграции | `fork-firmware-upgrade` | Обновления прошивки форка (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Обновления (действия) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Проверка и установка обновлений из выпусков GitHub | — |
| Интеграции | `spoolman_mirror_location` | Отражение местоположения в Spoolman (теперь отображается, необязательный `PRINTER_NAME`) | `disabled` |
| Интеграции | `spoolman_duplicate_uid_guard` | Защита от повторяющихся UID (`#694`) | `true` |
| Интеграции | `spoolman_extended_colors` | Расширенные метаданные цвета (`#818`) | `true` |
| Интеграции | `spoolman_drop_logging` | Диагностика сброса идентификатора катушки (`#1003`) | `false` |
| Компоненты Snapmaker | `openrfid_transport` | Транспорт OpenRFID для Moonraker (`socket` / `http`) | `socket` |
| Настройки печати | `pbo_safe_pause` | Безопасная пауза при пообъектной печати (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Тонкие настройки | `klipper_hooks` | Обработчики событий Klipper (`enabled` / `disabled`) | `enabled` |
| Тонкие настройки | `wlan_powersave_disable` | Отключение энергосбережения Wi-Fi (`true` / `false`) | `true` |
| Мониторинг и отладка | `service_supervisor` | Автоматический перезапуск служб (`true` / `false`) | `true` |
| Мониторинг и отладка | `memory_status` | Расширенная панель состояния памяти (`true` / `false`) | `true` |
| Состояние | `memory` | Панель «Память и cgroup» (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Устранение неполадок (действие) | `collect-extended-diag` | Сбор расширенной диагностики (архив со скрытыми конфиденциальными данными) | — |

## Контракты `u1control`, независимость ИИ от экрана и модульный API, этап 7 {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Схемы запросов и ответов, а также объекты состояния Klipper описаны в разделе [API и контракты ForgeU1](u1_apis.md). Все дополнения этапа 7 находятся внутри путей `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Контракты**: `auth_request` в nginx с `X-Api-Key`, JWT, cookie или одноразовым токеном. `block_while_printing: true` включён для всех настроек и действий, перезапускающих Klipper или принтер. Добавлены состояние вытяжки очистителя, состояние SpoolLink и `GET /firmware-config/api/capabilities`.
- **API**: RFID с чтением NTAG213 без записи, планировщик печати, сводка и файлы калибровки, телеметрия состояния, управление камерой и предварительные проверки печати.
- **Объекты и тонкие настройки Klipper**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` и включаемые вручную `phase_stepping_unlocked` и `adaptive_pa_coil`.
- **Обнаружение дефектов с помощью ИИ**: работает с любым из двух экранов (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Исправления, перенесённые из Snapmaker `u1-klipper` и `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| Исходный запрос | Патч | Краткое описание |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Заменяет `max(1.0, duty + 0.05)` на `min(1.0, duty + 0.05)`, чтобы при повторной загрузке на этапе 3 значение `0.85` повышалось плавно до `1.0`, без скачка до `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Сохраняет проверенную температуру сопла из файла G-code в `FLOW_CALIBRATE`, даже если другое поле скорости отклонено. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Включает `max_z_velocity` и `max_z_accel` в состояние `toolhead`, когда они заданы для `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Поднимает инструмент по Z перед первым перемещением по XY после выхода из пропущенного объекта (поверх `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Сохраняет измеренный коэффициент потока, если во время паузы из-за окончания филамента заправить тот же материал. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Копирует `result.get("print_stats", {})` с помощью `dict(...)`, чтобы события паузы и отмены срабатывали без подключённого клиента WebSocket. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Добавляет пять недостающих заглушек `BaseSlicer` в парсер U1, чтобы другие слайсеры, например Cura, не вызывали `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Добавляет `X-Request-Id` в `Access-Control-Allow-Headers` в ответах CORS от Moonraker. |

Из репозитория Snapmaker не перенесены `u1-fluidd` (`1.36.2` старше, чем `v1.39.0` в ForgeU1), `u1-moonraker#12` (конфликтует с `extended-afc`, а `01_fix_unescaped_quotes.patch` уже удаляет кавычки), `u1-moonraker#11` (уже входит в штатную `2.2.0`), `u1-klipper#19` и `u1-moonraker#16` (помечены как предназначенные только для проверки), `u1-klipper#26` (массовое изменение 198 файлов) и `u1-klipper#16` (непроверенная повторная парковка с повторным поиском начала координат XY).

К статическим страницам панели «Управление филаментом» в nginx не применяется `auth_request`. Браузер не передаёт токен Bearer при загрузке страниц, и сервер вернул бы `401` с `force_logins`. Данные по-прежнему передаются через WebSocket Moonraker с аутентификацией.

## Обновления приложений и подготовка к выпуску, этап 5 {#wave-5-application-updates-and-release-readiness}

| Компонент | Прежняя версия | Новая версия | Примечания |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` принимает новый `allowlist`, действующий только в корне. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Предварительный выпуск с исправлением из коммита `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Задаёт `GOTOOLCHAIN=auto`, поскольку `go.mod` требует `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Совместимо с `v1.0.3` и `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | Запрос `#992` изменяет только документацию. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) запускается по тегам семантических версий или вручную. Он собирает `extended`, `extended-afc` и `extended-multiace`, прикрепляет модульные слои и манифест приложений, формирует примечания к выпуску из [CHANGELOG.md](../CHANGELOG.md) и добавляет контрольные суммы.
- Имена файлов блокировки `extended-config.py` начинаются с точки, поэтому во Fluidd они скрыты.
- `extended-diag` также скрывает ключи `auth` и учётные данные внутри URL.
- `S99cloud` завершает cgroup OctoEverywhere принудительно, если она не остановится за 10 с.
- `01-check-ssh-config.patch` отклоняет каталоги `.ssh`, заданные символическими ссылками.

Также исправлены `#981` (нехватка памяти в настройках прошивки: пул чтения, лимит cgroup `64M` и `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (коды подтипов `#999`) и `#792` (переключатель **Питание считывателей RFID (слоты 3 и 4)**).

## Перенос изменений, исправления и переключатели настроек прошивки, этап 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Сборка и документация**: `rsync 3.2.7` собирается из исходников с OpenSSL 3 (`#970`, `#632`). Добавлены проверки shebang, окончаний строк и среды сборки, а также атомарное кэширование загрузок (`#801`). Описаны AllMyPrinters (`#1011`), файлы восстановления (`#926`) и совместимость с Wi-Fi (`#877`).
- **Klipper**: блокировка компенсации давления отдельно для каждого экструдера (`#745`), ширина линии в процентах при калибровке потока и в заданиях печати (`#824`), тайм-аут запуска очистителя (`#989`), блокировка ручной настройки и минимальная скорость вытяжного вентилятора (`#851`, `#895`), необязательное ожидание охлаждения Panda Breath (`#708`, `#552`) и изменения из `#842`, `#766`, `#735` и `#913`. `14_resonance_tester_debug_shapers.patch` исправляет `TEST_RESONANCES` `TypeError`. Умная калибровка потока (`#906`, `#556`) переработана и использует общий `[save_variables]` с `multiACE`.
- **Moonraker, аутентификация и камеры**: поддержка метаданных `#824`, псевдоним имени хоста в mDNS (`#975`), перезагрузка и выключение хоста из Fluidd через адаптер `sudo` от Desterly (`#783`). Во время печати эти действия отклоняются с `409`. OctoEverywhere пригоден для работы с веб-аутентификацией (`#752`). Для трансляций с камер можно требовать вход (`#653`), а RTSP на `:8554` и `:8555` остаётся открытым.
- **SpoolLink и RFID**: устранён конфликт `SET_SPOOL_ID` в `extended-afc`, обрезаются пробелы в названиях материалов и производителей (`#617`), обновляются кэшированные карточки Spoolman (`#902`), сохраняется подтип метки (`#366`), можно назначить выбранную во Fluidd катушку (`#617`). Добавлена документация по `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID поддерживает градиенты OpenSpool (`#818`), материалы поддержек Bambu (`#762`) и необязательный сброс катушки без метки (`#999`). Опциональный модуль записи поддерживает метки OpenSpool NTAG215 и NTAG216 (`#1030`).
- **Система**: имя хоста устройства (`#979`), пропуск обновления актуальных микроконтроллеров (`#1024`), собственный сервер управления Tailscale, например Headscale (`#517`), и диагностический журнал SSH на USB (`#1031`).
- **Языки сенсорного экрана**: польский, итальянский и европейский вариант португальского (`#1007`, `#917`). Штатный двоичный файл `gui` остаётся прежним.

### Новые настройки прошивки, этап 6 {#new-wave-6-firmware-config-settings}

| Раздел | Ключ или ID | Элемент управления | По умолчанию |
|---|---|---|---|
| Веб-интерфейс | `host_power_actions` | Перезагрузка и выключение хоста из Fluidd (`true` / `false`) | `true` |
| Удалённый доступ | `protect_cameras` | Защита трансляций с камер (`true` / `false`) | `false` |
| Удалённый доступ | `vpn_login_server` | Необязательный URL сервера управления Tailscale (`LOGIN_SERVER`) | — |
| Сеть | `hostname_mode` / `hostname` | Имя хоста (`stock` / `auto` / `override`) | `stock` |
| Сеть | `mdns_hostname_alias` | Псевдоним имени хоста в mDNS (`true` / `false`) | `true` |
| Определение филамента | `rfid_tag_writer` | Запись меток RFID (`true` / `false`) | `false` |
| Определение филамента | `rfid_clear_stale` | Сброс катушки без метки (`true` / `false`) | `false` |
| Компоненты Snapmaker | `gui_language` | Язык сенсорного экрана (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Интеграции | `skip_current_mcu_flash` | Пропуск прошивки актуальных микроконтроллеров (`true` / `false`) | `false` |
| Интеграции | `spoolman_cache_reconcile` | Очистка кэша карточек Spoolman (`true` / `false`) | `true` |
| Интеграции | `spoolman_keep_tag_subtype` | Сохранение подтипа метки (`true` / `false`) | `true` |
| Интеграции | `spoolman_fluidd_assign` | Назначение катушки, выбранной во Fluidd (`true` / `false`) | `false` |
| Интеграции | `panda_wait_cooldown` | Ожидание охлаждения Panda Breath (`enabled` / `disabled`) | `enabled` |
| Настройки печати | `smart_flow_calibration` | Умная калибровка потока (`disabled` / `enabled`) | `disabled` |
| Настройки печати | `exhaust_manual_lock` | Блокировка ручной настройки вытяжного вентилятора (`disabled` / `enabled`) | `disabled` |
| Настройки печати | `exhaust_min_speed` | Минимальная скорость вытяжного вентилятора (`0` / `10` / `20` / `30`) | `0` |
| Тонкие настройки | `host_temperature_sensor` | Датчик температуры системной платы (`disabled` / `enabled`) | `disabled` |
| Тонкие настройки | `z_accel` | Ускорение по оси Z (`stock` / `300` / `200` / `100`) | `stock` |
| Тонкие настройки | `idle_timeout` | Время ожидания при простое (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Тонкие настройки | `gcode_arcs` | Разрешение аппроксимации дуг (`stock` / `fine`) | `stock` |
| Тонкие настройки | `shaper_graphs` | Графики Input Shaper (`disabled` / `enabled`) | `disabled` |

### Доработки этапа 6.1 и проверка штатной `2.2.0.262` {#wave-61-polish-and-stock-220262-verification}

- **Блокировка выключения (`08-guard-power-during-print.patch`)**: `/machine/reboot` и `/machine/shutdown` возвращают `409` во время работы `systemUpgrade.sh` или `rk_ota`, даже если Klipper недоступен или `protect_active_print` выключен.
- **Псевдоним mDNS (`07-mdns-hostname-alias.patch`)**: в режиме имени хоста `stock` адрес `U1.local` не регистрируется, чтобы несколько принтеров не конфликтовали. В остальных режимах штатный `U1` разрешается в системное имя хоста. Пользовательские значения `mdns_hostname` регистрируются всегда.
- **Умная калибровка потока (`15_flow_calibrator_end_result.patch`)**: пропускает калибровку только при наличии `current_k` у целевого экструдера и записывает применённое значение.
- **Разбор NDEF (`12-add-ntag-raw-tag-access.patch`)**: строгая проверка выполняется только при включённом `[components] rfid_tag_writer`. Без него старые и клонированные метки остаются читаемыми.
- **Проверено со штатной корневой файловой системой `2.2.0.262` в Docker, без принтера**: файлы имени хоста, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` с защитой всех четырёх расположений камер, сборка `rsync 3.2.7` со штатным загрузчиком и патчи `41-feature-generic-purifier` как на `printer.cfg`, так и на `printer_v2.cfg`.

## Синхронизация с основным репозиторием (`5f58921a`) и обновление встроенных приложений {#upstream-sync-5f58921a-and-bundled-app-updates}

- **Выполнено слияние `upstream/develop` (`5f58921a`)**: включает `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (после `1.1.5`): исправляет обработку окончания филамента на U1, переключение инструментов на главном экране, длительное построение сетки стола и повторное подключение.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): добавляет необязательный модуль `snapmaker_purifier` для метрик верхней крышки.
- **Mainsail `v2.20.0` (`#1039`)**: включает перенесённый коммит `1f26f66b`.
- **DragonBreath `v1.1.22`**: восстанавливает штатную температурную кривую NTC (исправляет смещение примерно на 2 °C) и отфильтровывает одиночные выбросы АЦП PTC медианой по трём отсчётам.
- **Сообщения модуля записи RFID (`#1030`)**: перенесён коммит `01f49801`. `FILAMENT_TAG_PEEK` сообщает об отсутствии метки и ошибках чтения в консоли, без исключений на экране U1, а `FILAMENT_TAG_WRITE` ожидает завершения проверки метки до `30 s`.
- **Чтение NTAG213 (`#1033`)**: `13-read-ntag213.patch` останавливается на странице 45, если метка не определяет себя как NTAG215 или NTAG216. См. [Поддержка RFID](design/rfid.md).
- **Сброс катушки при отсутствии метки в SpoolLink (`#1034`)**: **Сброс катушки при отсутствии метки** (`[spoolman] clear_missing_card`, по умолчанию `true`).
- **Документация по восстановлению прошивки (`#1037`)**: изменение `37437566` перенесено в [Руководство по установке](install.md).
- **Ключи хоста SSH (`30-feature-ssh`)**: ключ хоста Ed25519 через символическую ссылку отклоняется. Обязательны `root:root` и `0600`.
- **Обновления прошивки только из форка**: сборка и загрузочный обработчик отклоняют зеркала основного проекта. Значение `fork_upgrade` по умолчанию — `auto`. См. [Обновление прошивки](firmware_upgrade.md).
- **Раздельные модульные обновления прошивки (`04-modular-updates`)**: слои монтируются только для чтения поверх точно совпадающей `BASE_VERSION`, переопределения приложений содержат только данные, откат срабатывает после двух неподтверждённых загрузок, восстановление через USB выполняет очистку. См. [Раздельные модульные обновления прошивки](modular_updates.md).

## Интерфейс Snapmaker U1 Studio, автономная справка и темы Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- В [настройках прошивки](firmware_config.md) появились тёмная и светлая палитры U1 Studio, адаптивная панель навигации, палитра команд (`/` или `Ctrl+K`/`⌘K`), карточки телеметрии (система, сеть, износ eMMC, память), фильтры по категориям и изменённым значениям, схема перестановки держателей RFID `T0–T3` и панель выполнения с таймером и текущим журналом.
- Добавлена автономная документация. `scripts/build_docs_bundle.py` упаковывает её в `docs-bundle.json` (руководства оператора и полный указатель) и `docs-reference.json` (документация для разработчиков и проектные документы, загружаемые по запросу). Обработчик Markdown, защищённый от XSS и работающий только через DOM, отображает её на странице **Справка и документация** и в контекстной панели справки.
- Добавлены темы U1 Studio для Fluidd и Mainsail (`[web] theme`: `u1-dark`, `u1-light` или `stock`, по умолчанию `u1-dark`). Кнопка аварийной остановки остаётся контрастной и малиновой. Пользовательские переопределения `.theme/` и `.fluidd-theme/` по-прежнему применяются. В обоих приложениях используется логотип `u1.svg` с четырьмя печатающими головками.

## Известные проблемы `2.2.0` в основном проекте {#known-220-upstream-issues}

- **Потеря соединения HelixScreen (`#1012`, `#1021`)**: в открытых задачах основного проекта описаны разрывы соединения (`disconnected`) и сбои подключения и обновления в текущих сборках `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). На этапе 4 добавлен `03-fix-klippy-ready-state.patch` в `12-patch-moonraker` для устранения гонки между `notify_klippy_ready` и `_klippy_started`, которая делала `startup` видимым при уведомлениях о готовности. Проверьте HelixScreen на принтере, прежде чем включать `gui: helixscreen`.
- **Периодические разрывы сети (сообщения о `#973`)**: несколько пользователей сообщили о разрывах Wi-Fi или сети каждые 2–3 минуты и скачках времени отклика выше `3000 ms` в сборках `2.2.0.262`. У других пользователей связь работала нормально. Проверьте стабильность соединения на целевом принтере перед длительной печатью.
- **Настройки TMC и компенсация вибраций двигателей (не проверено)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` и `tmc_current.cfg`) переопределяет параметры драйверов TMC2240/TMC2209 на системных платах с TMC. Настройки скрыты на платах `gd32h757`. См. [Тонкие настройки Klipper](tweaks.md) и [Версии принтера](design/printer_versions.md). Взаимодействие этих настроек с компенсацией вибраций двигателей `2.2.0` на оборудовании не проверялось.
- **Обнаружение налипания филамента с `[camera] internal: paxx12` (не проверено)**: если `[camera] internal` имеет значение `paxx12`, `60-app-camera` запускает `lmd` с `libv4l2-imposter.so` (`1920x1080` NV12 через `/tmp/capture-mipi-raw.sock` и `/dev/video11`). Обнаружение налипания штатным `2.2.0` не проверялось при работе службы подмены камеры `paxx12`.

## Контрольный список проверок безопасности принтера {#printer-safety-verification-checklist}

Выполните эти проверки на испытательном принтере, прежде чем использовать сборку форка для повседневной печати.

### Предстоящие проверки 1.2.0 {#pending-120-checks}

- Проверьте перенос ключей SSH и вход после перезагрузки. Перед возвратом к версии `1.1.0` подготовьте другой способ входа, поскольку эта версия ищет ключи в старом расположении.
- Измерьте частоту кадров встроенной камеры. После сохранения настроек Wi-Fi убедитесь, что доступ к `/oem/.hook-tmp` есть только у `root` и соединение Wi-Fi восстанавливается после перезагрузки.

### Предстоящие проверки 1.1.0 {#pending-110-checks}

Для этих проверок требуется разрешение оператора и физический принтер. Локальные тесты и эмуляция их не заменяют.

- Проверьте вход во Fluidd, защищённые камеры, удалённый экран и настройки прошивки при работающем и остановленном Moonraker. Убедитесь, что восстановление HTTPS и аутентификация клиентов работают.
- Установите модульное обновление поверх более старого образа Base. Проверьте подтверждение, откат после сбоя загрузки, восстановление с USB, повторное подключение к Wi-Fi и права доступа к USB-устройствам.
- Сравните время смены инструмента после неудачного переключения. Проверьте подачу филамента, температуру точного поиска начала координат по Z, очистку сопла, продувку, умную калибровку потока и восстановление настроек вентилятора после завершения и отмены.
- Проверьте охлаждение драйверов на поддерживаемых платах, ручную экспозицию камеры, обнаружение налипания на сопло, языки сенсорного экрана и повторное подключение HelixScreen.
- Запишите пиковое потребление памяти при простое и печати во время передачи файлов через Syncthing. Сравните расход памяти принтера с включённой и выключенной функцией «Спросить ИИ». Память браузера измерьте отдельно.

### Прошивка микроконтроллеров {#mcu-flashing}

- Убедитесь, что целевой профиль (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` и все используемые профили модов) собирается без неточного применения или отклонения патчей.
- Храните заведомо исправный штатный или предыдущий образ `.bin` на USB-накопителе FAT32 для восстановления.
- После локального обновления с USB убедитесь, что `mcu0` и все подключённые микроконтроллеры печатающих головок (`head0`–`head3`) сообщают ожидаемые версии, а Klipper переходит в `ready` без ошибок `check-restore` при загрузке.

### Перемещения {#motion}

- Проверьте поиск начала координат `G28`, парковку и снятие с парковки всех четырёх печатающих головок. Убедитесь, что нет ложных срабатываний датчика парковки (`#938`).
- Проверьте паузу и возобновление при пропущенном объекте (`#869`), а также зазор при паузе и возобновлении пообъектной печати, если высокий объект уже напечатан (`#763`).
- Если на плате с TMC включён `tmc_autotune.cfg` или `tmc_current.cfg`, выполните короткие пробные печати с компенсацией вибраций `2.2.0`. Проверьте, нет ли пропусков шагов, смещения слоёв, необычного шума или нагрева двигателей. Убедитесь, что платы `gd32h757` не загружают конфигурации TMC.

### Температура и вентиляторы {#thermal-and-fans}

- Проверьте точность показаний температуры стола и хотэнда при комнатной и заданной температуре. Убедитесь, что `Heated Bed Type` (`Stock` или `R3men Graphite Bed`) соответствует установленному оборудованию.
- Проверьте изменение скорости вентилятора обдува детали и время срабатывания `M106`/`M107` при смене инструмента (`#787`).
- Проверьте `[fan_generic exhaust_fan]` и `[fan_generic circulation_fan]` (`#963`), а также обнаружение верхней крышки Top Cover при перезапусках Klipper (`#989`).

### Условия запуска печати {#print-start-gating}

- Загрузите файлы G-code во вложенные каталоги, включая файлы с кавычками в метаданных филамента слайсера и с миниатюрами UFP. Убедитесь, что миниатюры и параметры запуска печати разбираются без ошибок (`#750`, `#960`, `#971`).
- Сверьте проверки разных сопел (`#929`) и допуск PCTG для `0.2 mm` (`#930`) с ожидаемым сопоставлением инструментов.
- Убедитесь, что `afc-lite` и полный мод `afc` нельзя включить одновременно (`#962`), и проверьте, что [обработчики печати Klipper](klipper_hooks.md) срабатывают при `PRINT_START`, `PRINT_END` и `CANCEL_PRINT`.

### Потеря доступа по SSH {#ssh-lockout}

- Прежде чем переключаться в режим `pubkey_only` (`#937`), убедитесь, что действующий вход по SSH от root работает и открытые ключи сохраняются после перезагрузки.
- Проверьте вход по ключу в новом сеансе терминала до закрытия действующего сеанса root.
- Убедитесь, что [настройки прошивки](firmware_config.md) доступны по HTTP на случай, если потребуется `Reset Extended to Defaults`.

### Экран {#display}

- Дайте штатному сенсорному экрану несколько раз уснуть и проснуться. Убедитесь, что физический ЖК-экран восстанавливается без чёрного экрана и ошибок DRM/IOMMU (`#896`).
- Убедитесь, что [удалённый доступ к экрану](remote_screen.md) (`/screen/stream`, `#827`) отображает и обновляет кадры при включённой и выключенной физической подсветке.
- При проверке HelixScreen следите за соединениями с Moonraker и Klipper при перезапусках и простое (`#1012`, `#1021`). Оставьте `[camera] internal` в значении `paxx12` или `snapmaker` для запуска `lmd`.

### Идентификация филамента {#filament-identity}

- Убедитесь, что все четыре слота подачи распознают штатные метки Snapmaker и метки OpenRFID после загрузки и перезапуска Klipper (`#1025`). Проверьте порядок физических держателей и работу перестановки (`#942`).
- Проверьте декодирование подтипов Snapmaker (коды `#999` 9–18, `Gradient` = 19 и резервное значение `Basic` для неизвестного подтипа).
- При использовании Spoolman проверьте, что кэш карточек истекает через 14 дней (`#1013`), что связь восстанавливается после перезапуска Spoolman (`#748`) и отражается местоположение загруженной катушки (`#987`).
