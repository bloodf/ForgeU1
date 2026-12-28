---
title: "Anycubic ACE tramite multiACE"
---

# Anycubic ACE tramite multiACE {#anycubic-ace-via-multiace}

Questa integrazione sperimentale è inclusa nel profilo ForgeU1 `extended-multiace`, presente sia nelle release ForgeU1 sia nelle build `rolling`. Il pacchetto del provider multiACE viene scaricato solo quando selezionato in Firmware Config; non è incluso nell'immagine firmware.

Questa integrazione include [multiACE](https://github.com/decay71/multiACE), l'implementazione Anycubic ACE upstream creata da [Decay (@decay71)](https://github.com/decay71) e sviluppata con i suoi collaboratori. Il pacchetto U1 originale è stato creato da `@paxx12`; l'implementazione ACE upstream è opera degli autori di multiACE.

Questa integrazione vincola una release pubblicata di multiACE per la convalida hardware sull'immagine `extended-multiace`. I primi test sulla stampante hanno confermato che un ACE 2 Pro può raggiungere lo stato pronto dopo la correzione di un problema di permessi del dispositivo seriale; le operazioni sul filamento e il comportamento alla riconnessione sono ancora in fase di test. L'integrazione resta sperimentale anche se la versione del provider è una release regolare.

multiACE segue lo stesso modello generale usato da altre applicazioni opzionali di terze parti in ForgeU1: la release del provider è vincolata nel sorgente firmware, scaricata su richiesta e verificata con un checksum SHA256.

## Abilitazione {#enable-it}

1. Installa l'immagine `extended-multiace` dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases).
2. Apri **Firmware Config** e poi **Integrations**.
3. Imposta **multiACE Integration** su **Enabled**.
4. Conferma l'azione e consenti il riavvio della stampante.

Entrambi i canali ForgeU1 `stable` e `rolling` includono un'immagine `extended-multiace` corrispondente.

Rimuovi eventuali copie multiACE installate separatamente o avviate manualmente prima di abilitare questa opzione. Due copie non devono essere attive contemporaneamente: entrambe potrebbero tentare di fornire gli stessi moduli Klipper o la stessa porta web.

Per l'adattatore testato con ACE 2 Pro (ID USB `1a86:7523`), aggiungi `v2_extra_usb_ids: 1a86:7523` sotto la sezione `[ace]` esistente in `/home/lava/printer_data/config/extended/ace.cfg`. Per scelta, l'impostazione predefinita non accetta ogni adattatore seriale generico come ACE. ForgeU1 installa una regola udev persistente per questo preciso ID USB affinché l'account `lava` possa aprire il dispositivo seriale dopo l'avvio e la riconnessione USB. La stessa regola copre anche l'adattatore CH9104 a quattro porte (ID USB `1a86:55d5`) usato per i collegamenti in cascata. Verifica questo comportamento dopo aver installato la modifica; la stampante di prova aveva precedentemente richiesto una correzione manuale dei permessi una tantum prima che ACE raggiungesse lo stato pronto.

Quando abilita multiACE, ForgeU1 controlla se il pacchetto installato differisce dalla versione vincolata e revisionata del firmware e lo aggiorna se necessario. Se multiACE è già abilitato, l'azione rapida **Upgrade pinned multiACE package** esegue lo stesso aggiornamento e poi riavvia.

La prima installazione installa anche le dipendenze web vincolate del provider nel pacchetto MultiACE con versione. Può richiedere più tempo degli avvii successivi e richiede che la stampante possa scaricare pacchetto e dipendenze. Le dipendenze persistono quindi dopo il riavvio senza richiedere la modalità di persistenza debug del firmware.

## Cosa gestisce ForgeU1 {#what-forgeu1-manages}

Il firmware gestisce il confine dell'integrazione mentre il provider gestisce il comportamento ACE:

- L'URL esatto della release del provider e il checksum SHA256 sono vincolati nella
  definizione del pacchetto firmware.
- La release è installata sotto `/oem/apps/multiace/` con un collegamento `latest`.
- I moduli Klipper del provider sono montati in sola lettura sui rispettivi percorsi originali solo
  quando è selezionato `components ace: multiace`.
- I file originali non vengono sovrascritti. La disabilitazione del componente rimuove i
  mount e ripristina i percorsi originali al successivo avvio di Klipper.
- La configurazione persistente è conservata sotto
  `/home/lava/printer_data/config/extended/multiace/`.
- La configurazione del provider viene collegata alla normale directory degli include
  Klipper estesi solo mentre l'integrazione gestita è abilitata.
- L'interfaccia web è servita tramite l'origine autenticata di Fluidd o Mainsail su
  `/multiace/`; il suo backend ascolta solo su localhost.
- Il pacchetto gestito del provider disabilita installazione e disinstallazione autonome,
  aggiornamento automatico e cambio modalità tramite copia dei file. Restano disponibili i cambi di modalità runtime da multiACE alla testina. ForgeU1 gestisce gli aggiornamenti del pacchetto tramite versione e checksum vincolati e revisionati.
- ForgeU1 mantiene una pulizia idempotente per le macro wrapper di aggiornamento obsolete nelle
  configurazioni persistenti create dal vecchio archivio di prova; non passa la vecchia variabile d'ambiente che disabilita gli aggiornamenti. Il pacchetto gestito del provider è distribuito senza quei wrapper e applica autonomamente la modalità gestita.

L'integrazione usa il marcatore indipendente dalla piattaforma `.multiace-managed` nella directory dello stato persistente. La PR del pacchetto gestito di Decay definisce questo contratto del provider:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (la directory contenente `printer.cfg`,
  `/home/lava/printer_data/config` su U1)
