---
title: "Guida alla configurazione dei tag NFC e di Spoolman"
---

# Guida alla configurazione dei tag NFC e di Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>di [ni4223](https://github.com/ni4223)</sub>

Applica un tag NFC a una bobina e la stampante la riconoscerà quando la carichi, compilando marca, materiale e colore, mentre [Spoolman](https://github.com/Donkie/Spoolman) tiene traccia del filamento rimanente.

**Vuoi solo che la stampante riconosca le bobine?** Non serve Spoolman. Segui la sezione 1, poi nella sezione 3 imposta Filament Detection su OpenRFID e lascia disattivata Spoolman Integration. Passa quindi direttamente alla [sezione 5](#5-writing-tags-without-spoolman).

## Indice {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Abilitare Spoolman e il rilevamento del filamento](#3-enable-spoolman-and-filament-detection)
- [4. Scrivere i tag con l'app](#4-writing-tags-with-the-app)
- [5. Scrivere i tag senza Spoolman](#5-writing-tags-without-spoolman)
- [6. Filament Manager](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Scarica il firmware dalla [pagina delle release ForgeU1](https://github.com/bloodf/ForgeU1/releases). Apri **Assets** e scarica il file che termina con `_upgrade.bin`, circa 260 MB. Ignora i file del codice sorgente.

Per l'integrazione di OrcaSlicer con profili RFID e Spoolman, vedi [Plugin e strumenti complementari](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Per questa guida serve ForgeU1 oppure upstream v1.6.0 o successivo.***

![File della release su GitHub](screenshots/github-releases.png)

### Installazione del firmware {#installing-the-firmware}

Descritta nella [guida all'installazione](install.md).

Mentre sei alla stampante, attiva la modalità avanzata. È disattivata per impostazione predefinita e servirà più avanti per la pagina delle impostazioni. Sul touchscreen vai a **Settings** e apri **Maintenance**:

![Settings con Maintenance evidenziato](screenshots/advanced-mode-1-maintenance.png)

Poi apri **Advanced Mode**, attivala e riavvia la stampante:

![Maintenance con Advanced Mode evidenziato](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Salta questa parte se vuoi solo che la stampante riconosca le bobine; vedi la nota iniziale.

Spoolman è un database dei tuoi filamenti. Non fa parte del firmware: devi eseguirlo tu. Io lo eseguo su un Raspberry Pi, ma va bene qualsiasi dispositivo: un NAS, un vecchio portatile, un mini PC o il tuo computer. L'unico requisito è che sia acceso durante la stampa, altrimenti la stampante non può consultarlo.

Configuralo ora, prima di proseguire, seguendo la [guida all'installazione di Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). Otterrai una pagina web su `http://<server-ip>:7912`. Quando arrivi a questo punto, torna qui.

La stampante comunica con Spoolman tramite la rete, quindi deve poterlo raggiungere, non basta che sia raggiungibile dal portatile. Assegna anche a quel dispositivo un IP fisso o una prenotazione sul router: se l'indirizzo cambia, la stampante smette di trovare le bobine senza segnalarlo.

## 3. Abilitare Spoolman e il rilevamento del filamento {#3-enable-spoolman-and-filament-detection}

Apri `http://<printer-ip>/firmware-config/` in un browser. L'IP della stampante si trova nelle impostazioni di rete sul touchscreen, per esempio `192.168.1.50`. Se la pagina non si carica, la modalità avanzata non è ancora attiva: torna alla sezione 1.

![Ricerca dell'indirizzo IP della stampante](screenshots/printer-ip.png)

In Firmware-config vai a **Settings** > **Integrations**.

![Impostazioni Firmware Config](screenshots/snapmaker-components.png)

**Filament Detection.** Imposta su **OpenRFID**. Legge molti più formati di tag rispetto al lettore originale, compresi i tag di fabbrica di Bambu, Elegoo, Creality e altri. Per maggiori dettagli vedi [Formato RFID e struttura del lettore](design/rfid.md).

**AFC Lite via Fluidd/Mainsail.** Imposta su **Enabled**. Questo rende disponibili le quattro corsie in Fluidd o Mainsail, mostrando quale bobina è caricata in ciascuna. Vedi [AFC-Lite](afc-lite.md).

**Spoolman Integration.** Imposta su **Enabled** e inserisci l'indirizzo Spoolman della sezione 2, con `http://` e la porta:

```
http://192.168.1.100:7912
```

La stampante verifica di poter raggiungere Spoolman prima di salvare, quindi un errore indica che l'indirizzo è errato o Spoolman non è in esecuzione. Dopo la verifica, Klipper e Moonraker si riavviano e tornano disponibili in pochi secondi. Non serve riavviare la stampante.

## 4. Scrivere i tag con l'app {#4-writing-tags-with-the-app}

Acquista tag **NTAG215** o **NTAG216**.

***La bobina SnapSpeed fornita con U1 ha già un tag Snapmaker, quindi puoi verificare la procedura di lettura e mappatura prima che arrivino i tuoi tag.***

I passaggi seguenti usano la mia app [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Altre app della comunità svolgono un compito simile e sono elencate nella [pagina delle app della comunità](spoolman.md#apps).

### Collegare l'app a Spoolman {#point-the-app-at-spoolman}

Apri **Settings**, incolla l'indirizzo Spoolman e premi **Save**.

### Applicare un tag a una nuova bobina {#tag-a-new-spool}

1. Compila **marca**, **materiale** e **colore**.
2. Avvicina un tag vuoto al telefono.

La bobina viene creata in Spoolman e il tag viene scritto in un'unica operazione.

### Applicare un tag a una bobina già presente in Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. Apri il selettore delle bobine e scrivi nella casella di ricerca. Puoi cercare per materiale, marca
   o colore.
2. Seleziona la bobina, poi avvicina il tag al telefono.

| Impostazioni | Nuova bobina | Ricerca |
|---|---|---|
| ![Impostazioni SpoolPainter, URL Spoolman](screenshots/spoolpainter-settings.png) | ![Schermata principale SpoolPainter](screenshots/spoolpainter-main.png) | ![Ricerca nel selettore delle bobine](screenshots/spoolpainter-search.png) |

### Applicare un tag su ogni lato {#put-a-tag-on-each-side}

Il lettore si trova all'interno della stampante, quindi legge un tag solo se è rivolto verso di esso. Dopo la prima scrittura l'app propone di associarne un altro.

*I tag possono essere riutilizzati senza prima rimuovere alcuna associazione. Se il tag appartiene già a un'altra bobina, l'app chiede conferma durante la scrittura e lo trasferisce.*

### Tag dei produttori {#vendor-tags}

I tag Bambu, Snapmaker, QIDI, Anycubic, Elegoo e Creality vengono letti e compilano automaticamente il modulo. L'associazione avviene tramite UID e non viene scritto nulla sul chip.

Bambu e Creality richiedono prima una configurazione una tantum per ogni marca sotto **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. Scrivere i tag senza Spoolman {#5-writing-tags-without-spoolman}

Spoolman non è necessario per riconoscere le bobine. Lascia vuoto l'indirizzo Spoolman in **Settings**: i selettori di bobina e filamento scompaiono, lasciando solo i campi del filamento.

Compilali, premi **Write to NFC** e avvicina un tag al telefono. La stampante legge i dettagli del filamento direttamente dal tag. Senza Spoolman perdi l'inventario e il monitoraggio del peso rimanente.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. Gestione filamenti {#6-filament-manager}

Apri `http://<printer-ip>/filament/` per vedere cosa risulta caricato nella stampante. Ogni estrusore ha una scheda con marca, materiale e colore rilevati e un indicatore della provenienza: tag, Spoolman o inserimento manuale.

![Filament Manager](screenshots/filament-manager.png)

**Read spool tags** rilegge tutti e quattro i canali, utile dopo aver cambiato una bobina per verificare il tag. Se Spoolman è connesso, ogni scheda dispone anche del pulsante **⊕ Spool** per selezionarne una manualmente.
