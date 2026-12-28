---
title: "Plugin e strumenti complementari"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugin e strumenti complementari {#companion-plugins-and-tools}

Questi plugin e strumenti hardware open source sono progettati per essere abbinati a **ForgeU1** e Snapmaker U1.

## Plugin OrcaSlicer {#orcaslicer-plugins}

| Progetto | Scopo | Integrazione con ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Plugin OrcaSlicer 2.5+ per configurare le stampe con mappatura testine, telecamere in diretta, profili filamento RFID, sincronizzazione Spoolman, gestione file e impostazioni firmware | Legge `GET /firmware-config/api/capabilities` e usa le [API Wave 7](u1_apis.md) (autenticazione `X-Api-Key`, Bearer, cookie o `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inventario Spoolman per OrcaSlicer con profili filamento sincronizzati automaticamente e slot stampante in tempo reale | Funziona insieme a [SpoolLink](spoolman.md) affinché i preset dello slicer corrispondano alle bobine caricate |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Calcola il prezzo di ogni piano di stampa usando costo del filamento Spoolman, energia, manodopera, commissioni, prezzi per lotto e preventivi | Legge i dati di costo del filamento dalla stessa istanza Spoolman usata da ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Crea sedi per magneti e NFC con pause di stampa automatiche per OrcaSlicer 2.5+ | Funziona con `PAUSE`/`RESUME` di Klipper e la pausa sicura per stampa per oggetto di ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Dispone i piani di stampa in base alla geometria reale delle parti, incastrando le forme concave | Strumento di disposizione nello slicer compatibile con i lavori di stampa ForgeU1 |

## Strumenti hardware e desktop complementari {#companion-hardware-and-desktop-tools}

| Progetto | Scopo | Integrazione con ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Bilancia filamento ESP32-S3 open source con NFC, inventario web locale, Spoolman opzionale e CAD stampabile | Monitora peso rimanente e tag delle bobine insieme a [OpenRFID](design/rfid.md#enabling-openrfid) e [Spoolman](spoolman.md) di ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Estensione Quick Look per macOS per file di stampa 3D / CAD (STL, 3MF multicolore, STEP, IGES, GLB, OBJ) e Markdown | Visualizza localmente in anteprima su macOS i piani U1 esportati e le guide del repository |

## Usare U1 Control con ForgeU1 {#using-u1-control-with-forgeu1}

1. Installa [U1 Control](https://github.com/bloodf/u1control) in OrcaSlicer 2.5+.
2. Indica l'indirizzo della stampante (`http://<printer-ip>`).
3. Se **Richiedi accesso** (`force_logins: true`) è abilitato in [Firmware Config](firmware_config.md), fornisci la chiave API Moonraker (`X-Api-Key`) o accedi affinché i controlli di autenticazione nginx riescano su `/firmware-config/`, `/screen/` e `/webcam*/`.
4. `u1control` chiama `GET /firmware-config/api/capabilities` per rilevare `brand: "ForgeU1"`, la versione del livello attivo, le telecamere, l'interfaccia dello schermo, la modalità di sola visualizzazione e gli endpoint disponibili.

Consulta [API e contratti ForgeU1](u1_apis.md) per il riferimento completo degli endpoint.
