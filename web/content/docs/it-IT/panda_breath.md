---
title: "Riscaldatore della camera DragonBreath e Panda Breath"
---

# Riscaldatore della camera {#chamber-heater}

Snapmaker U1 può comandare un riscaldatore esterno della camera tramite Klipper, usando la scheda [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) con uno di due firmware:

- **[DragonBreath](#dragonbreath) — consigliato.** Firmware aperto della comunità installato
  sulla scheda Panda Breath. È attivamente mantenuto, dispone di un modello di sicurezza sul dispositivo ed è la soluzione adottata come standard da questo firmware.
- **[Panda Breath](#panda-breath).** Firmware originale BIQU, controllato tramite la sua
  API WebSocket.

Entrambi usano un riscaldatore PTC della camera da 300 W con filtrazione dell'aria HEPA/carbone ed entrambi sono presentati a Klipper come un normale `heater_generic`, quindi i comandi di temperatura della camera dello slicer (`M141`/`M191`) funzionano senza configurazioni aggiuntive. **Solo uno può essere abilitato alla volta.**

Se possiedi già un Panda Breath, puoi convertirlo in DragonBreath tramite Wi-Fi con una [migrazione](#migrating-from-panda-breath-no-usb) senza USB.

## Rischi e garanzia {#risks-and-warranty}

> Queste indicazioni si applicano a **entrambi** i riscaldatori della camera: derivano dall'uso di una
> camera calda su U1, non da un dispositivo particolare.

### Garanzia {#warranty}

Installare e usare un riscaldatore della camera aumenta significativamente le temperature di esercizio prolungate all'interno dell'involucro. Questo accelera l'usura di elettronica, motori e altri componenti oltre le condizioni nominali. È improbabile che eventuali danni dovuti al maggiore stress termico siano coperti dalla garanzia. **L'uso è a tuo rischio.**

### Surriscaldamento della scheda madre {#motherboard-overheating}

La scheda madre U1 non ha margine termico sufficiente per temperature elevate prolungate nella camera. Sono documentati casi di surriscaldamento della scheda madre che causano errori durante la stampa. Il processore principale RK3562 inizia a ridurre le prestazioni per temperatura a 85 °C, peggiorando le prestazioni in tempo reale di Klipper e causando errori di movimento o comunicazione.

**È necessario un raffreddamento attivo aggiuntivo della scheda madre prima di usare un riscaldatore della camera.**

Soluzioni di raffreddamento stampabili disponibili su MakerWorld:

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — copre l'intera scheda madre, incluso il processore principale RK3562 (**consigliato**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — raffredda solo i driver passo-passo; **non** copre il processore principale RK3562 e non è sufficiente da solo.

Vedi anche: [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — discussione della comunità su ulteriori modifiche alle ventole, da valutare.

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) è un firmware aperto della comunità per la scheda Panda Breath. Controlla lo stesso riscaldatore PTC e la ventola di filtrazione, aggiunge un modello di sicurezza sul dispositivo (controlli dei sensori, limite della temperatura richiesta, riduzione della potenza dell'elemento, arresto per sovratemperatura, ventilazione di raffreddamento e watchdog delle comunicazioni) e si integra con Klipper come `heater_generic`.

> ⚠️ **Sicurezza.** DragonBreath controlla un riscaldatore **alimentato dalla rete elettrica** ed è fornito **senza
> garanzia**. Un guasto può causare surriscaldamento, incendio o danni. L'uso è a tuo rischio
> e **non lasciarlo mai incustodito durante il funzionamento.** È necessario un raffreddamento aggiuntivo della scheda madre: vedi
> [Rischi e garanzia](#risks-and-warranty).

## Prerequisiti {#prerequisites}

1. **Installa il raffreddamento della scheda madre** — vedi [Rischi e garanzia](#risks-and-warranty).
2. Una scheda Panda Breath **con firmware DragonBreath installato e configurata** sulla
   tua rete — vedi [Configurazione del dispositivo](#device-setup), oppure [migra](#migrating-from-panda-breath-no-usb) un Panda Breath esistente.
3. Un **lease DHCP statico** per il dispositivo DragonBreath — Klipper vi si connette tramite indirizzo IP
   a ogni stampa, quindi l'IP non deve cambiare.

## Abilitazione {#enabling}

Nell'interfaccia web Firmware Config su `http://<printer-ip>/firmware-config/`, apri **Integrations → PandaBreath / DragonBreath Chamber Heater** e scegli **DragonBreath (Recommended)**.

Ti verrà chiesto di:

- leggere e accettare l'avviso digitando **`I UNDERSTAND`**, e
- inserire l'**indirizzo IP** del dispositivo DragonBreath.

L'abilitazione scrive la configurazione Klipper e riavvia Klipper. **Non** modifica il dispositivo: DragonBreath gestisce la propria connessione alla stampante (vedi [Utilizzo](#usage)), quindi il dispositivo deve già essere aggiornato e configurato.

> Se Panda Breath è già abilitato, le due opzioni si escludono a vicenda: imposta
> prima l'opzione su **Disabled**, oppure usa
> [Migrate to DragonBreath](#migrating-from-panda-breath-no-usb).

![Impostazione del riscaldatore della camera DragonBreath](screenshots/dragonbreath-setting.png)

## Migrazione da Panda Breath senza USB {#migrating-from-panda-breath-no-usb}

Se Panda Breath è già configurato, Firmware Config offre l'azione **Migrate to DragonBreath**, che lo converte tramite Wi-Fi senza USB né installazione manuale del firmware:

1. Installa il firmware DragonBreath incluso nello slot OTA **inattivo** della scheda
   e riavvia il dispositivo in quello slot. Il firmware originale resta nell'altro slot, quindi la modifica è **reversibile**.
2. Le impostazioni Wi-Fi e Moonraker vengono **trasferite** dalla configurazione originale al
   primo avvio, quindi il dispositivo si riconnette alla rete senza una nuova configurazione.
3. Il collegamento Panda viene rimosso e la configurazione Klipper di DragonBreath viene scritta
   al suo posto.

![Migrazione a DragonBreath](screenshots/dragonbreath-migrate.png)

Per annullare la migrazione, avvia nuovamente il dispositivo nello slot originale: **Settings → Maintenance → Boot inactive slot** sul dispositivo. Funziona fino al successivo aggiornamento del firmware DragonBreath, che sovrascrive quello slot.

## Configurazione del dispositivo {#device-setup}

Se non esegui la migrazione, configura direttamente il dispositivo:

1. **Installa DragonBreath.** Nell'interfaccia web **originale** di Panda Breath, apri **Firmware
   Update** e carica `dragonbreath-<version>.bin` dalle [release DragonBreath](https://github.com/plastikman/DragonBreath/releases). Il firmware originale lo scrive nello slot inattivo e vi riavvia il dispositivo.
2. **Wi-Fi.** DragonBreath trasferisce le credenziali Wi-Fi dalla configurazione originale al
   primo avvio. Se non riesce a connettersi, per esempio perché la rete è cambiata, avvia un punto di accesso **`DragonBreath_XXXX`** (password **`987654321`**); connettiti e la pagina di configurazione si apre automaticamente, oppure visita `http://192.168.4.1`.
3. **Sorgente di controllo.** Nella pagina **`/setup`** del dispositivo, disponibile anche nel portale AP, imposta
   **Control source** su **Klipper / Moonraker** (predefinito) e inserisci l'host Moonraker della stampante. Puoi scegliere una sola sorgente: le altre (Bambu, Home Assistant, Klipper-MQTT) si escludono a vicenda.
4. **DHCP statico.** Riserva l'IP del dispositivo; Klipper vi si connette tramite IP a ogni
   stampa.

Per la documentazione completa del dispositivo, vedi il [repository DragonBreath](https://github.com/plastikman/DragonBreath).

## File di configurazione {#configuration-file}

L'abilitazione scrive una configurazione di connessione che puoi gestire:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Modificala in Fluidd/Mainsail o tramite SSH per cambiare IP o porta, poi riavvia Klipper:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` serve solo se imposti un **token di controllo** sul dispositivo, memorizzato nella
  NVS del dispositivo; Klipper lo invia come intestazione `X-DragonBreath-Auth`. Lascialo commentato se non ne hai configurato uno.
- Il riscaldatore stesso è definito in un file **gestito dal firmware**
  (`dragonbreath_heater.cfg`) incluso automaticamente. **Non modificarlo**: viene sovrascritto agli aggiornamenti del firmware. Limita la temperatura richiesta della camera a **70 °C**, limite rigido applicato dal firmware DragonBreath.

## Utilizzo {#usage}

DragonBreath appare in Fluidd/Mainsail come riscaldatore della camera (`heater_generic dragonbreath`) e interruttore di filtrazione. Usa il G-code standard:

| Comando | Effetto |
|---------|--------|
| `M141 S45` | Imposta la temperatura richiesta della camera a 45 °C |
| `M191 S45` | Imposta la temperatura richiesta della camera a 45 °C e attende che venga raggiunta |
| `M141 S0` | Spegne il riscaldamento della camera |

Nello slicer, imposta normalmente la temperatura della camera nel profilo del filamento: i comandi `M141`/`M191` nel G-code iniziale vengono gestiti automaticamente. Per esempi di macro iniziali, ordine di piano e camera e il problema dell'ordine dei comandi in OrcaSlicer, vedi [Uso del riscaldatore della camera](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Ventola di filtrazione.** La ventola è una semplice uscita acceso/spento (`output_pin dragonbreath_filter`): controllala con `SET_PIN PIN=dragonbreath_filter VALUE=1` (accesa) / `VALUE=0` (spenta). Per sicurezza, il dispositivo rifiuta di **accenderla** durante il riscaldamento o il raffreddamento; lo spegnimento è sempre consentito.

**Funzionamento del controllo.** Non esiste una modalità automatica o manuale separata. Klipper invia la temperatura richiesta e mantiene un «lease» heartbeat con il dispositivo; DragonBreath mantiene autonomamente quella temperatura sul proprio controller e **blocca il riscaldatore spento se Klipper si arresta o si blocca** tramite il watchdog delle comunicazioni. La camera segue i comandi dello slicer e delle macro, mentre il dispositivo fornisce la protezione di riserva.

### Comando nativo {#native-command}

| Comando | Descrizione |
|---------|-------------|
| `DRAGONBREATH_RESET` | Cancella un errore bloccante del dispositivo DragonBreath |

## Disabilitazione {#disabling}

Imposta **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. La configurazione Klipper viene rimossa e Klipper si riavvia. Questo non ripristina il firmware del dispositivo: vedi [Migrazione da Panda Breath](#migrating-from-panda-breath-no-usb) per riavviare la scheda nel firmware originale.

## Risoluzione dei problemi {#troubleshooting}

**Klipper mostra un errore del riscaldatore / errore `verify_heater`.** DragonBreath è un riscaldatore lento con letture a intervalli di 1 °C; la configurazione gestita usa già intervalli `verify_heater` più ampi. Se l'errore persiste, controlla il Wi-Fi tra stampante e dispositivo.

**Dispositivo non raggiungibile.** Imposta un lease DHCP statico e usa l'indirizzo IP in `dragonbreath.cfg`; mDNS può essere inaffidabile.

**Riscaldatore bloccato spento durante la stampa.** Il dispositivo spegne il riscaldatore se la connessione Klipper si interrompe, tramite il watchdog delle comunicazioni. Controlla la stabilità del Wi-Fi, poi cancella l'errore bloccante con `DRAGONBREATH_RESET`.

**Accesso bloccato / rete persa.** Sul dispositivo, tieni premuto **Power + Auto per 5 s** per cancellare rete e configurazione e tornare al punto di accesso di configurazione. Il firmware non viene modificato e il riscaldatore viene spento.

**La stampa fallisce o la stampante si riavvia durante stampe lunghe ad alta temperatura.** È un sintomo di surriscaldamento della scheda madre. Vedi [Surriscaldamento della scheda madre](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Integra [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) con il suo firmware **originale**. Questo firmware ricostruisce tramite reverse engineering l'API WebSocket di Panda Breath ed espone il dispositivo come un normale `heater_generic` di Klipper, quindi i comandi di temperatura della camera dello slicer (`M141`/`M191`) funzionano senza configurazioni aggiuntive.

> Se configuri un nuovo dispositivo o desideri la soluzione mantenuta, usa invece
> [DragonBreath](#dragonbreath).

## Prerequisiti {#prerequisites-1}

1. **Installa il raffreddamento della scheda madre** — vedi [Rischi e garanzia](#risks-and-warranty).
2. Dispositivo Panda Breath con firmware **v1.0.3 o v1.0.4**. La v1.0.4 aggiunge solo
   un'interfaccia MQTT facoltativa per Home Assistant; il percorso di controllo WebSocket usato da questa integrazione è invariato, quindi entrambe le versioni funzionano allo stesso modo.
3. **Lease DHCP statici** per la stampante e per il dispositivo Panda Breath sul
   router. L'IP della stampante viene inserito nel dispositivo Panda Breath durante la configurazione e non deve cambiare al riavvio. Klipper si connette a Panda Breath tramite indirizzo IP a ogni stampa.
4. Spegni e riaccendi Panda Breath e attendi almeno 5 secondi prima di abilitarlo.

## Abilitazione {#enabling-1}

Abilitalo nell'interfaccia web Firmware Config sotto **Integrations → PandaBreath / DragonBreath Chamber Heater → Panda Breath**.

Durante la configurazione l'interfaccia web chiederà l'indirizzo IP di Panda Breath e collegherà automaticamente il dispositivo alla stampante.

La modalità automatica Panda riscalda la camera fino alla temperatura richiesta sotto il controllo di Klipper, poi affida mantenimento e raffreddamento alla modalità automatica nativa di Panda. Richiede il firmware dispositivo v1.0.3 o v1.0.4. Esiste anche una **modalità manuale** precedente basata solo su `heater_generic`, ma è nascosta: è meno sicura se il dispositivo o la rete vengono persi durante la stampa e non è consigliata.

## File di configurazione {#configuration-file-1}

Dopo l'abilitazione, viene creato un file di configurazione in:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Per cambiare indirizzo IP o porta, modifica direttamente quel file in Fluidd/Mainsail o tramite SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Riavvia Klipper dopo aver salvato.

## Utilizzo {#usage-1}

Una volta abilitato, Panda Breath appare come riscaldatore della camera in Fluidd/Mainsail. Usa i comandi G-code standard per controllarlo:

| Comando | Effetto |
|---------|--------|
| `M141 S45` | Imposta la temperatura richiesta della camera a 45 °C |
| `M191 S45` | Imposta la temperatura richiesta della camera a 45 °C e attende che venga raggiunta |
| `M141 S0` | Spegne il riscaldamento della camera |

Nello slicer, imposta normalmente la temperatura della camera per il profilo del filamento: i comandi `M141`/`M191` nel G-code iniziale vengono gestiti automaticamente.

### Riscaldare insieme piano e camera {#heating-the-bed-and-chamber-together}

Per usare il piano mentre la camera si riscalda, avvia prima il piano nel G-code iniziale della macchina, poi imposta la temperatura della camera con `M141`, che non attende:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` è il segnaposto OrcaSlicer per la temperatura della camera. `M191` attende, quindi nulla di ciò che segue viene eseguito finché la camera non è calda. Se il G-code contiene un `M191` prima di queste righe, lo slicer lo ha aggiunto: disattiva l'opzione di controllo della temperatura della camera nel profilo del filamento, altrimenti il piano resta spento finché la camera non è calda.

### Attesa del raffreddamento {#waiting-for-cool-down}

Se la camera è più calda della temperatura richiesta all'inizio di una stampa, `M191` attende che si raffreddi. Per iniziare subito, imposta **Integrations → Panda Breath Cool-Down Wait** su **Disabled** in Firmware Config. L'impostazione appare quando Panda Breath è abilitato. L'attesa del riscaldamento della camera non cambia.

Materiali come il PLA possono ammorbidirsi e intasarsi in una camera calda, quindi lascia attiva l'attesa se li stampi dopo una stampa riscaldata.

### Comandi nativi {#native-commands}

Sono disponibili comandi aggiuntivi per il controllo diretto del dispositivo:

| Comando | Parametri | Descrizione |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Abilita o disabilita la modalità automatica nativa Panda |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Avvia il ciclo nativo di asciugatura del filamento |
| `PANDA_BREATH_DRY_STOP` | — | Arresta il ciclo di asciugatura attivo |

## Disabilitazione {#disabling-1}

Disabilita tramite **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. Il dispositivo viene scollegato automaticamente dalla stampante e il file di configurazione viene rimosso.

## Risoluzione dei problemi {#troubleshooting-1}

**Klipper mostra un errore del riscaldatore / errore verify_heater**

Panda Breath è un riscaldatore esterno lento con letture della temperatura a intervalli di 1 °C. La configurazione predefinita `verify_heater` usa intervalli estesi di controllo dell'aumento e dell'errore per evitare falsi positivi. Se gli errori persistono, controlla la connessione WiFi tra stampante e dispositivo Panda Breath.

**Dispositivo non raggiungibile su `PandaBreath.local`**

La risoluzione mDNS può essere inaffidabile. Imposta un lease DHCP statico e usa direttamente l'indirizzo IP in `panda_breath.cfg`.

**La stampa fallisce o la stampante si riavvia durante stampe lunghe ad alta temperatura**

È un sintomo di surriscaldamento della scheda madre. Vedi [Surriscaldamento della scheda madre](#motherboard-overheating) per le soluzioni di raffreddamento.

---

## Documentazione correlata {#related-documentation}

- [Firmware Configuration](firmware_config.md) — abilita il riscaldatore della camera tramite l'interfaccia web sotto Integrations
- [Include personalizzati per Klipper e Moonraker](klipper_includes.md) — personalizza ulteriormente `dragonbreath.cfg` / `panda_breath.cfg` generati
- [DragonBreath](https://github.com/plastikman/DragonBreath) — firmware del dispositivo, modello di sicurezza e configurazione
- [Uso del riscaldatore della camera](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — procedure di controllo e indicazioni sul G-code iniziale dello slicer
