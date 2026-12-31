---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Ultima release](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Versione preliminare](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) è un firmware personalizzato modulare open source per la stampante 3D Snapmaker U1 a 4 testine, basato sul firmware originale `2.2.0.262`. La documentazione è disponibile su [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 è un fork di [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) distribuito con licenza `GPL-3.0-or-later`. ForgeU1 è indipendente e non è affiliato a Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Attenzione**: sebbene l'installazione di firmware personalizzato non annulli automaticamente la garanzia del prodotto, eventuali danni causati dall'installazione o dall'uso del firmware personalizzato o a essi attribuibili non sono coperti dalla garanzia. L'uso è a proprio rischio. Consulta le [condizioni d'uso Snapmaker](https://www.snapmaker.com/terms-of-use) per i dettagli.
>
> Il firmware personalizzato è destinato a utenti con adeguate conoscenze tecniche. Assicurati di comprenderne le implicazioni prima di procedere.

## Per iniziare {#getting-started}

### Installazione {#installation}

Scarica il firmware dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases). Leggi le [note di rilascio](https://github.com/bloodf/ForgeU1/releases/latest) e segui la [guida all'installazione](install.md).

Apri **Help & Docs** in [Firmware Config](firmware_config.md) per leggere le guide inglesi offline. Il sito web, Firmware Config e Filament Manager supportano 15 lingue.

### Plugin complementari {#companion-plugins}

Abbina ForgeU1 a [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) e [PeekForge](https://github.com/bloodf/peekforge). Vedi [Plugin e strumenti complementari](plugins.md).

### Compilazione dai sorgenti {#building-from-source}

Consulta la [guida alla compilazione](development.md) per le istruzioni Docker. Il sito di documentazione Next.js per Vercel usa `web/`.

## Comunità {#community}

Unisciti al [Discord Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) e visita il canale **#u1-printer** per contattare altri utenti ForgeU1, condividere esperienze e ricevere aiuto.

## Funzionalità {#features}

**Web, API e configurazione:**

- [Configurazione firmware](firmware_config.md) - Personalizza ForgeU1 tramite l'interfaccia web U1 Studio, la documentazione offline o `extended2.cfg`
- [API e contratti ForgeU1](u1_apis.md) - Scambio delle capacità, API RFID/telecamera/stato/IA, pianificatore di stampa, stabilizzazione termica, modalità silenziosa e controlli preliminari
- [Aggiornamenti modulari separati](modular_updates.md) - Aggiorna livelli estesi (~8–15 MB) e app autonome senza reinstallare la base `.bin`
- [Fluidd o Mainsail](firmware_config.md#web) (selezionabile) - Scegli l'interfaccia web preferita con i temi Snapmaker U1 Studio
- [Canali di aggiornamento firmware](firmware_upgrade.md) - Aggiorna direttamente dalle release GitHub ForgeU1 con verifica SHA-256
- [Nome host della stampante](hostname.md) - Imposta il nome host DHCP e DNS locale dal nome della stampante o da un valore personalizzato
- [Plugin e strumenti complementari](plugins.md) - Plugin OrcaSlicer e strumenti hardware/desktop complementari per ForgeU1

**Telecamere e contenuti multimediali:**

- [Supporto telecamere](camera_support.md) - Sistema telecamere con accelerazione hardware e streaming WebRTC per telecamere interne e USB
- [Schermo remoto](remote_screen.md) - Visualizza e controlla da remoto lo schermo della stampante, con modalità opzionale di sola visualizzazione
- [Interfaccia touchscreen HelixScreen](helixscreen.md) - Sostituisci l'interfaccia touchscreen originale con l'interfaccia Klipper HelixScreen di terze parti
- [Traduzioni touchscreen](touchscreen_translations.md) - Scegli polacco, italiano o portoghese, oppure carica una traduzione personalizzata
- [HTTPS](https.md) - Configura certificati server e autenticazione client facoltativa
- [Syncthing](syncthing.md) - Sincronizza cartelle selezionate con dispositivi attendibili
- [Ask AI](assistant.md) - Controlla lo stato della stampante e trova guide locali con un modello browser facoltativo
- Supporto timelapse - Registra timelapse delle stampe con pulizia automatica
- [Strumento di recupero timelapse](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Recupera video timelapse non riproducibili

**Personalizzazione Klipper:**

- [Include personalizzati Klipper e Moonraker](klipper_includes.md) - Aggiungi file di configurazione personalizzati tramite Fluidd/Mainsail
- [Hook di stampa Klipper](klipper_hooks.md) - Reagisci a `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` senza modificare le macro originali
- [Correzione dello skew](skew_correction.md) - Correggi un telaio XY fuori squadra con `skew_correction` di Klipper e un hook di stampa
- [Modifiche Klipper](tweaks.md) - [Ottimizzazioni driver TMC](tweaks.md#tmc-autotune), [corrente ridotta](tweaks.md#tmc-reduced-current), [selezione piano riscaldato](tweaks.md#heated-bed-type) ed [elaborazione oggetti per mesh adattiva](tweaks.md#object-processing-for-adaptive-mesh) sperimentali
- [Stub AFC-Lite](afc-lite.md) - Livello sperimentale di compatibilità dell'interfaccia AFC per Fluidd/Mainsail
- [Anycubic ACE tramite multiACE](multiace.md) - Supporto sperimentale Anycubic ACE nel profilo di release `extended-multiace`
- [Riscaldatore camera Panda Breath](panda_breath.md) - Integrazione del riscaldatore camera e filtro dell'aria BIQU Panda Breath da 300 W tramite `heater_generic` di Klipper
- [Alimentatori di filamento](filament_feeders.md) - Selezione della configurazione degli alimentatori, incluso un precaricamento più lungo per [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) senza modificare manualmente `filament_feed.py` o `printer.cfg`
- [Esclusione testina guasta](faulty_toolhead.md) - Esclusione temporanea di un termistore guasto per continuare a usare le altre testine
- [Cambiare testina durante la stampa](switch_print_extruder.md) - Sposta manualmente una stampa in corso su un'altra testina con `SWITCH_PRINT_EXTRUDER`
- [Testina di riserva](backup_toolhead.md) - Continua una stampa con un'altra testina quando una bobina si blocca o finisce
- [Supporto tag RFID per filamento](design/rfid.md) - Supporto NTAG213/215/216 per il [formato OpenSpool](design/openspool.md)
- [Rilevamento filamento alternativo](design/rfid.md#enabling-openrfid) - Implementazioni di rilevamento alternative con supporto esteso a bobine e tag Bambu, Creality, Anycubic e altri
- [Integrazione Spoolman](spoolman.md) - Sincronizzazione automatica dei metadati del filamento e tracciamento delle bobine tramite Spoolman, con identificazione per ID o UID della scheda RFID e [app complementari della comunità](spoolman.md#apps) per etichettare e collegare le bobine
- [Guida alla configurazione di tag NFC e Spoolman](nfc_spoolman_setup.md) - Guida passo passo per etichettare le bobine e tracciarle in Spoolman

**Monitoraggio e notifiche:**

- [Monitoraggio](monitoring.md) - Integrazione con Prometheus, Home Assistant, DataDog e altri sistemi di monitoraggio
- [Notifiche push](notifications.md) - Notifiche di stampa, avanzamento ed errori con istantanee della telecamera e codici di errore tramite [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, email o webhook, configurate in Firmware Config
- Notifiche Moonraker Apprise - Invia notifiche di stampa a Discord, Telegram, Slack e oltre 90 servizi ([notificatori personalizzati](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Accesso remoto:**

- [Accesso remoto VPN](vpn.md) - Accesso remoto sicuro tramite Tailscale
- [Accesso remoto cloud](cloud.md) - Servizio cloud di accesso remoto per stampanti 3D

## Supporto {#support}

Segnala i [problemi ForgeU1](https://github.com/bloodf/ForgeU1/issues) su GitHub. Vedi [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) per i contributori della release.
