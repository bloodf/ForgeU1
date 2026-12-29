---
title: "Integrazione Spoolman"
---

# Integrazione Spoolman {#spoolman-integration}

Sincronizzazione automatica dei metadati del filamento e tracciamento delle bobine tramite [Spoolman](https://github.com/Donkie/Spoolman).

> È la prima configurazione? Consulta la
> [guida alla configurazione dei tag NFC e di Spoolman](nfc_spoolman_setup.md).

## Funzioni disponibili {#what-it-provides}

- Risolve una bobina Spoolman tramite ID o UID della scheda RFID e applica i suoi
  metadati (produttore, materiale, variante, colore) al canale dell'estrusore.
- Associa automaticamente gli UID delle schede RFID alle bobine, così la scansione di una
  scheda nota carica il filamento senza interventi manuali.
- Rimuove una bobina caricata da una scheda quando una lettura successiva di quel canale
  non trova alcun tag, affinché lo schermo e la bobina attiva non mantengano una bobina non più presente. Una bobina assegnata con `SET_SPOOL_ID` quando non era presente alcuna scheda sul canale rimane assegnata, così come una bobina il cui tag ha risposto ma non è stato letto. Controllato da **Clear Spool When Tag Missing** (`clear_missing_card` sotto `[spoolman]` in `extended2.cfg`, abilitato per impostazione predefinita).
- Tiene traccia della bobina attiva in Moonraker affinché Spoolman possa aggiornare il peso del
  filamento rimanente durante la stampa.
- Registra il consumo in millimetri per ID bobina nella cronologia dei lavori di Moonraker (`spool_usage` in `auxiliary_data`). Ignora i canali senza bobina assegnata. Questa registrazione non sottrae filamento una seconda volta in Spoolman.

## Schermate {#screenshots}

**Filament Manager** (`/filament/`) confronta ogni canale tra dati del tag ufficiale, filamento impostato dall'utente, bobina Spoolman attiva e tag RFID grezzo:

![Filament Manager](screenshots/filament-manager.png)

## Abilitazione {#enabling}

Abilita nell'interfaccia web [firmware-config](firmware_config.md) sotto **Settings > Integrations > Spoolman Integration** e inserisci l'URL Spoolman completo di schema e porta, per esempio `http://192.168.1.100:7912`. Imposta la stessa opzione su **Disabled** per disattivarlo.

## Creazione di una bobina {#creating-a-spool}

La scheda **Create** della finestra **Spoolman** crea e assegna una nuova bobina per il tag rilevato. È disponibile per i canali senza bobina assegnata il cui tag riporta un UID; se il canale ha già una bobina, assegnane una invece. Il modulo viene precompilato con produttore, materiale, colore e altri dati del tag quando disponibili; un tag vuoto o di terze parti parte dai valori predefiniti delle palette e viene compilato a mano, poi collegato alla nuova bobina tramite UID. Nome e densità del filamento seguono materiale, sottotipo e colore selezionati fino a una modifica manuale. Il modulo usa le stesse palette di **User**, con diametro, densità e temperature sotto **Advanced**.

![Scheda Create precompilata dal tag rilevato](screenshots/filament-manager-spoolman-create-spool.png)

La proprietà dell'UID viene verificata nuovamente all'invio: se il tag appartiene già a una bobina, viene assegnata quella invece di crearne un duplicato. Con i [tag nativi](#card-uid-storage), il tag viene collegato alla nuova bobina subito dopo la creazione; altrimenti viene memorizzato in `card_uids`.

## Assegnazione di una bobina {#assigning-a-spool}

La scheda **Assign**, aperta dal pulsante **Spoolman** della scheda, elenca gli UID delle schede memorizzati per ogni bobina. Compare prima la bobina già assegnata all'estrusore, poi quelle con lo stesso filamento del tag rilevato — stesso produttore, materiale, variante e colore — sotto **Suggested spools**. Usala per memorizzare un secondo tag della bobina o collegare un tag vuoto a una bobina esistente. Passando sopra l'indicatore Spoolman della scheda vengono elencati gli UID memorizzati per la bobina.

![Scheda Assign con la bobina suggerita elencata per prima](screenshots/filament-manager-spoolman-suggested-spools.png)

## Archiviazione degli UID delle schede {#card-uid-storage}

SpoolLink registra quale scheda RFID appartiene a quale bobina in uno di due archivi, selezionato sotto **Spoolman Tag Storage** in firmware-config. L'impostazione compare quando Spoolman Integration è abilitato. I tag nativi sono sperimentali.

- **Card UIDs** (predefinito) - il campo extra `card_uids` della bobina. Funziona con ogni
  versione di Spoolman e con tutte le app elencate [sotto](#apps).
- **Spoolman native tags** - i tag NFC/RFID di Spoolman, mostrati nella sezione
  **Tags** della bobina. Richiede Spoolman v0.27.0 o successivo e un'app che supporti i tag nativi; le [app non supportate](#not-supported-apps) non troveranno più le bobine.

Il cambio sposta tutti i collegamenti esistenti nel nuovo archivio e li cancella dal precedente, arrestando Moonraker nel frattempo. Una scheda elencata su più bobine, o che non è stato possibile spostare, resta dov'era e viene segnalata; correggi il problema in Spoolman, poi esegui **Retry Spoolman Tag Migration** sotto Troubleshooting in firmware-config. Il passaggio ai tag nativi elimina una voce `card_uids` per una scheda già associata a un'altra bobina, perché quel tag è il collegamento più recente. Filament Manager usa lo stesso archivio.

L'impostazione è memorizzata come `tag_store` (`card_uids` o `native`) nella sezione `[spoolman]` di `extended2.cfg`. Modificarla manualmente cambia archivio senza spostare i collegamenti.

## Cache delle schede {#card-cache}

SpoolLink conserva l'ultima bobina risolta di ogni scheda scansionata in `/oem/printer_data/config/extended/spoollink/<UID>.json`. La cache viene usata solo quando Spoolman non è raggiungibile durante la scansione di una scheda.

Le voci scadono affinché le schede non più usate non rimangano per sempre. Una voce viene rimossa se non è stata scritta per 14 giorni.

**L'età viene misurata sull'orologio di Spoolman, non della stampante.** L'orologio della stampante potrebbe essere errato o non sincronizzato (NTP non raggiungibile, nessun orologio con batteria), causando la rimozione prematura o la conservazione indefinita delle voci. Ogni risposta Spoolman riporta la propria ora nell'intestazione `Date`, che SpoolLink usa come riferimento:

- ogni scansione riuscita sovrascrive la voce della scheda e imposta l'ora di
  modifica del file (`mtime`) sull'ora Spoolman della risposta. La scrittura della voce non dipende da questo; se l'impostazione dell'ora fallisce, la voce viene comunque scritta
- la prima risposta Spoolman di un nuovo giorno (calendario Spoolman, UTC) avvia una
  procedura di scadenza che rimuove le voci più vecchie di 14 giorni. Quando Klippy diventa pronto, SpoolLink chiede a Spoolman la sua ora (`GET /api/v1/info`), così la prima procedura non deve attendere una scansione. In seguito, la prima scansione che raggiunge Spoolman dopo mezzanotte avvia la procedura successiva, consentendo la pulizia anche di una stampante accesa per giorni
- una procedura non attende Spoolman né una scansione e non può sovrapporsi alla
  scrittura di una voce della cache. Non viene rimosso nulla mentre Spoolman non è raggiungibile. Se Spoolman non è disponibile quando Klippy diventa pronto, la prima procedura inizia con la prima scansione che lo raggiunge
- la prima procedura dopo un aggiornamento imposta solo `mtime` delle voci esistenti
  sull'ora di Spoolman, quindi i loro 14 giorni iniziano da quel momento. Il file marcatore `.spoolman-time` nella directory della cache registra che l'operazione è avvenuta. Una voce il cui `mtime` non può essere impostato viene saltata con un avviso e non blocca le altre
- senza un'intestazione `Date` utilizzabile nelle risposte, per esempio dietro un proxy
  che la rimuove, nessuna voce scade e la cache resta invariata

Con **Spoolman Card Cache Cleanup** abilitato, impostazione predefinita, SpoolLink confronta anche la cache con Spoolman ogni volta che Klipper diventa pronto. Le voci la cui bobina è cambiata vengono riscritte. Le voci delle schede che non appartengono più a nessuna bobina attiva vengono rimosse, per esempio dopo l'archiviazione della bobina o lo spostamento del tag, affinché una scheda non venga associata a una vecchia bobina quando Spoolman non è raggiungibile. Una scheda presente su più bobine resta invariata. Nulla cambia se Spoolman non può essere letto o restituisce 1000 bobine o più. L'impostazione è `cache_reconcile` nella sezione `[spoolman]` di `extended2.cfg`.

Una scheda non scansionata per 14 giorni non è più nella cache. Se Spoolman non è raggiungibile alla scansione successiva, la scheda non può essere risolta offline.

## Dati del filamento {#filament-data}

SpoolLink applica produttore, materiale, variante e colori del filamento Spoolman al canale dell'estrusore.

### Variante {#variant}

Il campo extra `variant` del filamento imposta il sottotipo. Quando è vuoto, il sottotipo è `Basic` per i filamenti Snapmaker e vuoto per tutti gli altri produttori. Inserisci `-` o `none` per lasciare vuoto il sottotipo anche per un filamento Snapmaker.

Con **Keep Tag Subtype** abilitato, impostazione predefinita, un `variant` vuoto usa il sottotipo memorizzato sul tag scansionato, se presente. `variant`, `-` e `none` mantengono la precedenza. L'impostazione è `keep_tag_subtype` nella sezione `[spoolman]` di `extended2.cfg`.

### Colori {#colors}

La stampante memorizza fino a 5 colori. Gli ulteriori colori di un filamento Spoolman vengono omessi.

Con **Spoolman Transparency and Gradients** abilitato, impostazione predefinita, vengono applicati altri due valori:

- **Trasparenza.** Spoolman memorizza un colore come `RRGGBB` o `RRGGBBAA`, con
  alfa nelle ultime due cifre. Viene applicato come `ALPHA`. Un colore a 6 cifre è opaco (`0xFF`). La stampante ha un valore alfa per filamento, quindi un filamento multicolore usa l'alfa del primo colore.
- **Direzione multicolore.** Il valore `multi_color_direction` di Spoolman imposta
  `MULTI_MODE`: `1` (gradiente) per `coaxial`, `0` (segmento) per `longitudinal` o quando non impostato.

Quando è disabilitato, `ALPHA` è `0xFF` e `MULTI_MODE` è `0`. L'impostazione è `extended_colors` nella sezione `[spoolman]` di `extended2.cfg`.

## Protezione dai tag duplicati {#duplicate-tag-guard}

Un lettore RFID può rilevare il tag della bobina nella posizione adiacente. Con **Spoolman Duplicate Tag Guard** abilitato, impostazione predefinita, SpoolLink ignora un tag già presente su un'altra testina e registra un avviso, affinché la bobina della prima non venga assegnata due volte. Dopo aver spostato una bobina, il suo tag viene risolto una volta liberata la vecchia testina. L'assegnazione manuale di una bobina non viene mai bloccata.

La protezione copre ciò che SpoolLink assegna. I dati del filamento memorizzati sul tag stesso vengono applicati da Klipper e non sono filtrati.

Disabilitala per assegnare una bobina a più testine usando lo stesso tag. L'impostazione è `duplicate_uid_guard` nella sezione `[spoolman]` di `extended2.cfg`.

## Selezione di una bobina in Fluidd {#selecting-a-spool-in-fluidd}

Selezionare una bobina nel pannello Spoolman di Fluidd o Mainsail imposta la bobina attiva di Moonraker. Per impostazione predefinita, SpoolLink la ripristina sulla bobina della testina attiva.

Con **Assign Spool Selected in Fluidd** abilitato, disattivato per impostazione predefinita, la bobina selezionata viene invece assegnata alla testina attiva, come con `SET_SPOOL_ID`: i dati del filamento vengono applicati e il tag su quella testina viene collegato alla bobina.

- Una bobina già su una testina non viene assegnata a un'altra
- Cancellare la bobina attiva non libera la testina. Usa
  `SET_SPOOL_ID SPOOL_ID=0` o Filament Manager
- Se la bobina non può essere assegnata, la bobina attiva torna a quella della
  testina e l'errore è riportato in `moonraker.log`

L'impostazione è `fluidd_assign` nella sezione `[spoolman]` di `extended2.cfg`.

## Sincronizzazione della posizione {#location-mirroring}

Quando **Mirror Spoolman Location** è abilitato (sotto **Settings > Integrations**, disattivato per impostazione predefinita), SpoolLink mantiene la posizione Spoolman di ogni bobina allineata alla testina su cui è caricata:

- Caricare una bobina sull'estrusore `T<n>` imposta la sua posizione Spoolman su
  `<printer> T<n>`, sostituendo qualsiasi posizione precedente, anche impostata manualmente. Così la colonna della posizione in Spoolman e in ogni app Spoolman mostra dove si trova fisicamente una bobina, anche quando OrcaSlicer è chiuso e un tag viene scansionato direttamente sulla stampante.
- Scaricare una bobina cancella la sua posizione, ma solo se la posizione indica ancora
  quella testina (`<printer> T<n>`). Le posizioni impostate manualmente, come «Cassetto», uno scaffale o lo slot di un'altra stampante, vengono conservate allo scaricamento.
- `print_task_config.filament_spool_id` rimane la fonte di riferimento per
  sapere quale bobina si trova su quale testina; questa funzione scrive solo la colonna della posizione di Spoolman. Tutte le scritture su Spoolman sono eseguite senza garanzia: gli errori vengono registrati e non interrompono mai un'associazione.
- Quando la connessione a Spoolman torna disponibile, le posizioni delle bobine caricate
  vengono riscritte. Una bobina scaricata nel frattempo mantiene la vecchia posizione.

Il nome della stampante è per impostazione predefinita il suo nome host. Inseriscine un altro quando abiliti l'impostazione oppure lascialo vuoto per tornare al nome host. È memorizzato come `printer_name` sotto `[spoolman]` in `extended2.cfg`. Poiché viene eseguito nel Moonraker della stampante, copre scansioni RFID, `SET_SPOOL_ID` e associazioni OrcaSlicer: il plugin OrcaSlicer u1control offre la stessa opzione facoltativa ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), ma agisce solo quando OrcaSlicer è aperto.

## App {#apps}

Per plugin OrcaSlicer e hardware complementare compatibili con ForgeU1 e Spoolman (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`), vedi [Plugin e strumenti complementari](plugins.md).

App della comunità che supportano SpoolLink, affinché la scansione di un tag risolva automaticamente la sua bobina al caricamento del filamento. Le app senza tag nativi Spoolman sono elencate separatamente come [non supportate](#not-supported-apps).

| App | Autore | Piattaforma | Lettura | Supporto SpoolLink | Bobine precedenti | Tag Spoolman | Sorgente | Sostieni l'autore |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([release](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest); oppure compilazione dai sorgenti) | OpenSpool; qualsiasi tag tramite UID (NTAG, Mifare Classic) | Implementazione di riferimento — collega i tag alle bobine tramite UID, precompila dai tag OpenSpool | ✅ (vedi note) | ✅ (vedi note) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ([release](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA — installazione tramite AltStore o simili; la compilazione dai sorgenti richiede un account Apple Developer a pagamento per il diritto NFC) | OpenSpool; qualsiasi tag tramite UID (solo NTAG — Mifare Classic non disponibile su iOS) | Implementazione di riferimento — collega i tag alle bobine tramite UID, precompila dai tag OpenSpool | ✅ (vedi note) | ✅ (vedi note) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool; Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (decodifica del produttore e precompilazione; Bambu Lab e Creality richiedono una chiave per marca); qualsiasi tag tramite UID per l'associazione | Collega tag alle bobine; creazione e associazione di bobine, associazione di più tag e tag dei produttori | ✅ (vedi note) | ✅ (vedi note) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Codice di riferimento Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta TestFlight](https://testflight.apple.com/join/Y4BmejQk); oppure compilazione dai sorgenti) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; ogni altro tag tramite UID, incluso Mifare Classic | Collega gli UID dei tag alle bobine, incluso il collegamento tramite solo UID per Mifare Classic e altri tag altrimenti non leggibili | – | ✅ (vedi note) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, vedi note) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([release](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool; Bambu Lab (con chiave fornita dall'utente); vecchi tag Spool Studio per la conversione; qualsiasi tag tramite UID | Collega i tag alle bobine tramite UID della scheda NFC; scrive tag OpenSpool compatibili con Paxx12 e mostra lo stato delle testine riferito dalla stampante | ✅ (vedi note) | ✅ (vedi note) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Collega i tag alle bobine tramite UID durante scrittura e lettura, in `card_uids` e, su Spoolman 0.27.0+, come tag nativi Spoolman; scrive tag OpenSpool compatibili con Paxx12; più tag per bobina; riutilizzare un tag per un'altra bobina ne sposta l'UID | ✅ (vedi note) | ✅ secondo l'autore (vedi note) | Sorgente chiuso | — |

### App non supportate {#not-supported-apps}

Queste app non supportano i tag nativi Spoolman e memorizzano i collegamenti solo in `card_uids`. Funzionano solo quando [Archiviazione UID delle schede](#card-uid-storage) è impostata su **Card UIDs** (predefinito) e smettono di trovare le bobine quando si passa a **Spoolman native tags**.

| App | Autore | Piattaforma | Lettura | Supporto SpoolLink | Bobine precedenti | Tag Spoolman | Sorgente | Sostieni l'autore |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (desktop, lettore NFC USB ACR122U; [release](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG); Mifare Classic solo tramite UID | Collega tag alle bobine (fino a 2 tag per bobina) | ✅ (vedi note) | **Non supportato** — solo `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Server autonomo (Windows; [release](https://github.com/MKloberg/3dmrp/releases/latest)), telefono tramite Chrome su Android | Qualsiasi tag tramite UID (scansione Web NFC per selezionare; nessuna analisi del contenuto) | Gestore di farm di stampa — collega tag alle bobine, scansione NFC per selezionare; anche controllo corsie AFC e duplicazione dello schermo U1 | – (vedi note) | **Non supportato** — solo `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (sorgente senza licenza) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Note sulle app {#app-notes}

- **Legacy Spools** indica che l'app converte un tag precedente in un collegamento
  SpoolLink, affinché le bobine con tag precedenti a SpoolLink continuino a essere risolte:
  - **App SpoolLink** (Android e iOS) — un tag scansionato contenente un
    `spool_id` OpenSpool viene collegato automaticamente a quella bobina.
  - **SpoolPainter** — un tag scansionato contenente un `spool_id` OpenSpool
    risolve la bobina e propone di associarla nuovamente.
  - **SpoolTagger** — migra l'intera libreria Spoolman in un solo passaggio
    all'avvio.
  - **FilaSpool** — legge tag OpenSpool, OpenPrintTag e OpenTag3D; un
    tag scansionato con un `spool_id` appartenente a una delle sue
    bobine collegate a Spoolman viene registrato tramite UID su quella bobina, quindi i tag
    scritti in precedenza non vanno riscritti. I tag senza `spool_id`
    (inclusi OpenTag3D) vengono letti per i dati del filamento ma non collegati.
  - **3DMRP** — scrive secondo la convenzione corrente dalla v0.8.1; i collegamenti precedenti
    vengono aggiornati alla successiva nuova scansione.
  - **Spool Studio** — la v3 converte i tag scritti nel proprio vecchio
    formato spool-id, precedente a SpoolLink, dopo conferma; la v2 stabile resta
    disponibile per firmware precedenti a SpoolLink.
- **Spoolman tags** indica che l'app legge e scrive i tag NFC/RFID nativi di Spoolman
  (Spoolman v0.27.0 o successivo), quindi continua a funzionare quando [Archiviazione UID delle schede](#card-uid-storage) è impostata su **Spoolman native tags**. Salvo diversa indicazione, imposta nell'app lo stesso archivio della stampante: la stampante ne legge solo uno.
  - **App SpoolLink** (Android e iOS) — dalla v0.2.0, **Settings → Tag
    Storage** seleziona **Card UIDs** (predefinito) o **Spoolman native tags**;
    solo l'archivio selezionato viene letto e scritto.
  - **SpoolPainter** — dalla v2.5.0, **Settings → Spoolman tag storage** seleziona
    **Card UIDs** (predefinito) o **Spoolman native tags**; solo l'archivio selezionato
    viene letto e scritto. Il cambio copia i collegamenti nel nuovo archivio e
    conserva quelli precedenti.
  - **SpoolKid** — dalla v0.24, con interruttori separati per i due archivi; in
    lettura prevale un tag nativo e Settings può copiare i collegamenti tra archivi. Dalla
    v0.37 attiva l'archivio letto dalla stampante e vi copia i collegamenti.
  - **Spool Studio** — dalla v3.1.0. Dalla v3.1.3, un'impostazione per server seleziona
    entrambi gli archivi (predefinito, con prevalenza del tag nativo in lettura), solo
    `card_uids` o solo i tag nativi. Settings può anche copiare i collegamenti `card_uids`
    nei tag nativi.
  - **FilaSpool** — con Spoolman v0.27.0 o successivo scrive in entrambi gli archivi, quindi
    funziona con entrambe le impostazioni della stampante. Questa è una dichiarazione del suo autore;
    l'app ha sorgente chiuso, quindi non è stato possibile verificarla.
- **Sorgente**: eccetto FilaSpool, l'ultima release di ogni app ha
  il sorgente pubblico.
  - **SpoolKid** — open source con licenza MIT fino alla v0.9, poi sviluppato privatamente.
    Il sorgente è di nuovo pubblico dalla v0.34 (novembre 2026), ora con licenza AGPL-3.0.
  - **3DMRP** — il repository è pubblico ma non ha un file di licenza.
- Il supporto Android di 3DMRP è il suo client NFC mobile basato su Chrome (API Web NFC);
  il server della farm di stampa funziona solo su Windows.
- Le app che scrivono dati del filamento (materiale, colore, temperature) sui tag
  sono elencate in [Formato RFID e struttura del lettore](design/rfid.md#apps).

## Lettori esterni {#external-readers}

I lettori hardware della comunità inviano i tag rilevati allo stesso webhook `filament_detect/set` usato dai lettori integrati nella stampante. Per risolvere una bobina Spoolman tramite UID, il lettore deve riportare l'UID per ogni tag rilevato, anche quando non può altrimenti leggerlo, come [OpenRFID](design/rfid.md#enabling-openrfid) che ripiega sulla segnalazione del solo UID se un tag non può essere analizzato. Una chiamata senza `info` mantiene la scheda già presente nello slot. Per liberare lo slot, invia `info` e `"clear": 1` vuoti; vedi [Semantica di impostazione](design/filament_detect.md#set-semantics).

| Progetto | Autore | Supporto SpoolLink | Sorgente | Sostieni l'autore |
|---------|--------|--------------------|--------|---------------------|
| Esterno - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Parziale — segnala un tag solo se il suo contenuto è JSON OpenSpool valido; i tag illeggibili, vuoti o in formato proprietario non vengono mai segnalati, quindi quelle bobine non possono essere risolte tramite UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Esterno - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Completo — per impostazione predefinita segnala l'UID di ogni tag rilevato (modalità «solo UID»); può passare facoltativamente a una lettura completa che invia anche metadati OpenSpool, ma così salta i tag OpenSpool non validi | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

I dettagli hardware e di configurazione di entrambi i lettori sono in [Formato RFID e struttura del lettore](design/rfid.md#readers).

## Comandi G-code {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Assegna una bobina Spoolman a un canale dell'estrusore. Legge l'UID della scheda RFID del canale, lo associa alla bobina affinché una scansione successiva la risolva automaticamente, e applica i metadati del filamento al canale:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parametro | Predefinito | Descrizione |
|-----------|---------|-------------|
| `LANE` | — | Nome della corsia (per esempio `E0`); risolto tramite [AFC-Lite](afc-lite.md) quando abilitato, altrimenti dal nome stesso |
| `CHANNEL` | — | Indice del canale dell'estrusore (`0`-`3`), usato al posto di `LANE` |
| `SPOOL_ID` | `0` | ID della bobina Spoolman; `0` cancella l'assegnazione e scollega la scheda del canale da Spoolman, affinché la successiva scansione non la riassegni |

La macro è fornita dall'integrazione Spoolman stessa, quindi è disponibile ogni volta che Spoolman è abilitato, con o senza AFC-Lite. Viene omessa quando AFC-Klipper-Add-On è installato (`AFC_utils.py` in `extras` di Klipper), perché dispone del proprio `SET_SPOOL_ID`.

Come G-code, attende i comandi ancora in esecuzione, come un caricamento del filamento. L'[endpoint di assegnazione](#assign-endpoint) non attende.

## Endpoint di assegnazione {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) esegue la stessa operazione di `SET_SPOOL_ID` senza G-code, quindi funziona anche durante il caricamento di un estrusore. Filament Manager lo usa.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parametro | Predefinito | Descrizione |
|-----------|---------|-------------|
| `channel` | — | Indice del canale dell'estrusore (`0`-`3`) |
| `spool_id` | — | ID della bobina Spoolman; `0` cancella l'assegnazione e scollega la scheda |
| `card_uid` | `""` | UID della scheda RFID in esadecimale; se vuoto, viene usata la scheda sul canale |

Risponde con `channel`, `spool_id` e `card_uid` utilizzato una volta applicata la bobina, oppure con un errore. A differenza di `SET_SPOOL_ID SPOOL_ID=0`, la cancellazione non ripristina la calibrazione del flusso dell'estrusore.

La bobina deve esistere: se Spoolman non restituisce la bobina richiesta, non viene applicato nulla, anche se la scheda è collegata a un'altra bobina.

## Registro delle perdite di bobina {#spool-drop-log}

Per scoprire perché una testina perde la sua bobina, abilita **Log Spoolman Spool Drops** (`log_spool_drops` nella sezione `[spoolman]` di `extended2.cfg`, disattivato per impostazione predefinita). Ogni volta che l'ID della bobina di una testina cambia in `0`, anche dopo un riavvio di Klipper, viene scritta una riga in `moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` è il canale (`0`-`3`) e `spool_id` la bobina che aveva. Gli altri valori sono quelli al momento della perdita.

## Risoluzione dei problemi {#troubleshooting}

### Gli aggiornamenti in tempo reale da Spoolman non funzionano in Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd segnala «Live updates from Spoolman aren't working» e Spoolman registra `Refused a websocket handshake from an untrusted origin`. Il browser si connette direttamente a Spoolman per questi aggiornamenti e Spoolman rifiuta le pagine servite da un altro indirizzo.

Imposta `SPOOLMAN_CORS_ORIGIN` nell'ambiente di Spoolman sull'indirizzo con cui apri Fluidd o Mainsail, incluso `http://`, e riavvia Spoolman. Separa più indirizzi con virgole:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` consente ogni indirizzo, permettendo a qualsiasi sito visitato di leggere e modificare i tuoi dati Spoolman. Usalo solo su una rete attendibile. Vedi [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Conflitti noti {#known-conflicts}

- **Macro Spoolman precedenti a SpoolLink rimaste.** Se Spoolman era stato
  configurato manualmente, per esempio con un include Klipper della comunità in stile `spoolman_multi_tool` con `CHANGE_SPOOL` e macro correlate, prima del passaggio a SpoolLink, quel file entra in conflitto con l'integrazione e può impedire l'avvio di Klipper con un errore come:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Rinomina o rimuovi il vecchio include, per esempio aggiungendo il suffisso `.bak`, prima di abilitare Spoolman qui. Vedi [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) per un caso segnalato e una soluzione.

## Limitazioni {#limitations}

- Spoolman deve essere raggiungibile dalla stampante tramite HTTP.
- La creazione e l'assegnazione RFID richiedono l'attuale API v1 di Spoolman.
- I controlli sulla proprietà degli UID usano lo stesso limite di 1000 bobine candidate di SpoolLink.
- Una scheda scansionata non collegata a una bobina viene segnalata solo in
  `moonraker.log`, non nella console Klipper.

Per formato dei dati, campi personalizzati e flusso dei componenti, vedi le [note di progettazione](design/spoolman.md). Per lo stato delle corsie AFC che espone `spool_id`, vedi [AFC-Lite](afc-lite.md).
