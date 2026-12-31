---
title: "Modifiche del fork"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Modifiche del fork {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) è un fork `GPL-3.0-or-later` di [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Combina il firmware originale Snapmaker U1 `2.2.0.262` con patch della comunità e backport da `Snapmaker/u1-klipper` e `Snapmaker/u1-moonraker`. ForgeU1 non è affiliato a Snapmaker.

## Identità del fork e configurazione di compilazione {#fork-identity-and-build-configuration}

- **Repository**: `bloodf/ForgeU1` (rinominato da `bloodf/SnapmakerU1-Extended-Firmware`; avvisi in [README.md](../README.md), [RELEASE.md](../RELEASE.md) e [RELEASE.dev.md](../RELEASE.dev.md)).
- **Base originale**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configurato in [vars.mk](../vars.mk)).
- **Schema delle versioni**: i rilasci seguono Semantic Versioning (`vMAJOR.MINOR.PATCH`, a partire da `v1.0.0`, valore predefinito in `FORGEU1_VERSION` in [vars.mk](../vars.mk)) tramite [`scripts/next_version.sh`](../scripts/next_version.sh) e [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), ignorando i vecchi tag upstream `*-paxx12-*`. Le anteprime rolling manuali usano `v<next>-develop-<sha>` e le pull request usano `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` mantiene `"fork": "bloodf"` e `"codename": "bloodf"` per la compatibilità con `u1control`.
- **Aggiornamenti OTA**: ogni compilazione incorpora `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` in [vars.mk](../vars.mk)) in `/etc/FIRMWARE_SOURCE_URL` e rifiuta i mirror di aggiornamento upstream `paxx12` durante la compilazione e l'avvio. Le stampanti esistenti con `bloodf/SnapmakerU1-Extended-Firmware` possono ancora scaricare gli artefatti del rilascio `bloodf/ForgeU1`. **Firmware Upgrade Channel** in Firmware Config usa per impostazione predefinita `auto` (`stable` nelle compilazioni di rilascio, `rolling` nelle rolling), supporta `testing` e `none`, verifica prefisso del repository, profilo di compilazione, dimensione e checksum SHA-256 prima del flash e usa `/usr/local/bin/curl` con soli reindirizzamenti HTTPS. USB Local Update nella [guida all'installazione](install.md) rimane disponibile.
- **Protezione Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) è limitato a `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` affinché i push del fork non eseguano le distribuzioni della documentazione upstream.
- **Modello di sincronizzazione upstream**: le modifiche upstream vengono integrate tramite `git merge upstream/develop`, mantenendo i file di identità del fork e i branch delle PR mantenute sopra i commit upstream.

## ForgeU1 develop {#forgeu1-develop}

- In `64-app-openrfid`, OpenRFID riconosce il codice materiale Creality `01004` come Hyper Stardust PLA. Riporta `0` sia per la temperatura sia per il tempo di essiccazione perché il profilo non specifica dati di essiccazione.
- HelixScreen passa da `1.1.6` a `1.1.7`. La nuova versione include correzioni upstream per le schermate di input shaper e viti del piano della U1 e impedisce di muovere la testina dalla schermata di movimento durante una stampa. Se HelixScreen è già installato, esegui **Aggiorna HelixScreen** in Firmware Config dopo aver aggiornato il firmware. Non provato su una U1 fisica.
- Pushraker `0.4.10` sostituisce la `0.4.9`, limita la memoria dei modelli di notifica e invia le notifiche dei file G-code con durata, peso o nome insoliti.

## ForgeU1 1.3.0 {#forgeu1-130}

Installa il file Base `.bin` completo del tuo profilo per aggiornare il lettore dei manifesti di `extended-module`. Questa versione non è ancora stata provata su una U1 fisica.

- Il profilo sperimentale `extended-multiace` ora usa multiACE `2.02`. Firmware Config e il programma di installazione ignorano le versioni precedenti impostate localmente, come la `2.01.1`. Aggiorna il pacchetto separatamente con la stampante inattiva. La stampante si riavvierà.
- In `64-app-openrfid`, OpenRFID riconosce ora altri 72 ID di marca TigerTag (210 in totale) e il modello `vendor` mostra i nomi corrispondenti. L’`unique_id` cambia per queste 72 marche prima sconosciute, un aspetto rilevante per gli esportatori personalizzati.
- L’ID materiale TigerTag 10222 (MABS) viene ora riconosciuto e indicato come `ABS`. Le altre mappature dei materiali non cambiano. Le temperature provengono sempre dal tag. MABS e ABS ora hanno valori di `unique_id` distinti.
- In `64-app-openrfid`, `headers` in `[webhook_exporter]` di `openrfid_user.cfg` ora accetta un oggetto JSON con nomi e valori testuali, come `headers = {"X-Source": "OpenRFID"}`. Senza intestazioni, ometti l’opzione o usa `{}`. Un’opzione vuota, `null` o un altro valore non valido blocca solo quel webhook e il servizio resta attivo. Gli errori di invio vengono registrati senza l’URL.
- In `64-app-openrfid`, OpenRFID ora conserva la modalità colore (`MULTI_MODE`) dei tag Snapmaker M1, così i gradienti non vengono mostrati come colori a segmenti.
- In `64-app-openrfid`, OpenRFID ora riporta un sottotipo vuoto per i tag Snapmaker M1 con codice di sottotipo 0, come il firmware originale, invece di `Reserved`. Lo `unique_id` non cambia.
- In Firmware Config, un’impostazione salvata viene confermata appena le impostazioni sono ricaricate, senza attendere i controlli più lenti di stato o aggiornamenti.

## ForgeU1 1.2.0 {#forgeu1-120}

Installa l’immagine Base completa (`.bin`) del tuo profilo per aggiornare SSH, gli script di avvio, i binari della videocamera, l’esportatore Prometheus, gli strumenti HTTPS e `rsync`. Questa versione non è ancora stata testata su una stampante U1 fisica.

