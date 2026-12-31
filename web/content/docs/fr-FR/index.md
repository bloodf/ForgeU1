---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Dernière release](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Préversion](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) est un firmware personnalisé modulaire open source pour l'imprimante 3D Snapmaker U1 à 4 têtes, basé sur `2.2.0.262` d'origine. La documentation est disponible sur [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 est un fork de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware), sous licence `GPL-3.0-or-later`. ForgeU1 est indépendant et n'est pas affilié à Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Avertissement** : si l'installation d'un firmware personnalisé n'annule pas automatiquement la garantie du produit, aucun dommage causé par son installation ou son utilisation, ou qui leur est attribuable, n'est couvert par la garantie. Utilisation à vos risques. Consultez les [conditions d'utilisation Snapmaker](https://www.snapmaker.com/terms-of-use) pour plus de détails.
>
> Le firmware personnalisé est destiné aux utilisateurs disposant des connaissances techniques appropriées. Assurez-vous d'en comprendre les conséquences avant de continuer.

## Premiers pas {#getting-started}

### Installation {#installation}

Téléchargez le firmware depuis les [releases ForgeU1](https://github.com/bloodf/ForgeU1/releases). Lisez les [notes de version](https://github.com/bloodf/ForgeU1/releases/latest) et suivez le [guide d'installation](install.md).

Ouvrez **Help & Docs** dans [Firmware Config](firmware_config.md) pour lire les guides anglais hors ligne. Le site web, Firmware Config et Filament Manager prennent en charge 15 langues.

### Plugins compagnons {#companion-plugins}

Associez ForgeU1 à [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) et [PeekForge](https://github.com/bloodf/peekforge). Consultez [Plugins et outils compagnons](plugins.md).

### Compilation depuis les sources {#building-from-source}

Consultez le [guide de compilation](development.md) pour les instructions Docker. Le site de documentation Next.js pour Vercel utilise `web/`.

## Communauté {#community}

Rejoignez le [Discord Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) et visitez le canal **#u1-printer** pour échanger avec d'autres utilisateurs de ForgeU1, partager vos expériences et obtenir de l'aide.

## Fonctionnalités {#features}

**Web, API et configuration :**

- [Configuration du firmware](firmware_config.md) - Personnalisez ForgeU1 via l'interface web U1 Studio, la documentation hors ligne ou `extended2.cfg`
- [API et contrats ForgeU1](u1_apis.md) - Négociation des capacités, API RFID/caméra/état/IA, planificateur d'impression, stabilisation thermique, mode silencieux et contrôles préalables
- [Mises à jour modulaires séparées](modular_updates.md) - Mettez à jour les couches étendues (~8–15 MB) et les applications autonomes sans reflasher la base `.bin`
- [Fluidd ou Mainsail](firmware_config.md#web) (au choix) - Choisissez votre interface web préférée avec les thèmes Snapmaker U1 Studio
- [Canaux de mise à niveau du firmware](firmware_upgrade.md) - Mettez à jour directement depuis les releases GitHub ForgeU1 avec vérification SHA-256
- [Nom d'hôte de l'imprimante](hostname.md) - Définissez le nom d'hôte DHCP et DNS local à partir du nom de l'imprimante ou d'une valeur personnalisée
- [Plugins et outils compagnons](plugins.md) - Plugins OrcaSlicer et outils matériels ou de bureau compagnons pour ForgeU1

**Caméra et médias :**

- [Prise en charge des caméras](camera_support.md) - Système de caméra à accélération matérielle avec flux WebRTC pour les caméras internes et USB
- [Écran distant](remote_screen.md) - Consultez et contrôlez l'écran de l'imprimante à distance, avec un mode d'affichage seul facultatif
- [Interface tactile HelixScreen](helixscreen.md) - Remplacez l'interface tactile d'origine par l'interface Klipper tierce HelixScreen
- [Traductions de l’écran tactile](touchscreen_translations.md) - Choisissez le polonais, l’italien ou le portugais, ou téléversez une traduction personnalisée
- [HTTPS](https.md) - Configurez les certificats serveur et l’authentification client facultative
- [Syncthing](syncthing.md) - Synchronisez les dossiers sélectionnés avec des appareils de confiance
- [Ask AI](assistant.md) - Vérifiez l’état de l’imprimante et trouvez des guides locaux avec un modèle de navigateur facultatif
- Prise en charge du timelapse - Enregistrez des timelapses d'impression avec nettoyage automatique
- [Outil de récupération de timelapse](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Récupérez les vidéos timelapse illisibles

**Personnalisation de Klipper :**

- [Inclusions personnalisées Klipper et Moonraker](klipper_includes.md) - Ajoutez des fichiers de configuration personnalisés via Fluidd/Mainsail
- [Hooks d'impression Klipper](klipper_hooks.md) - Réagissez à `PRINT_START`, `PRINT_END` et `CANCEL_PRINT` sans modifier les macros d'origine
- [Correction de l'équerrage](skew_correction.md) - Corrigez un cadre XY non d'équerre avec `skew_correction` de Klipper et un hook d'impression
- [Ajustements Klipper](tweaks.md) - [Optimisations expérimentales des pilotes TMC](tweaks.md#tmc-autotune), [courant réduit](tweaks.md#tmc-reduced-current), [sélection du plateau chauffant](tweaks.md#heated-bed-type) et [traitement des objets pour le maillage adaptatif](tweaks.md#object-processing-for-adaptive-mesh)
- [Stub AFC-Lite](afc-lite.md) - Couche expérimentale de compatibilité de l'interface AFC pour Fluidd/Mainsail
- [Anycubic ACE via multiACE](multiace.md) - Prise en charge expérimentale de Anycubic ACE dans le profil de release `extended-multiace`
- [Chauffage d'enceinte Panda Breath](panda_breath.md) - Intégration du chauffage d'enceinte et filtre à air BIQU Panda Breath 300 W via `heater_generic` de Klipper
- [Alimentateurs de filament](filament_feeders.md) - Sélection de la configuration des alimentateurs, dont un préchargement de filament plus long pour [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini), sans modifier `filament_feed.py` ou `printer.cfg` à la main
- [Contournement d'une tête défectueuse](faulty_toolhead.md) - Contournement temporaire d'une thermistance de tête défaillante pour continuer à utiliser les autres têtes
- [Changer de tête pendant l’impression](switch_print_extruder.md) - Transférez à la main une impression en cours vers une autre tête avec `SWITCH_PRINT_EXTRUDER`
- [Tête de secours](backup_toolhead.md) - Poursuivez une impression avec une autre tête quand une bobine se bloque ou se vide
- [Prise en charge des tags RFID de filament](design/rfid.md) - Prise en charge des NTAG213/215/216 pour le [format OpenSpool](design/openspool.md)
- [Détection alternative du filament](design/rfid.md#enabling-openrfid) - Implémentations de détection alternatives avec prise en charge étendue des bobines et tags Bambu, Creality, Anycubic et autres
- [Intégration Spoolman](spoolman.md) - Synchronisation automatique des métadonnées du filament et suivi des bobines via Spoolman, avec identification par ID de bobine ou UID de carte RFID, et [applications communautaires compagnons](spoolman.md#apps) pour étiqueter et lier les bobines
- [Guide de configuration des tags NFC et de Spoolman](nfc_spoolman_setup.md) - Guide pas à pas pour étiqueter les bobines et les suivre dans Spoolman

**Surveillance et notifications :**

- [Surveillance](monitoring.md) - Intégration avec Prometheus, Home Assistant, DataDog et d'autres systèmes de surveillance
- [Notifications push](notifications.md) - Notifications d'impression, de progression et d'erreur avec captures de caméra et codes d'erreur via [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, e-mail ou webhook, configurées dans Firmware Config
- Notifications Moonraker Apprise - Envoyez des notifications d'impression à Discord, Telegram, Slack et plus de 90 services ([notificateurs personnalisés](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Accès à distance :**

- [Accès distant VPN](vpn.md) - Accès distant sécurisé via Tailscale
- [Accès distant cloud](cloud.md) - Service d'accès distant dans le cloud pour imprimantes 3D

## Assistance {#support}

Signalez les [problèmes ForgeU1](https://github.com/bloodf/ForgeU1/issues) sur GitHub. Consultez [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) pour les contributeurs de la release.
