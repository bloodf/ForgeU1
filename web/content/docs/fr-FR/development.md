---
title: "Compiler depuis les sources"
---

# Compiler depuis les sources {#building-from-source}

## Comprendre les overlays {#understanding-overlays}

ForgeU1 modifie le firmware Snapmaker d’origine au moyen d’overlays. Chaque overlay peut effectuer une ou plusieurs de ces tâches.

- Ajouter des correctifs pour modifier les fichiers du firmware existants
- Copier des fichiers supplémentaires dans le système de fichiers racine du firmware
- Exécuter des scripts de compilation pour installer des composants
- Activer des fonctions sans modifier les sources du firmware de base

Chaque overlay est autonome et numéroté pour définir son ordre d’application. Cette approche modulaire permet de :
- Activer ou désactiver des fonctions en incluant ou excluant des overlays
- Ajouter des modifications personnalisées sans conflit

Pour les composants tiers externes, voir [Intégrations tierces](design/third_party.md).

Pour les détails de l’API RFID externe et des correspondances, voir [Prise en charge RFID externe](design/filament_detect.md).

Pour les fonctions dépendantes de la carte mère, voir [Versions de l’imprimante](design/printer_versions.md).

## Prérequis {#prerequisites}

- Git avec prise en charge des sous-modules
- Docker avec son démon actif

Le script `./dev.sh` compile et exécute un conteneur Debian Trixie avec les outils de compilation natifs et les compilateurs croisés ARM64 utilisés pour compiler le firmware. Il n’exécute pas un système Debian ARM64.

Sous Windows, utilisez WSL2 avec l’intégration Docker Desktop et conservez le dépôt dans le système de fichiers Linux WSL, par exemple `~/src`. Le lanceur `./dev.sh` vérifie le type de système de fichiers du dépôt et s’arrête avant de lancer Docker lorsque WSL utilise un système de fichiers monté depuis Windows (`drvfs` ou `9p`). Déplacez le dépôt dans le système de fichiers Linux WSL et relancez la commande. Git extrait les fichiers texte avec des fins de ligne LF, y compris les scripts sans extension. Avant de créer l’image squashfs, le système de compilation s’arrête si un script préparé possède un shebang CRLF ou si l’analyse du système de fichiers ne peut pas se terminer.

## Dépôt des sources {#source-repository}

