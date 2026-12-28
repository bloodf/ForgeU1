---
title: "Plugins et outils compagnons"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins et outils compagnons {#companion-plugins-and-tools}

Ces plugins et outils matériels open source sont conçus pour accompagner **ForgeU1** et la Snapmaker U1.

## Plugins OrcaSlicer {#orcaslicer-plugins}

| Projet | Objectif | Utilisation avec ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Plugin OrcaSlicer 2.5+ pour préparer les impressions avec correspondance des têtes, caméras en direct, profils de filament RFID, synchronisation Spoolman, gestionnaire de fichiers et paramètres du firmware | Lit `GET /firmware-config/api/capabilities` et utilise les [API Wave 7](u1_apis.md) (authentification `X-Api-Key`, Bearer, cookie ou `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inventaire Spoolman pour OrcaSlicer avec profils de filament synchronisés automatiquement et emplacements d'imprimante en direct | Fonctionne avec [SpoolLink](spoolman.md) pour que les profils du slicer correspondent aux bobines chargées |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Calcule le prix de chaque plateau avec le coût du filament Spoolman, l'énergie, la main-d'œuvre, les frais, les tarifs par lot et les devis | Lit les données de coût du filament depuis la même instance Spoolman que ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Crée des logements pour aimants et NFC avec pauses d'impression automatiques pour OrcaSlicer 2.5+ | Fonctionne avec `PAUSE`/`RESUME` de Klipper et la pause sécurisée en impression par objet de ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Dispose les pièces sur les plateaux selon leur géométrie réelle afin d'imbriquer les formes concaves | Outil de disposition côté slicer compatible avec les impressions ForgeU1 |

## Matériel et outils de bureau compagnons {#companion-hardware-and-desktop-tools}

| Projet | Objectif | Utilisation avec ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Balance de filament ESP32-S3 open source avec NFC, inventaire web local, Spoolman facultatif et CAO imprimable | Suit le poids restant et les tags des bobines avec [OpenRFID](design/rfid.md#enabling-openrfid) et [Spoolman](spoolman.md) de ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Extension Coup d'œil macOS pour les fichiers d'impression 3D / CAO (STL, 3MF multicolore, STEP, IGES, GLB, OBJ) et Markdown | Prévisualise localement sur macOS les plateaux U1 exportés et les guides du dépôt |

## Utiliser U1 Control avec ForgeU1 {#using-u1-control-with-forgeu1}

1. Installez [U1 Control](https://github.com/bloodf/u1control) dans OrcaSlicer 2.5+.
2. Indiquez-lui l'adresse de votre imprimante (`http://<printer-ip>`).
3. Si **Exiger une connexion** (`force_logins: true`) est activé dans [Firmware Config](firmware_config.md), fournissez votre clé API Moonraker (`X-Api-Key`) ou connectez-vous afin que les vérifications d'authentification nginx réussissent sur `/firmware-config/`, `/screen/` et `/webcam*/`.
4. `u1control` appelle `GET /firmware-config/api/capabilities` pour détecter `brand: "ForgeU1"`, la version de la couche active, les caméras, l'interface de l'écran, le mode d'affichage seul et les points d'accès disponibles.

Consultez [API et contrats ForgeU1](u1_apis.md) pour la référence complète des points d'accès.
