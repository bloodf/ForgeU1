---
title: "Notifications push"
---

# Notifications push {#push-notifications}

Notifications d’impression, de progression, d’erreur et de filament avec captures de caméra, envoyées via ntfy, Pushover, Gotify, Telegram, Discord, courriel ou webhook. Le texte et l’image de chaque notification peuvent être modifiés et vous pouvez ajouter les vôtres.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*Notification de fin d’impression*

[pushraker](https://github.com/noon92/pushraker) est intégré au firmware, mais rien n’est envoyé tant que vous ne l’avez pas configuré : ouvrez **Push Notifications** dans la liste Links en haut de [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*Éditeur de modèle de notification*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*Filament insuffisant par courriel*

## Problèmes connus {#known-issues}

1. Bogue (jusqu’à `pushraker` 0.4.7) : si le courriel est la seule destination de notification activée, l’interface de paramètres refuse l’enregistrement.  
   Contournement : activez les notifications push sous `Push`, ajoutez un serveur `ntfy` fictif, par exemple `https://example.invalid`, ou cliquez simplement sur `Use public server`, puis désactivez les notifications push et enregistrez. Aucune notification ne sera envoyée via ntfy (confirmé par les journaux).

## Documentation pushraker {#pushraker-documentation}

- [Configuration](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Choisir un service](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Modifier les notifications](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Notifications personnalisées](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Dépannage](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Guide complet](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Questions et idées : le [canal pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) sur le Discord Snapmaker.
