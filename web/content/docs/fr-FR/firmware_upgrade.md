---
title: "Canaux de mise à niveau du firmware"
---

# Canaux de mise à niveau du firmware {#firmware-upgrade-channels}

ForgeU1 se met à jour directement depuis les releases GitHub de [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) via Firmware Config et bloque les vérifications OTA de Snapmaker upstream et de `paxx12`.

## Mises à jour des releases GitHub ForgeU1 {#forgeu1-github-releases-updates}

Chaque build de `bloodf/ForgeU1` (locale, pull request, continue et release) intègre `https://github.com/bloodf/ForgeU1` dans `/etc/FIRMWARE_SOURCE_URL`, omet `/etc/FIRMWARE_UPGRADE_URL` et refuse les URL de miroir upstream `paxx12` à la compilation (`01_store_version.sh`) et au démarrage (`10-firmware-imposter.sh`). Les imprimantes existantes flashées avec l'ancienne URL source `bloodf/SnapmakerU1-Extended-Firmware` peuvent encore télécharger les fichiers de release vérifiés depuis `bloodf/ForgeU1`.

Configurez le canal sous **Intégrations → Canal de mise à niveau du firmware** dans Firmware Config ; il est enregistré dans `extended/extended2.cfg` :

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (par défaut) — vérifie `rolling` lorsque `/etc/FULLVERSION` contient `-develop-`, et `stable` pour les builds de release.
- **stable** — interroge `https://api.github.com/repos/<owner>/<repo>/releases/latest` pour obtenir la dernière build qui n'est pas une préversion.
- **testing** — interroge `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` et sélectionne la release non brouillon la plus récente autre que `rolling`.
- **rolling** — interroge `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` pour obtenir la build continue `develop`.
- **none** — désactive les recherches de mise à jour ForgeU1 et masque **Rechercher une mise à niveau du firmware**.

Cet outil s'exécute depuis Firmware Config (`fork-firmware-upgrade.py`) avec `/usr/local/bin/curl` (s'il est installé) et `--proto =https --proto-redir =https`. Il ne nécessite ni Snapmaker Cloud ni redémarrage lors du changement de canal :

1. **Rechercher une mise à niveau du firmware** lit `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` ou `extended-multiace`) et `/etc/FULLVERSION`, trouve le fichier `U1_<profile>_*_upgrade.bin` correspondant au profil actuel, vérifie que l'URL de téléchargement correspond au préfixe `bloodf/ForgeU1` autorisé (ou au préfixe du dépôt GitHub configuré sur l'appareil), extrait sa taille en octets et son empreinte SHA256 du tableau `## Checksums` dans les notes de version, compare la version de la release à `/etc/FULLVERSION` et écrit `/run/fork-upgrade/pending.json` (dans un répertoire de mode `0700`) lorsqu'une mise à jour est disponible.
2. **Installer la mise à niveau du firmware** apparaît lorsque `/run/fork-upgrade/pending.json` est présent, vérifie que `pending.json` correspond à `/etc/BUILD_PROFILE` et au préfixe `releases/download/` du dépôt autorisé sur `github.com`, télécharge le fichier `.bin` correspondant uniquement par HTTPS, vérifie sa taille exacte en octets et son empreinte SHA256 par rapport aux métadonnées de release vérifiées (supprime le fichier temporaire et interrompt l'opération en cas de différence), puis exécute `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

Firmware Config et l’API de mise à jour de l’écran tactile affichent les paragraphes et les listes à puces de `## Notice` avant les changements de la version. Lisez ces avertissements avant d’installer une image de base ou une couche modulaire.

Dans les versions qui conservent l’ancienne action **Installer la mise à niveau du firmware**, l’imprimante vérifie l’URL de téléchargement enregistrée avant de lancer `curl`. Elle accepte uniquement les fichiers de version accessibles par HTTPS dans le dépôt GitHub indiqué dans `/etc/FIRMWARE_SOURCE_URL`. Si ce fichier est absent, elle utilise `bloodf/ForgeU1`.

`firmware-upgrade-install` et `fork-firmware-upgrade-install` définissent tous deux `block_while_printing: true` afin que Firmware Config refuse de lancer une mise à niveau pendant une impression active.

Voir [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) pour l'implémentation.

Pour des mises à jour plus légères de ~8–15 MB sans reflasher l'image `.bin` complète, voir [Mises à jour modulaires séparées du firmware](modular_updates.md).

## Firmware des MCU {#mcu-firmware}

Le firmware d'origine flashe le MCU principal et chaque MCU de tête à chaque mise à niveau. Lorsque **Intégrations → Ignorer le flashage des MCU à jour** est activé (`[components] skip_current_mcu_flash: true` dans `extended/extended2.cfg`), `systemUpgrade.sh` lit d'abord la version exécutée par chaque MCU et ignore ceux qui exécutent déjà la version du fichier de mise à niveau. Cela accélère les mises à niveau entre des builds de même base d'origine tout en flashant les MCU différents ou illisibles.

Par défaut (`skip_current_mcu_flash: false`), `systemUpgrade.sh` flashe tous les MCU comme le firmware d'origine.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

La mise à niveau est effectuée par le firmware actuel ; l'activation de l'option prend donc effet à partir de la prochaine mise à niveau du firmware.

Voir [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) pour l'implémentation.

## Point d'accès OTA de l'interface tactile {#touchscreen-gui-ota-endpoint}

Le firmware d'origine demande périodiquement à `https://id.snapmaker.com/api/device/firmware/latest` si une nouvelle build est disponible pendant la connexion à Snapmaker Cloud.

ForgeU1 redirige les vérifications de mise à jour `unisrv` via `libfirmware-imposter.so` (`10-firmware-imposter.sh`) vers `https://forgeu1.vercel.app/api/device/firmware/latest` (sauf si `[components] fork_upgrade` vaut `none`), en envoyant uniquement des paramètres de build non personnels : `channel`, `version`, `fullversion` (base `/etc/FULLVERSION`), `build_version` et `build_profile`. `libfirmware-imposter.so` supprime l'en-tête `Authorization` de la requête `/latest` réécrite et des requêtes suivantes vers la même origine (comme `/api/device/firmware/upgrade_desc` et `/api/device/firmware/current`).

ForgeU1 omet `/etc/FIRMWARE_UPGRADE_URL`, masque l'ancien `components.upgrade` dans Firmware Config et rejette les URL de miroir `paxx12` / `snapmakeru1-extended-firmware.pages.dev` à la compilation comme au démarrage.
