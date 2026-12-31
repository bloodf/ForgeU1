---
title: "Modifiche avanzate di Klipper"
---

# Modifiche avanzate di Klipper {#klipper-tweaks}

Modifiche sperimentali avanzate alla configurazione di Klipper e alle funzioni della stampante. Queste impostazioni si configurano tramite l'interfaccia web [Firmware Configuration](firmware_config.md). **Heated Bed Type** si trova in **Settings → Snapmaker Components**, **Print-by-Object Safe Pause** e **Object Processing for Adaptive Mesh** in **Settings → Print Preferences** e le altre impostazioni di questa pagina in **Settings → Tweaks**. Le impostazioni che riavviano Klipper sono bloccate durante una stampa.

> **Attenzione**: queste funzioni sperimentali possono modificare impostazioni di basso livello della stampante. Usale con cautela e controlla attentamente la stampante dopo averle abilitate.

## Schede madri con chip `gd32h757` {#mainboards-with-the-gd32h757-chip}

Alcune stampanti hanno una scheda madre con chip `gd32h757`. Caricano `printer_v2.cfg` invece di `printer.cfg` e comandano i motori X, Y e Z senza driver TMC. Per verificare, cerca `Main MCU model:` nel registro di sistema.

Su queste schede madri **TMC AutoTune**, **TMC Reduced Current**, **Driver Fan Boost** e **Max Speed** sono nascosti perché sono destinati alla scheda madre TMC. Anche AFC-Klipper-Add-On completo è nascosto. Le altre impostazioni e i tuoi file in `extended/klipper/` funzionano normalmente.

I file in `extended/klipper/` non devono usare `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` o `[tmc2209 stepper_z]`, altrimenti Klipper non si avvia. Se `tmc_autotune.cfg`, `tmc_current.cfg` o `10_max_speed.cfg` sono già presenti, eliminali.

Vedi [Versioni della stampante](design/printer_versions.md) per i dettagli.

## TMC AutoTune {#tmc-autotune}

Regola i registri del chopper SpreadCycle e del ritardo per i driver passo-passo TMC2240 X e Y.

Il firmware originale `2.2.0` usa i driver TMC2240 X e Y in modalità SpreadCycle, senza abilitare le soglie StealthChop e CoolStep, e applica `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` e `SLOPE_CONTROL=2` tramite `SET_TMC_FIELDS` dopo l'homing. Poiché i registri StealthChop (`driver_PWM_*`) e CoolStep (`driver_SE*`) non hanno effetto nella modalità SpreadCycle originale, `tmc_autotune.cfg` li omette e conserva solo i parametri SpreadCycle attivi (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` e `driver_IRUNDELAY`).

**Effetto:**
- Aumenta `driver_HEND` dal valore originale `8` a `9` su `stepper_x` e `stepper_y`, applicato anche dalla macro `SET_TMC_FIELDS` dopo l'homing
- Imposta `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` e `driver_IRUNDELAY: 0`
- Mantiene i valori originali `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` e `driver_TPFD: 2`

**Rischi:**
- Può modificare la risonanza dei motori o aumentarne la temperatura
- Può ridurre la coppia o causare perdite di passi sotto carichi elevati
- Modifica i parametri di basso livello dei driver, sostituendo i valori predefiniti originali

**Raccomandazioni:**
- Ripeti la compensazione delle vibrazioni dei motori (input shaper / `SHAPER_CALIBRATE`) dopo aver abilitato o disabilitato questa modifica
- Controlla la temperatura dei motori durante il primo utilizzo
- Prova stampe semplici prima di usarla in produzione
- Disabilitala se si verificano problemi

**Configurazione:** configura in **Settings → Tweaks → TMC AutoTune** nell'interfaccia web Firmware Configuration. Bloccato durante una stampa.

## Aumento velocità ventola driver {#driver-fan-boost}

**Settings → Tweaks → Driver Fan Boost** è disattivato per impostazione predefinita. Sulle schede madri TMC2240 consente alle temperature dei driver X e Y di aumentare la velocità della ventola di alimentazione. Il driver più caldo imposta una velocità minima del 40% a 55 °C, che sale al 100% a 75 °C. Il limite minimo viene rimosso sotto i 52 °C o quando entrambe le temperature dei driver non sono disponibili. Le regole originali degli ugelli possono comunque richiedere una velocità maggiore.

