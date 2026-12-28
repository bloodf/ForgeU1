---
title: "Formato RFID e struttura del lettore"
---

# Formato RFID e struttura del lettore {#rfid-format--reader-design}

Snapmaker U1 rileva automaticamente le proprietà del filamento leggendo i tag RFID sulle bobine. I tag vengono letti quando il filamento viene caricato nell'alimentatore e i dati vengono cancellati quando il filamento viene rimosso.

**Supporto firmware:**
- **Originale:** Mifare Classic 1K con formato proprietario Snapmaker
- **Esteso:** supporta tag personalizzati tramite OpenSpool, OpenRFID o lettori esterni

Per il formato del contenuto OpenSpool e il riferimento dei campi, vedi [Progettazione del formato OpenSpool](openspool.md).

## Lettori {#readers}

Cosa può identificare ogni sistema di rilevamento o lettore hardware.

| Lettore | Autore | Hardware | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Supporto |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (integrato, predefinito) | [Snapmaker](https://github.com/Snapmaker) | Interno | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Interno | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Esterno - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Esterno — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Esterno - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Esterno — ESP32-C3 + PN532, firmware installabile dal browser, [custodia stampabile](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Note:**

- **SpoolLink** significa che il lettore segnala alla stampante l'UID di un tag anche quando
  non può analizzarne il contenuto (formato sconosciuto, cifrato o vuoto), affinché la bobina possa comunque essere risolta tramite l'associazione UID di [SpoolLink](../spoolman.md#apps).
- Bambu e Creality richiedono la fornitura di chiavi di cifratura (vedi
  [Configurazione bobine Bambu / Creality](#enabling-openrfid) sotto).
- I lettori esterni si trovano fuori dalla stampante, per esempio su una drybox, e
  inviano i tag a U1 tramite rete. Per usarne uno, imposta RFID Detection System su **External**. Licenze: wasikuss MIT, baze CC BY-NC 4.0.

## App {#apps}

App della comunità che creano e scrivono tag per filamenti. Il modo più rapido per scrivere un tag è PrintTag-Web: aprilo in Chrome su Android, inserisci i dettagli del filamento e avvicina un tag NTAG215/216 al telefono. Funziona anche qualsiasi app che scrive NDEF con JSON (tipo MIME `application/json`).

| App | Autore | Piattaforma | Legge | Scrive | Tag dei produttori | Sorgente | Supporto |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, inclusi tutti i campi estesi U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (sorgente) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Codice di riferimento Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta TestFlight](https://testflight.apple.com/join/Y4BmejQk); compilazione dai sorgenti) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; solo UID per Mifare Classic e tag non riconosciuti | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool app](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (campi di base) | OpenSpool (campi di base) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (sorgente) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (sorgente) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, qualsiasi NDEF | OpenPrintTag, OpenTag3D, OpenSpool, qualsiasi NDEF | – | Sorgente chiuso | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (desktop, lettore NFC USB ACR122U consigliato) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Sorgente chiuso | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Sorgente chiuso | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Sorgente chiuso | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (inclusi `spool_id` e `subtype`) | – | Sorgente chiuso | — |

**Note:**

- I tag personalizzati sono leggibili da U1 solo con ForgeU1 o il firmware esteso upstream.
- PrintTag-Web richiede Chrome su Android (API Web NFC); non può leggere né
  scrivere tag su iOS, Chrome desktop o altri browser.
- Usa **NFC Tools** per esaminare il tipo e i record NDEF di un tag esistente.
- Le app che collegano anche i tag alle bobine Spoolman sono elencate in
  [Integrazione Spoolman](../spoolman.md#apps).

## Abilitazione di OpenRFID {#enabling-openrfid}

Il sistema di rilevamento OpenRFID è un'alternativa al rilevamento dei tag integrato di Snapmaker, basata sul progetto [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Aggiunge il supporto per bobine con tag di più produttori.

Per abilitarlo, apri l'interfaccia web [firmware-config](../firmware_config.md), vai a **Snapmaker Components > Filament Detection** e seleziona **OpenRFID** o **OpenRFID (force generic vendor)**.

- **OpenRFID** - Il filamento viene identificato per marca e tipo. Le bobine non riconosciute da Snapmaker Orca sono nascoste in Snapmaker Orca.
- **OpenRFID (force generic vendor)** - Come OpenRFID, ma le bobine sono etichettate come Generic per apparire sempre in Snapmaker Orca.
- **External** - Disabilita completamente i lettori integrati, utile per i [lettori esterni](#readers).

| Sistema | Abilitato per impostazione predefinita | Note |
|--------|-------------------|---------|
| Bambu | No | Richiede configurazione aggiuntiva (vedi sotto) |
| Creality | No | Richiede configurazione aggiuntiva (vedi sotto) |
| Anycubic | Sì | - |
| Snapmaker | Sì | - |
| Elegoo | No | Le bobine Elegoo con RFID vengono lette in modo inaffidabile |
| [OpenSpool](https://openspool.io/) | Sì | - |
| [OpenTag3D](https://opentag3d.info/) | Sì | - |
| TigerTag | Sì | Implementazione completamente offline |
| Qidi | Sì | - |
| [SpoolEase](https://spoolease.io/) | No | Tag NTAG NDEF; abilita il processore per usarli |

**Configurazione bobine Bambu / Creality**

Le bobine Bambu e Creality con tag richiedono chiavi di autenticazione. Aggiungile al file di configurazione utente OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Per le bobine **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Le bobine Bambu «Support» vengono caricate con il materiale base indicato sul tag (`PETG`, `ABS`, `PA` o `PLA`) e il sottotipo `Support`. In assenza di nome, viene usato `PLA`.

Per le bobine **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Dopo la modifica, riavvia la stampante.

Abilitare i sistemi di tag disabilitati per impostazione predefinita

Alcuni formati di tag sono disabilitati per impostazione predefinita, per esempio perché la lettura non è affidabile. Abilitali in `/oem/printer_data/config/extended/openrfid_user.cfg` rimuovendo il prefisso `#` dal processore del tag:

```
# [elegoo_tag_processor]
```

Anche i tag [SpoolEase](https://spoolease.io/) (NTAG NDEF) sono supportati ma non abilitati per impostazione predefinita. Aggiungi il processore allo stesso file per usarli:

```ini
[spoolease_tag_processor]
```

## Mappatura supporti RFID {#rfid-holder-mapping}

Sotto **Filament Detection**, i quattro riquadri mostrano i portabobina fisici visti dal davanti, lato touchscreen, e le testine assegnate. Seleziona due supporti per visualizzare l'anteprima delle nuove assegnazioni, poi scegli **Apply swap**. Ogni testina è assegnata a un solo supporto. I controlli restano disabilitati finché la pagina non rilegge la mappa. Se il registro indica che l'impostazione è stata salvata ma un servizio non si è riavviato, aggiorna la pagina e riavvia la stampante prima di stampare. Ripetere lo scambio lo annullerebbe.

La mappa è memorizzata in `extended2.cfg` ed è indipendente dal provider di rilevamento selezionato e dalla modalità multiACE.

- **Snapmaker:** una richiesta per una testina legge il supporto fisico mappato e
  il risultato viene memorizzato sotto quella testina.
- **OpenRFID:** le impostazioni generate degli slot del lettore indirizzano l'antenna
  fisica selezionata alla testina mappata. Sono caricate dopo `openrfid_user.cfg`, quindi la mappatura Firmware Config ha la precedenza sulle sezioni personalizzate da `slot_0_reader` a `slot_3_reader` presenti lì. Le altre opzioni OpenRFID, come le chiavi dei processori di tag, non sono alterate.
- **External:** l'opzione **External Reader Channels** viene mostrata solo quando
  è selezionato il rilevamento esterno. I lettori esterni inviano normalmente la testina di destinazione nel campo API `channel`, quindi il valore predefinito mantiene questo comportamento. Seleziona **Physical holder (apply mapping)** solo se il lettore esterno invia l'indice del supporto.

La modifica di una mappatura la salva e riavvia Klipper; anche OpenRFID viene riavviato se attivo. Applica le modifiche solo quando non è in corso alcuna stampa.

## Potenza del lettore RFID {#rfid-reader-power}

Per scegliere l'impostazione, vedi le [indicazioni](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Gli slot 3 e 4 condividono un chip lettore, come gli slot 1 e 2. Cambia solo la selezione della bobina, quindi con lo slot 3 selezionato la bobina dello slot 4 può comunque attivare il tag dello slot 4, che entra in collisione con il tag corretto o risponde al suo posto. In [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) lo slot 3 era influenzato da una bobina con tag nello slot 4, con tag NTAG, Mifare Classic (Bambu Lab) e Snapmaker. L'inverso non è stato osservato con il tag sul lato del mozzo della bobina, ma con una bobina Snapmaker nello slot 3 ridurre solo lo slot 3 ha impedito la lettura dello slot 4, quindi entrambi vengono ridotti insieme. Sono stati segnalati solo gli slot 3 e 4.

`reduced` imposta l'opzione originale `rf_power` degli slot 3 e 4 su `low` (circa un quarto della potenza massima: CWGsP 0x10, CWGsN 0x4, valori segnalati come funzionanti sull'hardware); `stock` non cambia nulla. Si applica al rilevamento Snapmaker e OpenRFID ed è memorizzato in `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Valori mancanti o non validi significano `stock` e viene registrato un avviso. A ogni avvio di Klipper, `extended/klipper/rfid_slot34_reduced.cfg` viene collegato alla configurazione salvata a potenza ridotta, solo per il rilevamento Snapmaker, oppure rimosso. Quando la potenza è ridotta, OpenRFID applica le impostazioni di potenza alle testine assegnate ai supporti fisici 3 e 4, anche dopo uno scambio tra lati. Carica queste impostazioni prima di `openrfid_user.cfg`, quindi i valori di potenza personalizzati mantengono la precedenza.

Dal firmware 2.2.0, `[fm175xx_reader]` di Klipper ha opzioni `rf_power` per canale (`max`, `high`, `medium`, `low`). `reduced` imposta `soc_ch_2_rf_power` (slot 3) e `soc_ch_1_rf_power` (slot 4) su `low`. Le configurazioni originali impostano tutti i canali su `max`, tranne `printer_v2.cfg`, che imposta lo slot 3 su `medium`. Su quelle schede, quindi, `stock` significa `medium` per lo slot 3 con il rilevamento Snapmaker. Il lettore OpenRFID non legge queste opzioni e usa la potenza massima per `stock`.

Avanzato: per il rilevamento Snapmaker, un file personalizzato in `extended/klipper/` il cui nome sia ordinato dopo `rfid_slot34_reduced.cfg` può sovrascrivere singoli valori, per esempio `soc_ch_2_rf_power: medium` sotto `[fm175xx_reader]`. Per OpenRFID, imposta `cw_gsp` / `cw_gsn` su `[gpio_enabled_rfid_reader slot_N_reader]` in `openrfid_user.cfg`.

## Comandi manuali {#manual-commands}

- Leggi tag: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Cancella dati del tag: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Controlla il tag corrente: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Identifica o scrivi un tag: vedi [Scrittura dei tag](#writing-tags)

## Cancellare una bobina senza tag {#clearing-a-spool-without-a-tag}

Quando il filamento viene caricato e non viene trovato alcun tag, lo slot mantiene la bobina ricevuta da un tag precedente o da Spoolman. Imposta **Clear Spool Without Tag** su **Enabled** sotto **Snapmaker Components > Filament Detection** per svuotare invece lo slot. L'impostazione è `rfid_clear_stale` sotto `[components]` in `extended2.cfg`, disattivata per impostazione predefinita.

- Si applica al rilevamento Snapmaker, quando viene caricato il filamento e a ogni
  avvio di Klipper. Una bobina senza tag assegnata tramite Spoolman viene quindi rimossa a ogni avvio di Klipper
- Un tag che risponde ma non può essere letto non svuota lo slot
- Il filamento impostato dall'utente viene mantenuto

## Scrittura dei tag {#writing-tags}

I comandi seguenti sono disattivati per impostazione predefinita. Imposta **RFID Tag Writer** su **Enabled** in [firmware-config](../firmware_config.md) sotto **Snapmaker Components > Filament Detection**; Klipper si riavvia. L'impostazione è `rfid_tag_writer` sotto `[components]` in `extended2.cfg`.

Con il rilevamento Snapmaker, la stampante scrive tag OpenSpool su NTAG215 e NTAG216 tramite il proprio lettore. Non è disponibile con il rilevamento OpenRFID o External, dove il lettore Klipper è disabilitato; in quel caso i comandi rispondono `built-in RFID reader is disabled`. `CHANNEL` va da `0` a `3`, lo stesso canale di `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` riporta `UID` del tag, il suo tipo, il suo
  contenuto (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` o `other data`) e se è scrivibile. Il lettore lo interrompe dopo 60 s. Senza tag sul canale risponde `channel <n>: no tag`. L'assenza di tag, una lettura fallita e il limite di tempo vengono segnalati nella console, non come errori di comando, perché un errore di comando genera un'eccezione macchina sullo schermo U1. Solo un comando rifiutato, per esempio per lettore occupato o stampa in corso, è un errore di comando
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` scrive
  un record OpenSpool. Facoltativi: `BRAND` (predefinito `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (da 0 a 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (fino a 4 `RRGGBB` separati da virgole), `OVERWRITE=1`. `UID` e i colori accettano solo cifre esadecimali, i colori con `#` facoltativo, `UID` con separatori `:` facoltativi. Il comando ritorna quando i controlli sul tag sono superati e iniziano le scritture delle pagine, con `writing tag <UID> (<n> pages)`, oppure con il rifiuto. L'unico risultato viene stampato nella console al termine. Se i controlli richiedono oltre 30 s, ritorna con `checking tag <UID>` e il risultato segue allo stesso modo. Il lettore interrompe una scrittura al passaggio successivo dopo 120 s e questa fallisce; una scrittura la cui ultima pagina è già stata scritta termina comunque come riuscita. Una lettura di ispezione o scrittura interrotta dal limite di tempo termina con `state` `failed`
- `FILAMENT_TAG_CANCEL` interrompe una scrittura in corso prima della pagina successiva. Una lettura di ispezione
  non può essere annullata: occupa la coda G-code fino al termine

Un nuovo comando viene rifiutato finché il lettore non ha terminato il lavoro precedente, anche dopo un timeout.

L'avanzamento è nell'oggetto stampante `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` e `message`.

Il tag scritto non viene caricato nello slot del filamento. Esegui `FILAMENT_DT_UPDATE CHANNEL=<n>` per leggerlo come un tag normale.

Regole:

- I comandi vengono rifiutati a meno che `print_stats` non riporti `standby`, `complete`,
  `cancelled` o `error`. Lo stato, il limite di tempo e `FILAMENT_TAG_CANCEL` vengono controllati all'esecuzione del comando, prima di ogni selezione del tag e lettura dell'ispezione e subito prima di ogni scrittura di pagina. È un controllo senza garanzia, non esiste un blocco dell'avvio di stampa: una stampa iniziata durante la scrittura di una pagina viene rilevata prima della successiva, quindi una scrittura di pagina, inclusa l'ultima scrittura della pagina 4, può sovrapporsi all'inizio della stampa
- `UID` deve essere quello riportato da `FILAMENT_TAG_PEEK`. Solo un'attivazione che termina
  sul timer del chip lettore senza risposta né errore conta come assenza di tag. Una collisione, anche se segnalata insieme al timer, un'attivazione che termina sul limite di tempo dell'host, un timeout dopo la risposta di un tag all'attivazione o qualsiasi altro errore termina il lavoro senza ulteriori tentativi
- La scrittura di una pagina o la sua rilettura viene ripetuta dopo un NAK, una mancata risposta o dati
  riletti errati. Una collisione o qualsiasi altro errore in questa fase termina il lavoro senza riprovare, con il tag nello stato descritto sotto
- I canali `0` e `1` condividono un chip lettore, come `2` e `3`. L'altro
  canale della coppia non deve rispondere oppure deve restituire `UID` di un altro tag; lo stesso tag, una collisione o un errore vengono rifiutati
- Vengono scritti solo NTAG215 e NTAG216: `GET_VERSION` deve essere
  `0004040201001103` o `0004040201001303` e il contenitore delle capacità `E1 10 3E 00` o `E1 10 6D 00`. Vengono rifiutati NTAG213, altri tag simili a NTAG, MIFARE Classic, tag con bit di blocco impostati, protezione con password che inizia nell'area dati del contenitore delle capacità (sotto la pagina 128 su NTAG215, sotto la 222 su NTAG216), mirror UID o contatore attivo, pagine di configurazione illeggibili o un `UID` che inizia con `E1`
- Quando una scrittura viene ripetuta, il tag viene selezionato nuovamente, l'altro canale
  viene ricontrollato e `GET_VERSION`, le pagine da 0 a 3, il blocco e le pagine di configurazione devono corrispondere alla prima ispezione. L'area dati deve contenere i dati ispezionati con le pagine scritte finora, e la pagina ritentata i dati vecchi o nuovi; qualsiasi altra situazione indica un altro tag
- Vengono scritte solo le pagine da 4 a 127, limitando il record a 496 byte su entrambi
  i tipi. Le pagine da 0 a 3, i byte di blocco, la configurazione e le pagine password non vengono mai scritti
- Un tag che contiene già dati viene rifiutato senza `OVERWRITE=1`. Vuoto significa
  che i TLV fino al terminatore sono solo TLV NULL, TLV di controllo blocco e memoria con lunghezza di 1 byte pari a 3 e TLV di messaggio NDEF vuoto, e il tag non viene interpretato come OpenSpool. L'ispezione legge l'intera area dati indicata nel contenitore delle capacità, 496 byte su NTAG215 e 872 su NTAG216, anche se vengono scritte solo le pagine da 4 a 127
- Prima della prima scrittura, il nuovo record viene analizzato insieme alle
  pagine da 0 a 3 del tag e ai dati successivi. La pagina 4 viene prima svuotata, poi vengono scritte le pagine dalla 5 in avanti e infine la pagina 4. Per ogni scrittura di pagina del piano, ogni combinazione dei vecchi e nuovi byte della pagina viene analizzata come una normale scansione legge il tag (pagine da 0 a 134) e deve restituire il vecchio contenuto, nulla o il nuovo record. La pagina 4 viene svuotata con `03 00 FE 00`, altrimenti `FE 00 00 00`, altrimenti `FE FE FE FE`, altrimenti resta com'è fino alla fine: viene scelta la prima opzione valida. Se il nuovo record non è interpretabile o nessuno svuotamento supera la verifica, il lavoro si arresta lasciando il tag invariato
- Ogni pagina viene riletta dopo la scrittura e l'intero record viene riletto
  e analizzato alla fine. Una scrittura interrotta a metà, anche con una pagina scritta parzialmente, lascia un tag leggibile come prima, vuoto o con il nuovo record. `filament_protocol_ndef` legge il contenitore delle capacità alla pagina 3 di un'immagine completa del tag, quindi i byte `UID` che gli somigliano vengono saltati. Si arresta a un tipo TLV riservato o a un TLV di controllo blocco o memoria la cui lunghezza non è 3, e rifiuta un messaggio NDEF che supera l'area dati indicata nel contenitore delle capacità. Un messaggio NDEF entro quell'area ma oltre i dati letti, oltre 520 byte su NTAG216 in una scansione normale, restituisce i propri record completi
- Un frame WRITE attende 25 ms per la risposta del tag, oltre i 10 ms che una scrittura
  EEPROM NTAG può richiedere
- L'accesso al tag viene eseguito sul thread del lettore tra le letture normali. Non
  modifica lo slot del filamento né `CARD_EVENT_TIME`

## Risoluzione dei problemi {#troubleshooting}

**Tag non rilevato:**
- Verifica che il tag sia NTAG213/215/216 o Mifare Classic 1K: i tag ISO15693
  (OpenPrintTag) non sono supportati dall'hardware U1
- Posiziona il tag entro 1-3 cm dall'antenna del lettore
- Posiziona il tag sul lato vicino all'involucro U1, che dipende dal lato della stampante su cui carichi la bobina
- Se è presente un tag del produttore, per esempio sui filamenti Bambu Lab, di solito interferisce con la lettura del tag aggiunto dall'utente; puoi coprire quello del produttore con nastro in alluminio
- Leggi manualmente il tag: `FILAMENT_DT_UPDATE CHANNEL=<n>` poi `FILAMENT_DT_QUERY CHANNEL=<n>`
- Per problemi OpenRFID, apri **Logs** in Fluidd e recupera `openrfid.log`

**Tag NTAG non letti:**
- Il supporto NTAG213/215/216 richiede ForgeU1; il firmware originale supporta solo
  Mifare Classic 1K con il formato proprietario Snapmaker
- Un NTAG213 ha un'area dati di 144 byte. Se non contiene un record letto dalla stampante,
  il tag segnala comunque il proprio `CARD_UID`
