---
title: "Cambiare testina durante la stampa"
---

# Cambiare testina durante la stampa {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER` sposta manualmente una stampa in corso su un'altra testina, per esempio per finire una stampa in PETG bianco da una seconda bobina di PETG bianco prima che la prima si esaurisca.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Invialo dalla console di Fluidd o Mainsail mentre la stampa è in corso o in pausa. Il comando:

1. Mette in pausa la stampa se è in corso. La pausa parcheggia la testina come una pausa normale.
2. Assegna alla nuova testina la temperatura della vecchia e spegne la vecchia.
3. Associa alla nuova testina ogni colore stampato dalla vecchia, per il resto della stampa.
4. Riprende come fa il rifornimento automatico originale dopo l'esaurimento del filamento: cambia testina, carica e spurga il filamento, pulisce l'ugello e continua.

Usa gli stessi passaggi del rifornimento automatico originale (`INNER_AUTO_REPLENISH_FILAMENT`), con la testina indicata invece di essere scelta in base a filamento e colore.

## Parametri {#parameters}

| Parametro | Descrizione |
|-----------|-------------|
| `EXTRUDER` | La testina su cui continuare, da `0` a `3` (da T1 a T4 sullo schermo) |
| `FORCE` | `1` consente una testina con tipo o sottotipo di filamento diverso o non impostato. La nuova testina riceve comunque la temperatura della vecchia |

## Quando rifiuta {#when-it-refuses}

Il comando non cambia nulla e segnala un errore quando:

- non c'è una stampa in corso, o la stampa sta terminando
- è in corso il caricamento o lo scaricamento del filamento
- la testina è quella che sta già stampando
- la testina ha un altro diametro o tipo di ugello
- la testina non ha filamento, o il suo filamento non è caricato
- il tipo o il sottotipo di filamento è diverso o non è impostato, e `FORCE=1` non è indicato
- il comando viene inviato da un file G-code invece che dalla console
- la stampa non va in pausa, per esempio all'interno di un oggetto escluso
