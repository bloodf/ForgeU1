---
title: "Aggiornamenti firmware modulari separati"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Aggiornamenti firmware modulari separati {#split-modular-firmware-updates}

ForgeU1 suddivide gli aggiornamenti in tre livelli. Dopo aver installato la base `.bin`, puoi aggiornare funzionalità estese e app incluse separatamente dalle [release ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Livelli {#layers}

| Livello | Artefatto di release | Dimensione tipica | Quando si aggiorna |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Aggiornamenti del sistema operativo originale Snapmaker, aggiornamenti kernel/moduli, installazioni sugli MCU o modifiche agli script di avvio iniziale/ripristino |
| Livello esteso | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interfaccia/backend Firmware Config, SpoolLink, Filament Manager, configurazioni OpenRFID, Fluidd/Mainsail, frammenti nginx, hook e file Python Klipper/Moonraker modificati |
| App autonome | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB ciascuna | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Il manifesto aggiorna solo le app definite nell’immagine di base installata. [Syncthing](syncthing.md) richiede ForgeU1 Base `v1.1.0` o successiva e MultiACE richiede il profilo `extended-multiace`.

Avvio principale, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` e script di ripristino rimangono sempre nell'immagine Base SquashFS di sola lettura e non possono essere sovrascritti da un livello modulare.

## Come funziona {#how-it-works}

1. In Firmware Config (**Panoramica** o **Aggiornamenti e backup**), fai clic su **Cerca aggiornamenti modulari** (usa `[components] fork_upgrade`, predefinito `auto`).
   - Se la release include `U1_apps_manifest_<version>.json`, `extended-module` verifica il prefisso URL del repository, la dimensione in byte e il digest SHA256, convalida il nome host HTTPS di ogni elemento rispetto alla definizione del pacchetto base e scrive sostituzioni contenenti solo dati in `/oem/modules/extended-pkg/<name>.override`.
   - Se la release include `U1_layer_<profile>_<version>.tar.gz` corrispondente a `/etc/BUILD_PROFILE` e una versione più recente, `extended-module` scrive `/run/modular-upgrade/pending-layer.json`.
2. Fai clic su **Installa livello esteso modulare** per scaricare, verificare dimensione e SHA256, estrarre in sicurezza in `/oem/modules/extended/layer-<version>`, verificare `manifest.json` (`profile` e `base_version`), aggiornare atomicamente i collegamenti simbolici `active`/`previous` e riavviare.
3. All'avvio, `S49modular-layer` esegue `extended-module boot-activate` dopo `S49extended-config` e prima di `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` e `S90lmd`.
   - I bind mount di sola lettura sostituiscono `bind_dirs` e `bind_files`, eccetto `etc/nginx/fluidd.d`, che prova prima un `overlayfs` scrivibile su tmpfs (affinché `bespok3d-pkg` possa creare collegamenti simbolici `web-location`) e ripiega su un bind mount di sola lettura se `overlayfs` non è disponibile.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) provano prima `overlayfs` scrivibile su tmpfs, poi `overlayfs` di sola lettura e infine bind mount di sola lettura per singolo file se `overlayfs` non è disponibile.
4. `S99modular-confirm` esegue controlli in background (30 tentativi a distanza di 3 s, ~90 s in totale) ed esegue `extended-module confirm-boot` quando Moonraker risponde con HTTP `200` o `401` su `http://127.0.0.1:7125/server/info`, Firmware Config risponde con HTTP `200` su `http://127.0.0.1:9091/api/enabled` (quando `[web] firmware_config` è `true` e `/oem/printer_data/.fluidd` esiste) e Klipper (`klippy.py`) è in esecuzione. Non richiede che Klipper sia `ready` né controlla `S50nginx` o `S90lmd`; se un altro servizio non funziona mentre questi controlli riescono, usa manualmente **Ripristina livello modulare** o `extended-module rollback`.

## Sicurezza e ripristino {#safety-and-recovery}

- **Vincolo versione base:** i livelli richiedono una corrispondenza esatta su `/etc/BASE_VERSION`. Se installi un nuovo `.bin` completo con una versione base diversa, `boot-activate` disabilita il livello obsoleto e si avvia sulla Base pulita.
- **Protezione dal ciclo di avvio:** se due avvii consecutivi non raggiungono `confirm-boot`, `S49modular-layer` ripristina automaticamente `active` a `previous` (oppure disabilita il livello per avviare la Base quando `previous` non esiste).
- **Ripristino manuale:** fai clic su **Ripristina livello modulare** in Firmware Config oppure esegui `extended-module rollback` tramite SSH.
- **Ripristino USB:** `extended-recover.txt` cancella `active`, `.boot-pending` e `/oem/modules/extended-pkg/*.override`. `full-recover.txt` rimuove completamente `/oem/modules`.
- **Sicurezza delle sostituzioni:** `extended-pkg` non esegue mai `source` sui file `.override`; analizza solo `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 cifre esadecimali) e `PKG_STRIP_COMPONENTS` (`0` o `1`).

## Compilazione locale degli artefatti modulari {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Disabilitare gli aggiornamenti modulari {#disabling-modular-updates}

Imposta **Integrazioni → Aggiornamenti modulari (livello e app)** su **Disabilitato** (`[components] modular_updates: false` in `extended2.cfg`).
