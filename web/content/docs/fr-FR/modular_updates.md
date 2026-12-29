---
title: "Mises à jour modulaires séparées du firmware"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Mises à jour modulaires séparées du firmware {#split-modular-firmware-updates}

ForgeU1 sépare les mises à jour en trois couches. Après avoir flashé la base `.bin`, vous pouvez mettre à jour séparément les fonctionnalités étendues et les applications fournies depuis les [releases ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Couches {#layers}

| Couche | Artefact de release | Taille typique | Quand elle est mise à jour |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Changements de version du système Snapmaker d'origine, mises à jour du noyau ou des modules, flashage des MCU ou modifications des scripts de démarrage initial et de récupération |
| Couche étendue | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interface et backend Firmware Config, SpoolLink, Filament Manager, configurations OpenRFID, Fluidd/Mainsail, extraits nginx, hooks et fichiers Python Klipper/Moonraker corrigés |
| Applications autonomes | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB chacune | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Le manifeste met à jour uniquement les applications définies dans l’image de base installée. [Syncthing](syncthing.md) nécessite ForgeU1 Base `v1.1.0` ou une version ultérieure et MultiACE nécessite le profil `extended-multiace`.

Le démarrage principal, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` et les scripts de récupération restent toujours dans l'image de base SquashFS en lecture seule et ne peuvent pas être écrasés par une couche modulaire.

## Fonctionnement {#how-it-works}

1. Dans Firmware Config (**Vue d'ensemble** ou **Mises à jour et sauvegarde**), cliquez sur **Rechercher une mise à jour modulaire** (utilise `[components] fork_upgrade`, par défaut `auto`).
   - Si la release contient `U1_apps_manifest_<version>.json`, `extended-module` vérifie le préfixe de l'URL de son dépôt, sa taille en octets et son empreinte SHA256, valide le nom d'hôte HTTPS de chaque entrée par rapport à la définition du paquet de base et écrit des remplacements de données uniquement dans `/oem/modules/extended-pkg/<name>.override`.
   - Si la release contient `U1_layer_<profile>_<version>.tar.gz` correspondant à `/etc/BUILD_PROFILE` et une version plus récente, `extended-module` écrit `/run/modular-upgrade/pending-layer.json`.
2. Cliquez sur **Installer la couche étendue modulaire** pour télécharger, vérifier la taille et SHA256, extraire en sécurité dans `/oem/modules/extended/layer-<version>`, vérifier `manifest.json` (`profile` et `base_version`), mettre à jour de manière atomique les liens symboliques `active`/`previous` et redémarrer.
3. Au démarrage, `S49modular-layer` exécute `extended-module boot-activate` après `S49extended-config` et avant `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` et `S90lmd`.
   - Des montages bind en lecture seule remplacent `bind_dirs` et `bind_files`, sauf `etc/nginx/fluidd.d`, qui essaie d'abord un `overlayfs` inscriptible adossé à tmpfs (afin que `bespok3d-pkg` puisse placer les liens symboliques `web-location`) et revient à un montage bind en lecture seule si `overlayfs` est indisponible.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) essaient d'abord `overlayfs` inscriptible adossé à tmpfs, puis `overlayfs` en lecture seule, et reviennent à des montages bind par fichier en lecture seule si `overlayfs` est indisponible.
4. `S99modular-confirm` vérifie en arrière-plan (30 tentatives espacées de 3 s, soit environ 90 s) et exécute `extended-module confirm-boot` dès que Moonraker répond HTTP `200` ou `401` sur `http://127.0.0.1:7125/server/info`, que Firmware Config répond HTTP `200` sur `http://127.0.0.1:9091/api/enabled` (lorsque `[web] firmware_config` vaut `true` et que `/oem/printer_data/.fluidd` existe) et que Klipper (`klippy.py`) fonctionne. Il n'exige pas Klipper `ready` et ne vérifie ni `S50nginx` ni `S90lmd` ; si un autre service échoue alors que ces contrôles réussissent, utilisez manuellement **Restaurer la couche modulaire** ou `extended-module rollback`.

## Sécurité et récupération {#safety-and-recovery}

- **Verrouillage de la version de base :** les couches exigent une correspondance exacte de `/etc/BASE_VERSION`. Si vous flashez un nouveau `.bin` complet avec une version de base différente, `boot-activate` désactive la couche périmée et démarre proprement sur la base.
- **Protection contre les boucles de démarrage :** si deux démarrages consécutifs n'atteignent pas `confirm-boot`, `S49modular-layer` restaure automatiquement `active` vers `previous` (ou désactive la couche pour démarrer sur la base si aucun `previous` n'existe).
- **Restauration manuelle :** cliquez sur **Restaurer la couche modulaire** dans Firmware Config ou exécutez `extended-module rollback` par SSH.
- **Récupération USB :** `extended-recover.txt` efface `active`, `.boot-pending` et `/oem/modules/extended-pkg/*.override`. `full-recover.txt` supprime entièrement `/oem/modules`.
- **Sécurité des remplacements :** `extended-pkg` n'exécute jamais `source` sur les fichiers `.override` ; il n'analyse que `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 caractères hexadécimaux) et `PKG_STRIP_COMPONENTS` (`0` ou `1`).

## Compiler les artefacts modulaires localement {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Désactiver les mises à jour modulaires {#disabling-modular-updates}

Réglez **Intégrations → Mises à jour modulaires (couche et applications)** sur **Désactivé** (`[components] modular_updates: false` dans `extended2.cfg`).
