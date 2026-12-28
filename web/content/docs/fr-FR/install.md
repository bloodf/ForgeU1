---
title: "Guide d'installation"
---

# Guide d'installation {#installation-guide}

Installez ForgeU1 sur votre Snapmaker U1 depuis une clé USB.

> **Avertissement** : si l'installation d'un firmware personnalisé n'annule pas automatiquement la garantie du produit, aucun dommage causé par son installation ou son utilisation, ou qui leur est attribuable, n'est couvert par la garantie. Utilisation à vos risques. Consultez les [conditions d'utilisation Snapmaker](https://www.snapmaker.com/terms-of-use) pour plus de détails.
>
> Le firmware personnalisé est destiné aux utilisateurs disposant des connaissances techniques appropriées. Assurez-vous d'en comprendre les conséquences avant de continuer.

## Prérequis {#prerequisites}

- Clé USB formatée en FAT32
- Fichier de firmware `.bin` téléchargé depuis les [releases ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Étapes d'installation {#installation-steps}

1. **Télécharger le firmware**
   - Téléchargez le dernier fichier `.bin` correspondant à votre profil depuis les [releases ForgeU1](https://github.com/bloodf/ForgeU1/releases) :
     - `U1_extended_<version>_upgrade.bin` pour les installations standard
     - `U1_extended-afc_<version>_upgrade.bin` pour le matériel AFC complet sur CAN (expérimental)
     - `U1_extended-multiace_<version>_upgrade.bin` pour Anycubic ACE via multiACE (expérimental)

2. **Préparer la clé USB**
   - Formatez une clé USB en FAT32
   - Copiez le fichier `.bin` téléchargé à la racine de la clé USB

3. **Installer sur l'imprimante**
   - Insérez la clé USB dans l'imprimante
   - Sur l'écran tactile de l'imprimante, accédez à : `Settings` > `About` > `Firmware Version` > `Local Update`
   - Sélectionnez le fichier `.bin` sur la clé USB
   - Confirmez l'installation
   - Attendez la fin de la mise à jour (l'imprimante redémarrera)

## Après l'installation {#post-installation}

Après l'installation, l'imprimante redémarre automatiquement.

**Étapes suivantes :**
- [Accès SSH](ssh_access.md) - Accédez à l'imprimante via SSH
- [Configuration du firmware](firmware_config.md) - Personnalisez ForgeU1 dans U1 Studio ou `extended2.cfg`
- [Mises à jour modulaires séparées](modular_updates.md) - Appliquez des mises à jour de couche plus légères après le flash initial de la base `.bin`
- [Prise en charge des caméras](camera_support.md) - Configurez le flux de caméra WebRTC
- [Écran distant](remote_screen.md) - Activez l'accès à l'écran distant et le mode d'affichage seul
- [Guide de configuration des tags NFC et de Spoolman](nfc_spoolman_setup.md) - Étiquetez vos bobines et suivez-les dans Spoolman
- [Plugins et outils compagnons](plugins.md) - Configurez `u1control`, `spooler` et d'autres outils compagnons

## Mise à jour des installations existantes {#updating-existing-installations}

Les builds ForgeU1 intègrent `https://github.com/bloodf/ForgeU1` dans `/etc/FIRMWARE_SOURCE_URL` et bloquent les vérifications OTA de Snapmaker upstream et de `paxx12`. Les imprimantes existantes flashées avec l'ancienne URL `bloodf/SnapmakerU1-Extended-Firmware` peuvent aussi télécharger les fichiers de release `bloodf/ForgeU1`. Pour mettre à jour depuis Firmware Config :

1. Ouvrez `http://<printer-ip>/firmware-config/` et accédez à **Vue d'ensemble** ou **Mises à jour et sauvegarde**.
2. Cliquez sur **Rechercher une mise à jour modulaire** pour les mises à jour de couche de ~8–15 MB sur le même système de base, ou sur **Rechercher une mise à niveau du firmware** pour une image `.bin` complète (utilise `auto` par défaut : `stable` sur les builds de release, `rolling` sur les builds continues).
3. Si une mise à jour est proposée pour votre profil de build, cliquez sur **Installer la couche étendue modulaire** ou **Installer la mise à niveau du firmware**. L'outil de mise à jour vérifie le préfixe du dépôt, la taille du fichier et la somme SHA256 avant le flashage.

La mise à jour locale par USB reste disponible avec le fichier `.bin` correspondant des [releases ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Retour au firmware d'origine {#reverting-to-stock-firmware}

Si vous devez revenir au firmware Snapmaker d'origine :

1. Téléchargez le fichier officiel `.bin` depuis le [wiki Snapmaker U1](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Suivez les mêmes étapes d'installation ci-dessus

## Récupération par flashage {#flash-recovery}

Si aucune des options de récupération ci-dessus n'a fonctionné et que l'imprimante reste inutilisable à cause d'un bug (par exemple bloquée sur l'écran de configuration, comme indiqué dans le [ticket #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), vous pouvez flasher directement le firmware sur la carte mère en suivant la procédure [U1 Flash Recovery](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Ne le faites qu'après avoir épuisé toutes les autres solutions possibles, y compris l'aide du service client Snapmaker.

**Remarque** : la récupération par flashage présente un risque accru d'endommager l'imprimante, soit par des dommages physiques à la carte mère, soit par une manipulation incorrecte pendant l'opération. Les utilisateurs qui flashent un fichier `.bin` directement sur la carte mère agissent en dehors des procédures et guides de dépannage documentés par Snapmaker. Utilisation à vos risques.

## Dépannage {#troubleshooting}

- **Échec de la mise à jour** : vérifiez que la clé USB est formatée en FAT32
- **Fichier introuvable** : vérifiez que le fichier `.bin` se trouve à la racine de la clé USB
- **L'imprimante ne démarre pas** : essayez de revenir au firmware d'origine
- **Klipper n'a pas démarré** : ouvrez Firmware Config à `http://IP/firmware-config`, accédez à **Actions** / **Récupération** et sélectionnez **Réinitialiser les paramètres étendus**. Cette opération réinitialise les paramètres étendus et redémarre l'imprimante.
- **Accès bloqué à l'interface web ou configuration bloquée** : placez un fichier déclencheur vide sur une clé USB FAT32 et redémarrez l'imprimante (voir [Récupération et réinitialisation](firmware_config.md#recovery--reset) dans [Configuration du firmware](firmware_config.md)) :
  - `extended-recover.txt` — réinitialise la configuration étendue
  - `full-recover.txt` — efface aussi `/oem/.printer_data` et `/oem/.debug` et redémarre lorsque `extended-recover.txt` ne suffit pas
  - `enable-ssh.txt` — réactive `[remote_access]` `ssh` au démarrage (peut être combiné avec `extended-recover.txt` ou `full-recover.txt`)
- **Problèmes d'interface web ou de connexion Wi-Fi** : dans les paramètres Wi-Fi d'origine sur l'écran tactile, activez **Enable Maximum Compatibility** et reconnectez-vous
- Pour obtenir de l'aide, ouvrez un ticket sur le [dépôt GitHub ForgeU1](https://github.com/bloodf/ForgeU1/issues)