- `64-app-openrfid` include `OpenRFID#40` (il layout OpenTag3D 2.004, così i tag 2.004 non registrano più un avviso di versione più recente) e `OpenRFID#31` (un aggiornamento del database TigerTag che aggiunge 17 materiali e 20 marchi).
- Gli hook dei servizi eseguiti come root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) e la persistenza del Wi-Fi (`49-feature-wifi-persistence`) preparano i file temporanei in `/oem/.hook-tmp` (`0700`), accessibile solo a root e fuori dalle directory di proprietà di `lava`. Gli hook della fotocamera fissano una configurazione esistente con un hard link prima di copiare i backup `.bak`.
- `S49extended-config` e `S49modular-layer` sincronizzano i file predefiniti con `sync-extended-config`, saltando i percorsi in cui `printer_data`, `config`, `extended` o una sottocartella sono link simbolici, e il ripristino (recovery) salta qualsiasi voce `extended.backup.N` esistente, compresi i link simbolici. Il ripristino della configurazione in `firmware-config.py` prepara i file in `/oem/.firmware-config-restore` (`0700`), accessibile solo a root, usa `lchown` e rifiuta i link simbolici nelle destinazioni di preparazione o di scambio. Quando è eseguito come root, `extended-config.py` rifiuta le configurazioni che sono link simbolici e chiama `fchown` solo sui file di lock che crea in modo esclusivo. Rifiuta inoltre i file non regolari, come le FIFO, durante la lettura o il blocco. La CI delle pull request esegue `test_extended_config_sync.py`.
- `67-app-monitoring` aggiorna `prometheus-klipper-exporter` alla `v0.19.0`, che include upstream i collector della U1, e mantiene la validazione esadecimale del colore del filamento di ForgeU1. Esporta le altre letture di un estrusore anche quando `temperature` manca o è `null`, omette i campi mancanti e conserva gli zeri riportati.
- `60-app-camera` scarta i fotogrammi V4L2 in eccesso prima della codifica, così gli stream della fotocamera interna mantengono la frequenza richiesta.
- Gli script di init di schermo remoto, OpenRFID, cloud, VPN ed exporter Prometheus segnalano `FAIL` quando il demone non può essere avviato, e `extended-pkg` segnala un errore quando non riesce a rimuovere un pacchetto.
- `30-feature-ssh` salva `authorized_keys_root` e `dropbear_ed25519_host_key` in `/oem/dropbear/` (`0700`), accessibile solo a root, fuori da `/oem/printer_data/` di proprietà di `lava`. Migra una sola volta i file esistenti e ripunta i vecchi collegamenti simbolici `/root/.ssh/authorized_keys`. `authorized_keys_lava` resta in `/oem/printer_data/dropbear/`. Gli archivi di chiavi che non sono file regolari, come FIFO o directory, vengono rifiutati perché `S50dropbear` non possa bloccarsi all’avvio. [Accesso SSH](ssh_access.md) spiega come rigenerare una chiave host migrata.
- Gli hook dei servizi eseguiti come root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` e `69-app-helixscreen`) controllano la presenza di collegamenti simbolici nei percorsi `printer_data` e scrivono i file di configurazione in modo atomico tramite file temporanei, evitando sovrascritture tramite collegamenti simbolici e che un `chown` ricorsivo esca dall’albero.
- Il vecchio `18_firmware_upgrade.yaml` salva lo stato dell’aggiornamento in sospeso in `/run/firmware-upgrade` (`0700`), accessibile solo a root, invece che in `/tmp`. `export-extended-config` crea i backup con `tarfile` di Python, omettendo gli hard link tra proprietari diversi e i collegamenti simbolici che puntano fuori da `extended/` e `/usr/local/share/`.
- La CI delle pull request esegue `test_init_launch.py`, `test_dropbear_keys.py` (anche con lo `S50dropbear` originale), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` e le suite `#941` sulle miniature Moonraker nelle sottodirectory (`test_metadata_thumbnails_941.py` e `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` integra `OpenRFID#28`, la correzione della temperatura del piano di `OpenRFID#32` e i miglioramenti alla gestione di più colori di `OpenRFID#37`. Se `bed_temp` non è impostato, OpenTag3D usa `min_bed_temp` o `max_bed_temp`. TigerTag riporta la temperatura del piano registrata sul tag anziché `0`. OpenSpool ignora i valori di `additional_color_hexes` che non sono liste e include tutti i colori decodificati nel calcolo dell’hash per `unique_id`.
- La CI delle pull request esegue `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` e `test_multiace_config_sanitizer.sh`. Il ciclo di test del pacchetto OpenRFID installato salta il test autonomo del wrapper.
- `48-feature-https` aggiorna `acme.sh` alla `3.1.8` e `dnspython` alla `2.9.2`. `forgeu1-https` richiede chiavi `ec-384` e usa la rotazione progressiva delle chiavi di `acme.sh` durante `--issue`, così i rinnovi pianificati migrano i certificati `ec-256` esistenti senza `--force`.
- `01-system-utils` compila `rsync` `3.2.9` (3.2 LTS) dal codice sorgente con OpenSSL 3, includendo le correzioni di sicurezza e integrità dei dati di `3.2.8` e `3.2.9` mantenendo il protocollo 31.

- `octoeverywhered` legge la chiave API di Moonraker nel processo del servizio. La chiave non compare negli argomenti JSON di avvio, nell’ambiente, nei registri di avvio o in `syslog`. Il servizio crea `octoeverywhere.conf` con permessi `0600` se manca, rifiuta i collegamenti simbolici e interrompe l’avvio se non riesce a salvare la configurazione del servizio ausiliario. Se usavi OctoEverywhere con l’autenticazione di Moonraker attiva, rigenera la chiave API di Moonraker dopo l’aggiornamento.
- `15_settings_security.yaml` passa la nuova password dell’utente `admin` di Moonraker a `curl` tramite l’ingresso standard (`--data-binary @-`) anziché dalla riga di comando. `extended-config.py` apre i file di blocco con `O_NOFOLLOW` e chiude il descrittore in caso di errore. `S49extended-config` elimina i collegamenti simbolici interrotti prima di copiare i file predefiniti, ripristinando così `extended2.cfg` prima del recupero dell’accesso SSH tramite USB.
- `30-helixscreen.sh` verifica se `/oem/printer_data/gui/wpa_supplicant.conf` o le cartelle superiori sono collegamenti simbolici prima di accedere al file. Imposta i permessi `0600` sulla configurazione Wi-Fi salvata e non riavvia `wpa_supplicant` se `chmod` o `chown` fallisce.
- `S99openrfid` passa il percorso `/var/run/openrfid.cfg` a `openrfid.py`, che scrive la configurazione unificata con `O_NOFOLLOW` e imposta i permessi a `0600`. Apre la cartella dei registri con `O_DIRECTORY | O_NOFOLLOW`, verifica `openrfid.log` con `fstat` ed evita i collegamenti simbolici durante la rotazione di mezzanotte e la pulizia delle copie di sicurezza. Se la scrittura su file viene rifiutata, continua a inviare i messaggi a `syslog` e `stderr`.
- `OpenRFID#47` OpenRFID ripete la lettura se l’UID è vuoto, entro il limite consueto. Le richieste ricevute durante la scansione conservano tutti i tentativi.
- `#725` SpoolLink registra i millimetri consumati per bobina nella cronologia dei lavori di Moonraker (`spool_usage`). Moonraker usa la strategia `basic` per il monitoraggio di questo campo della cronologia.
- `#1031` La diagnostica SSH tramite USB attende in sottofondo fino a 90 secondi il messaggio identificativo di Dropbear e un indirizzo IPv4 con ambito globale su `eth0` o `wlan0` (tramite DHCP o statico).
- `#1023` `#981` Firmware Config valuta `if_config` nel proprio processo e usa al massimo due thread per le letture.
- `stream-webrtc` include `"iceServers": []` nelle offerte affinché Fluidd `v1.39.0` inoltri i candidati ICE ricevuti in seguito.
- `#553` `#1029` Le guide descrivono tutti e cinque i pacchetti autonomi, incluso Syncthing `v2.2.0`. Spiegano come la U1 registra video a intervalli con la videocamera interna e come `fix_timelapse` può recuperare i fotogrammi esistenti.
- Tutti i client di aggiornamento conservano ogni sezione `## Notice`. Il vecchio client OTA verifica l’URL di origine del firmware prima di scaricarlo.
- Il pacchetto autonomo di OctoEverywhere passa da `5.4.1` a `5.5.2`.
- `OpenRFID#36` OpenRFID legge il secondo e il terzo colore delle etichette TigerTag.
- `OpenRFID#42` OpenRFID riconosce tutti i 18 tipi di materiale originali di Snapmaker, inclusi `PEBA` e `TPE`.
- `#1034` I test di SpoolLink impongono una ricerca rigorosa dei componenti e verificano che una nuova scansione della scheda ricarichi la bobina senza il componente `spoolman` di Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 integra le modifiche di `upstream/develop` fino a `cf0fc0d8`. Mantiene HelixScreen `1.1.6` e il proprio assistente al posto di `#1026`.
- La Base `1.1.0` consente la ripresa dello streaming RTSP per ogni client e aggiunge metriche Prometheus per i quattro hotend, l’utensile attivo e i canali degli alimentatori.
- Firmware Config e Filament Manager condividono un'impostazione della lingua del browser. I pannelli web e il sito supportano 15 lingue, incluso l'ebraico. Le [guide offline](firmware_config.md) rimangono in inglese. Le [traduzioni touchscreen personalizzate](touchscreen_translations.md) seguono upstream `#1032`.
- SpoolLink e Filament Manager paginano i risultati Spoolman oltre le 1.000 bobine. OpenRFID legge il secondo colore dei tag Bambu bicolore nel corretto ordine dei byte (`OpenRFID#50`).
- Un cambio utensile fallito azzera il timer. Il [priming intelligente durante il cambio utensile](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), l'aumento della ventola del driver (`#932`) e il raffreddamento rapido dell'ugello (`#903`) richiedono l'attivazione esplicita. Verifica il supporto della scheda e il comportamento di stampa prima dell'uso.
- Le [regole per dispositivi USB](data_persistence.md#usb-device-rules) richiedono un'attivazione separata e usano un formato di regole limitato (`#1046`, `#1047`). Le reti Wi-Fi salvate persistono dopo i riavvii (`#592`). La diagnostica oscura i valori `psk`. L'esposizione della fotocamera interna è automatica per impostazione predefinita (`#862`).
- Installa la nuova immagine Base per [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) e Pushraker `0.4.9` (`#1048`). HTTPS e Syncthing sono disattivati per impostazione predefinita. Pushraker limita l'uso della memoria durante la lettura di file di stampa grandi.
- Anche l’esposizione manuale della fotocamera, la memorizzazione delle reti Wi-Fi e Ask AI richiedono l’immagine di base `1.1.0`. Con le versioni precedenti della base, raccogli i dati diagnostici in Firmware Config. La riga di comando usa ancora il vecchio filtro.
- [Ask AI](assistant.md) è un'implementazione separata in sola lettura. Usa guide locali e un modello browser facoltativo. Non esegue modelli sulla stampante e non include codice da `paxx12/ai-assistant`.
- Il programma host che impacchetta le risorse gestisce interi con il bit alto impostato e nomi di file brevi. I controlli delle pull request compilano anche `extended-paxx12`.

## Pull request upstream integrate {#integrated-upstream-pull-requests}

Queste pull request upstream sono integrate nel fork `develop`. Tutte le patch Klipper, `fluidd.cfg` e Moonraker sono state verificate con una prova di applicazione sui sorgenti originali `2.2.0`. I test sulla stampante restano necessari prima dell'uso quotidiano.

| PR | Titolo | Note |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | In [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID riprova la sottoscrizione a Moonraker all'avvio. |
| `#827` | `Remote screen: proxy /screen/stream` | Vedi [Accesso remoto allo schermo](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Confronta i nomi host senza porte in `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Con test unitari. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Mantiene le conferme delle azioni durante l'aggiornamento e applica un timeout alle letture bloccate. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Esteso a `printer_v2.cfg` (`gd32h757`), con test unitari. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Vedi [Integrazione Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Migliore gestione degli errori HTTP e ripristino del canale quando Spoolman si riconnette. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Sostituisce la posizione al caricamento; cancella solo `<printer> T<n>` allo scaricamento. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Solo cherry-pick: codici sottotipo OpenRFID 9–18 e fallback per sottotipo sconosciuto, più `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Un `SKU` stabile diverso da zero, affinché `print_task_config` non perda gli scambi OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Associazione dei supporti, blocco dell'anteprima di scambio e segnalazione dei riavvii falliti. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`; mantiene la velocità non scalata tra i cambi utensile. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Spostato in `11-patch-klipper` come `11_purifier_startup_detection.patch`; `2.2.0` originale presenta ancora il bug. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Solo patch Moonraker, senza la modifica Klipper `toolchange_guard.cfg`. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Aggiorna anche la patch delle miniature `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Le chiavi di `root` e la chiave host sono salvate in `/oem/dropbear/` (migrate da `/oem/printer_data/dropbear/`); le chiavi di `lava` restano in `/oem/printer_data/dropbear/`. Vedi [Accesso SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Ribasato sul contesto `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), che disabilita anche il polling del connettore DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Vedi [Supporto fotocamere](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Vedi [Compilazione dai sorgenti](development.md). |
| `#1010` | `Update multiACE to v2.01` | Vedi [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Adattato nuovamente a `2.2.0` `fluidd.cfg` originale: `INNER_PAUSE` evita gli oggetti finiti più alti e `INNER_RESUME` sposta prima `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Vedi [Correzione della distorsione](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Le tre impostazioni sono bloccate durante una stampa. Vedi [Passaggi all'avvio della stampa](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Nuovo overlay `43-feature-switch-print-extruder`. Il commit della PR che fissa Pushraker è stato escluso (il fork include già `0.4.10`). Vedi [Cambiare testina durante la stampa](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Nuovo overlay `44-feature-backup-toolhead`, disattivato per impostazione predefinita. Il fork ignora la pausa di `SWITCH_PRINT_EXTRUDER` e protegge il file di ripristino. Vedi [Testina di riserva](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, ribasato sulla patch del gradiente `05`. |

## Correzioni destinate a upstream (`wave-3`) {#upstream-targeted-fixes-wave-3}

Questi branch si basano direttamente su `upstream/develop` (`7a94b56a`) e sono integrati nel fork `develop`:

| Issue / branch | Riepilogo | Note di integrazione |
|---|---|---|
| `chore/helixscreen-1.1.4` | Aggiorna HelixScreen incluso da `1.1.3` a `1.1.4` | SHA-256 e struttura dell'archivio verificati in `69-app-helixscreen` `extended-pkg/helixscreen` (relativo a `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Aumenta il limite cgroup di OctoEverywhere a `128M` e supervisiona con `fake-service --retry 5` | Protegge la rotazione dei log, rimuove il filtro di corrispondenza `-u lava` difettoso in `S99cloud` e corregge la gestione di `$DIR`/`$STATE_DIR` in `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Supporta il trigger USB `enable-ssh.txt` e `enable-ssh.txt.txt` in `S49extended-config` | Riabilita `[remote_access] ssh = true` prima dell'avvio di `S50dropbear` e documenta il comportamento di ripristino in [Configurazione firmware](firmware_config.md) e [Accesso SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Aggiunge `POST /server/spoollink/assign` (`server.spoollink.assign`) e Klipper `status: "clear"` | Aggira la coda G-code da Filament Manager (ripiega su `SET_SPOOL_ID` solo su `-32601`). Non esegue `FLOW_RESET_K` alla cancellazione. |

Risolto in `wave-4`: SpoolLink ora supporta i valori sentinella `-` e `none` nel campo `variant` di Spoolman per indicare un sottotipo esplicitamente vuoto, mantenendo il fallback Snapmaker `Basic` quando il modulo lascia `variant` vuoto o `'""'`.

## Rafforzamento Wave 4, correzioni e interruttori Firmware Config {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config**: `extended-config.py` usa un parser tollerante, blocco dei file e scritture atomiche. Il backend web aggiunge controlli CSRF same-origin, una sola azione alla volta (`409`), una protezione durante le stampe attive, input facoltativi e backup e ripristino della configurazione come `.tar.gz`. Le azioni vengono eseguite in un cgroup dedicato e continuano dopo la disconnessione del client. `S49extended-config` non si riavvia più in ciclo con un'unità USB di sola lettura e i file tweak v1 vengono rimossi su `gd32h757`.
- **Esecuzione e diagnostica**: `fake-service` riavvia i servizi con backoff esponenziale e azzeramento dopo 60 s di stabilità. Supervisiona i servizi VPN, cloud, schermo remoto ed esportatore Prometheus. Aggiunge l'archivio `extended-diag` con dati sensibili oscurati e un pannello di stato per memoria e cgroup, rende `extended-pkg` atomico con timeout dei download e rifiuta archivi di chiavi SSH collegati simbolicamente.
- **Moonraker, OTA e fotocamera**: corregge la race condition `notify_klippy_ready` / `_klippy_started` e la ricerca delle miniature nelle sottocartelle (anche per `extended-afc`), aggiunge `fork-firmware-upgrade.py` (GitHub Releases con verifica SHA-256), una modalità di streaming della fotocamera interna e collegamenti ai controlli della fotocamera.
- **SpoolLink e RFID**: limita i colori a 5, passa il tag `SKU`, serializza il mirroring della posizione per canale e lo ripete alla riconnessione, senza più bloccare l'avvio di Moonraker. Aggiunge una protezione UID duplicati (`#694`), colori con gradiente e alfa (`#818`), diagnostica degli ID bobina scartati (`#1003`), valori sentinella `variant` (`#897`) e conservazione di `CARD_UID` (`#847`). Include l'esportatore socket Unix della PR OpenRFID `#45`. Filament Manager sanifica gli argomenti G-code e sospende il polling nelle schede nascoste.
- **Sicurezza Klipper**: rende configurabile la pausa sicura Print-by-Object, aggiunge hook del ciclo di vita con isolamento degli errori (`print_hooks.py`), esegue `_CANCEL_PRINT_` dopo `TURN_OFF_HEATERS` e rimuove le impostazioni inutilizzate dei driver TMC da `tmc_autotune.cfg`.
- **CI e compilazione**: corregge la corrispondenza dei tag del changelog, le note di rilascio rolling e le chiavi della cache, risolve i commenti delle PR tramite SHA del commit, esegue più test unitari sulle pull request, fissa `AFC-Klipper-Add-On` e aggiunge `scripts/check_patches.sh` e `upstream_sync_check.yaml`.

### Nuove pagine e interruttori Firmware Config {#new-firmware-config-pages-and-toggles}

| Sezione | Chiave / ID | Controllo | Predefinito |
|---|---|---|---|
| Web | `protect_active_print` | Proteggi le stampe in corso (`true` / `false`) | `true` |
| Web | `config_restore` | Ripristina la configurazione estesa (`true` / `false`) | `true` |
| Ripristino (azione) | `export-extended-config` | Esporta il backup della configurazione estesa (`tarfile`) | — |
| Videocamera | `camera-internal-stream-mode` | Modalità di trasmissione della videocamera interna (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Videocamera (collegamenti) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Servizi (azione) | `restart-cameras` | Riavvia i flussi video delle videocamere | — |
| Integrazioni | `fork-firmware-upgrade` | Aggiornamenti del firmware del fork (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Aggiornamenti (azioni) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Controlla e installa aggiornamento GitHub | — |
| Integrazioni | `spoolman_mirror_location` | Replica la posizione di Spoolman (ora visibile, `PRINTER_NAME` facoltativo) | `disabled` |
| Integrazioni | `spoolman_duplicate_uid_guard` | Protezione dagli UID duplicati (`#694`) | `true` |
| Integrazioni | `spoolman_extended_colors` | Metadati estesi del colore (`#818`) | `true` |
| Integrazioni | `spoolman_drop_logging` | Diagnostica della perdita dell’ID della bobina (`#1003`) | `false` |
| Componenti Snapmaker | `openrfid_transport` | Trasporto tra OpenRFID e Moonraker (`socket` / `http`) | `socket` |
| Preferenze di stampa | `pbo_safe_pause` | Pausa sicura nella stampa per oggetto (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Regolazioni | `klipper_hooks` | Hook del ciclo di vita di Klipper (`enabled` / `disabled`) | `enabled` |
| Regolazioni | `wlan_powersave_disable` | Disattiva il risparmio energetico del Wi-Fi (`true` / `false`) | `true` |
| Monitoraggio e debug | `service_supervisor` | Supervisore del riavvio automatico dei servizi (`true` / `false`) | `true` |
| Monitoraggio e debug | `memory_status` | Pannello esteso dello stato della memoria (`true` / `false`) | `true` |
| Stato | `memory` | Pannello memoria e cgroup (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Risoluzione dei problemi (azione) | `collect-extended-diag` | Raccogli dati diagnostici estesi (archivio con dati sensibili oscurati) | — |

## Contratti Wave 7 `u1control`, indipendenza dello schermo IA e API modulari {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Vedi [API e contratti ForgeU1](u1_apis.md) per schemi di richiesta e risposta e oggetti di stato Klipper. Tutte le aggiunte Wave 7 rimangono nei percorsi `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Contratti**: nginx `auth_request` con `X-Api-Key`, JWT, cookie o token monouso; `block_while_printing: true` per ogni impostazione e azione che riavvia Klipper o la stampante; stato dello scarico del purificatore; stato SpoolLink; e `GET /firmware-config/api/capabilities`.
- **API**: RFID con letture NTAG213 in sola lettura, pianificatore di stampa, riepilogo e artefatti di calibrazione, telemetria dello stato, controlli della fotocamera e verifica preliminare della stampa.
- **Oggetti e modifiche Klipper**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` e le funzioni `phase_stepping_unlocked` e `adaptive_pa_coil` ad attivazione esplicita.
- **Rilevamento difetti IA**: funziona con entrambi gli schermi (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Correzioni riportate da Snapmaker `u1-klipper` e `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| PR upstream | Patch | Riepilogo |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Cambia `max(1.0, duty + 0.05)` in `min(1.0, duty + 0.05)` affinché i tentativi di caricamento della fase 3 aumentino gradualmente `0.85` fino a `1.0` invece di saltare a `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Mantiene la temperatura dell'ugello convalidata del file G-code in `FLOW_CALIBRATE` anche se un altro campo velocità viene rifiutato. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Riporta `max_z_velocity` e `max_z_accel` nello stato `toolhead` quando definiti su `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Solleva Z prima del primo spostamento XY dopo l'uscita da un oggetto saltato (applicato sopra `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Mantiene il fattore di flusso misurato quando lo stesso filamento viene ricaricato durante una pausa per esaurimento. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copia `result.get("print_stats", {})` con `dict(...)` affinché gli eventi pausa e annullamento vengano emessi senza client WebSocket connessi. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Aggiunge i cinque stub mancanti del parser U1 `BaseSlicer` affinché gli slicer diversi da Orca (come Cura) non generino `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Aggiunge `X-Request-Id` a `Access-Control-Allow-Headers` nelle risposte CORS di Moonraker. |

Esclusi da Snapmaker upstream: `u1-fluidd` (`1.36.2`, precedente a `v1.39.0` di ForgeU1), `u1-moonraker#12` (in conflitto con `extended-afc`; `01_fix_unescaped_quotes.patch` rimuove già le virgolette), `u1-moonraker#11` (già presente nell'originale `2.2.0`), `u1-klipper#19` e `u1-moonraker#16` (indicati solo per revisione), `u1-klipper#26` (PR massiva di 198 file) e `u1-klipper#16` (nuovo tentativo di parcheggio non testato con homing XY).

Le pagine statiche di Filament Manager non hanno nginx `auth_request` perché i caricamenti delle pagine non inviano un token Bearer e restituirebbero `401` con `force_logins`. I dati usano comunque il WebSocket Moonraker autenticato.

## Aggiornamenti delle applicazioni Wave 5 e preparazione al rilascio {#wave-5-application-updates-and-release-readiness}

| Componente | Precedente | Aggiornato | Note |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` accetta la nuova navigazione `allowlist` riservata a root. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Pre-release hotfix dal commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Imposta `GOTOOLCHAIN=auto` perché `go.mod` richiede `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatibile con `v1.0.3` e `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR solo documentazione `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) viene eseguito sui tag Semantic Versioning o tramite avvio manuale. Compila `extended`, `extended-afc` e `extended-multiace`, allega i livelli modulari e il manifest delle app e genera note di rilascio da [CHANGELOG.md](../CHANGELOG.md) con checksum.
- `extended-config.py` conserva i file di blocco come file nascosti, invisibili in Fluidd.
- `extended-diag` oscura anche le chiavi `auth` e le credenziali negli URL.
- `S99cloud` termina il cgroup OctoEverywhere se non esce entro 10 s.
- `01-check-ssh-config.patch` rifiuta le directory `.ssh` collegate simbolicamente.

Altri problemi risolti: `#981` (memoria esaurita in Firmware Config: pool di lettura, limite cgroup `64M` e `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (codici sottotipo `#999`) e `#792` (interruttore **RFID Reader Power (Slots 3 and 4)**).

## Acquisizioni upstream, correzioni e interruttori Firmware Config Wave 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Compilazione e documentazione**: compila `rsync 3.2.7` dai sorgenti con OpenSSL 3 (`#970`, `#632`), aggiunge controlli di shebang, terminazioni di riga e ambiente di compilazione e cache atomica dei download (`#801`), e documenta AllMyPrinters (`#1011`), i file di ripristino (`#926`) e la compatibilità Wi-Fi (`#877`).
- **Klipper**: blocco del pressure advance per estrusore (`#745`), larghezze di linea percentuali nella calibrazione del flusso e nei lavori di stampa (`#824`), timeout di avvio del purificatore (`#989`), blocco manuale e velocità minima della ventola di scarico (`#851`, `#895`), attesa facoltativa di raffreddamento Panda Breath (`#708`, `#552`) e modifiche da `#842`, `#766`, `#735` e `#913`. `14_resonance_tester_debug_shapers.patch` corregge un `TEST_RESONANCES` `TypeError`. Smart Flow Calibration (`#906`, `#556`) è stata rielaborata e condivide `[save_variables]` con `multiACE`.
- **Moonraker, autenticazione e fotocamera**: supporto metadati `#824`, alias mDNS del nome host (`#975`), riavvio e spegnimento dell'host da Fluidd tramite l'adattatore `sudo` di Desterly (`#783`), rifiutati con `409` durante una stampa. OctoEverywhere funziona con Web Authentication (`#752`). I flussi della fotocamera possono richiedere l'accesso (`#653`); RTSP su `:8554` e `:8555` resta aperto.
- **SpoolLink e RFID**: corregge la collisione `SET_SPOOL_ID` su `extended-afc` e rimuove gli spazi dai nomi di materiale e fornitore (`#617`), aggiorna le schede nella cache da Spoolman (`#902`), mantiene il sottotipo del tag (`#366`), può assegnare la bobina selezionata in Fluidd (`#617`) e documenta `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID ottiene colori a gradiente OpenSpool (`#818`), materiali di supporto Bambu (`#762`) e cancellazione facoltativa di una bobina senza tag (`#999`). Un writer facoltativo gestisce i tag OpenSpool NTAG215 e NTAG216 (`#1030`).
- **Sistema**: nome host del dispositivo (`#979`), esclusione dei flash MCU già aggiornati (`#1024`), server di controllo Tailscale personalizzato come Headscale (`#517`) e log diagnostico SSH su USB (`#1031`).
- **Lingue touchscreen**: polacco, italiano e portoghese europeo (`#1007`, `#917`), con il binario originale `gui` invariato.

### Nuove impostazioni Firmware Config Wave 6 {#new-wave-6-firmware-config-settings}

| Sezione | Chiave / ID | Controllo | Predefinito |
|---|---|---|---|
| Web | `host_power_actions` | Riavvia e spegni il sistema da Fluidd (`true` / `false`) | `true` |
| Accesso remoto | `protect_cameras` | Proteggi i flussi video delle videocamere (`true` / `false`) | `false` |
| Accesso remoto | `vpn_login_server` | URL facoltativo del server di controllo di Tailscale (`LOGIN_SERVER`) | — |
| Rete | `hostname_mode` / `hostname` | Nome host (`stock` / `auto` / `override`) | `stock` |
| Rete | `mdns_hostname_alias` | Alias mDNS del nome host (`true` / `false`) | `true` |
| Rilevamento del filamento | `rfid_tag_writer` | Scrittore di tag RFID (`true` / `false`) | `false` |
| Rilevamento del filamento | `rfid_clear_stale` | Cancella la bobina senza tag (`true` / `false`) | `false` |
| Componenti Snapmaker | `gui_language` | Lingua del touchscreen (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integrazioni | `skip_current_mcu_flash` | Salta la scrittura se il firmware della MCU è aggiornato (`true` / `false`) | `false` |
| Integrazioni | `spoolman_cache_reconcile` | Pulizia della cache delle schede di Spoolman (`true` / `false`) | `true` |
| Integrazioni | `spoolman_keep_tag_subtype` | Mantieni il sottotipo del tag (`true` / `false`) | `true` |
| Integrazioni | `spoolman_fluidd_assign` | Assegna la bobina selezionata in Fluidd (`true` / `false`) | `false` |
| Integrazioni | `panda_wait_cooldown` | Attendi il raffreddamento di Panda Breath (`enabled` / `disabled`) | `enabled` |
| Preferenze di stampa | `smart_flow_calibration` | Calibrazione intelligente del flusso (`disabled` / `enabled`) | `disabled` |
| Preferenze di stampa | `exhaust_manual_lock` | Blocco manuale della ventola di estrazione (`disabled` / `enabled`) | `disabled` |
| Preferenze di stampa | `exhaust_min_speed` | Velocità minima della ventola di estrazione (`0` / `10` / `20` / `30`) | `0` |
| Regolazioni | `host_temperature_sensor` | Sensore di temperatura della scheda madre (`disabled` / `enabled`) | `disabled` |
| Regolazioni | `z_accel` | Accelerazione dell’asse Z (`stock` / `300` / `200` / `100`) | `stock` |
| Regolazioni | `idle_timeout` | Tempo massimo di inattività (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Regolazioni | `gcode_arcs` | Risoluzione degli archi (`stock` / `fine`) | `stock` |
| Regolazioni | `shaper_graphs` | Grafici di Input Shaper (`disabled` / `enabled`) | `disabled` |

### Rifiniture Wave 6.1 e verifica dell'originale `2.2.0.262` {#wave-61-polish-and-stock-220262-verification}

- **Protezione alimentazione (`08-guard-power-during-print.patch`)**: `/machine/reboot` e `/machine/shutdown` restituiscono `409` mentre `systemUpgrade.sh` o `rk_ota` è in esecuzione, anche se Klipper non è raggiungibile o `protect_active_print` è disattivato.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)**: non registra `U1.local` nella modalità nome host `stock`, per evitare collisioni tra più stampanti. Nelle altre modalità, `U1` originale viene risolto nel nome host di sistema. I valori `mdns_hostname` personalizzati vengono sempre registrati.
- **Smart Flow Calibration (`15_flow_calibrator_end_result.patch`)**: salta la calibrazione solo quando l'estrusore destinazione ha un `current_k` e registra il valore applicato.
- **Parsing NDEF (`12-add-ntag-raw-tag-access.patch`)**: rigoroso solo con `[components] rfid_tag_writer` attivo, affinché i tag precedenti e clonati restino leggibili senza tale opzione.
- **Verificato rispetto al rootfs originale `2.2.0.262` (Docker, senza stampante)**: file del nome host, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` con tutte e quattro le posizioni della fotocamera protette, compilazione `rsync 3.2.7` con il loader originale e patch `41-feature-generic-purifier` sia su `printer.cfg` sia su `printer_v2.cfg`.

## Sincronizzazione upstream (`5f58921a`) e aggiornamenti delle app incluse {#upstream-sync-5f58921a-and-bundled-app-updates}

- **Unito `upstream/develop` (`5f58921a`)**: include `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (dopo `1.1.5`): aggiunge correzioni per esaurimento U1, selettore utensili nella schermata iniziale, mesh del piano lunga e nuovi tentativi di riconnessione.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): aggiunge il modulo facoltativo `snapmaker_purifier` per le metriche del coperchio superiore.
- **Mainsail `v2.20.0` (`#1039`)**: applica il cherry-pick di `1f26f66b`.
- **DragonBreath `v1.1.22`**: ripristina la curva di temperatura NTC originale (correggendo lo scarto di circa 2 °C) e filtra i picchi ADC PTC isolati con una mediana su 3 campioni.
- **Segnalazioni del writer di tag RFID (`#1030`)**: applica il cherry-pick di `01f49801`. `FILAMENT_TAG_PEEK` segnala tag mancanti ed errori di lettura nella console, non come eccezioni sullo schermo U1, e `FILAMENT_TAG_WRITE` attende fino a `30 s` per i controlli dei tag.
- **Supporto lettura NTAG213 (`#1033`)**: `13-read-ntag213.patch` si ferma alla pagina 45, a meno che il tag non indichi NTAG215 o NTAG216. Vedi [Supporto RFID](design/rfid.md).
- **Cancellazione SpoolLink per tag mancante (`#1034`)**: **Clear Spool When Tag Missing** (`[spoolman] clear_missing_card`, predefinito `true`).
- **Documentazione ripristino flash (`#1037`)**: applica il cherry-pick di `37437566` nella [guida all'installazione](install.md).
- **Chiavi host SSH (`30-feature-ssh`)**: rifiuta una chiave host Ed25519 collegata simbolicamente e impone `root:root` e `0600`.
- **Aggiornamenti firmware solo del fork**: le compilazioni e l'hook di avvio rifiutano i mirror upstream e `fork_upgrade` usa `auto` per impostazione predefinita. Vedi [Aggiornamento firmware](firmware_upgrade.md).
- **Aggiornamenti firmware modulari separati (`04-modular-updates`)**: montaggio dei livelli in sola lettura su un `BASE_VERSION` esatto, override delle app contenenti solo dati, rollback dopo 2 avvii non confermati e pulizia del ripristino USB. Vedi [Aggiornamenti firmware modulari separati](modular_updates.md).

## Interfaccia Snapmaker U1 Studio, documentazione di aiuto offline e temi Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Configurazione firmware](firmware_config.md) riprogettata con la palette U1 Studio Dark e Light, barra di navigazione adattabile, palette dei comandi (`/` o `Ctrl+K`/`⌘K`), schede di telemetria (System, Network, usura eMMC, Memory), filtri per sole modifiche e categoria, diagramma `T0–T3` per lo scambio dei supporti RFID e pannello di esecuzione con timer e log in tempo reale.
- Aggiunta documentazione offline, impacchettata da `scripts/build_docs_bundle.py` in `docs-bundle.json` (documentazione operatore e indice completo) e `docs-reference.json` (documentazione per sviluppo e progettazione, caricata su richiesta). Un renderer Markdown basato solo su DOM e protetto da XSS la mostra nella vista **Help & Docs** e in un pannello di aiuto contestuale.
- Aggiunti temi U1 Studio per Fluidd e Mainsail (`[web] theme`: `u1-dark`, `u1-light` o `stock`, predefinito `u1-dark`). Emergency Stop rimane cremisi ad alto contrasto, gli override utente `.theme/` e `.fluidd-theme/` restano validi ed entrambe le app ricevono il logo `u1.svg` a quattro teste.

## Problemi upstream `2.2.0` noti {#known-220-upstream-issues}

- **Perdita di connessione HelixScreen (`#1012`, `#1021`)**: issue upstream aperte segnalano che HelixScreen perde i collegamenti (`disconnected`) o non riesce a connettersi e aggiornarsi sulle compilazioni rolling `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). Wave 4 aggiunge `03-fix-klippy-ready-state.patch` in `12-patch-moonraker` per correggere la race condition `notify_klippy_ready` / `_klippy_started` che esponeva `startup` durante le notifiche di pronto; verifica HelixScreen su una stampante prima di abilitare `gui: helixscreen`.
- **Disconnessioni di rete intermittenti (segnalazioni `#973`)**: diversi utenti hanno segnalato disconnessioni Wi-Fi/rete ogni 2–3 minuti e picchi di ping oltre `3000 ms` sulle compilazioni `2.2.0.262`, mentre altri hanno segnalato connettività normale. Verifica la stabilità della connessione sulla stampante destinazione prima di stampe lunghe.
- **Modifiche TMC e compensazione delle vibrazioni dei motori (non testato)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` e `tmc_current.cfg`) sovrascrive i parametri dei driver TMC2240/TMC2209 sulle schede con TMC (nascosto sulle schede `gd32h757`; vedi [Modifiche Klipper](tweaks.md) e [Versioni della stampante](design/printer_versions.md)). L'interazione tra queste sostituzioni e la compensazione delle vibrazioni dei motori `2.2.0` non è stata verificata sull'hardware.
- **Rilevamento accumuli con `[camera] internal: paxx12` (non testato)**: quando `[camera] internal` è `paxx12`, `60-app-camera` avvia `lmd` con `libv4l2-imposter.so` (`1920x1080` NV12 tramite `/tmp/capture-mipi-raw.sock` e `/dev/video11`). Il rilevamento accumuli originale `2.2.0` non è stato verificato con il servizio sostitutivo della fotocamera `paxx12`.

## Elenco di verifica della sicurezza della stampante {#printer-safety-verification-checklist}

Completa questi controlli su una stampante di prova prima di usare una compilazione del fork quotidianamente.

### Controlli 1.2.0 in sospeso {#pending-120-checks}

- Verifica la migrazione delle chiavi SSH e l’accesso dopo il riavvio. Prima di tornare alla versione `1.1.0`, prepara un altro metodo di accesso perché questa versione cerca le chiavi nella vecchia posizione.
- Misura la frequenza dei fotogrammi della videocamera interna. Dopo aver salvato le impostazioni Wi-Fi, verifica che solo `root` possa accedere a `/oem/.hook-tmp` e che il Wi-Fi si riconnetta dopo il riavvio.

### Controlli 1.1.0 in sospeso {#pending-110-checks}

Questi controlli richiedono l'approvazione dell'operatore e una stampante fisica. Test locali ed emulazione non possono confermarli.

- Controlla l'accesso a Fluidd, le fotocamere protette, lo schermo remoto e Firmware Config con Moonraker avviato e arrestato. Conferma il ripristino HTTPS e l'autenticazione client.
- Installa un aggiornamento modulare su una Base precedente. Controlla conferma, rollback dopo avvio fallito, ripristino USB, riconnessione Wi-Fi e permessi dei dispositivi USB.
- Confronta i tempi di cambio utensile dopo un cambio fallito. Controlla priming, temperatura per l'homing Z preciso, pulizia, spurgo, Smart Flow Calibration e ripristino delle ventole dopo completamento e annullamento.
- Controlla il raffreddamento dei driver sulle schede supportate, l'esposizione manuale della fotocamera, il rilevamento degli accumuli sull'ugello, le lingue touchscreen e la riconnessione di HelixScreen.
- Registra i picchi di memoria a riposo e in stampa durante i trasferimenti Syncthing. Confronta la memoria della stampante con Ask AI attivo e disattivo. Misura separatamente la memoria del browser.

### Flash delle MCU {#mcu-flashing}

- Conferma che il profilo destinazione venga compilato senza fuzz o rifiuti delle patch (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`, oltre a eventuali profili mod).
- Conserva su un'unità USB FAT32 un'immagine originale o `.bin` precedente sicuramente funzionante per il ripristino.
- Dopo USB Local Update, verifica che `mcu0` e tutte le MCU delle teste collegate (`head0`–`head3`) riportino le versioni previste e che Klipper raggiunga `ready` senza errori `check-restore` all'avvio.

### Movimento {#motion}

- Verifica l'homing `G28` e tutte le transizioni di aggancio e sgancio delle quattro teste, controllando eventuali falsi errori del rilevatore di parcheggio (`#938`).
- Esegui un test di pausa e ripresa per oggetto saltato (`#869`) e uno di spazio libero durante pausa e ripresa della stampa per oggetto con un oggetto alto già stampato (`#763`).
- Sulle schede TMC, se abiliti `tmc_autotune.cfg` o `tmc_current.cfg`, prova stampe brevi per verificare passi persi, spostamenti di livello e rumori o riscaldamento anomali del motore rispetto alla compensazione delle vibrazioni `2.2.0`. Conferma che le schede `gd32h757` non carichino configurazioni TMC.

### Temperature e ventole {#thermal-and-fans}

- Verifica che le temperature di piano e hotend siano lette correttamente a temperatura ambiente e al setpoint, e conferma che `Heated Bed Type` (`Stock` rispetto a `R3men Graphite Bed`) corrisponda all'hardware installato.
- Verifica le variazioni di velocità della ventola di raffreddamento del pezzo e le tempistiche `M106`/`M107` durante i cambi utensile (`#787`).
- Verifica `[fan_generic exhaust_fan]` e `[fan_generic circulation_fan]` (`#963`) e il rilevamento della presenza del coperchio superiore dopo i riavvii di Klipper (`#989`).

### Controlli prima dell'avvio della stampa {#print-start-gating}

- Carica file G-code in sottodirectory (inclusi file con virgolette nei metadati filamento dello slicer e miniature UFP) e verifica che miniature e parametri di avvio stampa vengano interpretati correttamente (`#750`, `#960`, `#971`).
- Verifica i controlli per ugelli misti (`#929`) e l'autorizzazione PCTG `0.2 mm` (`#930`) rispetto alle associazioni degli utensili previste.
- Conferma che `afc-lite` e la mod completa `afc` non possano essere abilitati insieme (`#962`) e verifica che [Klipper Print Hooks](klipper_hooks.md) si attivino su `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`.

### Blocco dell'accesso SSH {#ssh-lockout}

- Verifica che l'accesso SSH root esistente funzioni e che le chiavi pubbliche siano salvate in modo persistente prima di passare alla modalità `pubkey_only` (`#937`).
- Prova l'accesso con chiave in una nuova sessione terminale prima di chiudere una sessione root attiva.
- Conferma che [Configurazione firmware](firmware_config.md) resti raggiungibile tramite HTTP nel caso sia necessario `Reset Extended to Defaults`.

### Display {#display}

- Lascia che il touchscreen originale entri in sospensione e si riattivi per diversi cicli, per confermare che l'LCD fisico si ripristini senza errori DRM/IOMMU da schermo nero (`#896`).
- Verifica che [Accesso remoto allo schermo](remote_screen.md) (`/screen/stream`, `#827`) mostri e aggiorni i fotogrammi con la retroilluminazione fisica accesa e spenta.
- Se provi HelixScreen, monitora lo stato dei collegamenti Moonraker e Klipper dopo riavvii e periodi di inattività (`#1012`, `#1021`) e mantieni `[camera] internal` impostato su `paxx12` o `snapmaker` affinché `lmd` si avvii.

### Identità del filamento {#filament-identity}

- Verifica che tutti e quattro gli slot dell'alimentatore rilevino i tag originali Snapmaker e OpenRFID dopo l'avvio e il riavvio di Klipper (`#1025`), e controlla l'ordine fisico dei supporti e il comportamento dello scambio (`#942`).
- Verifica la decodifica del sottotipo Snapmaker (codici `#999` 9–18, `Gradient` = 19 e fallback a `Basic` per sottotipo sconosciuto).
- Se usi Spoolman, verifica la scadenza della cache delle schede dopo 14 giorni (`#1013`), il ripristino dopo un riavvio Spoolman (`#748`) e il mirroring della posizione della bobina caricata (`#987`).
