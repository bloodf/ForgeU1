---
title: "Plugin Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugin Bespok3d {#bespok3d-plugins}

ForgeU1 include `bespok3d-pkg`, un gestore pacchetti GPL-3.0 sviluppato con metodo clean-room che consente di esplorare e installare plugin `.b3` compatibili della comunità dal catalogo [Bespok3d](https://github.com/Bespok3d) senza uscire da Firmware Config.

Il formato `.b3` e l'indice sono mantenuti dai contributori Bespok3d sotto `AGPL-3.0-or-later`. Nessun codice sorgente Bespok3d o archivio `.b3` è incluso in ForgeU1; i pacchetti vengono scaricati su richiesta dalla stampante tramite HTTPS.

## Come funziona su ForgeU1 {#how-it-works-on-forgeu1}

Apri **Aggiornamenti e plugin** in [Firmware Config](firmware_config.md) e seleziona la sezione **Bespok3d**:

1. Fai clic su **Aggiorna catalogo** per ottenere `index.json` da `Bespok3d/main-index`.
2. Sfoglia gli elementi contrassegnati come **Compatibile**, come `panda-pwr`, `u1-audio` o `layer-intervalometer`.
3. Installa, aggiorna, controlla i servizi (`start`, `stop`, `restart`) o disinstalla direttamente dall'interfaccia web.

ForgeU1 lascia intatto l'`S90lmd` originale ed esegue i servizi dei plugin in background sotto `S99bespok3d-plugins` con un limite di memoria cgroup `96M` e supervisione opzionale `fake-service`.

## Controlli dei conflitti e verifica {#conflict-guards-and-verification}

Prima di installare un archivio `.b3`, `bespok3d-pkg`:

- Rifiuta i plugin già integrati in ForgeU1 (inclusi `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` e `rfid-*`).
- Rifiuta diff `install.instrument`, installazioni `kernel-module` e collisioni di file con percorsi non gestiti.
- Rifiuta URL non HTTPS, archivi troppo grandi (`> 48 MB`), percorsi assoluti, attraversamenti `..`, collegamenti simbolici ZIP e file non elencati in `manifest.json["files"]` (eccetto `manifest.json` e `manifest.json.sig`).
- Controlla il digest `fingerprint` del catalogo per il rilevamento delle modifiche (se presente) e verifica ogni voce `sha256` elencata in `manifest.json["files"]`. Le firme GPG separate (`manifest.json.sig`) non sono ancora verificate.

Ogni file installato e descrittore di servizio viene registrato in `/oem/bespok3d/installed/<name>.json` affinché la disinstallazione rimuova correttamente tutti i collegamenti simbolici e i descrittori inseriti.

## Requisito del livello modulare attivo e controlli nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Overlay rootfs scrivibili:** le installazioni destinate a `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) o `/home/lava/moonraker/moonraker/components` (`moonraker-component`) richiedono un [livello esteso modulare](modular_updates.md) attivo affinché `extended-module boot-activate` monti tali directory con un `overlayfs` scrivibile su tmpfs. Su un avvio SquashFS base senza livello modulare attivo, tali directory restano di sola lettura e `bespok3d-pkg` rifiuta l'installazione durante il controllo preliminare di scrivibilità.
- **Convalida nginx:** `bespok3d-pkg` convalida la configurazione nginx con `nginx -t` durante installazione e aggiornamento (ripristinando in caso di errore) e durante `S49zbespok3d-relink` all'avvio (creando `/var/log/nginx` e `/var/cache/nginx` se mancanti e scollegando i frammenti `bespok3d-*` se la convalida fallisce, affinché `S50nginx` possa avviarsi). Non ricarica automaticamente un `nginx` in esecuzione dopo installazione o disinstallazione; ricarica `S50nginx` o riavvia per attivare le route aggiunte o rimosse.

## Configurazione {#configuration}

Abilita o disabilita il supporto plugin Bespok3d in **Impostazioni → Integrazioni → Plugin Bespok3d (.b3)** o in `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

Comandi CLI sulla stampante:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
