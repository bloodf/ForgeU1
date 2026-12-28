---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing condivide file come il G-code tra dispositivi attendibili. È sperimentale, disattivato per impostazione predefinita e richiede il firmware Base di ForgeU1 v1.1.0. Quando lo abiliti, ForgeU1 scarica la release stabile Linux arm64 fissata.

## Configurare Syncthing {#set-up-syncthing}

1. Abilita Autenticazione web in [Firmware Config](firmware_config.md) e accedi a Fluidd o Mainsail. Usa una rete attendibile.
2. Mentre la stampante è inattiva, apri **Integrazioni** in Firmware Config e abilita **Syncthing**. Il download richiede una connessione Internet.
3. Apri il collegamento **Syncthing** o visita `/syncthing/` allo stesso indirizzo della stampante. In **Actions → Settings → GUI**, imposta subito nome utente e password della GUI. Syncthing si avvia senza credenziali proprie per la GUI. Quando Autenticazione web è disattivata, i client considerati attendibili da Moonraker possono raggiungere la GUI prima che tu imposti una password.
4. Aggiungi ogni dispositivo tramite il suo ID e scegli una cartella dedicata da condividere. Tieni configurazione della stampante, credenziali e file necessari a una stampa attiva fuori dalle cartelle condivise. Associa solo dispositivi attendibili.

La GUI è in ascolto su `127.0.0.1:8384`. Fluidd e Mainsail inoltrano `/syncthing/` e verificano l'autorizzazione Moonraker. Con Autenticazione web attiva, il browser richiede un accesso Moonraker valido oltre alle eventuali credenziali GUI di Syncthing configurate. Le modifiche al servizio in Firmware Config rispettano **Proteggi stampe attive**.

## Uso delle risorse e ripristino {#resource-use-and-recovery}

Syncthing viene eseguito come `lava`, con affinità a una sola CPU, `nice 10` e un limite di memoria cgroup di `192 MiB` sulla stampante. ForgeU1 gestisce gli aggiornamenti. Scansioni e trasferimenti di grandi dimensioni continuano a usare CPU, spazio di archiviazione e banda di rete.

Lo stato si trova in `/oem/printer_data/syncthing/` e comprende chiavi dei dispositivi, configurazione, database e log. Disabilitare Syncthing rimuove il programma scaricato e conserva stato e file condivisi. Se Syncthing è abilitato ma il programma manca all'avvio, ForgeU1 tenta di ripristinarlo in background. Controlla `/run/syncthing-download.log` per gli errori di download.

Entrambe le procedure di ripristino USB riportano Syncthing all'impostazione predefinita disabilitata. `extended-recover.txt` conserva anche lo stato e i file condivisi di Syncthing. Esegui il backup dei dati prima di usare `full-recover.txt`.

## Sicurezza della release {#release-security}

ForgeU1 attualmente usa la versione fissata `2.2.0`. La correzione della sandbox del filesystem di Syncthing, monitorata in [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021), non è presente in questa release. ForgeU1 usa release stabili. Limita la sincronizzazione a cartelle dedicate e dispositivi attendibili finché la correzione non sarà disponibile in una release stabile.
