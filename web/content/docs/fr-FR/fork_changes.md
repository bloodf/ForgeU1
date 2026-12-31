---
title: "Modifications du fork"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Modifications du fork {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) est un fork `GPL-3.0-or-later` de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Il associe le micrologiciel Snapmaker U1 d’origine `2.2.0.262` à des correctifs communautaires et à des rétroportages de `Snapmaker/u1-klipper` et `Snapmaker/u1-moonraker`. ForgeU1 n’est pas affilié à Snapmaker.

## Identité du fork et configuration de compilation {#fork-identity-and-build-configuration}

- **Dépôt** : `bloodf/ForgeU1` (renommé depuis `bloodf/SnapmakerU1-Extended-Firmware` ; avis dans [README.md](../README.md), [RELEASE.md](../RELEASE.md) et [RELEASE.dev.md](../RELEASE.dev.md)).
- **Base d’origine** : `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configurée dans [vars.mk](../vars.mk)).
- **Schéma de version** : les versions suivent le versionnement sémantique (`vMAJOR.MINOR.PATCH`, à partir de `v1.0.0`, valeur par défaut dans `FORGEU1_VERSION` de [vars.mk](../vars.mk)) via [`scripts/next_version.sh`](../scripts/next_version.sh) et [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), sans tenir compte des anciennes balises amont `*-paxx12-*`. Les aperçus continus manuels utilisent `v<next>-develop-<sha>` et les pull requests utilisent `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` conserve `"fork": "bloodf"` et `"codename": "bloodf"` pour la compatibilité avec `u1control`.
- **Mises à jour OTA** : chaque compilation intègre `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` dans [vars.mk](../vars.mk)) dans `/etc/FIRMWARE_SOURCE_URL` et refuse les miroirs de mise à jour amont `paxx12` lors de la compilation et du démarrage. Les imprimantes déjà flashées avec `bloodf/SnapmakerU1-Extended-Firmware` restent autorisées à télécharger les fichiers de version `bloodf/ForgeU1`. **Firmware Upgrade Channel** dans Firmware Config utilise par défaut `auto` (`stable` pour les versions publiées, `rolling` pour les compilations continues), prend en charge `testing` et `none`, vérifie le préfixe du dépôt, le profil de compilation, la taille et la somme SHA-256 avant le flashage, et utilise `/usr/local/bin/curl` avec des redirections HTTPS uniquement. La mise à jour locale par USB décrite dans le [guide d’installation](install.md) reste disponible.
- **Protection Cloudflare Pages** : [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) est limité à `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` pour éviter que les pushes du fork ne lancent les déploiements de documentation amont.
- **Synchronisation avec l’amont** : les changements amont sont intégrés par `git merge upstream/develop`, les fichiers d’identité du fork et les branches de PR reprises restant superposés aux commits amont.

## ForgeU1 develop {#forgeu1-develop}

- Dans `64-app-openrfid`, OpenRFID reconnaît le code matériau Creality `01004` comme Hyper Stardust PLA. Il indique `0` pour la température et pour la durée de séchage, car le profil ne précise aucune donnée de séchage.
- HelixScreen passe de `1.1.6` à `1.1.7`. La nouvelle version inclut des correctifs amont pour les écrans d’input shaper et de vis du plateau de la U1, et empêche de déplacer la tête depuis l’écran de déplacement pendant une impression. Si HelixScreen est déjà installé, lancez **Mettre à niveau HelixScreen** dans Firmware Config après la mise à jour du firmware. Non testé sur une U1 physique.
- Pushraker `0.4.10` remplace la `0.4.9`, limite la mémoire des modèles de notification et envoie les notifications des fichiers G-code à durée, poids ou nom inhabituels.

## ForgeU1 1.3.0 {#forgeu1-130}

Installez le fichier Base `.bin` complet de votre profil pour mettre à jour le lecteur de manifestes de `extended-module`. Cette version n’a pas encore été testée sur une U1 physique.

- Le profil expérimental `extended-multiace` utilise désormais multiACE `2.02`. Firmware Config et le programme d’installation ignorent les versions antérieures imposées localement, comme la `2.01.1`. Mettez le paquet à jour séparément lorsque l’imprimante est au repos. Elle redémarrera.
- Dans `64-app-openrfid`, OpenRFID reconnaît désormais 72 identifiants de marque TigerTag supplémentaires (210 au total) et le modèle `vendor` affiche les noms correspondants. Le `unique_id` change pour ces 72 marques auparavant inconnues, ce qui concerne les exportateurs personnalisés.
- L’identifiant de matériau TigerTag 10222 (MABS) est désormais reconnu et signalé comme `ABS`. Les autres correspondances de matériaux ne changent pas. Les températures proviennent toujours du tag. MABS et ABS ont désormais des valeurs de `unique_id` distinctes.
- Dans `64-app-openrfid`, `headers` dans `[webhook_exporter]` de `openrfid_user.cfg` accepte désormais un objet JSON dont les noms et les valeurs sont du texte, par exemple `headers = {"X-Source": "OpenRFID"}`. Sans en-têtes, omettez l’option ou utilisez `{}`. Une option vide, `null` ou toute autre valeur invalide bloque uniquement ce webhook et le service reste actif. Les erreurs d’envoi sont journalisées sans l’URL.
- Dans `64-app-openrfid`, OpenRFID conserve désormais le mode de couleur (`MULTI_MODE`) des étiquettes Snapmaker M1, pour que les dégradés ne soient pas affichés comme des couleurs segmentées.
- Dans `64-app-openrfid`, OpenRFID indique désormais un sous-type vide pour les étiquettes Snapmaker M1 dont le code de sous-type est 0, comme le firmware d’origine, au lieu de `Reserved`. Le `unique_id` ne change pas.
- Dans Firmware Config, un réglage enregistré est confirmé dès que les réglages sont rechargés, sans attendre les vérifications d’état ou de mises à jour plus lentes.

## ForgeU1 1.2.0 {#forgeu1-120}

Installez l’image Base complète (`.bin`) de votre profil pour mettre à jour SSH, les scripts de démarrage, les binaires de la caméra, l’exportateur Prometheus, les outils HTTPS et `rsync`. Cette version n’a pas encore été testée sur une imprimante U1 physique.

- `64-app-openrfid` intègre `OpenRFID#40` (la structure OpenTag3D 2.004, de sorte que les tags 2.004 n’enregistrent plus d’avertissement de version plus récente) et `OpenRFID#31` (une mise à jour de la base de données TigerTag qui ajoute 17 matériaux et 20 marques).
- Les hooks de service exécutés en root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) et la persistance Wi-Fi (`49-feature-wifi-persistence`) préparent les fichiers temporaires dans `/oem/.hook-tmp` (`0700`), réservé à root et situé hors des répertoires appartenant à `lava`. Les hooks de caméra figent une configuration existante avec un lien physique avant de copier les sauvegardes `.bak`.
- `S49extended-config` et `S49modular-layer` synchronisent les fichiers par défaut avec `sync-extended-config`, en ignorant les chemins où `printer_data`, `config`, `extended` ou un sous-dossier est un lien symbolique, et la récupération ignore toute entrée `extended.backup.N` existante, y compris les liens symboliques. La restauration de la configuration dans `firmware-config.py` prépare les fichiers dans `/oem/.firmware-config-restore` (`0700`), réservé à root, utilise `lchown` et refuse les liens symboliques sur les cibles de préparation ou d’échange. Lorsqu’il est exécuté en root, `extended-config.py` refuse les configurations qui sont des liens symboliques et n’appelle `fchown` que sur les fichiers de verrou qu’il crée en exclusivité. Il rejette aussi les fichiers non ordinaires, comme les FIFO, lors de la lecture ou du verrouillage. La CI des pull requests exécute `test_extended_config_sync.py`.
- `67-app-monitoring` met à jour `prometheus-klipper-exporter` vers `v0.19.0`, qui intègre en amont les collecteurs U1, et conserve la validation hexadécimale de la couleur du filament propre à ForgeU1. Les autres mesures d’un extrudeur sont exportées même si `temperature` est absent ou vaut `null`, les champs manquants sont omis et les zéros signalés sont conservés.
- `60-app-camera` écarte les images V4L2 excédentaires avant l’encodage, de sorte que les flux de la caméra interne respectent la fréquence d’images demandée.
- Les scripts d’init de l’écran distant, d’OpenRFID, du cloud, du VPN et de l’exportateur Prometheus affichent `FAIL` lorsque le démon ne peut pas être lancé, et `extended-pkg` signale un échec lorsqu’il ne peut pas supprimer un paquet.
- `30-feature-ssh` stocke `authorized_keys_root` et `dropbear_ed25519_host_key` dans `/oem/dropbear/` (`0700`), réservé à root, hors de `/oem/printer_data/` qui appartient à `lava`. Les fichiers existants sont migrés une seule fois et les anciens liens symboliques `/root/.ssh/authorized_keys` sont redirigés. `authorized_keys_lava` reste dans `/oem/printer_data/dropbear/`. Les magasins de clés qui ne sont pas des fichiers ordinaires, comme des FIFO ou des répertoires, sont refusés afin que `S50dropbear` ne puisse pas bloquer au démarrage. [Accès SSH](ssh_access.md) explique comment régénérer une clé d’hôte migrée.
- Les hooks de service exécutés en root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` et `69-app-helixscreen`) recherchent les liens symboliques le long des chemins `printer_data` et écrivent les fichiers de configuration de façon atomique via des fichiers temporaires, ce qui évite l’écrasement par lien symbolique et les débordements d’un `chown` récursif.
- L’ancien `18_firmware_upgrade.yaml` stocke l’état de la mise à jour en attente dans `/run/firmware-upgrade` (`0700`), réservé à root, au lieu de `/tmp`. `export-extended-config` crée les sauvegardes avec `tarfile` de Python en omettant les liens physiques entre propriétaires différents et les liens symboliques pointant hors de `extended/` et de `/usr/local/share/`.
- La CI des pull requests exécute `test_init_launch.py`, `test_dropbear_keys.py` (aussi avec le `S50dropbear` d’origine), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` et les suites `#941` de miniatures Moonraker en sous-répertoires (`test_metadata_thumbnails_941.py` et `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` intègre `OpenRFID#28`, le correctif de température du plateau de `OpenRFID#32` et les améliorations du traitement multicolore de `OpenRFID#37`. Si `bed_temp` n’est pas défini, OpenTag3D utilise `min_bed_temp` ou `max_bed_temp`. TigerTag indique la température du plateau inscrite sur l’étiquette au lieu de `0`. OpenSpool ignore les valeurs de `additional_color_hexes` qui ne sont pas des listes et inclut toutes les couleurs décodées dans le calcul du hachage de `unique_id`.
- La CI des pull requests exécute `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` et `test_multiace_config_sanitizer.sh`. La boucle de tests du paquet OpenRFID installé saute le test autonome du wrapper.
- `48-feature-https` met à jour `acme.sh` vers `3.1.8` et `dnspython` vers `2.9.2`. `forgeu1-https` demande des clés `ec-384` et utilise la rotation progressive des clés d’`acme.sh` lors de `--issue` afin que les renouvellements planifiés migrent les certificats `ec-256` existants sans `--force`.
- `01-system-utils` compile `rsync` `3.2.9` (3.2 LTS) depuis les sources avec OpenSSL 3, intégrant les correctifs de sécurité et de sûreté des données de `3.2.8` et `3.2.9` tout en conservant le protocole 31.

- `octoeverywhered` lit la clé d’API de Moonraker dans le service lui-même. Elle ne figure donc ni dans les arguments JSON de démarrage, ni dans l’environnement, ni dans les journaux de démarrage ou `syslog`. Le service crée `octoeverywhere.conf` en mode `0600` si le fichier manque, refuse les liens symboliques et interrompt le démarrage si l’écriture de la configuration du service auxiliaire échoue. Si vous utilisiez OctoEverywhere avec l’authentification Moonraker activée, renouvelez la clé d’API de Moonraker après la mise à jour.
- `15_settings_security.yaml` transmet le nouveau mot de passe du compte `admin` de Moonraker à `curl` via l’entrée standard (`--data-binary @-`) au lieu de la ligne de commande. `extended-config.py` ouvre les fichiers de verrouillage avec `O_NOFOLLOW` et ferme le descripteur en cas d’erreur. `S49extended-config` supprime les liens symboliques cassés avant de copier les fichiers par défaut, ce qui rétablit `extended2.cfg` avant la récupération de l’accès SSH par USB.
- `30-helixscreen.sh` vérifie avant tout accès que ni `/oem/printer_data/gui/wpa_supplicant.conf` ni ses répertoires parents ne sont des liens symboliques. Le script applique le mode `0600` à la configuration Wi-Fi enregistrée et ne redémarre pas `wpa_supplicant` si `chmod` ou `chown` échoue.
- `S99openrfid` transmet le chemin `/var/run/openrfid.cfg` à `openrfid.py`, qui écrit la configuration fusionnée avec `O_NOFOLLOW` et impose le mode `0600`. Il ouvre le répertoire des journaux avec `O_DIRECTORY | O_NOFOLLOW`, vérifie `openrfid.log` avec `fstat` et ignore les liens symboliques lors de la rotation à minuit et du nettoyage des sauvegardes. Si l’écriture dans le fichier est refusée, les messages restent disponibles via `syslog` et `stderr`.
- `OpenRFID#47` OpenRFID réessaie de lire un UID vide dans la limite habituelle. Les demandes reçues pendant la lecture conservent tous leurs essais.
- `#725` SpoolLink enregistre les millimètres consommés par bobine dans l’historique des travaux de Moonraker (`spool_usage`). Moonraker utilise la stratégie `basic` pour le suivi de ce champ de l’historique.
- `#1031` Le diagnostic SSH par USB attend en arrière-plan jusqu’à 90 secondes la bannière de Dropbear et une adresse IPv4 de portée globale sur `eth0` ou `wlan0` (par DHCP ou statique).
- `#1023` `#981` Firmware Config évalue `if_config` dans son propre processus et utilise au plus deux fils d’exécution pour les lectures.
- `stream-webrtc` inclut `"iceServers": []` dans les offres pour que Fluidd `v1.39.0` transmette les candidats ICE reçus plus tard.
- `#553` `#1029` Les guides couvrent les cinq paquets autonomes, dont Syncthing `v2.2.0`. Ils expliquent comment la U1 enregistre des vidéos en accéléré avec la caméra interne et comment `fix_timelapse` peut récupérer les images existantes.
- Tous les clients de mise à jour conservent chaque section `## Notice`. L’ancien client OTA vérifie l’URL source du micrologiciel avant le téléchargement.
- Le paquet autonome OctoEverywhere passe de `5.4.1` à `5.5.2`.
- `OpenRFID#36` OpenRFID lit les deuxième et troisième couleurs des étiquettes TigerTag.
- `OpenRFID#42` OpenRFID reconnaît les 18 types de matériaux d’origine de Snapmaker, dont `PEBA` et `TPE`.
- `#1034` Les tests de SpoolLink imposent une recherche stricte des composants et vérifient qu’une nouvelle lecture de la carte recharge la bobine sans le composant `spoolman` de Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 intègre les changements de `upstream/develop` jusqu’à `cf0fc0d8`. Il conserve HelixScreen `1.1.6` et son propre assistant à la place de `#1026`.
- La Base `1.1.0` permet de reprendre le flux RTSP pour chaque client et ajoute des métriques Prometheus pour les quatre têtes chauffantes, l’outil actif et les canaux d’alimentation en filament.
- Firmware Config et Filament Manager partagent un réglage de langue du navigateur. Les panneaux web et le site prennent en charge 15 langues, dont l’hébreu. Les [guides hors ligne](firmware_config.md) restent en anglais. Les [traductions personnalisées de l’écran tactile](touchscreen_translations.md) suivent `#1032` en amont.
- SpoolLink et Filament Manager parcourent les résultats Spoolman au-delà de 1 000 bobines. OpenRFID lit la deuxième couleur des étiquettes Bambu bicolores dans le bon ordre d’octets (`OpenRFID#50`).
- Un changement d’outil échoué efface le minuteur. [L’amorçage intelligent au changement d’outil](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), l’accélération du ventilateur des pilotes (`#932`) et le refroidissement rapide de la buse (`#903`) sont facultatifs. Vérifiez la compatibilité de la carte et le comportement d’impression avant utilisation.
- Les [règles des périphériques USB](data_persistence.md#usb-device-rules) nécessitent une activation distincte et utilisent un format de règle restreint (`#1046`, `#1047`). Les réseaux Wi-Fi enregistrés persistent après redémarrage (`#592`). Les diagnostics masquent les valeurs `psk`. L’exposition de la caméra interne est automatique par défaut (`#862`).
- Installez la nouvelle image Base pour [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) et Pushraker `0.4.9` (`#1048`). HTTPS et Syncthing sont désactivés par défaut. Pushraker limite la mémoire utilisée pour lire les grands fichiers d’impression.
- L’exposition manuelle de la caméra, la conservation des réseaux Wi-Fi et Ask AI nécessitent aussi l’image de base `1.1.0`. Avec une base plus ancienne, recueillez les diagnostics dans Firmware Config. La ligne de commande utilise encore l’ancien filtre.
- [Ask AI](assistant.md) est une implémentation distincte en lecture seule. Elle utilise des guides locaux et un modèle de navigateur facultatif. Aucun modèle ne fonctionne sur l’imprimante et aucun code de `paxx12/ai-assistant` n’est inclus.
- L’outil de conditionnement des ressources de l’hôte gère les entiers à bit de poids fort et les noms de fichiers courts. Les vérifications des pull requests compilent aussi `extended-paxx12`.

## Pull requests amont intégrées {#integrated-upstream-pull-requests}

Ces pull requests amont sont intégrées au fork `develop`. Tous les correctifs Klipper, `fluidd.cfg` et Moonraker ont été vérifiés à blanc contre les sources d’origine `2.2.0`. Un test sur imprimante reste nécessaire avant une utilisation quotidienne.

| PR | Titre | Notes |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | Dans [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID réessaie son abonnement Moonraker au démarrage. |
| `#827` | `Remote screen: proxy /screen/stream` | Voir [Accès distant à l’écran](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Compare les noms d’hôtes sans les ports dans `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Avec des tests unitaires. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Conserve les confirmations d’action pendant l’actualisation et limite la durée des lectures bloquées. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Étendu à `printer_v2.cfg` (`gd32h757`), avec des tests unitaires. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Voir [Intégration Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Améliore la gestion des erreurs HTTP et le rétablissement des canaux lors de la reconnexion de Spoolman. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Remplace l’emplacement au chargement ; efface uniquement `<printer> T<n>` au déchargement. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Cherry-pick uniquement : codes de sous-type OpenRFID 9–18 et valeur de repli pour les sous-types inconnus, ainsi que `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Une valeur `SKU` stable et non nulle, pour que `print_task_config` ne perde pas les échanges OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Correspondance des supports, verrouillage de l’aperçu d’échange et signalement des échecs de redémarrage. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch` ; conserve la vitesse sans facteur d’échelle entre les changements d’outil. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Déplacé vers `11-patch-klipper` sous `11_purifier_startup_detection.patch` ; `2.2.0` d’origine présente toujours le bogue. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Correctif Moonraker uniquement, sans la modification Klipper `toolchange_guard.cfg`. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Actualise aussi le correctif de miniatures `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Les clés de `root` et la clé d’hôte sont stockées dans `/oem/dropbear/` (migrées depuis `/oem/printer_data/dropbear/`) ; les clés de `lava` restent dans `/oem/printer_data/dropbear/`. Voir [Accès SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Rebasé sur le contexte `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), qui désactive aussi l’interrogation du connecteur DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Voir [Prise en charge des caméras](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Voir [Compiler depuis les sources](development.md). |
| `#1010` | `Update multiACE to v2.01` | Voir [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Reporté sur `2.2.0` `fluidd.cfg` d’origine : `INNER_PAUSE` évite les objets finis plus hauts et `INNER_RESUME` déplace d’abord `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Voir [Correction de l’équerrage](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Les trois réglages sont bloqués pendant une impression. Voir [Étapes au démarrage de l’impression](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Nouvel overlay `43-feature-switch-print-extruder`. Le commit du PR qui fige Pushraker a été écarté (le fork fournit déjà `0.4.10`). Voir [Changer de tête pendant l’impression](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Nouvel overlay `44-feature-backup-toolhead`, désactivé par défaut. Le fork ignore la pause de `SWITCH_PRINT_EXTRUDER` et sécurise le fichier de restauration. Voir [Tête de secours](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, rebasé sur le correctif de dégradé `05`. |

## Correctifs destinés à l’amont (`wave-3`) {#upstream-targeted-fixes-wave-3}

Ces branches sont directement basées sur `upstream/develop` (`7a94b56a`) et intégrées au fork `develop` :

| Problème / branche | Résumé | Notes d’intégration |
|---|---|---|
| `chore/helixscreen-1.1.4` | Mettre à jour HelixScreen inclus de `1.1.3` à `1.1.4` | SHA-256 et structure de l’archive vérifiés dans `69-app-helixscreen` `extended-pkg/helixscreen` (lié à `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Augmenter la limite cgroup d’OctoEverywhere à `128M` et superviser avec `fake-service --retry 5` | Protège la rotation des journaux, retire le filtre de correspondance `-u lava` défectueux dans `S99cloud` et corrige la gestion de `$DIR`/`$STATE_DIR` dans `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Prendre en charge le déclencheur USB `enable-ssh.txt` et `enable-ssh.txt.txt` dans `S49extended-config` | Réactive `[remote_access] ssh = true` avant le démarrage de `S50dropbear` et documente la récupération dans [Configuration du micrologiciel](firmware_config.md) et [Accès SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Ajouter `POST /server/spoollink/assign` (`server.spoollink.assign`) et Klipper `status: "clear"` | Contourne la file G-code depuis Filament Manager (repli sur `SET_SPOOL_ID` uniquement avec `-32601`). N’exécute pas `FLOW_RESET_K` lors de l’effacement. |

Résolu dans `wave-4` : SpoolLink prend désormais en charge les valeurs sentinelles `-` et `none` dans le champ `variant` de Spoolman pour indiquer explicitement un sous-type vide, tout en conservant la valeur de repli Snapmaker `Basic` lorsque le formulaire laisse `variant` vide ou `'""'`.

## Renforcement, correctifs et options Firmware Config de la vague 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config** : `extended-config.py` utilise un analyseur tolérant, le verrouillage des fichiers et des écritures atomiques. Le backend web ajoute des contrôles CSRF de même origine, une action à la fois (`409`), une protection des impressions actives, des entrées facultatives et la sauvegarde et restauration de configuration sous `.tar.gz`. Les actions s’exécutent dans leur propre cgroup et survivent à une déconnexion du client. `S49extended-config` ne redémarre plus en boucle avec une clé USB en lecture seule, et les fichiers de réglages v1 sont supprimés lors de `gd32h757`.
- **Exécution et diagnostics** : `fake-service` redémarre les services avec un délai exponentiel et une remise à zéro après 60 s de stabilité. Il supervise les services VPN, cloud, écran distant et exportateur Prometheus. Ajoute l’archive `extended-diag` expurgée et un panneau d’état mémoire et cgroup, rend `extended-pkg` atomique avec des délais de téléchargement et refuse les magasins de clés SSH qui sont des liens symboliques.
- **Moonraker, OTA et caméra** : corrige la condition de concurrence `notify_klippy_ready` / `_klippy_started` et la recherche de miniatures dans les sous-dossiers (également pour `extended-afc`), ajoute `fork-firmware-upgrade.py` (GitHub Releases avec vérification SHA-256), ainsi qu’un mode de flux de caméra interne et des liens de commande de caméra.
- **SpoolLink et RFID** : limite les couleurs à 5, transmet le tag `SKU`, sérialise la mise en miroir des emplacements par canal et la rejoue à la reconnexion, et ne bloque plus le démarrage de Moonraker. Ajoute une protection contre les UID en double (`#694`), les dégradés et couleurs alpha (`#818`), des diagnostics de perte d’ID de bobine (`#1003`), les valeurs sentinelles `variant` (`#897`) et la conservation de `CARD_UID` (`#847`). Intègre l’exportateur par socket Unix de la PR OpenRFID `#45`. Filament Manager assainit les arguments G-code et suspend l’interrogation des onglets masqués.
- **Sécurité Klipper** : rend configurable la pause sûre de l’impression par objet, ajoute des hooks de cycle de vie isolés en cas d’erreur (`print_hooks.py`), exécute `_CANCEL_PRINT_` après `TURN_OFF_HEATERS` et retire les réglages inutilisés des pilotes TMC de `tmc_autotune.cfg`.
- **CI et compilation** : corrige la correspondance des balises du journal des modifications, les notes de version continues et les clés de cache ; résout les commentaires de PR par SHA de commit ; exécute davantage de tests unitaires sur les pull requests ; fixe `AFC-Klipper-Add-On` et ajoute `scripts/check_patches.sh` et `upstream_sync_check.yaml`.

### Nouvelles pages et options Firmware Config {#new-firmware-config-pages-and-toggles}

| Section | Clé / ID | Commande | Par défaut |
|---|---|---|---|
| Web | `protect_active_print` | Protéger les impressions actives (`true` / `false`) | `true` |
| Web | `config_restore` | Restaurer la configuration étendue (`true` / `false`) | `true` |
| Récupération (action) | `export-extended-config` | Exporter la sauvegarde de configuration étendue (`tarfile`) | — |
| Caméra | `camera-internal-stream-mode` | Mode de flux de la caméra interne (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Caméra (liens) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Services (action) | `restart-cameras` | Redémarrer les flux caméra | — |
| Intégrations | `fork-firmware-upgrade` | Mises à jour du micrologiciel du fork (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Mises à niveau (actions) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Vérifier et installer la mise à jour GitHub | — |
| Intégrations | `spoolman_mirror_location` | Reproduire l’emplacement Spoolman (désormais visible, `PRINTER_NAME` facultatif) | `disabled` |
| Intégrations | `spoolman_duplicate_uid_guard` | Protection contre les UID en double (`#694`) | `true` |
| Intégrations | `spoolman_extended_colors` | Métadonnées de couleur étendues (`#818`) | `true` |
| Intégrations | `spoolman_drop_logging` | Diagnostics de perte d’ID de bobine (`#1003`) | `false` |
| Composants Snapmaker | `openrfid_transport` | Transport Moonraker OpenRFID (`socket` / `http`) | `socket` |
| Préférences d’impression | `pbo_safe_pause` | Pause sûre de l’impression par objet (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Ajustements | `klipper_hooks` | Hooks de cycle de vie Klipper (`enabled` / `disabled`) | `enabled` |
| Ajustements | `wlan_powersave_disable` | Désactiver l’économie d’énergie Wi-Fi (`true` / `false`) | `true` |
| Surveillance et débogage | `service_supervisor` | Superviseur de redémarrage automatique des services (`true` / `false`) | `true` |
| Surveillance et débogage | `memory_status` | Panneau d’état mémoire étendu (`true` / `false`) | `true` |
| État | `memory` | Panneau mémoire et cgroups (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Dépannage (action) | `collect-extended-diag` | Collecter les diagnostics étendus (archive expurgée) | — |

## Contrats `u1control` de la vague 7, indépendance de l’écran IA et API modulaires {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Voir [API et contrats ForgeU1](u1_apis.md) pour les schémas de requêtes et de réponses et les objets d’état Klipper. Tous les ajouts de la vague 7 restent dans les chemins `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Contrats** : nginx `auth_request` avec `X-Api-Key`, JWT, cookie ou jeton à usage unique ; `block_while_printing: true` pour chaque réglage et action qui redémarre Klipper ou l’imprimante ; état de l’extraction du purificateur ; état de SpoolLink ; et `GET /firmware-config/api/capabilities`.
- **API** : RFID avec lectures ponctuelles NTAG213 en lecture seule, planificateur d’impression, résumé et artefacts de calibration, télémétrie de santé, commandes de caméra et vérification avant impression.
- **Objets et ajustements Klipper** : `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats`, ainsi que `phase_stepping_unlocked` et `adaptive_pa_coil` facultatifs.
- **Détection de défauts par IA** : fonctionne avec les deux écrans (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Correctifs rétroportés depuis Snapmaker `u1-klipper` et `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| PR amont | Correctif | Résumé |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Remplace `max(1.0, duty + 0.05)` par `min(1.0, duty + 0.05)` pour que les nouvelles tentatives de chargement de phase 3 augmentent progressivement `0.85` jusqu’à `1.0` au lieu de sauter à `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Conserve la température de buse validée du fichier G-code dans `FLOW_CALIBRATE` même si un autre champ de vitesse est rejeté. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Signale `max_z_velocity` et `max_z_accel` dans l’état `toolhead` lorsqu’ils sont définis sur `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Relève Z avant le premier déplacement XY après la sortie d’un objet ignoré (superposé à `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Conserve le facteur de débit mesuré lorsque le même filament est réintroduit pendant une pause pour épuisement. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copie `result.get("print_stats", {})` avec `dict(...)` pour déclencher les événements de pause et d’annulation sans client WebSocket connecté. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Ajoute les cinq stubs d’analyse U1 `BaseSlicer` manquants pour que les trancheurs autres qu’Orca, comme Cura, ne produisent pas `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Ajoute `X-Request-Id` à `Access-Control-Allow-Headers` dans les réponses CORS de Moonraker. |

Ignorés depuis l’amont Snapmaker : `u1-fluidd` (`1.36.2`, antérieur à `v1.39.0` de ForgeU1), `u1-moonraker#12` (conflit avec `extended-afc` ; `01_fix_unescaped_quotes.patch` retire déjà les guillemets), `u1-moonraker#11` (déjà dans `2.2.0` d’origine), `u1-klipper#19` et `u1-moonraker#16` (marqués pour revue uniquement), `u1-klipper#26` (PR groupée de 198 fichiers), et `u1-klipper#16` (nouvelle tentative de stationnement non testée avec remise à l’origine XY).

Les pages statiques de Filament Manager n’ont pas de `auth_request` nginx, car leur chargement n’envoie pas de jeton Bearer et renverrait `401` avec `force_logins`. Leurs données utilisent toujours le WebSocket Moonraker authentifié.

## Mises à jour des applications et préparation de la version, vague 5 {#wave-5-application-updates-and-release-readiness}

| Composant | Précédent | Mis à jour | Notes |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` accepte la nouvelle navigation `allowlist` réservée à la racine. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Préversion corrective issue du commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Définit `GOTOOLCHAIN=auto`, car `go.mod` nécessite `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatible avec `v1.0.3` et `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR de documentation uniquement `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) s’exécute sur les balises de versionnement sémantique ou sur lancement manuel. Il compile `extended`, `extended-afc` et `extended-multiace`, joint les couches modulaires et le manifeste des applications, puis génère les notes de version depuis [CHANGELOG.md](../CHANGELOG.md) avec les sommes de contrôle.
- `extended-config.py` conserve ses fichiers de verrouillage sous forme de fichiers cachés dans Fluidd.
- `extended-diag` masque aussi les clés `auth` et les identifiants dans les URL.
- `S99cloud` arrête le cgroup OctoEverywhere s’il ne se termine pas dans les 10 s.
- `01-check-ssh-config.patch` refuse les répertoires `.ssh` qui sont des liens symboliques.

Autres points traités : `#981` (mémoire insuffisante dans Firmware Config : pool de lecture, limite cgroup `64M` et `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (codes de sous-type `#999`) et `#792` (option **RFID Reader Power (Slots 3 and 4)**).

## Reprises amont, correctifs et options Firmware Config de la vague 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Compilation et documentation** : compile `rsync 3.2.7` depuis les sources avec OpenSSL 3 (`#970`, `#632`), ajoute des vérifications de shebang, de fins de ligne et d’environnement de compilation ainsi qu’un cache de téléchargement atomique (`#801`), et documente AllMyPrinters (`#1011`), les fichiers de récupération (`#926`) et la compatibilité Wi-Fi (`#877`).
- **Klipper** : verrouillage de l’avance de pression par extrudeur (`#745`), largeurs de ligne en pourcentage dans la calibration du débit et les tâches d’impression (`#824`), délai de démarrage du purificateur (`#989`), verrouillage manuel et vitesse minimale du ventilateur d’extraction (`#851`, `#895`), attente facultative de refroidissement Panda Breath (`#708`, `#552`) et ajustements de `#842`, `#766`, `#735` et `#913`. `14_resonance_tester_debug_shapers.patch` corrige un `TEST_RESONANCES` `TypeError`. Smart Flow Calibration (`#906`, `#556`) est remanié et partage `[save_variables]` avec `multiACE`.
- **Moonraker, authentification et caméra** : prise en charge des métadonnées `#824`, alias de nom d’hôte mDNS (`#975`), et redémarrage et arrêt de l’hôte depuis Fluidd via la couche `sudo` de Desterly (`#783`), refusés avec `409` pendant une impression. OctoEverywhere fonctionne avec Web Authentication (`#752`). Les flux caméra peuvent nécessiter une connexion (`#653`) ; RTSP sur `:8554` et `:8555` reste ouvert.
- **SpoolLink et RFID** : corrige la collision `SET_SPOOL_ID` sur `extended-afc` et supprime les espaces superflus des noms de matériaux et fournisseurs (`#617`), actualise les fiches en cache depuis Spoolman (`#902`), conserve le sous-type du tag (`#366`), peut affecter la bobine sélectionnée dans Fluidd (`#617`) et documente `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID prend en charge les dégradés OpenSpool (`#818`), les matériaux de support Bambu (`#762`) et l’effacement facultatif d’une bobine sans tag (`#999`). Un outil d’écriture facultatif gère les tags OpenSpool NTAG215 et NTAG216 (`#1030`).
- **Système** : nom d’hôte du périphérique (`#979`), omission du flashage des MCU à jour (`#1024`), serveur de contrôle Tailscale personnalisé tel que Headscale (`#517`) et journal de diagnostic SSH sur USB (`#1031`).
- **Langues de l’écran tactile** : polonais, italien et portugais européen (`#1007`, `#917`), sans modifier le binaire `gui` d’origine.

### Nouveaux réglages Firmware Config de la vague 6 {#new-wave-6-firmware-config-settings}

| Section | Clé / ID | Commande | Par défaut |
|---|---|---|---|
| Web | `host_power_actions` | Redémarrage et arrêt de l’hôte depuis Fluidd (`true` / `false`) | `true` |
| Accès distant | `protect_cameras` | Protéger les flux caméra (`true` / `false`) | `false` |
| Accès distant | `vpn_login_server` | URL facultative du serveur de contrôle Tailscale (`LOGIN_SERVER`) | — |
| Réseau | `hostname_mode` / `hostname` | Nom d’hôte (`stock` / `auto` / `override`) | `stock` |
| Réseau | `mdns_hostname_alias` | Alias de nom d’hôte mDNS (`true` / `false`) | `true` |
| Détection du filament | `rfid_tag_writer` | Écriture de tags RFID (`true` / `false`) | `false` |
| Détection du filament | `rfid_clear_stale` | Effacer la bobine sans tag (`true` / `false`) | `false` |
| Composants Snapmaker | `gui_language` | Langue de l’écran tactile (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Intégrations | `skip_current_mcu_flash` | Ignorer le flashage des MCU à jour (`true` / `false`) | `false` |
| Intégrations | `spoolman_cache_reconcile` | Nettoyage du cache des fiches Spoolman (`true` / `false`) | `true` |
| Intégrations | `spoolman_keep_tag_subtype` | Conserver le sous-type du tag (`true` / `false`) | `true` |
| Intégrations | `spoolman_fluidd_assign` | Affecter la bobine sélectionnée dans Fluidd (`true` / `false`) | `false` |
| Intégrations | `panda_wait_cooldown` | Attente de refroidissement Panda Breath (`enabled` / `disabled`) | `enabled` |
| Préférences d’impression | `smart_flow_calibration` | Calibration intelligente du débit (`disabled` / `enabled`) | `disabled` |
| Préférences d’impression | `exhaust_manual_lock` | Verrouillage manuel du ventilateur d’extraction (`disabled` / `enabled`) | `disabled` |
| Préférences d’impression | `exhaust_min_speed` | Vitesse minimale du ventilateur d’extraction (`0` / `10` / `20` / `30`) | `0` |
| Ajustements | `host_temperature_sensor` | Capteur de température de la carte mère (`disabled` / `enabled`) | `disabled` |
| Ajustements | `z_accel` | Accélération Z (`stock` / `300` / `200` / `100`) | `stock` |
| Ajustements | `idle_timeout` | Délai d’inactivité (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Ajustements | `gcode_arcs` | Résolution des arcs (`stock` / `fine`) | `stock` |
| Ajustements | `shaper_graphs` | Graphiques Input Shaper (`disabled` / `enabled`) | `disabled` |

### Finitions de la vague 6.1 et vérification sur `2.2.0.262` d’origine {#wave-61-polish-and-stock-220262-verification}

- **Protection d’alimentation (`08-guard-power-during-print.patch`)** : `/machine/reboot` et `/machine/shutdown` renvoient `409` pendant l’exécution de `systemUpgrade.sh` ou `rk_ota`, même si Klipper est inaccessible ou `protect_active_print` désactivé.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)** : n’enregistre pas `U1.local` en mode de nom d’hôte `stock`, afin d’éviter les collisions entre imprimantes. Dans les autres modes, `U1` d’origine se résout en nom d’hôte système. Les valeurs `mdns_hostname` personnalisées sont toujours enregistrées.
- **Smart Flow Calibration (`15_flow_calibrator_end_result.patch`)** : ignore la calibration uniquement lorsque l’extrudeur cible possède un `current_k` et enregistre la valeur appliquée.
- **Analyse NDEF (`12-add-ntag-raw-tag-access.patch`)** : stricte uniquement lorsque `[components] rfid_tag_writer` est activé, pour que les anciens tags et leurs clones restent lisibles sans cette option.
- **Vérifié sur le système de fichiers racine `2.2.0.262` d’origine (Docker, sans imprimante)** : fichiers de nom d’hôte, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` avec les quatre emplacements caméra protégés, compilation `rsync 3.2.7` sous le chargeur d’origine et correctifs `41-feature-generic-purifier` sur `printer.cfg` et `printer_v2.cfg`.

## Synchronisation amont (`5f58921a`) et mises à jour des applications incluses {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop` fusionné (`5f58921a`)** : inclut `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (après `1.1.5`) : ajoute des correctifs pour l’épuisement sur U1, le sélecteur d’outil de l’écran d’accueil, les grands maillages de plateau et les nouvelles tentatives de reconnexion.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`) : ajoute le module facultatif `snapmaker_purifier` pour les mesures du capot supérieur.
- **Mainsail `v2.20.0` (`#1039`)** : reprend `1f26f66b` par cherry-pick.
- **DragonBreath `v1.1.22`** : restaure la courbe de température NTC d’origine (corrigeant le décalage d’environ 2 °C) et filtre les pics ADC PTC isolés avec une médiane sur 3 échantillons.
- **Rapports de l’outil d’écriture RFID (`#1030`)** : reprend `01f49801` par cherry-pick. `FILAMENT_TAG_PEEK` signale les tags absents et les erreurs de lecture dans la console, sans exception sur l’écran U1, et `FILAMENT_TAG_WRITE` attend jusqu’à `30 s` pour vérifier les tags.
- **Lecture NTAG213 (`#1033`)** : `13-read-ntag213.patch` s’arrête à la page 45 sauf si le tag indique NTAG215 ou NTAG216. Voir [Prise en charge RFID](design/rfid.md).
- **Effacement SpoolLink en cas de tag absent (`#1034`)** : **Clear Spool When Tag Missing** (`[spoolman] clear_missing_card`, par défaut `true`).
- **Documentation de récupération après flashage (`#1037`)** : reprend `37437566` par cherry-pick dans le [guide d’installation](install.md).
- **Clés d’hôte SSH (`30-feature-ssh`)** : refuse une clé d’hôte Ed25519 qui est un lien symbolique et impose `root:root` et `0600`.
- **Mises à jour du micrologiciel du fork uniquement** : les compilations et le hook de démarrage refusent les miroirs amont et `fork_upgrade` vaut `auto` par défaut. Voir [Mise à jour du micrologiciel](firmware_upgrade.md).
- **Mises à jour modulaires séparées du micrologiciel (`04-modular-updates`)** : montage des couches en lecture seule sur un `BASE_VERSION` exact, remplacements d’applications limités aux données, retour arrière après 2 démarrages non confirmés et nettoyage de récupération USB. Voir [Mises à jour modulaires séparées du micrologiciel](modular_updates.md).

## Interface Snapmaker U1 Studio, aide hors ligne et thèmes Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Firmware Configuration](firmware_config.md) remanié avec la palette U1 Studio Dark et Light, une barre de navigation adaptative, une palette de commandes (`/` ou `Ctrl+K`/`⌘K`), des cartes de télémétrie (système, réseau, usure eMMC, mémoire), des filtres par catégorie et éléments modifiés, un schéma `T0–T3` d’échange des supports RFID et un volet d’exécution avec minuteur et journal en direct.
- Ajout de documentation hors ligne, regroupée par `scripts/build_docs_bundle.py` dans `docs-bundle.json` (documentation opérateur et index complet) et `docs-reference.json` (documentation de développement et de conception, chargée à la demande). Un moteur Markdown utilisant uniquement le DOM et protégé contre les XSS l’affiche dans la vue **Help & Docs** et un volet d’aide contextuel.
- Ajout des thèmes U1 Studio pour Fluidd et Mainsail (`[web] theme` : `u1-dark`, `u1-light` ou `stock`, par défaut `u1-dark`). L’arrêt d’urgence reste rouge foncé à contraste élevé, les remplacements utilisateur `.theme/` et `.fluidd-theme/` restent applicables, et les deux applications reçoivent le logo `u1.svg` à 4 têtes.

## Problèmes amont connus de `2.2.0` {#known-220-upstream-issues}

- **Perte de connexion HelixScreen (`#1012`, `#1021`)** : des problèmes amont ouverts signalent des pertes de liaison HelixScreen (`disconnected`) ou des échecs de connexion et de mise à jour sur les compilations continues `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). La vague 4 ajoute `03-fix-klippy-ready-state.patch` dans `12-patch-moonraker` pour corriger la condition de concurrence `notify_klippy_ready` / `_klippy_started` qui exposait `startup` pendant les notifications de disponibilité ; vérifiez HelixScreen sur une imprimante avant d’activer `gui: helixscreen`.
- **Coupures réseau intermittentes (signalements `#973`)** : plusieurs utilisateurs ont signalé des déconnexions Wi-Fi ou réseau toutes les 2 à 3 minutes et des pics de ping supérieurs à `3000 ms` sur les compilations `2.2.0.262`, tandis que d’autres ont signalé une connectivité normale. Vérifiez la stabilité de la connexion sur l’imprimante cible avant les impressions longues.
- **Ajustements TMC et compensation des vibrations moteur (non testé)** : `32-feature-klipper-tweaks` (`tmc_autotune.cfg` et `tmc_current.cfg`) remplace les paramètres des pilotes TMC2240/TMC2209 sur les cartes mères équipées de TMC (masqué sur les cartes `gd32h757` ; voir [Ajustements Klipper](tweaks.md) et [Versions de l’imprimante](design/printer_versions.md)). L’interaction entre ces remplacements et la compensation des vibrations moteur `2.2.0` n’a pas été vérifiée sur matériel.
- **Détection d’amas avec `[camera] internal: paxx12` (non testé)** : lorsque `[camera] internal` vaut `paxx12`, `60-app-camera` lance `lmd` avec `libv4l2-imposter.so` (`1920x1080` NV12 via `/tmp/capture-mipi-raw.sock` et `/dev/video11`). La détection d’amas `2.2.0` d’origine n’a pas été vérifiée avec le service de substitution de caméra `paxx12`.

## Liste de vérification de sécurité de l’imprimante {#printer-safety-verification-checklist}

Effectuez ces vérifications sur une imprimante de test avant d’utiliser une compilation du fork au quotidien.

### Vérifications 1.2.0 en attente {#pending-120-checks}

- Vérifiez la migration des clés SSH et la connexion après redémarrage. Avant de revenir à `1.1.0`, prévoyez un autre moyen de connexion car cette version cherche les clés à leur ancien emplacement.
- Mesurez la fréquence d’images de la caméra interne. Après avoir enregistré les paramètres Wi-Fi, vérifiez que seul `root` peut accéder à `/oem/.hook-tmp` et que le Wi-Fi se reconnecte après redémarrage.

### Vérifications 1.1.0 en attente {#pending-110-checks}

Ces vérifications nécessitent l’accord d’un opérateur et une imprimante physique. Les tests locaux et l’émulation ne peuvent pas les confirmer.

- Vérifiez la connexion Fluidd, les caméras protégées, l’écran distant et Firmware Config lorsque Moonraker fonctionne et lorsqu’il est arrêté. Confirmez la récupération HTTPS et l’authentification client.
- Installez une mise à jour modulaire sur une ancienne Base. Vérifiez la confirmation, le retour arrière après échec de démarrage, la récupération USB, la reconnexion Wi-Fi et les permissions des périphériques USB.
- Comparez la durée des changements d’outil après un échec. Vérifiez l’amorçage, la température de prise d’origine Z précise, l’essuyage, la purge, Smart Flow Calibration et la restauration des ventilateurs après fin et annulation.
- Vérifiez le refroidissement des pilotes sur les cartes compatibles, l’exposition manuelle de la caméra, la détection d’amas sur la buse, les langues de l’écran tactile et la reconnexion HelixScreen.
- Relevez les pics de mémoire au repos et pendant l’impression lors de transferts Syncthing. Comparez la mémoire de l’imprimante avec Ask AI activé et désactivé. Mesurez séparément la mémoire du navigateur.

### Flashage des MCU {#mcu-flashing}

- Confirmez que le profil cible se compile sans décalage ni rejet de correctif (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` et tout profil de mod).
- Conservez une image d’origine ou `.bin` précédente dont le fonctionnement est connu sur une clé USB FAT32 pour la récupération.
- Après la mise à jour locale par USB, vérifiez que `mcu0` et tous les MCU des têtes connectées (`head0`–`head3`) indiquent les versions attendues et que Klipper atteint `ready` sans échec `check-restore` au démarrage.

### Mouvements {#motion}

- Vérifiez la prise d’origine `G28` et les transitions d’amarrage et de désamarrage des quatre têtes, en recherchant les fausses erreurs de détecteur de stationnement (`#938`).
- Testez la pause et la reprise pour un objet ignoré (`#869`), puis le dégagement lors d’une pause et reprise de l’impression par objet avec un objet haut déjà imprimé (`#763`).
- Sur les cartes mères TMC, si vous activez `tmc_autotune.cfg` ou `tmc_current.cfg`, testez de courtes impressions et recherchez les pertes de pas, décalages de couches, bruits ou échauffements anormaux des moteurs avec la compensation des vibrations `2.2.0`. Confirmez que les cartes `gd32h757` ne chargent pas de configurations TMC.

### Chauffage et ventilateurs {#thermal-and-fans}

- Vérifiez l’exactitude des températures du plateau et de la buse à température ambiante et à la consigne, et confirmez que `Heated Bed Type` (`Stock` ou `R3men Graphite Bed`) correspond au matériel installé.
- Vérifiez les changements de vitesse du ventilateur de pièce et les délais `M106`/`M107` pendant les changements d’outil (`#787`).
- Vérifiez `[fan_generic exhaust_fan]` et `[fan_generic circulation_fan]` (`#963`) ainsi que la détection du capot supérieur après les redémarrages de Klipper (`#989`).

### Contrôles avant impression {#print-start-gating}

- Téléversez des fichiers G-code dans des sous-répertoires, notamment avec des guillemets dans les métadonnées de filament du trancheur et des miniatures UFP, puis vérifiez l’analyse des miniatures et des paramètres de démarrage (`#750`, `#960`, `#971`).
- Vérifiez les contrôles de buses mixtes (`#929`) et l’autorisation PCTG `0.2 mm` (`#930`) selon les affectations d’outils attendues.
- Confirmez que `afc-lite` et le mod complet `afc` ne peuvent pas être activés ensemble (`#962`) et vérifiez que les [hooks d’impression Klipper](klipper_hooks.md) se déclenchent sur `PRINT_START`, `PRINT_END` et `CANCEL_PRINT`.

### Perte d’accès SSH {#ssh-lockout}

- Vérifiez que la connexion SSH root existante fonctionne et que les clés publiques sont stockées de manière persistante avant de passer au mode `pubkey_only` (`#937`).
- Testez la connexion par clé dans une nouvelle session de terminal avant de fermer une session root active.
- Confirmez que [Firmware Configuration](firmware_config.md) reste accessible en HTTP si `Reset Extended to Defaults` est nécessaire.

### Affichage {#display}

- Laissez l’écran tactile d’origine se mettre en veille et se réveiller plusieurs fois pour confirmer que l’écran LCD physique récupère sans erreur DRM/IOMMU d’écran noir (`#896`).
- Vérifiez que [l’accès distant à l’écran](remote_screen.md) (`/screen/stream`, `#827`) affiche et actualise les images lorsque le rétroéclairage physique est allumé et éteint.
- Si vous testez HelixScreen, surveillez l’état des liaisons Moonraker et Klipper pendant les redémarrages et les périodes d’inactivité (`#1012`, `#1021`), et laissez `[camera] internal` sur `paxx12` ou `snapmaker` pour que `lmd` démarre.

### Identité du filament {#filament-identity}

- Vérifiez que les quatre emplacements d’alimentation détectent les tags Snapmaker d’origine et OpenRFID après le démarrage et le redémarrage de Klipper (`#1025`), puis vérifiez l’ordre physique des supports et le comportement d’échange (`#942`).
- Vérifiez le décodage des sous-types Snapmaker (codes `#999` 9–18, `Gradient` = 19 et repli sur `Basic` pour les sous-types inconnus).
- Si vous utilisez Spoolman, vérifiez l’expiration du cache des fiches après 14 jours (`#1013`), la récupération après un redémarrage Spoolman (`#748`) et la mise en miroir de l’emplacement des bobines chargées (`#987`).
