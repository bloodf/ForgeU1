---
title: "Notificaciones push"
---

# Notificaciones push {#push-notifications}

Notificaciones de impresión, progreso, errores y filamento con capturas de cámara, enviadas mediante ntfy, Pushover, Gotify, Telegram, Discord, correo electrónico o un webhook. Puede editar el texto y la imagen de cada notificación y añadir sus propias notificaciones.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*Notificación de impresión completada*

[pushraker](https://github.com/noon92/pushraker) está integrado en el firmware, pero no envía nada hasta que lo configure: abra **Notificaciones push** desde la lista de enlaces en la parte superior de [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*Editor de plantillas de notificación*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*Filamento insuficiente por correo electrónico*

## Problemas conocidos {#known-issues}

1. Error (hasta `pushraker` 0.4.7): Si el correo electrónico está activado como único destino de notificaciones, la interfaz de configuración no permite guardar.  
   Solución alternativa: Active las notificaciones push en `Push`, añada un servidor `ntfy` ficticio, como `https://example.invalid`, o haga clic en `Use public server`; después desactive las notificaciones push y haga clic en guardar. No se enviará ninguna notificación mediante ntfy (confirmado en los registros).

## Documentación de pushraker {#pushraker-documentation}

- [Configuración](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Elegir un servicio](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Editar notificaciones](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Notificaciones personalizadas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Solución de problemas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Guía completa](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Preguntas e ideas: el [canal de pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) en el Discord de Snapmaker.
