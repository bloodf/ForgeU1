---
title: "Versioni della stampante"
---

# Versioni della stampante {#printer-versions}

La U1 viene fornita con due schede principali. `S60klipper` legge il modello del chip della MCU principale e sceglie la configurazione Klipper. `S99firmware-config` legge lo stesso modello e crea un file indicatore, affinché le funzioni possano distinguere le schede.

| Indicatore | MCU principale | Configurazione Klipper | Driver X, Y e Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

Il chip è il modello mostrato da `/home/lava/bin/systemUpgrade.sh show-model mcu0`. Può differire dal nome del file firmware: il file originale per `printer-v1` è `at32f403a.bin`, ma riporta `stm32f103xe`.

## Altri modelli {#other-models}

Qualsiasi altro modello non riceve alcun indicatore e viene registrato un avviso con il modello. `S60klipper` avvia comunque Klipper con `printer.cfg`. Per supportare una nuova scheda principale, aggiungi il modello a `detect_printer_version` in `S99firmware-config` e alla tabella sopra.

## Quando esistono gli indicatori {#when-the-flags-exist}

- `S99firmware-config` ne crea uno a ogni avvio, prima dell'interfaccia web. Gli indicatori scompaiono dopo un riavvio.
- Se il modello non può essere letto, per esempio perché Klipper è fermo e la MCU è spenta, riprova per circa 5 secondi.
  Non riprova per un modello non riconosciuto.
- Se non riesce a identificare la scheda principale, registra un avviso e mantiene l'eventuale indicatore di un avvio precedente.
- Senza indicatore, le funzioni specifiche di una versione restano nascoste.
- Klipper si avvia prima che esistano gli indicatori, quindi non usarli negli hook `klipper.d`.

## Contrassegnare una funzione {#marking-a-feature}

Imposta `if` nella funzione `firmware-config` per mostrarla solo su una versione:

```yaml
if: test -e /var/run/printer-v1
```

Usa `printer-v2` per le funzioni della scheda `gd32h757`. Controlla sempre l'indicatore che deve esistere, non l'assenza dell'altro. Combinalo con altre condizioni in un elenco, oppure con `any`/`all` (vedi [funzioni di Firmware Config](../development.md#firmware-config-functions)).

`if` nasconde solo l'impostazione. Non rimuove i file già creati dall'impostazione.

## Modificare la configurazione Klipper {#changing-the-klipper-config}

Le patch a `printer.cfg` non si applicano a `printer_v2.cfg`. Applica patch a entrambi i file e prendi i pin da ciascun file originale. I file in `extended/klipper/` vengono caricati su entrambi, quindi devono usare solo sezioni presenti in entrambi, a meno che l'impostazione che li crea non sia limitata a una versione.
