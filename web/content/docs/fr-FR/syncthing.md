---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing partage des fichiers tels que le G-code entre appareils de confiance. Il est expérimental, désactivé par défaut et nécessite le firmware ForgeU1 v1.1.0 Base. ForgeU1 télécharge la version stable Linux arm64 fixée lorsque vous l’activez.

## Configurer Syncthing {#set-up-syncthing}

1. Activez Web Authentication dans [Firmware Config](firmware_config.md) et connectez-vous à Fluidd ou Mainsail. Utilisez un réseau de confiance.
2. Lorsque l’imprimante est inactive, ouvrez **Integrations** dans Firmware Config et activez **Syncthing**. Le téléchargement nécessite une connexion Internet.
3. Ouvrez le lien **Syncthing** ou accédez à `/syncthing/` sur la même adresse d’imprimante. Dans **Actions → Settings → GUI**, définissez immédiatement un nom d’utilisateur et un mot de passe pour l’interface. Syncthing démarre sans ses propres identifiants d’interface. Lorsque Web Authentication est désactivé, les clients approuvés par Moonraker peuvent accéder à l’interface avant la définition d’un mot de passe.
4. Ajoutez chaque appareil par son identifiant et choisissez un dossier dédié à partager. Gardez la configuration de l’imprimante, les identifiants et les fichiers nécessaires à une impression active hors des dossiers partagés. Associez uniquement des appareils de confiance.

L’interface écoute sur `127.0.0.1:8384`. Fluidd et Mainsail transmettent `/syncthing/` et vérifient l’autorisation Moonraker. Lorsque Web Authentication est activé, un navigateur doit disposer d’une connexion Moonraker valide en plus des éventuels identifiants d’interface Syncthing configurés. Les changements de service dans Firmware Config respectent **Protect Active Prints**.

## Ressources et récupération {#resource-use-and-recovery}

Syncthing s’exécute sous `lava`, avec une affinité sur un seul processeur, `nice 10` et une limite de mémoire cgroup de `192 MiB` sur l’imprimante. ForgeU1 gère les mises à niveau. Les analyses et transferts importants utilisent néanmoins du processeur, du stockage et de la bande passante réseau.

L’état se trouve dans `/oem/printer_data/syncthing/`, notamment les clés d’appareil, la configuration, la base de données et les journaux. Désactiver Syncthing supprime le programme téléchargé mais conserve l’état et les fichiers partagés. Si Syncthing est activé et que le programme manque au démarrage, ForgeU1 tente de le restaurer en arrière-plan. Consultez `/run/syncthing-download.log` pour les erreurs de téléchargement.

Les deux déclencheurs de récupération USB rétablissent le réglage Syncthing désactivé par défaut. `extended-recover.txt` conserve aussi l’état Syncthing et les fichiers partagés. Sauvegardez vos données avant d’utiliser `full-recover.txt`.

## Sécurité de la version {#release-security}

ForgeU1 fixe actuellement `2.2.0`. Le correctif du bac à sable du système de fichiers Syncthing suivi dans [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) est absent de cette version. ForgeU1 utilise les versions stables. Limitez la synchronisation à des dossiers dédiés et appareils de confiance en attendant le correctif dans une version stable.
