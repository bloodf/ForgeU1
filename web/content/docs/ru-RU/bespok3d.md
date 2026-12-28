---
title: "Плагины Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Плагины Bespok3d {#bespok3d-plugins}

ForgeU1 включает `bespok3d-pkg` — независимо разработанный менеджер пакетов под GPL-3.0. Он позволяет просматривать и устанавливать совместимые плагины сообщества `.b3` из каталога [Bespok3d](https://github.com/Bespok3d) прямо в настройках прошивки.

Формат `.b3` и индекс поддерживают участники Bespok3d на условиях `AGPL-3.0-or-later`. В ForgeU1 не входят исходный код Bespok3d и архивы `.b3`. Принтер скачивает пакеты по запросу через HTTPS.

## Как это работает в ForgeU1 {#how-it-works-on-forgeu1}

Откройте **Обновления и плагины** в [настройках прошивки](firmware_config.md) и выберите раздел **Bespok3d**:

1. Нажмите **Обновить каталог**, чтобы получить `index.json` из `Bespok3d/main-index`.
2. Просмотрите записи с отметкой **Совместимо**, например `panda-pwr`, `u1-audio` или `layer-intervalometer`.
3. Устанавливайте, обновляйте и удаляйте плагины и управляйте их службами (`start`, `stop`, `restart`) прямо из веб-интерфейса.

ForgeU1 сохраняет заводской `S90lmd` и запускает фоновые службы плагинов под управлением `S99bespok3d-plugins` с ограничением памяти cgroup `96M` и необязательным контролем через `fake-service`.

## Защита от конфликтов и проверки {#conflict-guards-and-verification}

Перед установкой любого архива `.b3` программа `bespok3d-pkg`:

- Отклоняет плагины, уже встроенные в ForgeU1, в том числе `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` и `rfid-*`.
- Отклоняет разницы `install.instrument`, размещение в `kernel-module` и конфликты с путями, которые не принадлежат пакету.
- Отклоняет URL без HTTPS, слишком большие архивы (`> 48 MB`), абсолютные пути, переходы по `..`, символические ссылки в ZIP и файлы, отсутствующие в `manifest.json["files"]` (кроме `manifest.json` и `manifest.json.sig`).
- Сверяет контрольную сумму `fingerprint` для обнаружения изменений в каталоге, если она есть, и проверяет каждую запись `sha256` из `manifest.json["files"]`. Отдельные подписи GPG (`manifest.json.sig`) пока не проверяются.

Каждый установленный файл и описание службы записываются в `/oem/bespok3d/installed/<name>.json`. При удалении плагина все созданные символические ссылки и описания удаляются.

## Требование активного модульного слоя и проверки nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Доступные для записи оверлеи rootfs.** Для размещения в `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) или `/home/lava/moonraker/moonraker/components` (`moonraker-component`) нужен активный [модульный слой расширений](modular_updates.md), чтобы `extended-module boot-activate` смонтировал эти папки с доступным для записи `overlayfs` на tmpfs. При загрузке базового SquashFS без активного модульного слоя папки остаются доступны только для чтения. `bespok3d-pkg` отклоняет установку при предварительной проверке записи.
- **Проверка nginx.** `bespok3d-pkg` проверяет конфигурацию nginx командой `nginx -t` при установке и обновлении, откатывая изменения при ошибке. Проверка выполняется и во время `S49zbespok3d-relink` при загрузке. Если `/var/log/nginx` или `/var/cache/nginx` нет, они создаются. Если проверка не проходит, ссылки на фрагменты `bespok3d-*` удаляются, чтобы `S50nginx` мог запуститься. После установки или удаления работающий `nginx` автоматически не перечитывает конфигурацию. Перезагрузите конфигурацию `S50nginx` или перезагрузите принтер, чтобы добавить или удалить маршруты.

## Настройка {#configuration}

Включайте и отключайте поддержку плагинов Bespok3d через **Настройки → Интеграции → Плагины Bespok3d (.b3)** или в `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

Команды на принтере:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
