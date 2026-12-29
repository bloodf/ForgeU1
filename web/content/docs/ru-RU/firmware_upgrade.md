---
title: "Каналы обновления прошивки"
---

# Каналы обновления прошивки {#firmware-upgrade-channels}

ForgeU1 обновляется напрямую из GitHub Releases репозитория [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) через настройки прошивки и блокирует проверки OTA от Snapmaker и исходного проекта `paxx12`.

## Обновления ForgeU1 через GitHub Releases {#forgeu1-github-releases-updates}

Каждая сборка `bloodf/ForgeU1` (локальная, для запроса на слияние, текущая и релизная) встраивает `https://github.com/bloodf/ForgeU1` в `/etc/FIRMWARE_SOURCE_URL`, исключает `/etc/FIRMWARE_UPGRADE_URL` и отклоняет URL зеркала исходного проекта `paxx12` при сборке (`01_store_version.sh`) и при загрузке (`10-firmware-imposter.sh`). Принтеры, прошитые с устаревшим URL источника `bloodf/SnapmakerU1-Extended-Firmware`, по-прежнему могут скачивать проверенные файлы выпусков из `bloodf/ForgeU1`.

Выберите канал в разделе **Интеграции → Канал обновления прошивки**. Настройка хранится в `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (по умолчанию) — проверяет `rolling`, если `/etc/FULLVERSION` содержит `-develop-`, и `stable` для сборок выпусков.
- **stable** — запрашивает у `https://api.github.com/repos/<owner>/<repo>/releases/latest` последнюю сборку, не помеченную как предварительный выпуск.
- **testing** — запрашивает `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` и выбирает новейший выпуск, который не является черновиком или `rolling`.
- **rolling** — запрашивает у `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` текущую сборку `develop`.
- **none** — отключает проверку обновлений ForgeU1 и скрывает действие **Проверить обновления прошивки**.

Программа обновления запускается из настроек прошивки (`fork-firmware-upgrade.py`), используя `/usr/local/bin/curl` (если установлен) с `--proto =https --proto-redir =https`. Для неё не нужен Snapmaker Cloud, а для смены канала не нужна перезагрузка:

1. Действие **Проверить обновления прошивки** читает `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` или `extended-multiace`) и `/etc/FULLVERSION`, находит файл `U1_<profile>_*_upgrade.bin` для текущего профиля, убеждается, что URL скачивания начинается с разрешённого префикса `bloodf/ForgeU1` или префикса настроенного на устройстве репозитория GitHub, извлекает размер в байтах и сумму SHA256 из таблицы `## Checksums` в примечаниях к выпуску, сравнивает версию выпуска с `/etc/FULLVERSION` и записывает `/run/fork-upgrade/pending.json` в папку с правами `0700`, если доступно обновление.
2. Действие **Установить обновление прошивки** появляется при наличии `/run/fork-upgrade/pending.json`. Оно проверяет, что `pending.json` соответствует `/etc/BUILD_PROFILE` и разрешённому префиксу репозитория `releases/download/` на `github.com`, скачивает найденный файл `.bin` только по HTTPS и сверяет точный размер в байтах и сумму SHA256 с проверенными данными выпуска. При любом несовпадении удаляет временный файл и прерывает операцию. После успешной проверки запускает `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

В настройках прошивки и в API обновления сенсорного экрана абзацы и пункты списка из раздела `## Notice` идут перед списком изменений выпуска. Прочитайте эти предупреждения перед установкой базового образа или модульного слоя.

В сборках с прежним действием **Установить обновление прошивки** принтер проверяет сохранённый URL загрузки перед запуском `curl`. Он принимает только файлы выпусков, доступные по HTTPS в репозитории GitHub, указанном в `/etc/FIRMWARE_SOURCE_URL`. Если файл настроек отсутствует, принтер использует `bloodf/ForgeU1`.

И `firmware-upgrade-install`, и `fork-firmware-upgrade-install` задают `block_while_printing: true`, поэтому настройки прошивки не запускают обновление во время печати.

Реализация приведена в [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware).

О небольших обновлениях (~8–15 МБ) без перепрошивки полного образа `.bin` см. в разделе [Раздельные модульные обновления прошивки](modular_updates.md).

## Прошивка микроконтроллеров {#mcu-firmware}

Заводская прошивка при каждом обновлении прошивает основной микроконтроллер и микроконтроллеры всех печатающих головок. Если включён параметр **Интеграции → Пропускать прошивку актуальных микроконтроллеров** (`[components] skip_current_mcu_flash: true` в `extended/extended2.cfg`), `systemUpgrade.sh` сначала считывает текущую версию каждого микроконтроллера и пропускает те, на которых уже установлена версия из файла обновления. Это ускоряет переход между сборками с одной заводской базой. Микроконтроллеры с другой версией или с недоступной для чтения версией по-прежнему прошиваются.

По умолчанию (`skip_current_mcu_flash: false`) `systemUpgrade.sh` прошивает все микроконтроллеры так же, как заводская прошивка.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

Обновление выполняет прошивка, с которой выполняется переход. Поэтому параметр вступает в силу при следующем обновлении.

Реализация приведена в [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu).

## Адрес OTA для интерфейса сенсорного экрана {#touchscreen-gui-ota-endpoint}

При входе в Snapmaker Cloud заводская прошивка периодически спрашивает у `https://id.snapmaker.com/api/device/firmware/latest`, доступна ли новая сборка.

ForgeU1 перенаправляет проверки обновлений с `unisrv` через `libfirmware-imposter.so` (`10-firmware-imposter.sh`) на `https://forgeu1.vercel.app/api/device/firmware/latest`, если `[components] fork_upgrade` не установлено в `none`. Передаются только параметры сборки без персональных данных: `channel`, `version`, `fullversion` (база `/etc/FULLVERSION`), `build_version` и `build_profile`. `libfirmware-imposter.so` удаляет заголовок `Authorization` как из перенаправленного запроса `/latest`, так и из последующих запросов к тому же источнику, например `/api/device/firmware/upgrade_desc` и `/api/device/firmware/current`.

ForgeU1 исключает `/etc/FIRMWARE_UPGRADE_URL`, скрывает устаревшую настройку `components.upgrade` в настройках прошивки и отклоняет URL зеркал `paxx12` / `snapmakeru1-extended-firmware.pages.dev` при сборке и при загрузке.
