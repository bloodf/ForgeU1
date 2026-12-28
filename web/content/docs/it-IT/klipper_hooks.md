---
title: "Hook di stampa Klipper"
---

# Hook di stampa Klipper {#klipper-print-hooks}

ForgeU1 applica una patch a `fluidd.cfg` per aggiungere un sistema di hook per `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`. Funzioni e macro personalizzate possono reagire agli eventi del ciclo di vita della stampa senza modificare le macro originali.

## Funzionamento {#how-it-works}

Alla fine di `PRINT_START`, in `PRINT_END` e in `CANCEL_PRINT`, la macro modificata chiama `RUN_PRINT_HOOKS`, fornito da `klippy/extras/print_hooks.py`, quando `print_hooks` è caricato. Ogni `gcode_macro` corrispondente viene eseguito isolatamente: un hook che fallisce registra un errore e mostra un messaggio nella console senza interrompere gli hook successivi, `TURN_OFF_HEATERS` o `CANCEL_PRINT_BASE`.

| Evento | Prefisso hook | Chiamata |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **dopo** l'originale |
| `PRINT_END` | `_PRINT_END_` | **prima** dell'originale |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **dopo** `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS` |

`_PRINT_END_` viene eseguito prima del parcheggio e dello spegnimento dei riscaldatori, affinché gli hook di pulizia terminino prima dello spegnimento. `_CANCEL_PRINT_` viene eseguito dopo `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS`, quindi i riscaldatori sono già spenti quando vengono eseguiti gli hook di annullamento.

La funzione può essere abilitata o disabilitata in Firmware Config sotto **Tweaks > Klipper Lifecycle Hooks** (`[print_hooks] enabled` in `extended/klipper/01_print_hooks.cfg`).

## Registrare un hook {#registering-a-hook}

Crea un `gcode_macro` con il prefisso corrispondente in qualsiasi file `.cfg` caricato da Klipper. La posizione consigliata è `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Non occorre modificare alcuna macro esistente. Gli hook vengono individuati durante l'esecuzione dalla configurazione attiva.

## Ordine degli hook {#hook-ordering}

Gli hook vengono individuati tramite `printer.lookup_objects('gcode_macro')` ed eseguiti in ordine alfabetico per nome della macro. Se l'ordine tra gli hook è importante, usa un prefisso numerico nel nome della macro, per esempio `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`.

## Passaggio dei parametri {#passing-parameters}

Gli hook non ricevono parametri. Se un hook richiede valori forniti dallo slicer, per esempio la temperatura del piano, leggili da `printer.configfile.settings` o tramite una variabile `gcode_macro` condivisa.

## Esempio: LED della camera {#example-cavity-led}

Accendi il LED della camera all'inizio di una stampa e spegnilo quando termina o viene annullata.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
