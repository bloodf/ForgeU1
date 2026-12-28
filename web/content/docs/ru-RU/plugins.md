---
title: "Плагины и инструменты"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Плагины и инструменты {#companion-plugins-and-tools}

Эти плагины с открытым исходным кодом и аппаратные инструменты предназначены для работы с **ForgeU1** и Snapmaker U1.

## Плагины OrcaSlicer {#orcaslicer-plugins}

| Проект | Назначение | Совместная работа с ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Плагин OrcaSlicer 2.5+ для подготовки печати с назначением головок, видеопотоками камер, профилями филамента RFID, синхронизацией Spoolman, управлением файлами и настройками прошивки | Читает `GET /firmware-config/api/capabilities` и использует [API Wave 7](u1_apis.md) (аутентификация через `X-Api-Key`, Bearer, cookie или `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Инвентарь Spoolman для OrcaSlicer с автоматической синхронизацией профилей филамента и текущих слотов принтера | Работает вместе со [SpoolLink](spoolman.md), чтобы профили слайсера соответствовали загруженным катушкам |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Рассчитывает себестоимость каждой пластины с учётом цены филамента из Spoolman, энергии, работы, сборов, цен на партии и смет | Читает цены филамента из того же экземпляра Spoolman, который использует ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Создаёт карманы для магнитов и меток NFC с автоматическими паузами печати в OrcaSlicer 2.5+ | Работает с `PAUSE`/`RESUME` в Klipper и безопасной паузой ForgeU1 при пообъектной печати |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Раскладывает детали на печатной пластине по их фактической геометрии так, чтобы выступы занимали выемки соседних деталей | Работает целиком в слайсере и совместим с заданиями ForgeU1 |

## Оборудование и программы для компьютера {#companion-hardware-and-desktop-tools}

| Проект | Назначение | Совместная работа с ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Открытые весы для филамента на ESP32-S3 с NFC, локальным веб-инвентарём, необязательной интеграцией Spoolman и моделями для печати | Отслеживает остаток филамента по массе и метки вместе с [OpenRFID](design/rfid.md#enabling-openrfid) и [Spoolman](spoolman.md) в ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Расширение быстрого просмотра macOS для Markdown и файлов CAD и 3D-печати (STL, многоцветные 3MF, STEP, IGES, GLB, OBJ) | Локально показывает экспортированные пластины U1 и руководства из репозитория на macOS |

## Использование U1 Control с ForgeU1 {#using-u1-control-with-forgeu1}

1. Установите [U1 Control](https://github.com/bloodf/u1control) в OrcaSlicer 2.5+.
2. Укажите адрес принтера (`http://<printer-ip>`).
3. Если в [настройках прошивки](firmware_config.md) включён параметр **Требовать вход** (`force_logins: true`), укажите ключ API Moonraker (`X-Api-Key`) или войдите, чтобы пройти проверки аутентификации nginx для `/firmware-config/`, `/screen/` и `/webcam*/`.
4. `u1control` вызывает `GET /firmware-config/api/capabilities`, чтобы определить `brand: "ForgeU1"`, версию активного слоя, камеры, интерфейс экрана, режим только для просмотра и доступные адреса API.

Полный список адресов API см. в разделе [API и контракты ForgeU1](u1_apis.md).
