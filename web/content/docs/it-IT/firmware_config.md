---
title: "Configurazione firmware"
---

# Configurazione firmware {#firmware-configuration}


> Se usi ancora `extended.cfg`, migra le impostazioni a `extended2.cfg` oppure usa Firmware Config. Gli aggiornamenti da ForgeU1 1.0.5 mantengono l'`extended2.cfg` esistente.

Puoi configurare ForgeU1 in due modi.

1. **Interfaccia web Firmware Config** - Uno strumento web per gestire impostazioni, aggiornamenti firmware e risoluzione dei problemi
2. **extended2.cfg** - Un file di configurazione per personalizzare il comportamento del firmware

## Interfaccia web Firmware Config {#firmware-config-web-interface}

Accedi allo strumento Firmware Config su `http://<printer-ip>/firmware-config/` oppure tramite **Firmware Config** nella barra superiore di Fluidd e Mainsail. Il pulsante si apre in una nuova scheda. Fluidd lo mostra quando la connessione Moonraker selezionata usa lo stesso nome host di questa pagina, indipendentemente dalla porta, e lo nasconde quando è selezionato un altro nome host.

L'interfaccia è organizzata in cinque viste (**Panoramica**, **Impostazioni**, **Azioni**, **Aggiornamenti e backup** e **Aiuto e documentazione**) in una barra di navigazione adattiva (barra inferiore sugli schermi piccoli), con ricerca unificata tramite tavolozza comandi (`/` o `Ctrl+K`/`⌘K`), filtri per categoria, un interruttore **Solo modificati** che mostra le impostazioni diverse dai valori predefiniti, indicatori `Idle only` sui controlli bloccati durante le stampe, un pannello laterale di aiuto contestuale (`?` su righe, finestre e intestazione) e un selettore di temi `Auto` / `Dark` / `Light`. Le impostazioni con due opzioni usano selettori a segmenti; quelle con tre o più opzioni usano menu a discesa. Tutte le risorse e la documentazione vengono caricate localmente senza font, CDN o script esterni.

