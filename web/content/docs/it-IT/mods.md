---
title: "Mod"
---

# Mod {#mods}

`overlays/mods/<name>/` è uno spazio per overlay personali e sperimentali che non fanno parte della compilazione mantenuta `firmware-extended`. Consente a chi mantiene un fork o un insieme di funzioni personali di raccogliere il lavoro in un'unica directory di overlay combinabile, senza mantenere un intero fork separato.

## Nomenclatura {#naming}

Per le mod personali, assegna alla directory il tuo nome utente GitHub, non il nome della funzione aggiunta:

```text
overlays/mods/<username>/
```

Questo evita collisioni tra i nomi delle mod personali e ne chiarisce la proprietà. Le mod mantenute dal progetto possono usare il nome di una funzione quando il progetto pubblica un profilo specifico. Attualmente includono `devel`, `qemu`, `afc` e `multiace`.

## Aggiungere una mod {#adding-a-mod}

1. Crea `overlays/mods/<username>/` con i tuoi overlay numerati
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`), seguendo la stessa struttura delle altre categorie di overlay: vedi [Struttura degli overlay](development.md#overlay-structure).
2. Compila il tuo firmware con la mod:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Le mod sono combinabili e vengono applicate nell'ordine indicato, quindi possono essere concatenate
   tra loro e con le mod mantenute, per esempio `extended-<username>-devel`.

### Organizzazione delle directory {#directory-layout}

Una mod è una directory di overlay numerati sotto il tuo nome utente, come qualsiasi altra categoria di overlay. Per esempio, una mod chiamata `alice` che aggiunge un MOTD personalizzato e disabilita un servizio originale potrebbe essere così:

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Ogni directory numerata (`01-custom-motd/`) viene applicata in questo ordine: prima `pre-scripts/`, poi `patches/`, quindi viene copiato `root/` e infine viene eseguito `scripts/`. In presenza di più directory numerate nella stessa mod, l'intera sequenza si ripete in ordine numerico.

### Patch {#patches}

I file in `patches/` sono diff unificati (formato `diff -u` / `git diff`), applicati con `patch -p1` dalla radice del firmware. Il percorso in `patches/` rispecchia quello nel firmware, quindi `patches/etc/init.d/S50motd.patch` applica una patch a `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Generane una rispetto al file originale (per esempio da `./dev.sh make extract`, vedi [Estrarre il firmware](development.md#extract-firmware)), quindi riducila alle sole sezioni necessarie.

### File radice {#root-files}

I file in `root/` vengono copiati così come sono nel filesystem radice del firmware, mantenendo percorso e permessi; per esempio `root/etc/motd` diventa `$ROOTFS_DIR/etc/motd`. Usalo per i nuovi file; usa `patches/` per modificare i file già presenti nel firmware originale. Assicurati che ogni script init o binario sia già `chmod 755` nell'albero `root/` della mod (e incluso nel commit con tali permessi) prima della copia: la copia non corregge i permessi.

### Script {#scripts}

I file in `scripts/` (e `pre-scripts/`, eseguiti prima dell'applicazione di `patches/` e `root/`) sono script shell eseguibili eseguiti nell'ambiente `create_firmware.sh`, che esporta `$ROOTFS_DIR`:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

Usa `scripts/` per ciò che una semplice copia di file o patch non può esprimere, per esempio valori noti solo durante la compilazione, download e compilazione di una dipendenza nel rootfs o installazione di un pacchetto; non per inserire un file statico, che appartiene invece a `root/`.

## Regole {#rules}

- Le mod personali non sono mantenute da questo progetto. Mantenerle funzionanti
  con il firmware più recente è responsabilità dell'autore della mod.
- Non è garantito che le mod funzionino insieme. Se la combinazione di due mod causa
  problemi, spetta agli autori delle mod risolverli, non a questo repository.
- Le mod sono escluse dai rilasci stabili per impostazione predefinita. I profili mantenuti
  `afc` e `multiace` sono distribuiti nei rilasci stabili e nelle compilazioni rolling come immagini firmware sperimentali separate.
- Una mod sufficientemente matura può essere promossa in
  `overlays/firmware-extended/` tramite una normale PR.
