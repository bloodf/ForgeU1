---
title: "Correzione dell'asimmetria"
---

# Correzione dell'asimmetria {#skew-correction}

La build Klipper di U1 include il modulo `skew_correction` di Klipper (`klippy/extras/skew_correction.py` in [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Con il firmware esteso puoi abilitarlo da `extended/klipper/` e caricarlo all'inizio di ogni stampa con un [hook di stampa](klipper_hooks.md).

## Misurazione {#measure}

Crea `extended/klipper/skew_correction.cfg` con questa sola riga e riavvia Klipper:

```cfg
[skew_correction]
```

Questo carica il modulo senza correzione e aggiunge i comandi per l'asimmetria. Stampa un quadrato di calibrazione e misura con un calibro le diagonali `AC` e `BD` e il lato `AD`, come descritto nella [guida Klipper alla correzione dell'asimmetria](https://www.klipper3d.org/Skew_Correction.html). Poi esegui questo comando nella console con le tue misure in mm:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Mostra l'asimmetria in radianti e gradi senza modificare nulla.

## Configurazione {#configure}

Aggiungi un profilo con il valore in radianti in `xy_skew` e gli hook nello stesso file:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Riavvia Klipper. La correzione è attiva dalla fine di `PRINT_START` fino all'inizio di `PRINT_END` o `CANCEL_PRINT`. Esegui `GET_CURRENT_SKEW` durante una stampa per verificarla.

## Note {#notes}

- Usa `SKEW_PROFILE LOAD` nell'hook, non `SET_SKEW XY=...`. Nel modulo U1, `SET_SKEW XY=...` non reimposta la posizione `gcode_move`, quindi il movimento successivo che non specifica sia `X` sia `Y` può spostare la testina in X. `SKEW_PROFILE LOAD` e `SET_SKEW CLEAR=1` la reimpostano
- I cambi utensile in `extruder.py` muovono la testina con `toolhead.manual_move`, che ignora le trasformazioni `gcode_move`, quindi quei movimenti non sono corretti
- In caso di errore di stampa `[virtual_sdcard]` esegue `CANCEL_PRINT` (`on_error_gcode` in `fluidd.cfg`), quindi l'hook di annullamento cancella la correzione. Una stampa in pausa la mantiene
- Per misurare nuovamente, rimuovi la macro `_PRINT_START_SKEW`, riavvia Klipper e stampa il quadrato

## Vedi anche {#see-also}

- [Include personalizzati per Klipper e Moonraker](klipper_includes.md)
- [Hook di stampa Klipper](klipper_hooks.md)
