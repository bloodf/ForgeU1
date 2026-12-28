---
title: "Notifiche push"
---

# Notifiche push {#push-notifications}

Notifiche di stampa, avanzamento, errori e filamento con immagini della fotocamera, inviate tramite ntfy, Pushover, Gotify, Telegram, Discord, email o webhook. Il testo e l'immagine di ogni notifica sono modificabili e puoi aggiungerne di personalizzate.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*Notifica di stampa completata*

[pushraker](https://github.com/noon92/pushraker) è integrato nel firmware, ma non invia nulla finché non viene configurato: apri **Push Notifications** dall'elenco Links in cima a [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*Editor dei modelli di notifica*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*Filamento insufficiente via email*

## Problemi noti {#known-issues}

1. Bug (fino a `pushraker` 0.4.7): se l'email è abilitata come unica destinazione delle notifiche, l'interfaccia delle impostazioni rifiuta il salvataggio.  
   Soluzione temporanea: abilita le notifiche push sotto `Push`, aggiungi un server `ntfy` fittizio, come `https://example.invalid`, oppure fai clic su `Use public server`, quindi disabilita le notifiche push e salva. Nessuna notifica verrà inviata tramite ntfy (confermato dai log).

## Documentazione pushraker {#pushraker-documentation}

- [Configurazione](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Scelta di un servizio](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Modifica delle notifiche](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Notifiche personalizzate](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Risoluzione dei problemi](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Guida completa](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Domande e idee: il [canale pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) sul Discord Snapmaker.
