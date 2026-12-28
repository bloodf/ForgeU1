---
title: "Implementazione stub AFC-Lite"
---

# Implementazione stub AFC-Lite {#afc-lite-stub-implementation}

**SPERIMENTALE**: questa funzione è sperimentale e può essere rimossa in qualsiasi momento senza preavviso.

## Panoramica {#overview}

Livello di compatibilità leggero che simula [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) per abilitare i pannelli AFC in Fluidd/Mainsail. È solo uno stub per la segnalazione dello stato e non implementa il controllo effettivo dell'hardware AFC.

## Scopo {#why-this-exists}

Fornire la possibilità di gestire gli estrusori U1 tramite l'interfaccia `Fluidd/Mainsail`.

## Funzioni disponibili {#what-it-provides}

**Integrazione dello stato:**

- Endpoint di stato compatibili con AFC per l'interfaccia Fluidd/Mainsail
- Mappa i 4 estrusori U1 sulle corsie AFC (E0-E3)
- Mostra le informazioni sul filamento da `print_task_config`
- Finestra di avvio stampa Fluidd con selezione della corsia per utensile (Moonraker riporta
  i metadati `filament_weights` e `filament_colors`; ripeti la scansione dei metadati dei file caricati prima dell'aggiornamento)

**Macro:**

- `CHANGE_TOOL` - wrapper di `AUTO_FEEDING`
- `LANE_UNLOAD` - wrapper di `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - wrapper di `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - wrapper di `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - wrapper di `SET_PRINT_EXTRUDER_MAP`

## Limitazioni {#limitations}

**Non supportato:**

- Integrazione Spoolman (prevista per una release futura)
- Tracciamento del filamento e database
- Configurazione della corsia di esaurimento
- Mappatura di un singolo estrusore su più utensili logici
- Hardware AFC (hub, buffer, dispositivi fisici)

**Vincoli tecnici:**

- Nessuna impostazione di configurazione AFC.cfg si applica ad AFC-Lite
- La modifica tramite AFC del filamento caricato via RFID (colore, materiale ecc.) non è supportata e causa un errore
- La modifica del peso non è supportata, il peso è bloccato a 1000 g
- La modifica della corsia di esaurimento non è supportata
- Tutte le operazioni sul filamento usano `AUTO_FEEDING` nativo di U1
- Solo segnalazione dello stato, nessun controllo AFC effettivo

## Abilitazione e disabilitazione {#enablingdisabling}

> **AFC Lite e AFC-Klipper-Add-On completo non possono essere abilitati
> contemporaneamente.** L'abilitazione dell'add-on completo disattiva prima AFC Lite;
> l'abilitazione di AFC Lite mentre l'add-on completo è attivo viene rifiutata:
> disabilita prima l'add-on completo.

Abilita tramite le impostazioni Fluidd/Mainsail sotto **Integrations > AFC Lite via Fluidd/Mainsail**, oppure manualmente:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Per disabilitare:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Esempi {#examples}

**Sincronizzazione Snapmaker Orca:**

![Sincronizzazione AFC Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Rimappatura degli utensili:**

![Rimappatura utensili AFC](images/afc_tools.gif)

## Vedi anche {#see-also}

- [Integrazione Spoolman](spoolman.md) — ricerca automatica delle bobine, associazione dell'UID della scheda e tracciamento della bobina attiva tramite il componente SpoolLink