Esegui `DRIVER_FAN_STATUS` nella console Klipper per vedere entrambe le temperature, l'aumento e la velocità della ventola di alimentazione. La ventola può essere più rumorosa quando i driver sono caldi.

## Corrente TMC ridotta {#tmc-reduced-current}

Riduce la corrente di funzionamento dei motori passo-passo degli assi X e Y da 1,2 A a 1,0 A.

**Effetto:**
- Riduce a 1,0 A la corrente dei motori degli assi X e Y
- Riduce il calore prodotto dai motori
- Rende più silenzioso il funzionamento dei motori

**Rischi:**
- Può causare perdite di passi sotto carichi elevati o durante movimenti veloci
- Può causare spostamenti dei livelli nelle stampe impegnative
- Può ridurre la precisione di posizionamento con accelerazioni elevate

**Raccomandazioni:**
- Ripeti la compensazione delle vibrazioni dei motori (input shaper / `SHAPER_CALIBRATE`) dopo aver abilitato o disabilitato questa modifica
- Controlla la qualità di stampa dopo l'abilitazione
- Verifica l'assenza di spostamenti dei livelli o problemi di posizionamento
- Disabilita la modifica se si verificano problemi di movimento

**Configurazione:** configura in **Settings → Tweaks → TMC Reduced Current** nell'interfaccia web Firmware Configuration. Bloccato durante una stampa.

## Velocità massima {#max-speed}

Aumenta i limiti di movimento XY e accelera i cambi utensile. Modifica solo le impostazioni di movimento, senza cambiare i registri dei driver passo-passo, quindi l'homing senza sensori non viene alterato.

Entrambi i livelli fanno funzionare la stampante oltre i limiti di movimento previsti da Snapmaker: la colonna `Stock` qui sotto riporta la configurazione nominale e ogni valore alla sua destra supera le specifiche della macchina. Questi valori sono stati provati dalla comunità, non convalidati dal produttore; la maggiore velocità comporta maggiore usura.

