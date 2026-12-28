---
title: "Guida all'installazione"
---

# Guida all'installazione {#installation-guide}

Installa ForgeU1 sulla Snapmaker U1 da un'unità USB.

> **Attenzione**: sebbene l'installazione di firmware personalizzato non annulli automaticamente la garanzia del prodotto, eventuali danni causati dall'installazione o dall'uso del firmware personalizzato o a essi attribuibili non sono coperti dalla garanzia. L'uso è a proprio rischio. Consulta le [condizioni d'uso Snapmaker](https://www.snapmaker.com/terms-of-use) per i dettagli.
>
> Il firmware personalizzato è destinato a utenti con adeguate conoscenze tecniche. Assicurati di comprenderne le implicazioni prima di procedere.

## Prerequisiti {#prerequisites}

- Unità USB formattata FAT32
- File firmware `.bin` scaricato dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Passaggi di installazione {#installation-steps}

1. **Scarica il firmware**
   - Scarica l'ultimo file `.bin` corrispondente al tuo profilo dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` per installazioni standard
     - `U1_extended-afc_<version>_upgrade.bin` per hardware AFC completo tramite CAN (sperimentale)
     - `U1_extended-multiace_<version>_upgrade.bin` per Anycubic ACE tramite multiACE (sperimentale)

2. **Prepara l'unità USB**
   - Formatta un'unità USB come FAT32
   - Copia il file `.bin` scaricato nella radice dell'unità USB

3. **Installa sulla stampante**
   - Inserisci l'unità USB nella stampante
   - Sul touchscreen della stampante, vai a: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Seleziona il file `.bin` dall'unità USB
   - Conferma l'installazione
   - Attendi il completamento dell'aggiornamento (la stampante si riavvierà)

## Dopo l'installazione {#post-installation}

Dopo l'installazione, la stampante si riavvia automaticamente.

**Passaggi successivi:**
- [Accesso SSH](ssh_access.md) - Accedi alla stampante tramite SSH
- [Configurazione firmware](firmware_config.md) - Personalizza ForgeU1 in U1 Studio o `extended2.cfg`
- [Aggiornamenti modulari separati](modular_updates.md) - Applica aggiornamenti del livello più piccoli dopo l'installazione iniziale della base `.bin`
- [Supporto telecamere](camera_support.md) - Configura lo streaming WebRTC della telecamera
- [Schermo remoto](remote_screen.md) - Abilita l'accesso remoto allo schermo e la modalità di sola visualizzazione
- [Guida alla configurazione di tag NFC e Spoolman](nfc_spoolman_setup.md) - Etichetta le bobine e tracciale in Spoolman
- [Plugin e strumenti complementari](plugins.md) - Configura `u1control`, `spooler` e altri strumenti complementari

## Aggiornare installazioni esistenti {#updating-existing-installations}

Le build ForgeU1 incorporano `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL` e bloccano i controlli OTA upstream di Snapmaker e `paxx12`. Anche le stampanti esistenti aggiornate con il vecchio URL `bloodf/SnapmakerU1-Extended-Firmware` possono scaricare i file delle release `bloodf/ForgeU1`. Per aggiornare da Firmware Config:

1. Apri `http://<printer-ip>/firmware-config/` e vai a **Panoramica** o **Aggiornamenti e backup**.
2. Fai clic su **Cerca aggiornamenti modulari** per aggiornamenti del livello da ~8–15 MB sullo stesso sistema operativo base, oppure su **Cerca aggiornamenti firmware** per un'immagine `.bin` completa (usa `auto` per impostazione predefinita: `stable` sulle build di release, `rolling` sulle build continue).
3. Se è elencato un aggiornamento per il tuo profilo di build, fai clic su **Installa livello esteso modulare** o **Installa aggiornamento firmware**. Il programma verifica il prefisso del repository, la dimensione del file e SHA256 prima dell'installazione.

L'aggiornamento USB locale resta disponibile usando il file `.bin` corrispondente dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Ripristino del firmware originale {#reverting-to-stock-firmware}

Se devi tornare al firmware originale Snapmaker:

1. Scarica il file `.bin` ufficiale dal [wiki Snapmaker U1](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Segui gli stessi passaggi di installazione riportati sopra

## Ripristino tramite installazione diretta {#flash-recovery}

Se nessuna delle opzioni di ripristino precedenti ha funzionato e la stampante resta inutilizzabile a causa di un bug (per esempio se si blocca nella schermata di configurazione, come descritto nella [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), puoi installare il firmware direttamente sulla scheda madre seguendo la procedura [U1 Flash Recovery](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Questa operazione va eseguita solo dopo aver esaurito tutte le altre possibili soluzioni, incluso il confronto con l'assistenza clienti Snapmaker.

**Nota**: il ripristino tramite installazione diretta comporta un rischio maggiore di danneggiare la stampante, per danni fisici alla scheda madre o per una gestione errata durante la procedura. Gli utenti che installano un `.bin` direttamente sulla scheda madre operano al di fuori delle procedure e delle guide di risoluzione dei problemi documentate da Snapmaker. L'uso è a proprio rischio.

## Risoluzione dei problemi {#troubleshooting}

- **Aggiornamento non riuscito**: assicurati che l'unità USB sia formattata come FAT32
- **File non trovato**: assicurati che il file `.bin` sia nella directory radice dell'unità USB
- **La stampante non si avvia**: prova a ripristinare il firmware originale
- **Klipper non si avvia**: apri Firmware Config su `http://IP/firmware-config`, vai a **Azioni** / **Ripristino** e seleziona **Ripristina impostazioni estese predefinite**. Questo ripristina le impostazioni estese e riavvia la stampante.
- **Accesso all'interfaccia web bloccato o configurazione non completabile**: crea un file di attivazione vuoto su un'unità USB FAT32 e riavvia la stampante (vedi [Ripristino e reset](firmware_config.md#recovery--reset) in [Configurazione firmware](firmware_config.md)):
  - `extended-recover.txt` — ripristina i valori predefiniti della configurazione estesa
  - `full-recover.txt` — cancella anche `/oem/.printer_data` e `/oem/.debug` e riavvia quando `extended-recover.txt` non basta
  - `enable-ssh.txt` — riabilita `[remote_access]` `ssh` all'avvio (può essere combinato con `extended-recover.txt` o `full-recover.txt`)
- **Problemi con l'interfaccia web o la connessione Wi-Fi**: nelle impostazioni Wi-Fi originali della stampante sul touchscreen, abilita **Enable Maximum Compatibility** e riconnettiti
- Per ulteriore assistenza, apri una issue sul [repository GitHub ForgeU1](https://github.com/bloodf/ForgeU1/issues)
