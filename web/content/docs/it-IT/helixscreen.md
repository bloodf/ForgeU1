---
title: "Interfaccia touchscreen HelixScreen (sperimentale)"
---

# Interfaccia touchscreen HelixScreen (sperimentale) {#helixscreen-touchscreen-gui-experimental}

Sostituisci l'interfaccia touchscreen originale Snapmaker con [HelixScreen](https://github.com/prestonbrown/helixscreen), un'interfaccia touchscreen Klipper di terze parti.

> **Nota**: HelixScreen viene scaricato su richiesta quando selezionato dall'utente. Vedi
> [progettazione dell'integrazione di terze parti](design/third_party.md) per i dettagli su come
> vengono gestiti i componenti esterni.

> **Attenzione**: questa funzione è sperimentale e sostituisce completamente l'interfaccia originale.
> Le funzioni dello schermo Snapmaker che non fanno parte di HelixScreen non sono disponibili
> quando è selezionato. Per tornare all'interfaccia originale basta cambiare un'impostazione.

## Opzioni {#options}

- **snapmaker** - interfaccia touchscreen originale Snapmaker (predefinita)
- **helixscreen** - HelixScreen

## Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Snapmaker Components e seleziona HelixScreen sotto Touchscreen GUI. Questo scarica e installa HelixScreen (circa 46 MB in `/oem/apps/helixscreen`), quindi riavvia la stampante per applicarlo: l'interfaccia viene sostituita solo durante l'avvio di `lmd`.

Selezionando di nuovo Snapmaker, `/oem/apps/helixscreen` viene rimosso e la stampante viene riavviata; pertanto, passando di nuovo a HelixScreen, il download viene ripetuto.

## Configurazione manuale (avanzata) {#manual-setup-advanced}

Richiede l'[accesso SSH](ssh_access.md) alla stampante.

**Passaggio 1:** scarica HelixScreen (richiede una connessione Internet):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Passaggio 2:** modifica `extended/extended2.cfg` e imposta `gui`:

```ini
[components]
gui: helixscreen
```

**Passaggio 3:** riavvia.

## Come funziona {#how-it-works}

L'interfaccia originale è `/usr/bin/gui`, avviata e supervisionata da `/usr/bin/lmd` da un percorso compilato nel binario: non esiste uno script init o un launcher da reindirizzare. L'hook `/etc/hooks/lmd.d/30-helixscreen.sh` esegue quindi un bind mount del binario `helix-screen` sopra `/usr/bin/gui` prima dell'avvio di `lmd`, affinché `lmd` esegua e supervisioni HelixScreen come farebbe con l'interfaccia originale. Il binario originale non viene mai avviato, quindi non acquisisce mai il controllo DRM e il display passa correttamente alla nuova interfaccia.

Il bind mount viene applicato a ogni avvio di `lmd` e vive solo in memoria, quindi selezionando `snapmaker` (o riavviando senza l'impostazione) si ripristina il comportamento originale senza modifiche da annullare sul disco.

[Schermo remoto](remote_screen.md) continua a funzionare: HelixScreen esegue il rendering tramite DRM e non scrive mai nel framebuffer acquisito da `fb-http`, quindi gli viene richiesto di duplicare ogni fotogramma renderizzato in `/dev/fb0`.

## Impostazioni {#settings}

HelixScreen scrive impostazioni, temi e associazioni delle bobine in `printer_data/config/extended/helixscreen/`, così rimangono disponibili dopo un riavvio o un aggiornamento del firmware. Per impostazione predefinita le conserverebbe nella propria directory di installazione, sostituita ogni volta che viene scaricata una nuova versione.

La directory viene spostata da `extended-recover` e rimossa da `full-recover` insieme al resto della configurazione estesa: vedi [Persistenza dei dati](data_persistence.md).

## Rilevamento dei difetti con IA {#ai-defect-detection}

Il rilevamento dei difetti con IA integrato (`defect_detection.py` e il backend della fotocamera `lmd`) rimane attivo quando è selezionato `gui: helixscreen`. Poiché HelixScreen non espone il menu originale delle impostazioni IA, attiva o disattiva il rilevamento generale, il rilevamento spaghetti, i controlli del piano e il rilevamento degli accumuli sull'ugello in Firmware Config (**AI Defect Detection**) oppure tramite `/server/ai_detection/status` e `/server/ai_detection/config` (vedi [API e contratti U1 Extended](u1_apis.md)).

## Limitazioni note {#known-limitations}

- **La fotocamera non deve essere impostata su Disabled.** In quel caso `lmd` non viene avviato
  affatto, ed è questo processo ad avviare l'interfaccia; vale anche per l'interfaccia originale.
