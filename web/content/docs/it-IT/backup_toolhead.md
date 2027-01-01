---
title: "Testina di riserva"
---

# Testina di riserva {#backup-toolhead}

Continua una stampa con un'altra testina quando una bobina si blocca o finisce.

Il firmware originale cambia da solo soltanto quando una bobina finisce, e solo verso un filamento compatibile. Quando una bobina si aggroviglia, mette in pausa e attende. Questa funzione copre anche la bobina aggrovigliata e consente di scegliere una riserva di un altro colore o marca.

È disattivata per impostazione predefinita.

## Configurazione {#setup}

1. Sul touchscreen, attiva **Auto-Refill** e **Air Printing Detection**
2. Carica una bobina di riserva e imposta il suo filamento sul touchscreen
3. In Firmware Config, apri **Snapmaker Components → Backup Toolhead** e seleziona una modalità

![Backup Toolhead nelle impostazioni di Firmware Config](images/backup_toolhead_setting.png)

| Modalità | Cosa fa |
|---|---|
| Disabled | Comportamento originale |
| Automatic | Passa a una testina con la stessa marca, lo stesso tipo e sottotipo. È preferito lo stesso colore. Un altro colore viene usato solo se l'impostazione di ricarica automatica originale lo consente |
| Touchscreen | Come sopra, e chiede una riserva sul touchscreen quando non c'è una bobina identica |

## Scegliere sul touchscreen {#choosing-on-the-touchscreen}

Il numero nel cerchio è il numero della testina, e il colore è quello del filamento caricato. Il testo è nella lingua selezionata sul touchscreen.

![Due testine stanno stampando, per ciascuna è selezionata una riserva](images/backup_toolhead_start.png)

- **All'avvio di una stampa**, ogni riga mostra una testina che stampa e quelle che possono sostituirla. Se una è già contrassegnata, è quella che subentra senza alcun tocco: la ricarica automatica originale la sceglierebbe. Tocca per confermarla o per sceglierne un'altra. La stampa non attende la risposta, e la domanda si chiude dopo un minuto. Non viene posta per una testina che ha una bobina identica caricata come riserva
- **Quando metti in pausa una stampa**, le altre testine vengono proposte per 20 secondi. Toccane una per continuare con essa, oppure attendi per lasciare la stampa in pausa. La nuova testina eredita anche la riserva scelta all'avvio

  ![La stampa è in pausa, è selezionato il bianco nella testina 2](images/backup_toolhead_pause.png)

- **Quando una bobina si ferma e non è nota alcuna riserva**, la stampa viene messa in pausa e la domanda resta aperta per 10 minuti
- **Durante un cambio**, lo schermo mostra quale testina subentra. Tocca per chiuderlo

  ![La testina 2 si è fermata, passaggio alla testina 4](images/backup_toolhead_switch.png)

La riserva richiede lo stesso tipo di filamento (ad esempio PLA e PLA) e lo stesso ugello. La scelta vale solo per la stampa corrente.

L'interfaccia touchscreen originale viene arrestata mentre è mostrata la domanda e prosegue in seguito. I suoi file non vengono modificati. La domanda non è disponibile con [HelixScreen](helixscreen.md); in quel caso la funzione si comporta come in modalità automatica.

## Da sapere {#good-to-know}

> Le testine iniziano a muoversi da sole dopo la pausa. Tieni le mani fuori dalla stampante.

- Una bobina aggrovigliata può lasciare un segno sulla stampa. La stampante se ne accorge dopo circa 6 mm di filamento, quindi le ultime linee prima del cambio possono essere sottili o presentare un vuoto
- Una testina che si è fermata non viene più usata come riserva nella stessa stampa
- Il messaggio di filamento aggrovigliato può restare sul touchscreen mentre la stampa prosegue

## Con `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) sposta una stampa su un'altra testina dalla console. I due possono essere usati insieme:

- La pausa provocata dal comando non apre la domanda sul touchscreen
- Se il comando viene inviato mentre una domanda è aperta, un tocco non cambia più testina una volta che il comando è iniziato
- La riserva scelta all'avvio resta alla vecchia testina. Se la nuova si ferma, viene usata una testina compatibile, oppure ti viene chiesto in modalità Touchscreen
- Backup Toolhead propone solo lo stesso tipo di filamento. Per continuare con un altro tipo, usa il comando con `FORCE=1`

## Verificare che funzioni {#checking-that-it-works}

Il registro si trova in `/var/run/backup-toolhead.log`. Tramite SSH, questo comando considera aggrovigliata la testina in stampa senza toccare alcuna bobina:

```bash
/etc/init.d/S99backup-toolhead test
```

La stampante mette in pausa, passa alla riserva e continua.
