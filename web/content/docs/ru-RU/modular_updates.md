---
title: "Раздельные модульные обновления прошивки"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Раздельные модульные обновления прошивки {#split-modular-firmware-updates}

ForgeU1 делит обновления на три слоя. После установки базового `.bin` расширения и комплектные приложения можно обновлять отдельно через [выпуски ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Слои {#layers}

| Слой | Файл выпуска | Обычный размер | Когда обновляется |
|---|---|---|---|
| Базовый `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 МБ | Новая версия заводской ОС Snapmaker, обновление ядра или модулей, прошивка микроконтроллеров либо изменение скриптов ранней загрузки и восстановления |
| Слой расширений | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 МБ | Интерфейс и сервер настроек прошивки, SpoolLink, управление филаментом, настройки OpenRFID, Fluidd/Mainsail, фрагменты конфигурации nginx, обработчики и исправленные файлы Python Klipper/Moonraker |
| Автономные приложения | `U1_apps_manifest_<version>.json` + `extended-pkg` | По 2–25 МБ | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Манифест обновляет только приложения, описанные в установленном базовом образе. Для [Syncthing](syncthing.md) нужна ForgeU1 Base `v1.1.0` или новее, а для MultiACE — профиль `extended-multiace`.

Основная загрузка, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` и скрипты восстановления всегда остаются в базовом образе SquashFS только для чтения. Модульный слой не может их перезаписать.

## Как это работает {#how-it-works}

1. В настройках прошивки (**Обзор** или **Обновления и резервное копирование**) нажмите **Проверить обновление модульного слоя** (используется `[components] fork_upgrade`, по умолчанию `auto`).
   - Если в выпуск входит `U1_apps_manifest_<version>.json`, `extended-module` проверяет префикс URL репозитория, размер в байтах и сумму SHA256, сверяет имя хоста HTTPS каждой записи с базовым описанием пакета и записывает в `/oem/modules/extended-pkg/<name>.override` переопределения, содержащие только данные.
   - Если в выпуск входит `U1_layer_<profile>_<version>.tar.gz`, соответствующий `/etc/BUILD_PROFILE` и имеющий более новую версию, `extended-module` записывает `/run/modular-upgrade/pending-layer.json`.
2. Нажмите **Установить модульный слой расширений**. Принтер скачает слой, проверит размер и SHA256, безопасно распакует его в `/oem/modules/extended/layer-<version>`, проверит `manifest.json` (`profile` и `base_version`), атомарно обновит символические ссылки `active`/`previous` и перезагрузится.
3. При загрузке `S49modular-layer` запускает `extended-module boot-activate` после `S49extended-config` и перед `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` и `S90lmd`.
   - Монтирование с привязкой только для чтения заменяет `bind_dirs` и `bind_files`, за исключением `etc/nginx/fluidd.d`. Для этой папки сначала пробуется доступный для записи `overlayfs` на tmpfs, чтобы `bespok3d-pkg` смог создать символические ссылки `web-location`. Если `overlayfs` недоступен, используется монтирование с привязкой только для чтения.
   - Для `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) сначала пробуется доступный для записи `overlayfs` на tmpfs, затем `overlayfs` только для чтения. Если `overlayfs` недоступен, каждый файл монтируется отдельно с привязкой только для чтения.
4. `S99modular-confirm` выполняет фоновую проверку (30 попыток с интервалом 3 с, всего около 90 с). Запускает `extended-module confirm-boot`, когда Moonraker отвечает HTTP `200` или `401` на `http://127.0.0.1:7125/server/info`, настройки прошивки отвечают HTTP `200` на `http://127.0.0.1:9091/api/enabled` (когда `[web] firmware_config` равно `true` и существует `/oem/printer_data/.fluidd`), а Klipper (`klippy.py`) запущен. Проверка не требует состояния Klipper `ready` и не проверяет `S50nginx` и `S90lmd`. Если другая служба не работает при успешных проверках, выполните **Откатить модульный слой** или вручную запустите `extended-module rollback`.

## Безопасность и восстановление {#safety-and-recovery}

- **Привязка к версии базы.** Для слоя требуется точное совпадение `/etc/BASE_VERSION`. При установке более нового полного `.bin` с другой версией базы `boot-activate` отключит устаревший слой и загрузится с чистой базой.
- **Защита от цикла загрузки.** Если при двух последовательных загрузках не удаётся достичь `confirm-boot`, `S49modular-layer` автоматически откатывает `active` на `previous`. Если `previous` отсутствует, слой отключается для загрузки с базы.
- **Ручной откат.** Нажмите **Откатить модульный слой** в настройках прошивки или выполните `extended-module rollback` по SSH.
- **Восстановление через USB.** `extended-recover.txt` очищает `active`, `.boot-pending` и `/oem/modules/extended-pkg/*.override`. `full-recover.txt` полностью удаляет `/oem/modules`.
- **Защита при переопределении.** `extended-pkg` никогда не выполняет `source` для файлов `.override`. Он разбирает только `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 шестнадцатеричных символа) и `PKG_STRIP_COMPONENTS` (`0` или `1`).

## Локальная сборка файлов модульного обновления {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Отключение модульных обновлений {#disabling-modular-updates}

Установите **Интеграции → Модульные обновления (слой и приложения)** в положение **Отключено** (`[components] modular_updates: false` в `extended2.cfg`).