- `MULTIACE_PRINTER_DATA`

Il marcatore e i percorsi consentono a multiACE di distinguere un'installazione gestita dalla piattaforma da una autonoma senza legare il codice del provider a percorsi o nomi specifici del firmware. ForgeU1 passa il contratto a cinque variabili al servizio web gestito e mantiene i percorsi U1 predefiniti del provider per Klipper.

## Disabilitazione o rimozione {#disable-or-remove-it}

In Firmware Config, imposta **multiACE Integration** su **Disabled** e conferma il riavvio. Il servizio ForgeU1 arresta l'interfaccia web, rimuove i mount del provider e il pacchetto scaricato. La configurazione ACE persistente viene lasciata intenzionalmente in posizione affinché possa essere esaminata o riutilizzata se l'integrazione viene riabilitata.

Se un pacchetto è presente ma non può essere attivato, l'hook di attivazione fallisce in modo sicuro: smonta eventuali mount parziali del provider e lascia disponibili i percorsi Klipper originali. Un file in conflitto o una porta web del provider già occupata viene trattato come errore invece di sostituire silenziosamente un'altra installazione.

## Versione vincolata e ambito attuali {#current-pin-and-scope}

ForgeU1 vincola multiACE alla versione `2.01.1` della [pre-release `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (hotfix da `release1.99`), compilata dal commit sorgente [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). L'URL esatto dell'archivio gestito e SHA256 sono vincolati nella definizione del pacchetto; l'installer non segue una release `latest` variabile né un branch non verificato. Questa release include il tunnel Gen 1, l'helper di verifica preliminare web e i moduli Klipper separati (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` e altri) come file richiesti del pacchetto gestito. ForgeU1 monta ciascuno di essi con bind nell'albero Klipper `extras`.

Mentre multiACE è abilitato, `filament_feed_ace.py` e `extruder_ace.py` sostituiscono `filament_feed.py` e `extruder.py`, quindi queste patch ForgeU1 sono inattive:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (solo l'hunk `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- il limite `preload_length` superiore da `39-feature-filament-feeders`

L'archivio gestito `v2.01.1` contiene `tools/merge_ace_cfg.py`, quindi ForgeU1 richiama l'helper del provider durante l'aggiornamento del pacchetto per unire le nuove opzioni del modello a un `ace.cfg` utente esistente.

Questa è un'integrazione preliminare per i test hardware. Sono stati verificati struttura del pacchetto, controllo del checksum, sintassi shell e test del confine gestito lato provider; caricamento e scaricamento ACE, cambi utensile, ripristino e comportamento nelle stampe lunghe richiedono ancora prove su una stampante collegata.

Segnala protocollo ACE, rilevamento del dispositivo e comportamento dell'interfaccia multiACE nel tracker multiACE su https://github.com/decay71/multiACE/issues. Segnala problemi di pacchettizzazione firmware, selezione dei componenti, permessi dei dispositivi e attivazione nel tracker ForgeU1 su https://github.com/bloodf/ForgeU1/issues.

L'immagine `extended-multiace` è separata dal profilo AFC; nessuna immagine li combina.