Compilez depuis le [dépôt ForgeU1](https://github.com/bloodf/ForgeU1). Le site Next.js pour Vercel utilise `web/` et est déployé sur [forgeu1.vercel.app](https://forgeu1.vercel.app). Les paquets **Help & Docs** hors ligne de l’imprimante proviennent de `docs/` via `scripts/build_docs_bundle.py`.

### Utiliser le miroir Codeberg {#using-codeberg-mirror}

Pour récupérer les dépendances tierces de caméra et d’écran `paxx12` depuis [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configurez Git pour réécrire le préfixe d’URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Ce réglage global affecte tous les dépôts qui utilisent le préfixe indiqué.

## Démarrage rapide {#quick-start}

Compilez les outils et téléchargez le firmware :

```bash
./dev.sh make tools
./dev.sh make firmware
```

La compilation vérifie les téléchargements par rapport aux valeurs SHA256 fixées. Elle ne remplace un téléchargement en cache qu’après vérification du fichier de remplacement.

Compilez le profil ForgeU1 `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Les workflows de publication définissent `FIRMWARE_SOURCE_URL` sur l’URL du dépôt dans lequel ils s’exécutent et l’image l’enregistre dans `/etc/FIRMWARE_SOURCE_URL`. Les autres compilations ne possèdent pas ce fichier.

Ouvrez un shell dans l’environnement de développement :

```bash
./dev.sh bash
```

## Tests {#tests}

Exécutez les tests de téléchargement et de cache sans télécharger le firmware d’origine :

```bash
./dev.sh make test-downloads
```

Exécutez la suite complète :

```bash
./dev.sh make test
```

La cible complète exécute les tests de régression du téléchargement, du cache et des protections de compilation, compile les outils du firmware et vérifie que l’image d’origine fixée reste identique octet par octet après extraction et reconditionnement. Elle télécharge l’image d’origine si elle n’est pas déjà en cache. Les tests de protection couvrent le rejet du système de fichiers WSL et la détection des shebangs CRLF dans les fichiers préparés.

La CI des pull requests exécute cette suite avant de compiler les profils rolling actuels. Une nouvelle exécution pour la même pull request annule celle qu’elle remplace ; les pull requests distinctes s’exécutent indépendamment.

## Mods {#mods}

L’argument `PROFILE` est analysé comme `<firmware>[-<mod>]*` : un nom de firmware obligatoire suivi de zéro ou plusieurs noms de mods facultatifs, chacun relié par un `-`. Le nom du firmware sélectionne les overlays de `overlays/firmware-<firmware>/` et chaque nom de mod ajoute ceux de `overlays/mods/<mod>/`. Les mods peuvent être librement combinés, par exemple `extended-devel`, `extended-qemu` ou `extended-devel-qemu`.

Exécutez `make mods` pour afficher les firmwares et mods actuellement disponibles.

Voir [Mods](mods.md) pour les conventions de nommage et les règles de contribution de votre propre mod.

## Overlays {#overlays}

Les overlays sont organisés en catégories selon leur portée et les mods de compilation. Chaque overlay est numéroté pour indiquer son ordre d’application dans sa catégorie.

### Catégories d’overlays {#overlay-categories}

- **common/** - Modifications principales appliquées à toutes les compilations de firmware
- **firmware-\<name\>/** - Modifications propres à un firmware, par exemple `firmware-extended/`
- **mods/\<name\>/** - Overlays facultatifs et combinables activés en ajoutant `-<name>` à `PROFILE`, par exemple `mods/devel/`

## Options de compilation {#build-options}

- `extended-devel` - Ajoute les overlays du mod `devel` depuis `overlays/mods/devel/`
  - par exemple `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - Ajoute les overlays du mod `qemu` depuis `overlays/mods/qemu/` (branchement à chaud eth0 et correspondance hwdb virtio-touch pour l’environnement de développement QEMU)
  - par exemple `./dev.sh make build PROFILE=extended-qemu`
  - Les profils QEMU utilisent gzip pour SquashFS, car le noyau d’émulation fixé ne peut pas monter les images Zstandard. Les profils d’imprimante utilisent toujours Zstandard.
  - QEMU conserve l’heure de la machine hôte grâce à son horloge virtuelle pour que le navigateur accepte les nouvelles sessions.
- `extended-afc` - **Expérimental ; inclus dans les versions ForgeU1.** Ajoute les overlays du mod `afc` depuis `overlays/mods/afc/` et intègre [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) complet pour le matériel AFC physique (hubs, tampons, contrôle des voies) sur bus CAN. Voir [Mod AFC expérimental](#experimental-afc-mod) ci-dessous.
  - par exemple `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Expérimental ; inclus dans les versions ForgeU1.** Ajoute le mod `multiace` maintenu depuis `overlays/mods/multiace/` pour prendre en charge Anycubic ACE. Ce profil est distinct de `extended-afc`.
  - par exemple `./dev.sh make build PROFILE=extended-multiace`

### Fonctions du mod de développement {#devel-mod-features}

Le micrologiciel compilé avec le mod `devel` fournit des outils de développement supplémentaires :

**Gestionnaire de paquets Entware**

> Entware est considéré comme un composant très peu fiable
> et peut être retiré à tout moment sans préavis.

Le mod de développement prend en charge Entware pour installer des paquets supplémentaires. Après avoir démarré le micrologiciel de développement, initialisez Entware :

```bash
entware-ctrl init
```

Cette commande configure l’environnement Entware dans `/userdata/extended/entware` et installe les paquets d’amorçage.

Autres commandes entware-ctrl :

- `entware-ctrl start` - Activer Entware (monter /opt)
- `entware-ctrl stop` - Désactiver Entware (démonter /opt)
- `entware-ctrl nuke` - Supprimer complètement l’installation d’Entware

Après l’initialisation, utilisez `opkg` pour installer des paquets depuis le dépôt Entware.

### Mod AFC expérimental {#experimental-afc-mod}

> **Expérimental** : le mod `afc` n’est pas maintenu par ForgeU1 (voir
> [Mods](mods.md#rules)) et peut cesser de fonctionner ou être retiré à tout moment sans
> préavis. Il est fourni dans les versions ForgeU1 comme profil facultatif et reste
> désactivé dans Firmware Config jusqu’à son activation explicite.

Contrairement à [AFC-Lite Stub](afc-lite.md), couche de compatibilité limitée au signalement d’état et incluse dans la compilation `extended` habituelle, le mod `afc` ajoute le **véritable** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) pour les personnes disposant de matériel AFC (hubs, tampons, commande des voies) connecté par bus CAN. Il :

- Clone `AFC-Klipper-Add-On` depuis le dépôt amont à la compilation dans
  `/home/lava/AFC-Klipper-Add-On`.
- Ajoute des règles udev activant la puce du bus CAN intégré à 1 Mbps afin que les
  MCU AFC externes soient accessibles — voir [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) pour le câblage et le flashage des MCU.
- Corrige l’analyseur de métadonnées G-code de Moonraker et la gestion des extrudeurs de Klipper
  pour les rendre compatibles avec les extrudeurs virtuels des voies AFC.
- Ajoute une option **Enable AFC-Klipper-Add-On Plugin** sous
  **Integrations** dans Firmware Config de Fluidd/Mainsail, qui exécute le programme d’installation d’AFC-Klipper-Add-On pour l’intégrer à Klipper. Elle est désactivée par défaut, même dans les compilations `extended-afc`. AFC Lite et le module complet sont mutuellement exclusifs : activer le module complet supprime la configuration d’AFC Lite, et activer AFC Lite pendant que le module complet est actif est refusé — désactivez d’abord le module complet.

### Structure des répertoires {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Structure des overlays {#overlay-structure}

Chaque répertoire d’overlay peut contenir :

- `patches/` - Correctifs appliqués au micrologiciel extrait
- `root/` - Fichiers copiés dans le système de fichiers racine du micrologiciel
- `scripts/` - Scripts exécutés pendant la compilation du micrologiciel
- `pre-scripts/` - Scripts exécutés avant le processus principal de compilation

### Ordre d’application {#application-order}

Les overlays sont appliqués dans l’ordre suivant :

1. Tous les overlays de `common/` (par ordre numérique)
1. Overlays propres au micrologiciel de `firmware-${firmware}/` (par ordre numérique)
1. Overlays propres aux mods de `mods/${mod}/` (par ordre numérique), pour chaque `-${mod}` dans `PROFILE`, dans l’ordre indiqué

### Intégrer les correctifs Klipper amont {#integrating-upstream-klipper-patches}

L’overlay `11-patch-klipper` dans `firmware-extended/` rétroporte des commits Klipper amont. Pour ajouter des correctifs :

1. **Téléchargez le commit sous forme de correctif depuis GitHub :**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub fournit tout commit sous forme de correctif en ajoutant `.patch` à son URL.

2. **Nommez-le avec un préfixe d’ordre et le hash du commit :**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Placez-le dans le chemin cible de l’overlay :**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   Le répertoire `patches/` correspond à la racine du micrologiciel ; `patches/home/lava/klipper/` applique donc les correctifs à `/home/lava/klipper/`, où Klipper est installé.

4. **Modifiez le correctif pour retirer les blocs inutiles :**
   Les commits amont contiennent souvent des modifications de `docs/` et de configuration qui ne s’appliquent pas ici. Retirez ces blocs et ne gardez que les modifications de code Python dans `klippy/`.

5. **Documentez-le dans le README de l’overlay :**
   Ajoutez dans `11-patch-klipper/README.md` les liens vers les commits amont.

## Structure du projet {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Configuration {#configuration}

Modifiez `vars.mk` pour configurer le micrologiciel de base et le noyau.

## Extraire le micrologiciel {#extract-firmware}

Pour extraire et examiner le micrologiciel de base :

```bash
./dev.sh make extract
```

Résultat : `tmp/extracted-<version>/` (le `FIRMWARE_VERSION` de `vars.mk`)

## Mettre à jour le micrologiciel {#upgrade-firmware}

Pour compiler et déployer le micrologiciel directement sur une imprimante connectée :

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Exemple :

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Par défaut, le script utilise `snapmaker` comme mot de passe SSH. Pour utiliser un autre mot de passe :

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Processus de publication {#release-process}

Le projet utilise GitHub Actions et le versionnement sémantique (`vMAJOR.MINOR.PATCH`) pour les versions :

1. Ajoutez une section pour la version dans [CHANGELOG.md](../CHANGELOG.md) (ou laissez `scripts/generate_changelog.py` classer les commits depuis la précédente balise SemVer)
2. Poussez une balise de version telle que `v1.0.0` sur `main` (ou lancez `.github/workflows/release.yaml` manuellement)
3. Les profils ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), les couches modulaires et le manifeste des applications sont compilés
4. Les notes de version classées et les sommes de contrôle sont générées et publiées sur GitHub Releases

## Outils {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Outil de paquets de micrologiciels Android
- `img_maker` - Créer des images Rockchip
- `img_unpack` - Décompresser des images Rockchip
- `mkkrnlimg` - Créer des images de noyau

### upfile {#upfile}

Utilitaire d’extraction des fichiers de mise à jour Snapmaker.
