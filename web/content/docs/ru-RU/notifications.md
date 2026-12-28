---
title: "Push-уведомления"
---

# Push-уведомления {#push-notifications}

Уведомления о ходе и завершении печати, ошибках и филаменте со снимками камеры. Их можно отправлять через ntfy, Pushover, Gotify, Telegram, Discord, электронную почту или вебхук. Текст и изображение каждого уведомления можно менять. Можно добавлять свои уведомления.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Уведомление о завершении печати в приложении ntfy со снимком до парковки головки">

*Уведомление о завершении печати*

[pushraker](https://github.com/noon92/pushraker) встроен в прошивку, но не отправляет уведомления без настройки. Откройте **Push-уведомления** в списке ссылок вверху [настроек прошивки](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="Редактор уведомления о начале печати: заголовок, текст, доступные переменные, изображение и предпросмотр">

*Редактор шаблонов уведомлений*

<img src="screenshots/pushraker-email.png" width="600" alt="Письмо о нехватке филамента со списком катушек в порядке их использования принтером">

*Уведомление по электронной почте о нехватке филамента*

## Известные проблемы {#known-issues}

1. Ошибка (до `pushraker` 0.4.7 включительно): интерфейс не сохраняет настройки, если уведомления настроены только по электронной почте.\
   Обходной способ: включите push-уведомления в `Push`, добавьте фиктивный сервер `ntfy`, например `https://example.invalid`, или нажмите `Use public server`. Затем выключите push-уведомления и сохраните настройки. Через ntfy уведомления не отправляются. Это проверено по журналам.

## Документация pushraker {#pushraker-documentation}

- [Настройка](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Выбор службы](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Редактирование уведомлений](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Свои уведомления](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Устранение неполадок](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Полное руководство](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Вопросы и идеи можно обсуждать в [канале pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) на сервере Snapmaker в Discord.
