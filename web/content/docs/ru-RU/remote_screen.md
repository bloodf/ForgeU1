---
title: "Удалённый доступ к экрану"
---

# Удалённый доступ к экрану {#remote-screen-access}


Просматривайте сенсорный экран принтера и управляйте им удалённо из браузера.

## Возможности {#features}

- Дублирование всего экрана с поддержкой сенсорного управления.
- Работает в браузерах компьютеров, планшетов и телефонов.
- Использует аутентификацию Fluidd или Mainsail.
- Поддержка прогрессивного веб-приложения (PWA).

## Доступ {#access}

После включения: `http://<printer-ip>/screen/`

## Включение удалённого экрана {#enabling-remote-screen}

Удалённый экран по умолчанию выключен.

### Через веб-интерфейс настроек прошивки (рекомендуется) {#using-firmware-config-web-ui-preferred}

В веб-интерфейсе [настроек прошивки](firmware_config.md) откройте раздел «Веб» и включите удалённый доступ к экрану.

### Ручная настройка {#manual-setup-advanced}

**Шаг 1.** В `/home/lava/printer_data/config/extended/extended2.cfg` задайте для remote_screen значение true:
```ini
[web]
remote_screen: true
```

**Шаг 2.** В `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` задайте для enabled значение true:
```ini
[webcam gui]
enabled: true
```

**Шаг 3.** Перезагрузите принтер, чтобы применить изменения.

**Редактирование через Fluidd или Mainsail:**
1. Включите **Advanced Mode** в настройках принтера.
2. Откройте вкладку конфигурации Fluidd или Mainsail.
3. Измените файлы конфигурации.
4. Сохраните файлы и перезагрузите принтер.

**Редактирование по SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Диагностика {#troubleshooting}

**Удалённый экран недоступен:**
- Проверьте, включён ли удалённый экран в обоих файлах конфигурации.
- Перезагрузите принтер после включения.
- Проверьте, работают ли веб-интерфейсы Fluidd и Mainsail.

**Изображение на экране зависло:**
- Обновите страницу браузера.
- Проверьте, реагирует ли физический экран принтера.
- Перезапустите службу: `ssh lava@<printer-ip>`, затем `sudo /etc/init.d/S99fb-http restart`.

## Режим просмотра {#view-only-mode}

В разделе **Веб** [настроек прошивки](firmware_config.md) переключите **Режим удалённого экрана** между `Control (Touch Enabled)` и `View Only (Touch Blocked)`. Значение сохраняется в `[web] remote_screen_view_only` файла `extended2.cfg` и управляет `/run/remote-screen-view-only`:

- `GET /screen/mode` возвращает `{"view_only":true}` или `{"view_only":false}` после аутентификации.
- В режиме просмотра `/screen/touch` возвращает `403`, а `/screen/snapshot` и `/screen/stream` продолжают передавать кадры.

## Технические подробности {#technical-details}

Легковесный HTTP-сервер на Python (`fb-http.py`) делает снимки кадрового буфера и обрабатывает касания. Доступ к нему идёт через nginx. Подробнее о реализации см. [README слоя расширений](../overlays/firmware-extended/61-app-remote-screen/README.md).
