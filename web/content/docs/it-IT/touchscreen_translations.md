---
title: "Traduzioni del touchscreen"
---

# Traduzioni del touchscreen {#touchscreen-translations}

Scegli una traduzione inclusa o carica i tuoi testi e messaggi di errore per il touchscreen. Per impostazione predefinita la stampante usa le lingue originali.

| Opzione | Lingua |
|---|---|
| `stock` | Lingue del firmware originale (predefinito) |
| `pl-PL` | Polski (polacco) |
| `it-IT` | Italiano |
| `pt-PT` | Português (portoghese, Portogallo) |

## Selezionare una lingua {#selecting-a-language}

1. Apri [U1 Studio](firmware_config.md).
2. In Snapmaker Components, scegli la lingua in **Touchscreen Language**.
   L'interfaccia touchscreen si riavvia.
3. Sul touchscreen seleziona English. Ora viene mostrata la lingua selezionata.

In alternativa, imposta manualmente tramite [SSH](ssh_access.md), in `extended/extended2.cfg`, e riavvia:

```ini
[components]
gui_language: pl-PL
```

## Caricare una lingua {#uploading-a-language}

1. Parti dai file inglesi originali in `/home/lava/resource/locales/en-GB.json`
   e `/home/lava/resource/text/exception_en-GB.json`. Seleziona **Use stock languages** prima di copiare i file, per ottenere il testo inglese originale.
2. Chiama i file `<code>.json` e `exception_<code>.json`, usando lo stesso
   codice lingua in entrambi. Per esempio `cs-CZ` e `sr-Latn-RS`. Non è possibile sovrascrivere l'inglese (`en-GB`) né le traduzioni incluse. Imposta `language_name` nel file del touchscreen sul nome mostrato in U1 Studio.
3. Apri **Touchscreen language files** nelle impostazioni di U1 Studio. Scegli entrambi i
   file, seleziona **Upload language files**, quindi **Enable** per la lingua salvata. Il touchscreen si riavvia. Seleziona English sul touchscreen.

Usa JSON UTF-8 con chiavi univoche, i tipi di valore originali e lo stesso numero di segnaposto `#` e `%` in ogni stringa. Ogni file può avere dimensione massima di 256 KiB. Fornisci almeno metà delle voci di testo originali in ciascun file. Per le voci mancanti viene usato il testo inglese originale corrente. Puoi salvare fino a 32 lingue caricate.

Seleziona un'altra lingua o **Use stock languages** prima di sostituire una lingua caricata attiva. L'eliminazione di una lingua caricata attiva ripristina prima le lingue originali. L'impostazione **Protect Active Prints** blocca modifiche ed eliminazioni delle lingue durante una stampa o una pausa.

Se non riesci ad aprire U1 Studio, usa la procedura USB `extended-recover.txt` o `full-recover.txt` nella [guida all'installazione](install.md). Il ripristino riporta la selezione alle lingue originali. I file caricati restano sul disco e possono essere selezionati nuovamente in seguito.

## Limiti {#limits}

- La lingua selezionata sostituisce solo l'inglese. Le altre lingue originali
  non cambiano, quindi seleziona English sul touchscreen per visualizzarla.
- Viene tradotta solo l'interfaccia originale Snapmaker, non
  [HelixScreen](helixscreen.md), le interfacce web o altre app. Non viene modificato nulla quando HelixScreen è l'interfaccia selezionata.
- Le [notifiche push](notifications.md) prendono i messaggi di errore dallo stesso
  file inglese, quindi vengono inviate anch'esse nella lingua selezionata.
- La maggior parte delle lingue caricate usa i caratteri Roboto originali. I tag `ar-SA` e `ro-RO` usano
  caratteri inclusi per arabo e rumeno. Il testo che usa altri caratteri non supportati potrebbe non essere visualizzato correttamente.

## Aggiungere una lingua {#adding-a-language}

Le traduzioni sono benvenute come pull request. Il funzionamento della funzione e le istruzioni per aggiungere o aggiornare una lingua sono nel [README dell'overlay](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Riconoscimenti {#credits}

Il meccanismo e la traduzione polacca sono di xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). Le traduzioni italiana e portoghese sono di u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). La funzione di caricamento e i caratteri aggiuntivi si basano sulla modifica upstream [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032).
