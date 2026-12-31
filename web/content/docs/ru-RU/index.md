---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Последний выпуск](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Предварительный выпуск](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) — открытая модульная прошивка для 3D-принтера Snapmaker U1 с четырьмя печатающими головками, основанная на заводской прошивке `2.2.0.262`. Документация доступна на [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 — форк [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) с лицензией `GPL-3.0-or-later`. ForgeU1 — независимый проект, не связанный со Snapmaker.

![Настройки прошивки ForgeU1 в интерфейсе Studio](screenshots/firmware-config.png)

> **Предупреждение**. Установка сторонней прошивки сама по себе не лишает изделие гарантии. Однако гарантия не покрывает повреждения, вызванные установкой или использованием сторонней прошивки либо связанные с ними. Используйте на свой страх и риск. Подробности см. в [условиях использования Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> Сторонняя прошивка предназначена для пользователей с соответствующими техническими знаниями. Прежде чем продолжить, убедитесь, что понимаете последствия.

## Начало работы {#getting-started}

### Установка {#installation}

Скачайте прошивку со страницы [выпусков ForgeU1](https://github.com/bloodf/ForgeU1/releases). Прочитайте [примечания к выпуску](https://github.com/bloodf/ForgeU1/releases/latest) и следуйте [руководству по установке](install.md).

Откройте **Справка и документация** в [настройках прошивки](firmware_config.md), чтобы читать руководства на английском без интернета. Сайт, настройки прошивки и управление филаментом поддерживают 15 языков.

### Плагины для работы с ForgeU1 {#companion-plugins}

Используйте с ForgeU1 [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) и [PeekForge](https://github.com/bloodf/peekforge). См. [Плагины и инструменты](plugins.md).

### Сборка из исходного кода {#building-from-source}

Инструкции для Docker приведены в [руководстве по сборке](development.md). Сайт документации на Next.js для Vercel использует `web/`.

## Сообщество {#community}

Присоединяйтесь к [Discord Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) и откройте канал **#u1-printer**, чтобы общаться с другими пользователями ForgeU1, делиться опытом и получать помощь.

## Возможности {#features}

**Веб-интерфейс, API и настройки:**

- [Настройки прошивки](firmware_config.md) — настройте ForgeU1 через веб-интерфейс U1 Studio, документацию на принтере или `extended2.cfg`
- [API и контракты ForgeU1](u1_apis.md) — согласование возможностей, API RFID, камер, состояния и ИИ, планирование заданий печати, выдержка при заданной температуре, тихий режим и предпечатные проверки
- [Раздельные модульные обновления](modular_updates.md) — обновляйте слои расширений (~8–15 МБ) и автономные приложения без перепрошивки базового `.bin`
- [Fluidd или Mainsail](firmware_config.md#web) (на выбор) — выберите веб-интерфейс с темами Snapmaker U1 Studio
- [Каналы обновления прошивки](firmware_upgrade.md) — обновляйте напрямую из GitHub Releases ForgeU1 с проверкой SHA-256
- [Имя хоста принтера](hostname.md) — используйте имя принтера или своё значение в DHCP и локальном DNS
- [Плагины и инструменты](plugins.md) — плагины OrcaSlicer, оборудование и программы для работы с ForgeU1

**Камера и мультимедиа:**

- [Поддержка камер](camera_support.md) — аппаратное ускорение обработки изображения и трансляция по WebRTC для встроенной камеры и USB-камер
- [Удалённый экран](remote_screen.md) — просматривайте экран принтера и управляйте им удалённо. Доступен режим только для просмотра
- [Интерфейс сенсорного экрана HelixScreen](helixscreen.md) — замените заводской интерфейс сторонним интерфейсом Klipper HelixScreen
- [Переводы сенсорного интерфейса](touchscreen_translations.md) — выбор польского, итальянского или португальского, загрузка своего перевода.
- [HTTPS](https.md) — настройка серверных сертификатов и необязательной аутентификации клиентов.
- [Syncthing](syncthing.md) — синхронизация выбранных папок между доверенными устройствами.
- [Спросить ИИ](assistant.md) — проверка состояния принтера и поиск в локальной документации с возможностью использовать модель браузера.
- Поддержка таймлапсов — записывайте таймлапсы печати с автоматической очисткой
- [Инструмент восстановления таймлапсов](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) — восстанавливайте таймлапсы, которые не воспроизводятся

**Настройка Klipper:**

- [Подключение пользовательских настроек Klipper и Moonraker](klipper_includes.md) — добавляйте свои файлы настроек через Fluidd/Mainsail
- [Обработчики этапов печати Klipper](klipper_hooks.md) — реагируйте на `PRINT_START`, `PRINT_END` и `CANCEL_PRINT` без изменения заводских макросов
- [Коррекция перекоса](skew_correction.md) — компенсируйте отклонение осей XY от прямого угла с помощью `skew_correction` в Klipper и обработчика печати
- [Дополнительные настройки Klipper](tweaks.md) — экспериментальные [оптимизация драйверов TMC](tweaks.md#tmc-autotune), [пониженный ток](tweaks.md#tmc-reduced-current), [выбор нагреваемого стола](tweaks.md#heated-bed-type) и [обработка объектов для адаптивной карты высот](tweaks.md#object-processing-for-adaptive-mesh)
- [Заглушка AFC-Lite](afc-lite.md) — экспериментальный слой совместимости с интерфейсом AFC для Fluidd/Mainsail
- [Anycubic ACE через multiACE](multiace.md) — экспериментальная поддержка Anycubic ACE в профиле выпуска `extended-multiace`
- [Нагреватель камеры Panda Breath](panda_breath.md) — интеграция нагревателя камеры мощностью 300 Вт и воздушного фильтра BIQU Panda Breath через `heater_generic` в Klipper
- [Устройства подачи филамента](filament_feeders.md) — выбор устройства подачи, в том числе увеличение длины предварительной подачи для [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) без ручного редактирования `filament_feed.py` или `printer.cfg`
- [Обход неисправной печатающей головки](faulty_toolhead.md) — временный обход одного неисправного термистора, чтобы продолжить печать остальными головками
- [Смена головки во время печати](switch_print_extruder.md) — ручной перенос текущей печати на другую головку с помощью `SWITCH_PRINT_EXTRUDER`
- [Резервная головка](backup_toolhead.md) — продолжение печати другой головкой, если катушка застряла или закончилась
- [Поддержка меток RFID для филамента](design/rfid.md) — поддержка NTAG213/215/216 в [формате OpenSpool](design/openspool.md)
- [Альтернативное распознавание филамента](design/rfid.md#enabling-openrfid) — альтернативные способы распознавания с расширенной поддержкой катушек и меток Bambu, Creality, Anycubic и других производителей
- [Интеграция Spoolman](spoolman.md) — автоматическая синхронизация сведений о филаменте и отслеживание катушек через Spoolman с поиском по ID катушки или UID карты RFID. Для маркировки и привязки катушек доступны [приложения сообщества](spoolman.md#apps)
- [Руководство по меткам NFC и настройке Spoolman](nfc_spoolman_setup.md) — пошаговая инструкция по маркировке катушек и их отслеживанию в Spoolman

**Мониторинг и уведомления:**

- [Мониторинг](monitoring.md) — интеграция с Prometheus, Home Assistant, DataDog и другими системами мониторинга
- [Push-уведомления](notifications.md) — уведомления о печати, ходе задания и ошибках со снимками с камеры и кодами ошибок через [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, электронную почту или вебхук. Настраиваются в настройках прошивки
- Уведомления Moonraker через Apprise — отправляйте уведомления о печати в Discord, Telegram, Slack и более 90 других служб ([свои обработчики уведомлений](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Удалённый доступ:**

- [Удалённый доступ по VPN](vpn.md) — защищённый удалённый доступ через Tailscale
- [Облачный удалённый доступ](cloud.md) — облачная служба удалённого доступа для 3D-принтеров

## Поддержка {#support}

Сообщайте о [проблемах ForgeU1](https://github.com/bloodf/ForgeU1/issues) на GitHub. Список участников выпуска приведён в [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md).