Firmware Config e Filament Manager seguono per impostazione predefinita la lingua del browser. Usa il selettore della lingua per cambiarla. Le due pagine condividono la preferenza (`u1-locale`) nello stesso browser e sulla stessa origine. L'ebraico usa un layout da destra a sinistra. Le traduzioni mancanti e le guide offline usano l'inglese. Leggi le guide tradotte sul [sito ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config nella barra superiore di Fluidd](screenshots/firmware-config-topbar.png) | ![Firmware Config nella barra superiore di Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Nota:** l'interfaccia Firmware Config è disponibile solo quando è abilitata la modalità avanzata. Sul touchscreen della stampante, vai a **Settings > Maintenance > Advanced Mode** e abilitala, poi riavvia la stampante.

![Panoramica Firmware Config](screenshots/firmware-config.png)

### Stato {#status}

Mostra informazioni di sistema tra cui:
- Versione firmware base
- Versione e profilo della build
- Slot firmware attivo (A/B)
- Nome dispositivo

### Collegamenti rapidi {#quick-links}

Collegamenti dinamici basati sulle impostazioni correnti:
- **Interfaccia web** - Apre Fluidd/Mainsail
- **Telecamera interna** - Stream della telecamera (quando il servizio con accelerazione hardware `v4l2-mpp` è abilitato)
- **Telecamera USB** - Stream della telecamera USB (quando abilitata)
- **Schermo remoto** - Accesso allo schermo remoto (quando abilitato)
- **Notifiche push** - Impostazioni delle notifiche ([Notifiche push](notifications.md))

### Impostazioni {#settings}

Dopo un salvataggio, la finestra attende le impostazioni aggiornate. Se il salvataggio è riuscito ma la pagina non ha potuto ricaricarle, chiudi la finestra e scegli **Aggiorna** invece di ripetere la modifica. Le richieste di aggiornamento scadono dopo 30 secondi. Le azioni diventano disponibili man mano che ogni elenco viene caricato con le rispettive richieste di conferma.

Modifica le impostazioni direttamente dall'interfaccia web:

| Impostazione | Opzioni | Descrizione |
|---------|---------|-------------|
| Interfaccia | Fluidd, Mainsail | Passa da un'interfaccia web all'altra |
| Tema web | Snapmaker U1 scuro, Snapmaker U1 chiaro, Originale | Scegli il tema Snapmaker U1 Studio per Fluidd e Mainsail (`[web] theme`, predefinito `u1-dark`). Ricarica Fluidd o Mainsail dopo il cambio; **Originale** ripristina le preferenze native dell'app |
| Richiedi accesso (solo Fluidd) | Abilitato, Disabilitato | Richiede l'accesso per l'API Moonraker |
| Regole dispositivi USB | Disabilitato, Abilitato | Applica all'avvio [permessi seriali USB o impostazioni di alimentazione hub](data_persistence.md#usb-device-rules) senza abilitare la modalità debug del touchscreen |
| Certificato HTTPS | Disabilitato, Autofirmato, Manuale, ACME | Configura [HTTPS e certificati client opzionali](https.md) |
| Syncthing | Disabilitato, Abilitato | [Sincronizza cartelle selezionate](syncthing.md) con dispositivi associati |
| Ask AI | Disabilitato, Abilitato | Mostra l'[assistente in sola lettura nel browser](assistant.md) |
| Esposizione telecamera interna | Auto, Manuale | Seleziona il controllo dell'esposizione per la telecamera interna con accelerazione hardware |
| Telecamera interna | Accelerazione hardware (v4l2-mpp), Snapmaker, Disabilitato | Seleziona il servizio telecamera (valore INI `paxx12` mantenuto per compatibilità) |
| Risoluzione telecamera interna | 1080p30, 1080p25, 1080p15, 1080p5 | Frequenza fotogrammi della telecamera interna (solo servizio `v4l2-mpp`; risoluzione fissa a 1080p per il rilevamento IA) |
| Stream RTSP telecamera | Abilitato, Disabilitato | Abilita lo streaming RTSP |
| Telecamera USB | Abilitato, Disabilitato | Abilita il supporto della telecamera USB |
| Risoluzione telecamera USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Risoluzione e frequenza fotogrammi della telecamera USB (solo servizio `v4l2-mpp`) |
| Schermo remoto | Abilitato, Disabilitato | Abilita l'accesso allo schermo remoto |
| Proteggi stampe attive | Abilitato, Disabilitato | Rifiuta le modifiche di Firmware Config e le richieste di riavvio/spegnimento host da Fluidd/Mainsail che interromperebbero una stampa attiva ([dettagli](#protect-active-prints)) |
| Ripristino configurazione estesa | Abilitato, Disabilitato | Mostra la sezione di backup e ripristino ([dettagli](#backup-and-restore)) |
| Riavvio e spegnimento host da Fluidd | Abilitato, Disabilitato | Consente i pulsanti di riavvio/spegnimento host di Fluidd e Mainsail tramite l'helper `sudo` presente nell'elenco consentito |
| Proteggi stream telecamere | Abilitato, Disabilitato | Richiede l'accesso Moonraker per `/webcam/` fino a `/webcam4/` (solo Fluidd; RTSP `:8554`/`:8555` non passa da nginx) |
| Esportatore metriche Klipper | Abilitato, Disabilitato | Abilita le metriche Prometheus |
| Provider VPN | Nessuno, Tailscale | Abilita l'accesso remoto VPN (sperimentale), con URL opzionale del server di controllo personalizzato (Headscale) |
| Cloud | Nessuno, OctoEverywhere | Abilita l'accesso remoto basato su cloud (sperimentale); funziona insieme all'autenticazione web |
| Rete | Nome host, alias mDNS del nome host | Configura il nome host DHCP/sistema ([nome host](hostname.md)) e l'annuncio `<mdns_hostname>.local` |
| Componenti Snapmaker | Rilevamento filamento, scrittura tag RFID, cancellazione bobina senza tag, tipo di piano riscaldato, alimentatori filamento, interfaccia touchscreen (sperimentale), lingua touchscreen | Seleziona hardware e componenti dell'interfaccia Snapmaker integrati ([traduzioni](touchscreen_translations.md)) |
| Integrazioni | Aggiornamento firmware, esclusione aggiornamento MCU già aggiornati, AFC Lite tramite Fluidd/Mainsail, integrazione Spoolman, archivio tag Spoolman, pulizia cache schede Spoolman, mantenimento sottotipo tag, assegnazione bobina selezionata in Fluidd, riscaldatore camera PandaBreath / DragonBreath (con interruttore attesa raffreddamento) | Integrazioni opzionali di accessori e servizi |
| Preferenze di stampa | Calibrazione mesh del piano forzata, elaborazione oggetti per mesh adattiva, timelapse forzato, pausa sicura per stampa per oggetto, calibrazione flusso intelligente, blocco manuale ventola di estrazione, velocità minima ventola di estrazione | Preferenze di comportamento della stampa ([modifiche](tweaks.md)) |
| Modifiche | Velocità massima, TMC AutoTune, corrente TMC ridotta, potenza lettore RFID (slot 3 e 4), sensore temperatura scheda madre, accelerazione Z, timeout inattività, risoluzione archi, grafici Input Shaper, hook ciclo di vita Klipper, disabilitazione risparmio energetico Wi-Fi | Modifiche sperimentali a Klipper ([modifiche](tweaks.md)) |
| Risoluzione dei problemi | Esclusione testina guasta | Esclusione temporanea del termistore della testina per continuare a usare le altre testine ([faulty_toolhead](faulty_toolhead.md)) |

![Impostazioni Firmware Config](screenshots/firmware-config-settings.png)

Le modifiche vengono applicate immediatamente e i servizi interessati vengono riavviati.

Firmware Config esegue una modifica alla volta. Una modifica avviata mentre un'altra è in corso viene rifiutata con `Another operation is already in progress`. Una modifica già avviata viene portata a termine anche se chiudi la pagina.

### Proteggi stampe attive {#protect-active-prints}

Mentre una stampa è in corso o in pausa, Firmware Config e Moonraker rifiutano:

- Aggiornamenti firmware da URL o file
- Ripristino di un backup della configurazione estesa
- **Riavvia Klipper** e **Riavvia sistema**
- Richieste di riavvio e spegnimento host da Fluidd e Mainsail (Moonraker restituisce HTTP `409`)
- **Ripristina impostazioni estese predefinite**, **Ripristina impostazioni estese e firmware di backup** e **Passa al firmware di backup**
- Altre impostazioni e azioni contrassegnate con `block_while_printing: true` nel rispettivo file YAML

Le impostazioni senza quel contrassegno continuano a riavviare i servizi durante una stampa. Firmware Config chiede a Moonraker lo stato della stampa. Se Moonraker non risponde entro 2 secondi, la modifica è consentita, così puoi comunque riparare una stampante con una configurazione danneggiata.

Per eseguire comunque queste modifiche durante una stampa, imposta **Proteggi stampe attive** su **Disabilitato**.

### Potenza lettore RFID (slot 3 e 4) {#rfid-reader-power-slots-3-and-4}

Mantieni **Originale** se tutti i tag vengono letti correttamente. Gli slot 3 e 4 condividono un lettore e, con una bobina con tag nello slot 4, lo slot 3 potrebbe non essere letto o mostrare il filamento dello slot 4. In tal caso scegli **Ridotta**, che abbassa la potenza del lettore degli slot 3 e 4 a circa un quarto. Entrambi cambiano insieme perché ridurre solo lo slot 3 ha impedito a un utente di leggere lo slot 4. Gli slot 1 e 2 non vengono mai modificati.

Se uno slot smette di leggere il proprio tag, torna a **Originale** e controlla la posizione del tag.

Per verificare una modifica:

1. Carica una bobina con tag sia nello slot 3 sia nello slot 4.
2. Apri la pagina Filamento e premi **Leggi tag bobina** alcune volte. La modifica dell'impostazione riavvia i lettori, quindi i tag devono essere letti di nuovo.
3. Ripeti con la sola bobina dello slot 3, poi con la sola bobina dello slot 4.

Ogni slot deve mostrare sempre il proprio filamento. Dettagli: [Potenza lettore RFID](design/rfid.md#rfid-reader-power).

### Risoluzione dei problemi {#troubleshooting}

Azioni disponibili:
- **Mostra versioni MCU** - Mostra le versioni firmware dei microcontrollori
- **Raccogli log di sistema** - Genera e scarica i log di sistema per il debug
- **Esporta backup della configurazione estesa** - Scarica la configurazione estesa ([dettagli](#backup-and-restore))
- **Riavvia Klipper** - Riavvia il servizio Klipper
- **Riavvia Moonraker** - Riavvia il servizio Moonraker
- **Riavvia sistema** - Riavvia la stampante
- **Annulla modifiche** - Rimuove le modifiche alla configurazione e disabilita la persistenza dei dati
- **Ripristina firmware di backup** - Ripristina la versione firmware precedente

### Scorciatoie da tastiera {#keyboard-shortcuts}

Quando il focus è fuori dai campi di testo, dai selettori e dalla composizione IME:

| Scorciatoia | Azione |
| --- | --- |
| `/` o `Ctrl+K` / `⌘K` | Apri la ricerca unificata tra impostazioni, azioni e documentazione |
| `?` | Apri il pannello di aiuto contestuale per la pagina corrente |
| `ArrowUp` / `ArrowDown` | Spostati tra i risultati della ricerca nella tavolozza comandi |
| `Home` / `End` | Vai al primo o all'ultimo risultato della ricerca |
| `Enter` | Apri il risultato della ricerca selezionato |
| `Escape` | Chiudi il pannello, la finestra modale o la tavolozza comandi in primo piano |

### Backup e ripristino {#backup-and-restore}

**Esporta** scarica `extended-config-backup.tar.gz`, una copia della cartella `extended` con `extended2.cfg` e i file in `klipper/` e `moonraker/`. Contiene eventuali password e token memorizzati in questi file, quindi non condividerla pubblicamente. Le modifiche che sono collegamenti a file nel firmware vengono memorizzate come copie. Dopo un ripristino rimangono come nel backup e gli aggiornamenti firmware non le aggiornano più. Per ricollegare una modifica, disabilitala e riabilitala. Il backup esclude i collegamenti simbolici che puntano a qualcosa di diverso dai file in `extended/` o `/usr/local/share/`, e i collegamenti fisici a file che appartengono a un altro utente.

Per ripristinare un backup:

1. Seleziona il file `.tar.gz` e premi **Ripristina**
2. La cartella `extended` corrente viene rinominata in `extended.backup.N` e il backup prende il suo posto
3. Riavvia la stampante

Il file può essere al massimo di 10 MB, anche dopo la decompressione, con al massimo 500 elementi e 2 MB per file. Gli archivi con collegamenti, file di dispositivo o percorsi esterni alla cartella vengono rifiutati e la configurazione corrente resta invariata.

Imposta **Ripristino configurazione estesa** su **Disabilitato** per nascondere la sezione e rifiutare i caricamenti di ripristino.

### Aggiornamento firmware {#firmware-upgrade}

Aggiorna il firmware usando uno di questi due metodi:

**Scarica da URL:**
1. Inserisci un URL firmware
2. Fai clic su "Scarica e aggiorna"
3. Il sistema scarica e installa il firmware

**Carica file:**
1. Seleziona o trascina un file firmware
2. Fai clic su "Carica e aggiorna"
3. Il file viene caricato e installato

Il sistema si riavvia automaticamente dopo un aggiornamento riuscito.

## File di configurazione (extended2.cfg) {#configuration-file-extended2cfg}

Per la configurazione avanzata, modifica direttamente il file di configurazione.

### Posizione del file {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Modifica del file di configurazione {#editing-the-configuration-file}

Il file `extended2.cfg` viene creato automaticamente dal firmware.

Alcune opzioni di Firmware Config, come modifiche e strumenti di risoluzione dei problemi, installano file in `extended/klipper/` o `extended/moonraker/` invece di scrivere in `extended2.cfg`.

#### Tramite Fluidd/Mainsail {#via-fluiddmainsail}

1. Sulla stampante, vai a **Settings > Maintenance > Advanced Mode** e abilitalo
2. Apri Fluidd o Mainsail nel browser web (`http://<printer-ip>`)
3. Vai alla scheda **Configuration**
4. Vai alla directory `extended` e apri `extended2.cfg`
5. Aggiungi o modifica le opzioni di configurazione (vedi sotto)
6. Salva il file
7. Riavvia la stampante

#### Tramite SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Dopo il salvataggio, riavvia la stampante.

### Opzioni di configurazione {#configuration-options}

#### [web] {#web}

**frontend** - Selezione dell'interfaccia web (solo una può essere attiva)
- `fluidd` (predefinito) - Interfaccia web Fluidd
- `mainsail` - Interfaccia web Mainsail

**firmware_config** - Abilita o disabilita l'interfaccia web Firmware Config
- `true` (predefinito) - Firmware Config disponibile su `/firmware-config/` quando la modalità avanzata è abilitata
- `false` - Firmware Config disabilitato anche quando la modalità avanzata è abilitata

**remote_screen** - Abilita l'accesso allo schermo remoto su `http://<printer-ip>/screen/`
- `true` - Abilita la visualizzazione dello schermo remoto e il controllo tattile nel browser web
- `false` (predefinito) - Accesso allo schermo remoto disabilitato

Nota: lo schermo remoto richiede una configurazione Moonraker aggiuntiva. Consulta [Accesso allo schermo remoto](remote_screen.md) per la configurazione completa.

**protect_active_print** - Rifiuta le modifiche di Firmware Config che interromperebbero una stampa attiva
- `true` (predefinito) - Vedi [Proteggi stampe attive](#protect-active-prints)
- `false` - Consente tali modifiche

**config_restore** - Ripristina un backup della configurazione estesa in Firmware Config
- `true` (predefinito) - Vedi [Backup e ripristino](#backup-and-restore)
- `false` - Nasconde la sezione e rifiuta i caricamenti di ripristino

**host_power_actions** - Consente le azioni di riavvio e spegnimento host da Fluidd e Mainsail
- `true` (predefinito) - Crea `/run/host-power-actions.enabled` affinché `/usr/bin/sudo` consenta `reboot`, `poweroff` e `halt` presenti nell'elenco consentito
- `false` - Rimuove il file di controllo affinché l'helper rifiuti i comandi di alimentazione dell'host

**protect_cameras** - Richiede l'accesso Moonraker per `/webcam/` fino a `/webcam4/`
- `true` - Impone `auth_request /webcam_auth_check;` sugli endpoint webcam del sito nginx attivo (solo Fluidd; RTSP su `:8554` e `:8555` non passa da nginx)
- `false` (predefinito) - Mantiene gli endpoint HTTP webcam accessibili senza accesso

#### [camera] {#camera}

**internal** - Selezione del servizio telecamera interna (solo uno può essere attivo)
- `paxx12` (predefinito) - Servizio telecamera v4l2-mpp con accelerazione hardware, WebRTC e timelapse
- `snapmaker` - Servizio telecamera Snapmaker nativo
- `none` - Disabilita la telecamera interna

**internal_resolution** - Frequenza fotogrammi della telecamera interna (solo servizio `v4l2-mpp`; risoluzione fissa a 1080p per il rilevamento IA)
- `1080p30`, `1080p25` (predefinito), `1080p15`, `1080p5`

**usb** - Selezione del servizio telecamera USB
- `paxx12` - Abilita la telecamera USB con il servizio `v4l2-mpp` con accelerazione hardware su `http://<printer-ip>/webcam2/`
- `none` (predefinito) - Telecamera USB disabilitata

**usb_resolution** - Risoluzione e frequenza fotogrammi della telecamera USB (solo servizio `v4l2-mpp`)
- `1080p30`, `1080p25` (predefinito), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Abilita il supporto streaming RTSP (solo servizio `v4l2-mpp`)
- `true` - Abilita lo streaming RTSP su `rtsp://<printer-ip>:8554/stream` (interna) e `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (predefinito) - Streaming RTSP disabilitato

**logs** - Destinazione dei log del servizio telecamera
- `syslog` - Abilita i log su `/var/log/messages`

#### [components] {#components}

**rfid** - Sistema di rilevamento dei tag filamento
- `snapmaker` (predefinito) - Lettore RFID integrato Snapmaker
- `external` - Disabilita i lettori integrati (utile per lettori esterni)
- `openrfid` - Rilevamento alternativo con supporto esteso per bobine e tag
- `openrfid-generic` - Come openrfid, etichetta tutti i produttori delle bobine come generici

Consulta [Rilevamento filamento alternativo](design/rfid.md#enabling-openrfid) per le istruzioni di configurazione.

**rfid_tag_writer** - Abilita i comandi di scrittura dei tag OpenSpool NTAG215/216 (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Carica `filament_tag_writer` in Klipper
- `false` (predefinito) - Mantiene disabilitata la scrittura dei tag

**rfid_clear_stale** - Cancella le informazioni memorizzate sulla bobina quando nessun tag risponde al caricamento o all'avvio di Klipper
- `true` - Considera `FM175XX_CARD_ACTIVATE_ERR` al caricamento/avvio come cancellazione (le modifiche manuali vengono comunque mantenute)
- `false` (predefinito) - Mantiene le informazioni sulla bobina memorizzate in precedenza

**skip_current_mcu_flash** - Salta l'installazione sugli MCU che eseguono già la versione firmware di destinazione durante `upgrade_all`
- `true` - Salta l'installazione sugli MCU principali e delle testine quando `get_mcu_version` corrisponde a `MCU_DESC` (vedi [Canali di aggiornamento firmware](firmware_upgrade.md))
- `false` (predefinito) - Aggiorna tutti gli MCU come il firmware originale

**gui_language** - Lingua dell'interfaccia touchscreen originale
- `stock` (predefinito) - Lingue del firmware originale
- `pl-PL`, `it-IT`, `pt-PT` - Traduzione inclusa mostrata al posto dell'inglese, vedi [Traduzioni touchscreen](touchscreen_translations.md)

Puoi anche [caricare una lingua touchscreen personalizzata](touchscreen_translations.md#uploading-a-language). La lingua del touchscreen è indipendente dalla preferenza del browser.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Testina di riserva](backup_toolhead.md) quando una bobina si blocca o finisce
- `none` - Comportamento originale (predefinito)
- `auto` - Passa a una testina con filamento compatibile
- `screen` - Consente anche di scegliere una riserva sul touchscreen

#### [rfid_power] {#rfid_power}

**slot34** - Potenza del lettore RFID degli slot 3 e 4
- `stock` (predefinito) - Potenza dalla configurazione originale (`medium` per lo slot 3 su alcune schede, altrimenti piena)
- `reduced` - Circa il 25% della potenza originale per gli slot 3 e 4

Vedi [Potenza lettore RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Abilita l'accesso remoto SSH tramite dropbear
- `true` - Abilita l'accesso SSH (autenticazione con password e chiave pubblica)
- `pubkey_only` - Abilita l'accesso SSH solo con chiave pubblica (accesso con password disabilitato)
- `false` (predefinito) - SSH disabilitato

Vedi [Accesso SSH](ssh_access.md) per dettagli sulle chiavi autorizzate e host.

**vpn** - Provider VPN per accesso remoto (solo uno può essere attivo)
- `none` (predefinito) - VPN disabilitata
- `tailscale` - Connettiti alla tua Tailnet tramite [Tailscale](https://tailscale.com)

**vpn_login_server** - URL opzionale del server di controllo Tailscale personalizzato (per esempio Headscale), passato come `--login-server` a `tailscale up`

Consulta [Accesso remoto VPN](vpn.md) per le istruzioni di configurazione.

**cloud**
- `none` (predefinito) - Nessun provider cloud abilitato.
- `octoeverywhere` - Accesso remoto [OctoEverywhere.com](https://octoeverywhere.com) (legge la chiave API Moonraker tramite `moonraker.sock` quando Autenticazione web è abilitata)

Consulta [Cloud per stampa 3D](cloud.md) per le istruzioni di configurazione.

#### [network] {#network}

**wlan_powersave_disable** - Disattiva il risparmio energetico Wi-Fi
- `true` (predefinito) - Disabilita il risparmio energetico Wi-Fi
- `false` - Mantiene il comportamento originale del risparmio energetico Wi-Fi

**hostname_mode** - Modalità del nome host DHCP e di sistema (vedi [Nome host della stampante](hostname.md))
- `stock` (predefinito) - Mantiene il nome host originale `U1` e non esegue il servizio di controllo del nome
- `auto` - Sincronizza il nome host dal nome della stampante
- `custom` - Usa `[network] hostname`

**hostname** - Nome host RFC 1123 personalizzato (1–63 caratteri) usato quando `hostname_mode` è `custom`

**mdns_hostname_alias** - Pubblica anche `<mdns_hostname>.local` come servizio mDNS `_http._tcp` accanto al record mDNS del numero di serie
- `true` (predefinito) - Pubblica l'alias quando è valido e diverso dal nome basato sul numero di serie
- `false` - Pubblica solo il record originale del numero di serie

#### [runtime] {#runtime}

**service_supervisor** - Riavvia i servizi ForgeU1 dopo un arresto anomalo
- `true` (predefinito) - Esegue Firmware Config e altri servizi supportati sotto `fake-service`
- `false` - Li avvia direttamente

#### [monitoring] {#monitoring}

**klipper_exporter** - Abilita l'esportatore di metriche Prometheus per Klipper
- `:9101` - Abilita le metriche su `http://<printer-ip>:9101/metrics`
- Formato personalizzato: `[host]:port` (per esempio `127.0.0.1:9101`, `:8080`)
- Non impostato (predefinito) - Esportatore Klipper disabilitato

Vedi [Monitoraggio](monitoring.md) per l'integrazione con Grafana, Home Assistant o DataDog.

#### [spoolman] {#spoolman}

Gestito da Firmware Config in **Impostazioni → Integrazioni**. Le chiavi opzionali includono `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` e `fluidd_assign`. Vedi [Integrazione Spoolman](spoolman.md) per i dettagli.

### Esempio di configurazione {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Identificare le impostazioni personalizzate {#identifying-customized-settings}

Quando modifichi un file di configurazione, il sistema crea automaticamente accanto a esso un file `.default` contenente i valori predefiniti originali. Per esempio, se personalizzi `extended2.cfg`, troverai `extended2.cfg.default` nella stessa directory.

Questo consente di:
- Vedere quali file hai personalizzato
- Confrontare le modifiche con i valori predefiniti
- Ripristinare i valori predefiniti se necessario

I file `.default` vengono aggiornati a ogni avvio per riflettere i valori predefiniti del firmware corrente.

## Note importanti {#important-notes}

- Dopo aver modificato `extended2.cfg`, riavvia la stampante affinché le modifiche abbiano effetto
- Il file usa il formato INI con sezioni come `[camera]` e `[web]`
- Le righe che iniziano con `#` sono commenti e vengono ignorate
- Se `extended2.cfg` contiene una riga non analizzabile, i servizi usano le impostazioni predefinite finché non viene corretta
- Un solo servizio telecamera può essere attivo alla volta per la telecamera interna
- Una sola interfaccia web può essere attiva alla volta
- Molte impostazioni di Firmware Config aggiornano `extended2.cfg`, ma alcune opzioni
  gestiscono file anche in `extended/klipper/` o `extended/moonraker/`

## Ripristino e reset {#recovery--reset}

### Ripristino della configurazione predefinita {#reset-to-default-configuration}

Per ripristinare la configurazione estesa predefinita, rimuovi o rinomina la cartella `extended` nella scheda Configuration di Fluidd/Mainsail, poi riavvia.

### Recupero password {#password-recovery}

Se dimentichi la password amministratore Moonraker quando Richiedi accesso/password (solo Fluidd) è abilitato:

1. Crea un file vuoto chiamato `extended-recover.txt` su un'unità USB
2. Inserisci l'unità USB nella stampante
3. Riavvia la stampante
4. La configurazione estesa (comprese le impostazioni di autenticazione) verrà salvata e ripristinata
5. Rimuovi l'unità USB
6. Riabilita Richiedi accesso/password (solo Fluidd) in Firmware Config per generare una nuova password amministratore

**Importante:** il metodo `extended-recover.txt` ripristina TUTTA la configurazione estesa, non solo l'autenticazione. Anche le altre impostazioni (telecamera, VPN ecc.) torneranno ai valori predefiniti.

### Ripristino da problemi di configurazione {#recovery-from-configuration-issues}

Se una configurazione non valida compromette Moonraker (la stampante non si connette al WiFi):

1. Crea un file vuoto chiamato `extended-recover.txt` su un'unità USB
2. Inserisci l'unità USB nella stampante
3. Riavvia la stampante
4. Verrà creato un backup della configurazione estesa in `extended.backup.N` e saranno ripristinati i valori predefiniti
5. Rimuovi l'unità USB (il file di ripristino verrà eliminato automaticamente)

Su Windows con "Nascondi le estensioni per i tipi di file conosciuti" abilitato, il file potrebbe essere salvato come `extended-recover.txt.txt`. Entrambi i nomi sono riconosciuti.

La stampante deve poter eliminare `extended-recover.txt` e `full-recover.txt`. Se l'unità USB è protetta da scrittura, il ripristino viene saltato perché si ripeterebbe a ogni avvio.

**Importante:** sia `extended-recover.txt` sia `full-recover.txt` ripristinano `[remote_access]` `ssh` a `false`. Se la configurazione iniziale non può essere completata, SSH è inaccessibile a meno che tu non inserisca anche `enable-ssh.txt` nell'unità USB (vedi [Riabilitare SSH tramite USB](#re-enabling-ssh-via-usb)).

### Ripristino completo {#full-recovery}

Se il ripristino delle impostazioni estese descritto sopra non basta, per esempio se una modifica persistente o il flag `/oem/.debug` mantiene uno stato danneggiato tra i riavvii, usa il ripristino completo. Oltre a ripristinare la configurazione estesa, rimuove `/oem/.printer_data` e `/oem/.debug`, quindi riavvia affinché l'overlay (`S01aoverlayfs`) e i dati della stampante (`S48setup-lava-env`) vengano ricostruiti dai valori predefiniti al prossimo avvio.

1. Crea un file vuoto chiamato `full-recover.txt` su un'unità USB
   (anche `full-recover.txt.txt` è riconosciuto)
2. Inserisci l'unità USB nella stampante
3. Riavvia la stampante
4. La stampante rimuove il file di ripristino, cancella i flag di persistenza e debug,
   contrassegna la configurazione estesa per il ripristino e si riavvia
5. Rimuovi l'unità USB

**Importante:** il ripristino completo reimposta TUTTA la configurazione estesa (incluso `[remote_access]` `ssh` a `false`) e cancella modifiche persistenti e dati della stampante. Usalo solo quando un normale ripristino `extended-recover.txt` non risolve il problema.

### Riabilitare SSH tramite USB {#re-enabling-ssh-via-usb}

Sia `extended-recover.txt` sia `full-recover.txt` ripristinano `[remote_access]` `ssh` in `extended2.cfg` a `false`, bloccando l'accesso SSH se la configurazione iniziale non può essere completata. Per abilitare SSH all'avvio senza touchscreen o interfaccia web:

1. Crea un file vuoto chiamato `enable-ssh.txt` su un'unità USB FAT32
   (anche `enable-ssh.txt.txt` è riconosciuto su Windows con estensioni dei file nascoste)
2. Inserisci l'unità USB nella stampante
3. Riavvia la stampante
4. Durante l'avvio, `S49extended-config` imposta `[remote_access]` `ssh` su `true` in
   `extended2.cfg`, scrive `/mnt/udisk/enable-ssh-log.txt` con il risultato e gli indirizzi IPv4 correnti ed elimina il file di attivazione solo se l'aggiornamento riesce e `[remote_access]` `ssh` viene riletto come `true`; altrimenti `enable-ssh.txt` rimane sull'unità USB e il log registra l'errore e suggerisce `extended-recover.txt`.
5. La stampante attende in background fino a 90 secondi che Dropbear risponda e che venga assegnato un indirizzo IPv4. Nel registro, `dropbear` indica se il servizio risponde e `ssh_enable` se l'impostazione è stata applicata. Attendi 2 minuti interi prima di rimuovere l'unità USB.

Puoi inserire `enable-ssh.txt` accanto a `extended-recover.txt` (o `full-recover.txt`) sulla stessa unità USB per ripristinare la configurazione e mantenere SSH abilitato dopo il ripristino.

### Estensioni personalizzate installate tramite SSH {#custom-extensions-installed-via-ssh}

I metodi di ripristino descritti sopra reimpostano solo le modifiche apportate tramite la configurazione estesa supportata. L'installazione di estensioni o modifiche di terze parti tramite SSH (per esempio [helixscreen](https://github.com/prestonbrown/helixscreen)) scrive file al di fuori di questo meccanismo, quindi né `extended-recover.txt` né `full-recover.txt` garantiscono l'annullamento di tali modifiche. Queste modifiche possono compromettere il sistema e, in alcuni casi, rendere molto difficile il ripristino.

Installa estensioni personalizzate tramite SSH solo se comprendi i rischi e sai come ripristinare la stampante. Se qualcosa non funziona, prova il ripristino in quest'ordine:

1. `extended-recover.txt` — ripristina solo la configurazione estesa
2. `full-recover.txt` — cancella anche le modifiche persistenti, i dati della stampante e il flag
   di debug, quindi riavvia
3. Reinstalla il firmware originale o ForgeU1 (vedi [Guida all'installazione](install.md)) se
   nessuno dei due metodi di ripristino risolve il problema

## Documentazione correlata {#related-documentation}

- [Supporto telecamere](camera_support.md) - Funzioni delle telecamere e streaming WebRTC
- [Include personalizzati Klipper e Moonraker](klipper_includes.md) - Aggiungi file di configurazione personalizzati
- [Hook di stampa Klipper](klipper_hooks.md) - Reagisci agli eventi del ciclo di vita della stampa tramite macro hook
- [Persistenza dei dati](data_persistence.md) - Comprendere l'archiviazione persistente
- [Accesso remoto VPN](vpn.md) - Accesso remoto sicuro tramite Tailscale
- [Riscaldatore camera Panda Breath](panda_breath.md) - Integrazione BIQU Panda Breath con Klipper
