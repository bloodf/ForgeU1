---
title: "Canali di aggiornamento firmware"
---

# Canali di aggiornamento firmware {#firmware-upgrade-channels}

ForgeU1 si aggiorna direttamente dalle release GitHub [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) tramite Firmware Config e blocca i controlli OTA upstream di Snapmaker e `paxx12`.

## Aggiornamenti dalle release GitHub ForgeU1 {#forgeu1-github-releases-updates}

Ogni build di `bloodf/ForgeU1` (locale, pull request, continua e release) incorpora `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL`, omette `/etc/FIRMWARE_UPGRADE_URL` e rifiuta gli URL mirror upstream `paxx12` in fase di build (`01_store_version.sh`) e all'avvio (`10-firmware-imposter.sh`). Le stampanti esistenti aggiornate con il vecchio URL sorgente `bloodf/SnapmakerU1-Extended-Firmware` possono ancora scaricare i file di release verificati da `bloodf/ForgeU1`.

Configura il canale in **Integrazioni → Canale di aggiornamento firmware** in Firmware Config, memorizzato in `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (predefinito) — controlla `rolling` quando `/etc/FULLVERSION` contiene `-develop-` e `stable` sulle build di release.
- **stable** — interroga `https://api.github.com/repos/<owner>/<repo>/releases/latest` per l'ultima build che non sia una versione preliminare.
- **testing** — interroga `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` e sceglie la release non in bozza più recente diversa da `rolling`.
- **rolling** — interroga `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` per la build continua `develop`.
- **none** — disabilita la ricerca di aggiornamenti ForgeU1 e nasconde **Cerca aggiornamenti firmware**.

Questo programma di aggiornamento viene eseguito da Firmware Config (`fork-firmware-upgrade.py`) usando `/usr/local/bin/curl` (se installato) con `--proto =https --proto-redir =https` e non richiede Snapmaker Cloud né un riavvio quando si cambia canale:

1. **Cerca aggiornamenti firmware** legge `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` o `extended-multiace`) e `/etc/FULLVERSION`, individua il file `U1_<profile>_*_upgrade.bin` per il profilo corrente, verifica che l'URL di download corrisponda al prefisso `bloodf/ForgeU1` consentito (o al prefisso del repository GitHub configurato sul dispositivo), legge la dimensione in byte e il digest SHA256 dalla tabella `## Checksums` nelle note di rilascio, confronta la versione della release con `/etc/FULLVERSION` e scrive `/run/fork-upgrade/pending.json` (in una directory con permessi `0700`) quando è disponibile un aggiornamento.
2. **Installa aggiornamento firmware** appare quando `/run/fork-upgrade/pending.json` è presente, verifica che `pending.json` corrisponda a `/etc/BUILD_PROFILE` e al prefisso `releases/download/` del repository consentito su `github.com`, scarica il file `.bin` corrispondente solo tramite HTTPS, verifica la dimensione esatta in byte e il digest SHA256 rispetto ai metadati della release controllata (rimuovendo il file temporaneo e interrompendo in caso di discrepanza) ed esegue `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

Firmware Config e l’API di aggiornamento del touchscreen mostrano i paragrafi e gli elenchi puntati di `## Notice` prima delle modifiche della versione. Leggi questi avvisi prima di installare un’immagine di base o un livello modulare.

Nelle versioni che mantengono la vecchia azione **Installa aggiornamento firmware**, la stampante verifica l’URL di download salvato prima di eseguire `curl`. Accetta solo i file delle release disponibili tramite HTTPS nel repository GitHub indicato in `/etc/FIRMWARE_SOURCE_URL`. Se il file di configurazione manca, usa `bloodf/ForgeU1`.

Sia `firmware-upgrade-install` sia `fork-firmware-upgrade-install` impostano `block_while_printing: true` affinché Firmware Config rifiuti di avviare un aggiornamento durante una stampa attiva.

Vedi [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) per l'implementazione.

Per aggiornamenti più leggeri da ~8–15 MB senza reinstallare l'immagine `.bin` completa, vedi [Aggiornamenti firmware modulari separati](modular_updates.md).

## Firmware MCU {#mcu-firmware}

Il firmware originale aggiorna l'MCU principale e ogni MCU delle testine a ogni aggiornamento. Quando **Integrazioni → Salta aggiornamento MCU già aggiornati** è abilitato (`[components] skip_current_mcu_flash: true` in `extended/extended2.cfg`), `systemUpgrade.sh` legge prima la versione in esecuzione di ogni MCU e salta quelli che eseguono già la versione del file di aggiornamento. Questo velocizza gli aggiornamenti tra build della stessa base originale, continuando ad aggiornare gli MCU diversi o non leggibili.

Per impostazione predefinita (`skip_current_mcu_flash: false`), `systemUpgrade.sh` aggiorna tutti gli MCU come il firmware originale.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

L'aggiornamento viene eseguito dal firmware da cui si parte, quindi l'abilitazione dell'opzione ha effetto dal successivo aggiornamento firmware.

Vedi [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) per l'implementazione.

## Endpoint OTA dell'interfaccia touchscreen {#touchscreen-gui-ota-endpoint}

Il firmware originale chiede periodicamente a `https://id.snapmaker.com/api/device/firmware/latest` se è disponibile una nuova build mentre è connesso a Snapmaker Cloud.

ForgeU1 reindirizza i controlli di aggiornamento `unisrv` tramite `libfirmware-imposter.so` (`10-firmware-imposter.sh`) a `https://forgeu1.vercel.app/api/device/firmware/latest` (a meno che `[components] fork_upgrade` sia `none`), inviando solo parametri di build non personali: `channel`, `version`, `fullversion` (Base `/etc/FULLVERSION`), `build_version` e `build_profile`. `libfirmware-imposter.so` rimuove l'intestazione `Authorization` sia dalla richiesta `/latest` riscritta sia dalle richieste successive alla stessa origine (come `/api/device/firmware/upgrade_desc` e `/api/device/firmware/current`).

ForgeU1 omette `/etc/FIRMWARE_UPGRADE_URL`, nasconde il vecchio `components.upgrade` in Firmware Config e rifiuta gli URL mirror `paxx12` / `snapmakeru1-extended-firmware.pages.dev` sia in fase di build sia all'avvio.