Valori derivati da [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Due livelli:**

| | Originale | Balanced | Aggressive |
|---|---|---|---|
| Velocità massima XY | 500 mm/s | 600 mm/s | 750 mm/s |
| Accelerazione massima | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Velocità cambio utensile | 400 mm/s | 550 mm/s | 700 mm/s |
| Velocità lenta di ingresso nella sede | 60 mm/s | 40 mm/s | 60 mm/s |
| Velocità di aggancio nella sede | 10 mm/s | 30 mm/s | 50 mm/s |
| Accelerazione cambio utensile | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Quale scegliere:** inizia con `Balanced` e passa a `Aggressive` solo quando i cambi utensile sono affidabili. La velocità di ingresso nella sede di `Balanced` è volutamente inferiore a quella originale: il movimento è breve, quindi un avvicinamento leggermente più lento è previsto e non è una regressione.

**Requisiti:**
- Posizioni delle sedi calibrate correttamente
- Tensione delle cinghie corretta
- Input shaper calibrato per la stampante (esegui `SHAPER_CALIBRATE`)
- Cambi utensile già affidabili con la configurazione originale

**Rischi:**
- Usura accelerata dovuta al funzionamento oltre i limiti nominali della stampante
- Collisioni con le sedi delle testine se le loro posizioni non sono corrette
- Spostamenti dei livelli e perdite di passi sotto carichi elevati
- Temperature più alte di driver e motori
- Risonanze e altri difetti di qualità se l'input shaper non è calibrato

**Raccomandazioni:**
- Calibra completamente la stampante prima di abilitare la modifica
- Inizia con `Balanced` e una piccola stampa di prova e osserva i primi cambi utensile
- Disabilita la modifica se noti problemi di allineamento delle sedi o spostamenti dei livelli

**Nota:** questa modifica non può essere combinata con [TMC Reduced Current](#tmc-reduced-current): il funzionamento dei motori X/Y a 1,0 A con questi limiti di velocità aumentati non è stato testato. Firmware Config rifiuta questa combinazione e indica quale modifica disabilitare prima. [TMC AutoTune](#tmc-autotune) può essere usato insieme a Max Speed; le due opzioni non modificano più alcuna impostazione in comune.

**Configurazione:** questa funzione può essere configurata **solo** tramite l'interfaccia web Firmware Configuration. La configurazione manuale non è supportata.

## Tipo di piano riscaldato {#heated-bed-type}

Seleziona la configurazione per il piano riscaldato installato. Il valore predefinito è `Stock`; seleziona `R3men Graphite Bed` solo se quel piano è installato.

**Effetto:**
- Applica la definizione del termistore R3men e le impostazioni del riscaldatore del piano, inclusa una temperatura massima di 120°C
- Imposta il finecorsa e la posizione massima dell'asse Z a 265 mm e limita i movimenti di parcheggio a 260,5 mm
- Riavvia Klipper dopo la modifica della selezione

**Nota sul termistore:** sia il piano originale sia quello R3men usano un termistore NTC standard da 100K. La configurazione R3men usa un valore beta diverso (`4157.62`) per introdurre intenzionalmente uno scostamento nella misurazione, quindi il piano raggiunge una temperatura superiore a quella mostrata. R3men ha aggiunto questo scostamento per aiutare gli angoli del piano a raggiungere la temperatura richiesta e pubblica il valore nelle sue [istruzioni di installazione](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Valori calcolati rispetto alla tabella del sensore originale:

| Mostrata | Effettiva |
|-------|--------|
| 50°C | 51,5°C |
| 60°C | 62,2°C |
| 80°C | 82,9°C |
| 100°C | 103,7°C |
| 120°C (limite) | 123,9°C |

R3men dichiara il piano adatto fino a 130°C. La selezione della configurazione R3men è facoltativa, ma seleziona `sensor_type: R3men_bed`, che richiede la definizione del termistore R3men. L'opzione R3men modifica anche le impostazioni del riscaldatore e dell'asse Z descritte sopra.

Per rinunciare allo scostamento del valore beta mantenendo le altre impostazioni R3men:
1. Seleziona `R3men Graphite Bed` in Firmware Configuration
2. Apri `extended/klipper/r3men_bed.cfg` in Fluidd o Mainsail
3. Sostituisci `sensor_type: R3men_bed` con `sensor_type: Generic 3950`
4. Salva il file e riavvia Klipper

`Generic 3950` è un tipo di termistore integrato in Klipper e non richiede una definizione personalizzata. Firmware Configuration non può selezionare il termistore separatamente: selezionando nuovamente `R3men Graphite Bed` il file viene sovrascritto e `sensor_type: R3men_bed` ripristinato, quindi ripeti la modifica se necessario.

**Rischi:**
- Selezionare la configurazione R3men per un altro piano applica impostazioni del riscaldatore e dell'asse Z non adatte all'hardware
- Impostazioni errate del riscaldatore o dell'asse Z possono causare riscaldamento o movimenti non sicuri

**Raccomandazioni:**
- Imposta **Printable height** a 260,5 mm nelle impostazioni della stampante nello slicer. Il piano R3men è più spesso e lascia meno corsa sull'asse Z
- Verifica che il piano riscaldato in grafite R3men sia installato prima di selezionarlo
- Controlla attentamente la stampante durante il primo riscaldamento del piano e i primi movimenti dell'asse Z
- Quando rimonti il piano originale, seleziona `Stock` prima del riscaldamento o dell'homing. Fino a quel momento restano attivi il limite di 120°C, lo scostamento della temperatura e l'altezza Z di 265 mm

**Configurazione:** seleziona il piano installato in **Settings → Snapmaker Components → Heated Bed Type** nell'interfaccia web Firmware Configuration. Conferma l'avviso. Klipper si riavvia per applicare la selezione.

## Pausa sicura per stampa per oggetto {#print-by-object-safe-pause}

Impedisce alla testina di urtare oggetti completati più alti durante la pausa o la ripresa di una stampa per oggetto.

**Effetto:**
- Ripristina `INNER_PAUSE.max_printed_z` a `0.0` in `PRINT_START`
- Aggiorna `max_printed_z` in modo monotono in `SET_PRINT_STATS_INFO` ogni volta che la Z corrente supera il valore memorizzato, così gli slicer che azzerano `CURRENT_LAYER` per ogni oggetto non cancellano l'altezza rilevata
- In pausa, abbassa il piano della maggiore tra la discesa originale di 5 mm e la distanza necessaria a superare `max_printed_z` più il margine configurato (`2.0` mm predefiniti o `5.0` mm), fino a un massimo di `move_z_max_heigh`
- Alla ripresa, passa `XY_FIRST=1` a `RESUME_BASE` affinché la testina si muova orizzontalmente sopra l'oggetto attivo prima di sollevare il piano
- Quando impostato su `Disabled`, salta sia il margine Z aggiuntivo in `INNER_PAUSE` sia `XY_FIRST=1` in `INNER_RESUME`, ripristinando il comportamento originale di pausa e ripresa

**Opzioni:**
- `Enabled — 2 mm clearance` (predefinito): supera l'oggetto stampato più alto di 2 mm
- `Enabled — 5 mm clearance`: supera l'oggetto stampato più alto di 5 mm
- `Disabled`: usa la discesa originale in pausa e il movimento diagonale alla ripresa

**Configurazione:** configura in **Settings → Print Preferences → Print-by-Object Safe Pause** nell'interfaccia web Firmware Configuration. Bloccato durante una stampa.

## Hook del ciclo di vita Klipper {#klipper-lifecycle-hooks}

Esegue gli hook `gcode_macro` personalizzati registrati con i prefissi `_PRINT_START_`, `_PRINT_END_` e `_CANCEL_PRINT_` tramite l'extra Klipper `print_hooks` (`RUN_PRINT_HOOKS`). Vedi [Hook di stampa Klipper](klipper_hooks.md) per esempi di macro.

**Effetto:**
- Esegue gli hook corrispondenti in ordine alfabetico per nome della macro
- Isola ogni hook nel proprio gestore degli errori: se un hook fallisce, l'errore viene registrato e mostrato nella console, mentre gli altri hook e la macro chiamante continuano
- Esegue gli hook `_CANCEL_PRINT_` dopo `TURN_OFF_HEATERS` in `CANCEL_PRINT` affinché i riscaldatori siano spenti prima dell'esecuzione di qualsiasi hook di annullamento
- Protegge le chiamate agli hook in `fluidd.cfg` con `{% if 'print_hooks' in printer %}` affinché una configurazione mancante non generi mai un errore di comando sconosciuto

**Opzioni:**
- `Enabled (Error-Isolated)` (predefinito): imposta `enabled: True` in `extended/klipper/01_print_hooks.cfg`
- `Disabled`: imposta `enabled: False` in `extended/klipper/01_print_hooks.cfg` per saltare tutti gli hook del ciclo di vita

**Configurazione:** configura in **Settings → Tweaks → Klipper Lifecycle Hooks** nell'interfaccia web Firmware Configuration. Bloccato durante una stampa.

## Elaborazione oggetti per mesh adattiva {#object-processing-for-adaptive-mesh}

Abilita l'elaborazione degli oggetti nel gestore file di Moonraker per supportare le funzioni di mesh adattiva.

**Effetto:**
- Elabora i file G-code per estrarre le informazioni sugli oggetti
- Genera i contorni per il livellamento con mesh adattiva
- Consente impostazioni e controlli di stampa per singolo oggetto

**Rischi:**
- Può causare tempi di elaborazione molto lunghi per file G-code grandi (> 100MB)
- Può allungare i tempi di caricamento dei file
- Snapmaker Orca può rimanere al 100% per molto tempo durante l'invio delle stampe
- Uso elevato della memoria durante l'elaborazione dei file
- Può ritardare l'inizio delle stampe

**Importante:**
- Abilitare questa impostazione da sola non basta per usare la mesh adattiva
- Devi anche aggiornare il G-code iniziale dello slicer per usare: `BED_MESH_CALIBRATE ADAPTIVE=1`
- Questo indica a Klipper di creare la mesh solo nell'area in cui verranno stampati gli oggetti

**Raccomandazioni:**
- **Approccio consigliato:** abilita `Exclude Object` nelle impostazioni dello slicer invece di questa opzione
- Le etichette degli oggetti generate dallo slicer sono più affidabili e non richiedono elaborazione sul server
- Abilita l'elaborazione degli oggetti di Moonraker solo se lo slicer non supporta l'esclusione degli oggetti
- Disabilitala se stampi spesso file G-code grandi
- Controlla i tempi di caricamento dei file dopo l'abilitazione
- Considera di dividere i modelli grandi in stampe più piccole se l'elaborazione è troppo lenta

**Configurazione:** questa funzione può essere configurata **solo** tramite l'interfaccia web Firmware Configuration. La configurazione manuale non è supportata.

## Forza il livellamento automatico del piano {#force-auto-bed-leveling}

Sostituisce la preferenza di calibrazione della mesh del piano affinché ogni stampa esegua una mesh prima di iniziare.

- **Force Full Mesh**: esegue una mesh completa del piano prima di ogni stampa (`extended/klipper/bed_leveling_force.cfg`).
- **Force Adaptive Mesh**: sonda solo l'area coperta dagli oggetti stampati (`extended/klipper/bed_leveling_adaptive_force.cfg`). La mesh adattiva richiede che **Exclude Object** sia abilitato nello slicer affinché Klipper riceva i contorni degli oggetti; altrimenti viene eseguita una mesh completa.
- **Disabled** (predefinito): segue la normale preferenza di stampa Snapmaker.

Configura in **Settings → Print Preferences → Force Bed Mesh Calibration**. Bloccato durante una stampa.

## Impone timelapse {#force-timelapse}

Consente a `TIMELAPSE_START` di ignorare la preferenza timelapse Snapmaker e registrare un timelapse ogni volta che lo slicer richiama le macro timelapse (`extended/klipper/timelapse_force.cfg`).

Se lo slicer offre entrambi i metodi, quello tradizionale scatta una foto a ogni cambio di strato. Quello fluido parcheggia prima la testina. Forzare la registrazione non seleziona il metodo né aggiunge le macro mancanti.

Il G-code dello slicer deve chiamare `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` e `TIMELAPSE_STOP`.

Configura in **Settings → Print Preferences → Force Timelapse** (`disabled` per impostazione predefinita). Bloccato durante una stampa.

## Calibrazione intelligente del flusso {#smart-flow-calibration}

Salta la calibrazione del flusso prima della stampa per le testine il cui filamento caricato non è stato scaricato, rimosso, modificato o riassegnato dall'ultima calibrazione del flusso riuscita.

**Effetto:**
- Tiene traccia dello stato della corsia e della firma del filamento, incluso `filament_spool_id` quando definito su `print_task_config`, così le assegnazioni dirette SpoolLink invalidano la corsia
- Esegue la verifica della corsia sia da `_PRINT_START_SMART_FLOW` sia all'interno dei wrapper di calibrazione e preriscaldamento, in modo che funzioni anche con Klipper Lifecycle Hooks disabilitato
- Registra una corsia come valida solo quando la calibrazione del flusso riesce (`SUCCESS=1` da `flow_calibrator.py`), impedendo la memorizzazione dei valori predefiniti di ripiego
- Usa un collegamento simbolico `smart_flow_save_variables.cfg` separato gestito da `klipper.d/20-smart-flow-vars.sh`, che evita di aggiungere `[save_variables]` quando un'altra configurazione attiva, per esempio `multiACE`, ne definisce già uno
- Fornisce le macro `SMART_FLOW_RESET` e `SMART_FLOW_MARK_VALID`, ciascuna con un parametro facoltativo `EXTRUDER=0..3`

**Configurazione:** configura in **Settings → Print Preferences → Smart Flow Calibration** nell'interfaccia web Firmware Configuration (`disabled` per impostazione predefinita). Bloccato durante una stampa.

## Raffreddamento rapido dell'ugello {#fast-nozzle-cooldown}

Assistenza sperimentale della ventola di raffreddamento del pezzo per il raffreddamento finale dell'ugello prima dell'homing preciso di Z. Abilitala in **Settings → Print Preferences → Fast Nozzle Cooldown**. È disabilitata per impostazione predefinita e l'impostazione è bloccata durante la stampa.

Nel G-code iniziale dello slicer, trova l'ultimo `M109` dell'ugello attivo dopo `FINELY_CLEAN_NOZZLE_STAGE_2` e prima di `G28 Z` preciso. Sostituisci solo quell'attesa con `FAST_NOZZLE_COOLDOWN S=<temperature>`, mantenendo la temperatura richiesta dallo slicer. Per esempio, sostituisci `M109 S130` con `FAST_NOZZLE_COOLDOWN S=130`. Mantieni entrambe le fasi di pulizia dell'ugello, i comandi della ventola ausiliaria e tutti i passaggi di homing e sondaggio.

Il comando esegue l'attesa originale `M109` alla stessa temperatura. Con l'impostazione abilitata, durante il raffreddamento aziona anche la ventola del pezzo e ne ripristina la velocità precedente circa 5 °C sopra la temperatura richiesta. L'opzione `settle_margin` della configurazione `[fast_nozzle_cooldown]` imposta questo margine in °C. Lascia invariati gli altri comandi `M109`, comprese le attese per il cambio utensile e la calibrazione del flusso.

## Controlli della ventola di estrazione {#exhaust-fan-controls}

Aggiunge controlli facoltativi per bloccare la regolazione manuale e impostare una portata minima della ventola di estrazione del purificatore durante le modalità della camera che trattengono il calore.

**Effetto:**
- **Exhaust Fan Manual Lock**: mentre una modalità della camera è attiva, un comando manuale di velocità su `exhaust_fan`, incluso `0%`, o tramite `control/purifier` resta attivo fino al ritorno della modalità allo stato inattivo, all'arresto della stampa o all'esecuzione di `SET_PURIFIER EXHAUST_LOCK=0`. Se la camera raggiunge la temperatura critica, la ventola aumenta comunque alla massima velocità e l'allarme di temperatura critica mette in pausa la stampa
- **Exhaust Fan Minimum Speed**: mantiene la ventola di estrazione a `10%`, `20%` o `30%` invece di `0%` nelle modalità di preriscaldamento e camera calda quando il blocco manuale non è attivo

**Configurazione:** configura in **Settings → Print Preferences → Exhaust Fan Manual Lock** e **Exhaust Fan Minimum Speed** (`disabled` e `0%` per impostazione predefinita). Bloccato durante una stampa.

## Passaggi all'avvio della stampa {#print-start-steps}

I profili U1 di OrcaSlicer chiamano tre comandi del firmware originale all'avvio di una stampa. Agiscono sulle testine usate dalla stampa. La stampante le legge dal file, quindi i comandi funzionano allo stesso modo se avvii la stampa da OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca o dal touchscreen.

| Comando | Cosa fa |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Preleva ogni testina una volta, circa 5 secondi ciascuna |
| `SM_PRINT_AUTO_FEED` | Carica il filamento che si trova nell'alimentatore ma non nella testina |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Spurga 20 mm di filamento al primo uso di una testina, circa 15 secondi ciascuna |

Il profilo misto `0.4+0.6 nozzle` di OrcaSlicer non contiene questi comandi. Per usarli, copia il G-code di avvio e di cambio filamento dal profilo da 0.4 mm.

Ogni comando ha un'impostazione in **Settings → Print Preferences**, attiva per impostazione predefinita. Bloccato durante una stampa.

| Impostazione | Disattivata |
|---|---|
| Toolhead Check at Print Start | Una testina che non può essere prelevata emerge al suo primo uso durante la stampa |
| Load Filament at Print Start | La stampa va in pausa al primo uso di una testina non caricata. La ripresa dopo la fine del filamento carica comunque la nuova bobina |
| Purge at First Use | Le prime linee di ogni testina possono risultare sottili |

Con lo spurgo disattivato, l'ugello non si riscalda nemmeno alla temperatura di stampa per poi raffreddarsi di nuovo prima della stampa, operazione che richiede circa un minuto. Un G-code di avvio che estrude prima del primo `G28 Z` non viene modificato.

## Sensore temperatura scheda madre {#mainboard-temperature-sensor}

Aggiunge una voce `[temperature_sensor Mainboard]` usando il sensore `temperature_host` di Klipper per mostrare la temperatura del processore principale nella dashboard.

- Limiti: da `0` a `100` °C (Klipper si arresta sopra `100` °C)
- Configura in **Settings → Tweaks → Mainboard Temperature Sensor** (`disabled` per impostazione predefinita). Bloccato durante una stampa.

## Accelerazione Z {#z-acceleration}

Sostituisce `[printer] max_z_accel` dal valore originale di `500` mm/s² a `300`, `200` o `100` mm/s² per movimenti Z-hop più silenziosi.

- Configura in **Settings → Tweaks → Z Acceleration** (`stock` per impostazione predefinita). Bloccato durante una stampa.

## Timeout inattività {#idle-timeout}

Sostituisce `[idle_timeout] timeout` dal valore originale di `5` minuti (`300` s) a `10`, `20`, `30` o `60` minuti (`600`, `1200`, `1800` o `3600` s).

- Configura in **Settings → Tweaks → Idle Timeout** (`stock` per impostazione predefinita). Bloccato durante una stampa.

## Risoluzione archi {#arc-resolution}

Sostituisce `[gcode_arcs] resolution` dal valore originale di `0.5` mm a `0.1` mm per una segmentazione più fine degli archi; usa leggermente più CPU dell'host nei movimenti con archi densi.

- Configura in **Settings → Tweaks → Arc Resolution** (`stock` per impostazione predefinita). Bloccato durante una stampa.

## Grafici Input Shaper {#input-shaper-graphs}

Abilita `[resonance_tester] debug: 1` affinché `SHAPER_CALIBRATE` e `TEST_RESONANCES` scrivano riepiloghi CSV dello shaper e grafici PNG se `matplotlib` è installato in Python.

- L'abilitazione verifica `matplotlib` in `python3` e segnala se l'output PNG è disponibile
- Include la patch Klipper `14_resonance_tester_debug_shapers.patch` affinché `debug: 1` non provochi più un arresto `TypeError` durante `TEST_RESONANCES`
- Configura in **Settings → Tweaks → Input Shaper Graphs** (`disabled` per impostazione predefinita). Bloccato durante una stampa.

## Come configurare {#how-to-configure}

1. Apri l'interfaccia web della stampante (Fluidd o Mainsail)
2. Seleziona **Firmware Config** nel menu
3. Vai a **Settings → Tweaks**
4. Seleziona l'opzione desiderata per ogni modifica
5. Conferma la finestra di avviso se richiesto
6. Klipper si riavvia automaticamente per applicare le modifiche

Le modifiche hanno effetto subito dopo il riavvio di Klipper; non occorre riavviare la stampante.

## Dettagli tecnici {#technical-details}

Queste modifiche funzionano aggiungendo, aggiornando o rimuovendo file di configurazione in `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` - impostazione di abilitazione o disabilitazione degli hook del ciclo di vita Klipper (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - collegamento simbolico di sostituzione per Print-by-Object Safe Pause (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, assente per il valore predefinito di 2 mm)
- `klipper/smart_flow_calibration.cfg` e `klipper/smart_flow_save_variables.cfg` - macro Smart Flow Calibration e collegamento simbolico `[save_variables]` protetto
- `klipper/fast_nozzle_cooldown.cfg` - abilita l'assistenza della ventola per `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` e `klipper/purifier_exhaust_min_*.cfg` - sostituzioni per il blocco e la velocità minima della ventola di estrazione
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - modifiche Klipper facoltative
- `klipper/tmc_autotune.cfg` - parametri SpreadCycle di TMC AutoTune
- `klipper/tmc_current.cfg` - impostazioni della corrente ridotta
- `klipper/10_max_speed.cfg` - limiti di movimento e velocità di cambio utensile Max Speed (entrambi i livelli usano questo file)
- `klipper/r3men_bed.cfg` - impostazioni del riscaldatore e dell'asse Z del piano in grafite R3men
- `moonraker/object_processing.cfg` - impostazioni di elaborazione degli oggetti Moonraker
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - passaggi di avvio stampa disattivati

Questi file, se presenti, vengono inclusi automaticamente dalla configurazione principale della stampante. Le modifiche manuali possono essere sovrascritte dall'interfaccia Firmware Configuration.

La definizione del termistore R3men è fornita separatamente dal firmware e inclusa nella configurazione di Klipper.
