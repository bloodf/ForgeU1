---
title: "Plugins Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins Bespok3d {#bespok3d-plugins}

ForgeU1 comprend `bespok3d-pkg`, un gestionnaire de paquets GPL-3.0 développé en salle blanche, qui permet de parcourir et d'installer des plugins communautaires `.b3` compatibles depuis le catalogue [Bespok3d](https://github.com/Bespok3d) sans quitter Firmware Config.

Le format `.b3` et son index sont maintenus par les contributeurs Bespok3d sous `AGPL-3.0-or-later`. Aucun code source Bespok3d ni archive `.b3` n'est inclus dans ForgeU1 ; les paquets sont téléchargés à la demande par HTTPS depuis l'imprimante.

## Fonctionnement sur ForgeU1 {#how-it-works-on-forgeu1}

Ouvrez **Mises à jour et plugins** dans [Firmware Config](firmware_config.md) et sélectionnez la section **Bespok3d** :

1. Cliquez sur **Actualiser le catalogue** pour récupérer `index.json` depuis `Bespok3d/main-index`.
2. Parcourez les entrées marquées **Compatible**, comme `panda-pwr`, `u1-audio` ou `layer-intervalometer`.
3. Installez, mettez à jour, contrôlez les services (`start`, `stop`, `restart`) ou désinstallez directement depuis l'interface web.

ForgeU1 laisse le `S90lmd` d'origine intact et exécute les services de plugins en arrière-plan sous `S99bespok3d-plugins` avec une limite mémoire cgroup de `96M` et une supervision facultative `fake-service`.

## Protection contre les conflits et vérification {#conflict-guards-and-verification}

Avant d'installer une archive `.b3`, `bespok3d-pkg` :

- Refuse les plugins déjà intégrés à ForgeU1 (dont `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` et `rfid-*`).
- Refuse les diffs `install.instrument`, les placements `kernel-module` et les collisions avec des chemins non détenus.
- Rejette les URL non HTTPS, les archives trop volumineuses (`> 48 MB`), les chemins absolus, les traversées `..`, les liens symboliques ZIP et les fichiers non listés dans `manifest.json["files"]` (sauf `manifest.json` et `manifest.json.sig`).
- Contrôle l'empreinte `fingerprint` de détection des changements du catalogue (si présente) et vérifie chaque entrée `sha256` listée dans `manifest.json["files"]`. Les signatures GPG détachées (`manifest.json.sig`) ne sont pas encore vérifiées.

Chaque fichier installé et descripteur de service est enregistré dans `/oem/bespok3d/installed/<name>.json` afin que la désinstallation supprime proprement tous les liens symboliques et descripteurs placés.

## Exigence d'une couche modulaire active et contrôles nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Overlays rootfs inscriptibles :** les placements visant `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) ou `/home/lava/moonraker/moonraker/components` (`moonraker-component`) nécessitent une [couche étendue modulaire](modular_updates.md) active afin que `extended-module boot-activate` monte ces répertoires avec un `overlayfs` inscriptible adossé à tmpfs. Lors d'un démarrage sur la base SquashFS sans couche modulaire active, ces répertoires restent en lecture seule et `bespok3d-pkg` refuse l'installation lors de sa vérification préalable d'écriture.
- **Validation nginx :** `bespok3d-pkg` valide la configuration nginx avec `nginx -t` lors de l'installation et de la mise à jour (avec restauration en cas d'erreur), ainsi que pendant `S49zbespok3d-relink` au démarrage (création de `/var/log/nginx` et `/var/cache/nginx` si absents et dissociation des extraits `bespok3d-*` si la validation échoue afin que `S50nginx` puisse démarrer). Il ne recharge pas automatiquement un `nginx` en cours d'exécution après installation ou désinstallation ; rechargez `S50nginx` ou redémarrez pour activer les routes ajoutées ou supprimées.

## Configuration {#configuration}

Activez ou désactivez la prise en charge des plugins Bespok3d sous **Paramètres → Intégrations → Plugins Bespok3d (.b3)** ou dans `extended2.cfg` :

```ini
[components]
bespok3d_plugins: true
```

Commandes CLI sur l'imprimante :

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
