---
title: "Alimentatori di filamento"
---

# Alimentatori di filamento {#filament-feeders}

Seleziona la configurazione degli alimentatori di filamento usata da U1. La differenza principale tra le configurazioni è la **lunghezza di precaricamento**: la distanza per cui gli alimentatori spingono il filamento verso la testina quando viene inserito. Il valore originale è 950 mm, adatto agli alimentatori integrati di U1. Le configurazioni che allontanano gli alimentatori dalla testina richiedono un precaricamento più lungo, altrimenti il filamento si ferma prima di raggiungerla.

Per supportare percorsi più lunghi, il limite superiore `preload_length` in `klippy/extras/filament_feed.py` viene aumentato da 1500 mm a 2500 mm. Questo viene sempre applicato. Il valore originale predefinito di 950 mm non cambia, quindi non ha effetto finché non viene configurato un valore maggiore.

## Configurazione {#configuration}

Seleziona la configurazione degli alimentatori nell'interfaccia web Firmware Config sotto **Snapmaker Components → Filament Feeders**:

| Opzione | Lunghezza di precaricamento | Uso |
|---|---|---|
| Default | 950 mm (originale) | Posizione degli alimentatori integrati U1 |
| BIQU PopStation mini | 2000 mm | Alimentatori installati in una [BIQU PopStation mini](#biqu-popstation-mini) |

Selezionare un'opzione diversa da **Default** collega un file di configurazione in `extended/klipper/` che sostituisce `preload_length` sia per `[filament_feed left]` sia per `[filament_feed right]`, poi riavvia Klipper. `printer.cfg` non viene modificato. Se torni a un firmware senza questa funzione, il collegamento viene rimosso automaticamente al successivo avvio.

> **Seleziona un'opzione diversa da quella predefinita solo con l'hardware corrispondente installato.**
> Con gli alimentatori nella posizione originale, un precaricamento più lungo può spingere con forza il filamento
> nella testina.

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) è una stazione di conservazione e alimentazione del filamento posta sotto U1, con gli alimentatori U1 spostati nel cassetto della stazione.

La guida BIQU richiede di accedere tramite SSH, `touch /oem/.debug`, aumentare il limite in `filament_feed.py` a 2500 e impostare `preload_length: 2000` in `printer.cfg`. Gli aggiornamenti del firmware originale sovrascrivono queste modifiche. Con ForgeU1 salta tutti questi passaggi e seleziona invece **Snapmaker Components → Filament Feeders → BIQU PopStation mini**.

## Lunghezza di precaricamento personalizzata {#custom-preload-length}

Se nessuna opzione è adatta al percorso del filamento, lascia **Filament Feeders** su **Default** e crea un file personalizzato in `extended/klipper/` tramite Fluidd/Mainsail (vedi [Include personalizzati Klipper](klipper_includes.md)):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Sono accettati valori tra 600 e 2500. Riavvia Klipper dopo il salvataggio.

## Risoluzione dei problemi {#troubleshooting}

**Il filamento si ferma prima di raggiungere la testina:** verifica che **Filament Feeders** corrisponda al tuo hardware. Se usi un file personalizzato, verifica che si trovi in `extended/klipper/` e abbia estensione `.cfg`.

**Klipper non si avvia con un errore `preload_length`:** il valore è fuori dall'intervallo 600–2500 mm.
