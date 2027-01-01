---
title: "Configuration du firmware"
---

# Configuration du firmware {#firmware-configuration}


> Si vous utilisez encore `extended.cfg`, migrez vos paramètres vers `extended2.cfg` ou utilisez Firmware Config. Les mises à niveau depuis ForgeU1 1.0.5 conservent le `extended2.cfg` existant.

Vous pouvez configurer ForgeU1 de deux façons.

1. **Interface web Firmware Config** - Outil web de gestion des paramètres, mises à niveau du firmware et dépannage
2. **extended2.cfg** - Fichier de configuration permettant de personnaliser le comportement du firmware

## Interface web Firmware Config {#firmware-config-web-interface}

Accédez à l'outil Firmware Config à `http://<printer-ip>/firmware-config/`, ou avec **Firmware Config** dans la barre supérieure de Fluidd et Mainsail. Le bouton s'ouvre dans un nouvel onglet. Fluidd l'affiche lorsque la connexion Moonraker sélectionnée utilise le même nom d'hôte que cette page, quel que soit le port, et le masque lorsqu'un autre nom d'hôte est sélectionné.

L'interface comporte cinq vues (**Vue d'ensemble**, **Paramètres**, **Actions**, **Mises à jour et sauvegarde** et **Aide et documentation**) dans une barre de navigation adaptative (en bas sur les petits écrans), avec une recherche unifiée par palette de commandes (`/` ou `Ctrl+K`/`⌘K`), des filtres de catégorie, un bouton **Modifiés uniquement** montrant les paramètres différents de leurs valeurs par défaut, des marqueurs `Idle only` sur les commandes bloquées pendant les impressions, un volet d'aide contextuel (`?` sur les lignes, les dialogues et l'en-tête), et un sélecteur de thème `Auto` / `Dark` / `Light`. Les paramètres à deux options utilisent des boutons radio segmentés ; ceux à trois options ou plus utilisent des listes déroulantes. Tous les éléments et documents sont chargés localement, sans polices, CDN ou scripts externes.

Firmware Config et Filament Manager utilisent par défaut la langue de votre navigateur. Utilisez le sélecteur de langue pour la remplacer. Les deux pages partagent cette préférence (`u1-locale`) dans ce navigateur sur la même origine. L’hébreu utilise une disposition de droite à gauche. Les traductions manquantes et les guides hors ligne utilisent l’anglais. Consultez les guides traduits sur le [site ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config dans la barre supérieure de Fluidd](screenshots/firmware-config-topbar.png) | ![Firmware Config dans la barre supérieure de Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Remarque :** l'interface Firmware Config n'est disponible que lorsque le mode avancé est activé. Sur l'écran tactile de l'imprimante, accédez à **Settings > Maintenance > Advanced Mode**, activez-le, puis redémarrez l'imprimante.

![Vue d'ensemble de Firmware Config](screenshots/firmware-config.png)

### État {#status}

Affiche les informations système, notamment :
- Version du firmware de base
- Version et profil de build
- Emplacement du firmware actif (A/B)
- Nom de l'appareil

### Liens rapides {#quick-links}

Liens dynamiques selon les paramètres actuels :
- **Interface web** - Ouvre Fluidd/Mainsail
- **Caméra interne** - Flux de caméra (lorsque le service `v4l2-mpp` à accélération matérielle est activé)
- **Caméra USB** - Flux de la caméra USB (si activée)
- **Écran distant** - Accès à l'écran distant (si activé)
- **Notifications push** - Paramètres de notification ([Notifications push](notifications.md))

### Paramètres {#settings}

Après un enregistrement, le dialogue attend les paramètres mis à jour. Si l'enregistrement a réussi mais que la page n'a pas pu les recharger, fermez le dialogue et choisissez **Actualiser** au lieu de répéter la modification. Les demandes d'actualisation expirent après 30 secondes. Les actions et leurs demandes de confirmation deviennent disponibles au chargement de chaque liste.

Modifiez les paramètres directement depuis l'interface web :

| Paramètre | Options | Description |
|---------|---------|-------------|
| Interface | Fluidd, Mainsail | Alterne entre les interfaces web |
| Thème web | Snapmaker U1 sombre, Snapmaker U1 clair, Origine | Choisit le thème Snapmaker U1 Studio pour Fluidd et Mainsail (`[web] theme`, par défaut `u1-dark`). Rechargez Fluidd ou Mainsail après le changement ; **Origine** restaure les préférences natives de l'application |
| Exiger une connexion (Fluidd uniquement) | Activé, désactivé | Exige une connexion pour accéder à l'API Moonraker |
| Règles des périphériques USB | Désactivé, activé | Applique les [autorisations série USB ou les paramètres d'alimentation du concentrateur](data_persistence.md#usb-device-rules) au démarrage sans activer le mode de débogage de l'écran tactile |
| Certificat HTTPS | Désactivé, autosigné, manuel, ACME | Configure [HTTPS et les certificats clients facultatifs](https.md) |
| Syncthing | Désactivé, activé | [Synchronise les dossiers sélectionnés](syncthing.md) avec les appareils associés |
| Demander à l'IA | Désactivé, activé | Affiche l'[assistant de navigateur en lecture seule](assistant.md) |
| Exposition de la caméra interne | Automatique, manuel | Sélectionne le contrôle d'exposition de la caméra interne à accélération matérielle |
| Caméra interne | Accélération matérielle (v4l2-mpp), Snapmaker, désactivé | Sélectionne le service de caméra (valeur INI `paxx12` conservée pour compatibilité) |
| Résolution de la caméra interne | 1080p30, 1080p25, 1080p15, 1080p5 | Fréquence d'images de la caméra interne (service `v4l2-mpp` uniquement ; résolution fixée à 1080p pour la détection par IA) |
| Flux RTSP de la caméra | Activé, désactivé | Active le flux RTSP |
| Caméra USB | Activé, désactivé | Active la prise en charge de la caméra USB |
| Résolution de la caméra USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Résolution et fréquence d'images de la caméra USB (service `v4l2-mpp` uniquement) |
| Écran distant | Activé, désactivé | Active l'accès à l'écran distant |
| Protéger les impressions actives | Activé, désactivé | Refuse les modifications Firmware Config et les demandes de redémarrage ou d'arrêt de l'hôte depuis Fluidd/Mainsail qui arrêteraient une impression active ([détails](#protect-active-prints)) |
| Restauration de la configuration étendue | Activé, désactivé | Affiche la section de sauvegarde et de restauration ([détails](#backup-and-restore)) |
| Redémarrage et arrêt de l'hôte depuis Fluidd | Activé, désactivé | Autorise les boutons de redémarrage et d'arrêt de l'hôte dans Fluidd et Mainsail via l'outil `sudo` autorisé |
| Protéger les flux de caméra | Activé, désactivé | Exige une connexion Moonraker pour `/webcam/` à `/webcam4/` (Fluidd uniquement ; RTSP `:8554`/`:8555` contourne nginx) |
| Exportateur de métriques Klipper | Activé, désactivé | Active les métriques Prometheus |
| Fournisseur VPN | Aucun, Tailscale | Active l'accès distant VPN (expérimental), avec URL facultative de serveur de contrôle personnalisé (Headscale) |
| Cloud | Aucun, OctoEverywhere | Active l'accès distant cloud (expérimental) ; fonctionne avec l'authentification web |
| Réseau | Nom d'hôte, alias mDNS du nom d'hôte | Configure le nom d'hôte DHCP/système ([nom d'hôte](hostname.md)) et l'annonce `<mdns_hostname>.local` |
| Composants Snapmaker | Détection du filament, écriture de tags RFID, effacement des bobines sans tag, type de plateau chauffant, alimentateurs de filament, interface tactile (expérimental), langue de l'écran tactile | Sélectionne les composants matériels et d'interface Snapmaker intégrés ([traductions](touchscreen_translations.md)) |
| Intégrations | Mise à niveau du firmware, ignorer le flashage des MCU à jour, AFC Lite via Fluidd/Mainsail, intégration Spoolman, stockage des tags Spoolman, nettoyage du cache de cartes Spoolman, conserver le sous-type du tag, attribuer la bobine sélectionnée dans Fluidd, chauffage d'enceinte PandaBreath / DragonBreath (et option d'attente du refroidissement) | Intégrations facultatives d'accessoires et de services |
| Préférences d'impression | Forcer la calibration du maillage du plateau, traitement des objets pour le maillage adaptatif, forcer le timelapse, pause sécurisée en impression par objet, calibration intelligente du débit, verrouillage manuel du ventilateur d'extraction, vitesse minimale du ventilateur d'extraction | Préférences de comportement d'impression ([ajustements](tweaks.md)) |
| Ajustements | Vitesse maximale, TMC AutoTune, courant TMC réduit, puissance du lecteur RFID (emplacements 3 et 4), capteur de température de la carte mère, accélération Z, délai d'inactivité, résolution des arcs, graphiques Input Shaper, hooks du cycle de vie Klipper, désactiver la mise en veille Wi-Fi | Ajustements Klipper expérimentaux ([ajustements](tweaks.md)) |
| Dépannage | Contournement d'une tête défectueuse | Contournement temporaire de la thermistance d'une tête afin de continuer à utiliser les autres têtes ([faulty_toolhead](faulty_toolhead.md)) |

![Paramètres de Firmware Config](screenshots/firmware-config-settings.png)

Les modifications sont appliquées immédiatement et les services concernés sont redémarrés.

Firmware Config exécute une modification à la fois. Toute modification lancée pendant une autre est refusée avec `Another operation is already in progress`. Une modification commencée s'exécute jusqu'au bout, même si vous fermez la page.

### Protéger les impressions actives {#protect-active-prints}

Pendant une impression en cours ou en pause, Firmware Config et Moonraker refusent :

- Les mises à niveau du firmware depuis une URL ou un fichier
- La restauration d'une sauvegarde de configuration étendue
- **Redémarrer Klipper** et **Redémarrer le système**
- Les demandes de redémarrage et d'arrêt de l'hôte depuis Fluidd et Mainsail (Moonraker renvoie HTTP `409`)
- **Réinitialiser les paramètres étendus**, **Réinitialiser les paramètres étendus et restaurer le firmware de sauvegarde** et **Passer au firmware de sauvegarde**
- Les autres paramètres et actions marqués `block_while_printing: true` dans leur fichier YAML

Les paramètres sans ce marqueur redémarrent toujours les services pendant une impression. Firmware Config demande l'état de l'impression à Moonraker. Si Moonraker ne répond pas dans les 2 secondes, la modification est autorisée, afin de pouvoir réparer une imprimante dont la configuration est défectueuse.

Pour effectuer malgré tout ces modifications pendant une impression, réglez **Protéger les impressions actives** sur **Désactivé**.

### Puissance du lecteur RFID (emplacements 3 et 4) {#rfid-reader-power-slots-3-and-4}

Conservez **Origine** si tous vos tags sont lus correctement. Les emplacements 3 et 4 partagent un lecteur et, lorsqu'une bobine étiquetée occupe l'emplacement 4, l'emplacement 3 peut ne pas être lu ou afficher le filament de l'emplacement 4. Dans ce cas, choisissez **Réduite**, ce qui ramène la puissance du lecteur des emplacements 3 et 4 à environ un quart. Les deux changent ensemble, car réduire seulement l'emplacement 3 a empêché la lecture de l'emplacement 4 chez un utilisateur. Les emplacements 1 et 2 ne sont jamais modifiés.

Si un emplacement cesse alors de lire son propre tag, revenez à **Origine** et vérifiez le placement du tag.

Pour vérifier une modification :

1. Chargez une bobine étiquetée sur les emplacements 3 et 4.
2. Ouvrez la page Filament et appuyez plusieurs fois sur **Lire les tags des bobines**. La modification du réglage redémarre les lecteurs ; les tags doivent donc être relus.
3. Répétez avec uniquement la bobine de l'emplacement 3, puis uniquement celle de l'emplacement 4.

Chaque emplacement doit afficher son propre filament à chaque fois. Détails : [Puissance du lecteur RFID](design/rfid.md#rfid-reader-power).

### Dépannage {#troubleshooting}

Actions disponibles :
- **Afficher la version des MCU** - Affiche les versions du firmware des microcontrôleurs
- **Collecter les journaux système** - Génère et télécharge les journaux système pour le débogage
- **Exporter la sauvegarde de configuration étendue** - Télécharge la configuration étendue ([détails](#backup-and-restore))
- **Redémarrer Klipper** - Redémarre le service Klipper
- **Redémarrer Moonraker** - Redémarre le service Moonraker
- **Redémarrer le système** - Redémarre l'imprimante
- **Annuler les modifications** - Supprime les modifications de configuration et désactive la persistance des données
- **Restaurer le firmware de sauvegarde** - Restaure la version précédente du firmware

### Raccourcis clavier {#keyboard-shortcuts}

Lorsque le focus est hors des champs de texte, sélecteurs et compositions IME :

| Raccourci | Action |
| --- | --- |
| `/` ou `Ctrl+K` / `⌘K` | Ouvre la recherche unifiée dans les paramètres, actions et documents |
| `?` | Ouvre le volet d'aide contextuel de la page actuelle |
| `ArrowUp` / `ArrowDown` | Parcourt les résultats de recherche de la palette de commandes |
| `Home` / `End` | Passe au premier ou au dernier résultat de recherche |
| `Enter` | Ouvre le résultat de recherche sélectionné |
| `Escape` | Ferme le volet, la fenêtre modale ou la palette de commandes au premier plan |

### Sauvegarde et restauration {#backup-and-restore}

**Exporter** télécharge `extended-config-backup.tar.gz`, une copie du dossier `extended` contenant `extended2.cfg` et les fichiers de `klipper/` et `moonraker/`. Elle contient les mots de passe et jetons stockés dans ces fichiers : ne la partagez donc pas publiquement. Les ajustements qui sont des liens vers des fichiers du firmware sont enregistrés sous forme de copies. Après restauration, ils restent tels qu'ils étaient dans la sauvegarde et les mises à niveau du firmware ne les mettent plus à jour. Pour relier à nouveau un tel ajustement, désactivez-le puis activez-le. La sauvegarde exclut les liens symboliques qui pointent vers autre chose que des fichiers de `extended/` ou `/usr/local/share/`, ainsi que les liens physiques vers des fichiers appartenant à un autre utilisateur.

Pour restaurer une sauvegarde :

1. Sélectionnez le fichier `.tar.gz` et appuyez sur **Restaurer**
2. Le dossier `extended` actuel est renommé en `extended.backup.N` et la sauvegarde prend sa place
3. Redémarrez l'imprimante

Le fichier peut atteindre 10 MB, et jusqu'à 10 MB après décompression, avec au plus 500 entrées et 2 MB par fichier. Les archives contenant des liens, des fichiers de périphérique ou des chemins hors du dossier sont refusées et la configuration actuelle reste inchangée.

Réglez **Restauration de la configuration étendue** sur **Désactivé** pour masquer la section et refuser les fichiers de restauration envoyés.

### Mise à niveau du firmware {#firmware-upgrade}

Mettez à niveau le firmware avec l'une des deux méthodes suivantes :

**Télécharger depuis une URL :**
1. Saisissez l'URL du firmware
2. Cliquez sur « Télécharger et mettre à niveau »
3. Le système télécharge et installe le firmware

**Envoyer un fichier :**
1. Sélectionnez ou faites glisser un fichier de firmware
2. Cliquez sur « Envoyer et mettre à niveau »
3. Le fichier est envoyé et installé

Le système redémarre automatiquement après une mise à niveau réussie.

## Fichier de configuration (extended2.cfg) {#configuration-file-extended2cfg}

Pour une configuration avancée, modifiez directement le fichier de configuration.

### Emplacement du fichier {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Modification du fichier de configuration {#editing-the-configuration-file}

Le fichier `extended2.cfg` est créé automatiquement par le firmware.

Certaines options de Firmware Config, comme les ajustements et les outils de dépannage, installent des fichiers dans `extended/klipper/` ou `extended/moonraker/` au lieu d'écrire dans `extended2.cfg`.

#### Via Fluidd/Mainsail {#via-fluiddmainsail}

1. Sur l'imprimante, accédez à **Settings > Maintenance > Advanced Mode** et activez-le
2. Ouvrez Fluidd ou Mainsail dans votre navigateur web (`http://<printer-ip>`)
3. Accédez à l'onglet **Configuration**
4. Accédez au répertoire `extended` et ouvrez `extended2.cfg`
5. Ajoutez ou modifiez vos options de configuration (voir ci-dessous)
6. Enregistrez le fichier
7. Redémarrez l'imprimante

#### Via SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Après l'enregistrement, redémarrez l'imprimante.

### Options de configuration {#configuration-options}

#### [web] {#web}

**frontend** - Sélection de l'interface web (une seule peut être active)
- `fluidd` (par défaut) - Interface web Fluidd
- `mainsail` - Interface web Mainsail

**firmware_config** - Active ou désactive l'interface web Firmware Config
- `true` (par défaut) - Firmware Config disponible à `/firmware-config/` lorsque le mode avancé est activé
- `false` - Firmware Config désactivé même lorsque le mode avancé est activé

**remote_screen** - Active l'accès à l'écran distant à `http://<printer-ip>/screen/`
- `true` - Active l'affichage et le contrôle tactile de l'écran distant dans le navigateur web
- `false` (par défaut) - Accès à l'écran distant désactivé

Remarque : l'écran distant nécessite une configuration Moonraker supplémentaire. Consultez [Accès à l'écran distant](remote_screen.md) pour la configuration complète.

**protect_active_print** - Refuse les modifications Firmware Config qui arrêteraient une impression active
- `true` (par défaut) - Voir [Protéger les impressions actives](#protect-active-prints)
- `false` - Les autorise

**config_restore** - Restaure une sauvegarde de configuration étendue dans Firmware Config
- `true` (par défaut) - Voir [Sauvegarde et restauration](#backup-and-restore)
- `false` - Masque la section et refuse les fichiers de restauration envoyés

**host_power_actions** - Autorise les actions de redémarrage et d'arrêt de l'hôte depuis Fluidd et Mainsail
- `true` (par défaut) - Crée `/run/host-power-actions.enabled` afin que `/usr/bin/sudo` autorise `reboot`, `poweroff` et `halt`
- `false` - Supprime le fichier de contrôle afin que l'outil refuse les commandes d'alimentation de l'hôte

**protect_cameras** - Exige une connexion Moonraker pour `/webcam/` à `/webcam4/`
- `true` - Applique `auth_request /webcam_auth_check;` aux emplacements webcam du site nginx actif (Fluidd uniquement ; RTSP sur `:8554` et `:8555` contourne nginx)
- `false` (par défaut) - Laisse les points d'accès HTTP des webcams accessibles sans connexion

#### [camera] {#camera}

**internal** - Sélection du service de caméra interne (un seul peut être actif)
- `paxx12` (par défaut) - Service de caméra v4l2-mpp à accélération matérielle avec WebRTC et timelapse
- `snapmaker` - Service de caméra natif Snapmaker
- `none` - Désactive la caméra interne

**internal_resolution** - Fréquence d'images de la caméra interne (service `v4l2-mpp` uniquement ; résolution fixée à 1080p pour la détection par IA)
- `1080p30`, `1080p25` (par défaut), `1080p15`, `1080p5`

**usb** - Sélection du service de caméra USB
- `paxx12` - Active la caméra USB avec le service `v4l2-mpp` à accélération matérielle à `http://<printer-ip>/webcam2/`
- `none` (par défaut) - Caméra USB désactivée

**usb_resolution** - Résolution et fréquence d'images de la caméra USB (service `v4l2-mpp` uniquement)
- `1080p30`, `1080p25` (par défaut), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Active la prise en charge du flux RTSP (service `v4l2-mpp` uniquement)
- `true` - Active le flux RTSP à `rtsp://<printer-ip>:8554/stream` (interne) et `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (par défaut) - Flux RTSP désactivé

**logs** - Destination des journaux du service de caméra
- `syslog` - Active la journalisation dans `/var/log/messages`

#### [components] {#components}

**rfid** - Système de détection des tags de filament
- `snapmaker` (par défaut) - Lecteur RFID intégré de Snapmaker
- `external` - Désactive les lecteurs intégrés (utile pour les lecteurs externes)
- `openrfid` - Détection alternative avec prise en charge étendue des bobines et tags
- `openrfid-generic` - Identique à openrfid, présente tous les fabricants de bobines comme génériques

Consultez [Détection alternative du filament](design/rfid.md#enabling-openrfid) pour les instructions de configuration.

**rfid_tag_writer** - Active les commandes d'écriture de tags OpenSpool NTAG215/216 (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Charge `filament_tag_writer` dans Klipper
- `false` (par défaut) - Laisse l'écriture de tags désactivée

**rfid_clear_stale** - Efface les informations de bobine enregistrées lorsqu'aucun tag ne répond au chargement ou au démarrage de Klipper
- `true` - Traite `FM175XX_CARD_ACTIVATE_ERR` au chargement ou au démarrage comme un effacement (les modifications manuelles sont conservées)
- `false` (par défaut) - Conserve les informations de bobine enregistrées précédemment

**skip_current_mcu_flash** - Ignore le flashage des MCU exécutant déjà la version cible du firmware pendant `upgrade_all`
- `true` - Ignore le flashage du MCU principal et des MCU des têtes lorsque `get_mcu_version` correspond à `MCU_DESC` (voir [Canaux de mise à niveau du firmware](firmware_upgrade.md))
- `false` (par défaut) - Flashe tous les MCU comme le firmware d'origine

**gui_language** - Langue de l'interface tactile d'origine
- `stock` (par défaut) - Langues du firmware d'origine
- `pl-PL`, `it-IT`, `pt-PT` - Traduction fournie affichée à la place de l'anglais, voir [Traductions de l'écran tactile](touchscreen_translations.md)

Vous pouvez aussi [téléverser une langue personnalisée pour l’écran tactile](touchscreen_translations.md#uploading-a-language). La langue de l’écran tactile est indépendante de la préférence du navigateur.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Tête de secours](backup_toolhead.md) quand une bobine se bloque ou se vide
- `none` - Comportement d’origine (par défaut)
- `auto` - Passe à une tête avec un filament compatible
- `screen` - Permet en plus de choisir une tête de secours sur l’écran tactile

#### [rfid_power] {#rfid_power}

**slot34** - Puissance du lecteur RFID des emplacements 3 et 4
- `stock` (par défaut) - Puissance de la configuration d'origine (`medium` pour l'emplacement 3 sur certaines cartes, sinon pleine puissance)
- `reduced` - Environ 25 % de la puissance d'origine pour les emplacements 3 et 4

Voir [Puissance du lecteur RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Active l'accès distant SSH via dropbear
- `true` - Active l'accès SSH (connexion par mot de passe et clé publique)
- `pubkey_only` - Active l'accès SSH uniquement par clé publique (connexion par mot de passe désactivée)
- `false` (par défaut) - SSH désactivé

Consultez [Accès SSH](ssh_access.md) pour les détails sur les clés autorisées et les clés d'hôte.

**vpn** - Fournisseur VPN pour l'accès distant (un seul peut être actif)
- `none` (par défaut) - VPN désactivé
- `tailscale` - Connectez-vous à votre Tailnet via [Tailscale](https://tailscale.com)

**vpn_login_server** - URL facultative d'un serveur de contrôle Tailscale personnalisé (par exemple Headscale), transmise sous `--login-server` à `tailscale up`

Consultez [Accès distant VPN](vpn.md) pour les instructions de configuration.

**cloud**
- `none` (par défaut) - Aucun fournisseur cloud activé.
- `octoeverywhere` - Accès distant [OctoEverywhere.com](https://octoeverywhere.com) (lit la clé API de Moonraker via `moonraker.sock` lorsque l'authentification web est activée)

Consultez [Clouds pour l'impression 3D](cloud.md) pour les instructions de configuration.

#### [network] {#network}

**wlan_powersave_disable** - Désactive l'économie d'énergie Wi-Fi
- `true` (par défaut) - Désactive l'économie d'énergie Wi-Fi
- `false` - Conserve le comportement d'économie d'énergie Wi-Fi d'origine

**hostname_mode** - Mode du nom d'hôte DHCP et système (voir [Nom d'hôte de l'imprimante](hostname.md))
- `stock` (par défaut) - Conserve le nom d'hôte d'origine `U1` et ne lance pas le service de surveillance du renommage
- `auto` - Synchronise le nom d'hôte avec le nom de l'imprimante
- `custom` - Utilise `[network] hostname`

**hostname** - Nom d'hôte RFC 1123 personnalisé (1 à 63 caractères) utilisé lorsque `hostname_mode` vaut `custom`

**mdns_hostname_alias** - Annonce aussi `<mdns_hostname>.local` comme service mDNS `_http._tcp` à côté de l'enregistrement mDNS du numéro de série
- `true` (par défaut) - Annonce l'alias lorsqu'il est valide et différent du nom basé sur le numéro de série
- `false` - Annonce uniquement l'enregistrement d'origine du numéro de série

#### [runtime] {#runtime}

**service_supervisor** - Redémarre les services ForgeU1 en cas de panne
- `true` (par défaut) - Exécute Firmware Config et les autres services pris en charge sous `fake-service`
- `false` - Les démarre directement

#### [monitoring] {#monitoring}

**klipper_exporter** - Active l'exportateur de métriques Prometheus pour Klipper
- `:9101` - Active les métriques à `http://<printer-ip>:9101/metrics`
- Format personnalisé : `[host]:port` (par exemple `127.0.0.1:9101`, `:8080`)
- Non défini (par défaut) - Exportateur Klipper désactivé

Consultez [Surveillance](monitoring.md) pour l'intégration avec Grafana, Home Assistant ou DataDog.

#### [spoolman] {#spoolman}

Géré par Firmware Config sous **Paramètres → Intégrations**. Les clés facultatives comprennent `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` et `fluidd_assign`. Consultez [Intégration Spoolman](spoolman.md) pour plus de détails.

### Exemple de configuration {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Identifier les paramètres personnalisés {#identifying-customized-settings}

Lorsque vous modifiez un fichier de configuration, le système crée automatiquement un fichier `.default` à côté, contenant les valeurs d'origine par défaut. Par exemple, si vous personnalisez `extended2.cfg`, vous trouverez `extended2.cfg.default` dans le même répertoire.

Cela facilite les opérations suivantes :
- Voir les fichiers que vous avez personnalisés
- Comparer vos modifications aux valeurs par défaut
- Restaurer les valeurs par défaut si nécessaire

Les fichiers `.default` sont mis à jour à chaque démarrage pour refléter les valeurs par défaut du firmware actuel.

## Remarques importantes {#important-notes}

- Après modification de `extended2.cfg`, redémarrez l'imprimante pour appliquer les changements
- Le fichier utilise un format INI avec des sections telles que `[camera]` et `[web]`
- Les lignes commençant par `#` sont des commentaires ignorés
- Si `extended2.cfg` contient une ligne qui ne peut pas être analysée, les services utilisent leurs paramètres par défaut jusqu'à sa correction
- Un seul service de caméra peut être actif à la fois pour la caméra interne
- Une seule interface web peut être active à la fois
- De nombreux paramètres Firmware Config mettent à jour `extended2.cfg`, mais certaines options
  gèrent les fichiers dans `extended/klipper/` ou `extended/moonraker/`

## Récupération et réinitialisation {#recovery--reset}

### Réinitialiser la configuration {#reset-to-default-configuration}

Pour restaurer la configuration étendue par défaut, supprimez ou renommez le dossier `extended` dans l'onglet Configuration de Fluidd/Mainsail, puis redémarrez.

### Récupération du mot de passe {#password-recovery}

Si vous avez oublié votre mot de passe administrateur Moonraker alors que l'option de connexion/mot de passe obligatoire (Fluidd uniquement) est activée :

1. Créez un fichier vide nommé `extended-recover.txt` sur une clé USB
2. Insérez la clé USB dans l'imprimante
3. Redémarrez l'imprimante
4. La configuration étendue, y compris les paramètres d'authentification, sera sauvegardée et réinitialisée
5. Retirez la clé USB
6. Réactivez l'option de connexion/mot de passe obligatoire (Fluidd uniquement) dans Firmware Config pour générer un nouveau mot de passe administrateur

**Important :** la méthode `extended-recover.txt` réinitialise TOUTE la configuration étendue, pas seulement l'authentification. Vos autres paramètres (caméra, VPN, etc.) seront aussi réinitialisés.

### Récupération après des problèmes de configuration {#recovery-from-configuration-issues}

Si une configuration invalide bloque Moonraker (l'imprimante ne se connecte pas au Wi-Fi) :

1. Créez un fichier vide nommé `extended-recover.txt` sur une clé USB
2. Insérez la clé USB dans l'imprimante
3. Redémarrez l'imprimante
4. La configuration étendue sera sauvegardée dans `extended.backup.N` puis réinitialisée
5. Retirez la clé USB (le fichier de récupération sera automatiquement supprimé)

Sous Windows, si « Masquer les extensions des fichiers dont le type est connu » est activé, le fichier peut être enregistré sous `extended-recover.txt.txt`. Les deux noms sont reconnus.

L'imprimante doit pouvoir supprimer `extended-recover.txt` et `full-recover.txt`. Si la clé USB est protégée en écriture, la récupération est ignorée, car elle se répéterait à chaque démarrage.

**Important :** `extended-recover.txt` et `full-recover.txt` réinitialisent tous deux `[remote_access]` `ssh` à `false`. Si la configuration initiale ne peut pas se terminer, l'accès SSH est bloqué sauf si vous placez aussi `enable-ssh.txt` sur la clé USB (voir [Réactiver SSH par USB](#re-enabling-ssh-via-usb)).

### Récupération complète {#full-recovery}

Si la réinitialisation étendue ci-dessus ne suffit pas, par exemple si une modification persistante ou l'indicateur `/oem/.debug` maintient un état défectueux après redémarrage, utilisez la récupération complète. En plus de réinitialiser la configuration étendue, elle supprime `/oem/.printer_data` et `/oem/.debug`, puis redémarre afin que l'overlay (`S01aoverlayfs`) et les données de l'imprimante (`S48setup-lava-env`) soient reconstruits à partir des valeurs par défaut au démarrage suivant.

1. Créez un fichier vide nommé `full-recover.txt` sur une clé USB
   (`full-recover.txt.txt` est aussi reconnu)
2. Insérez la clé USB dans l'imprimante
3. Redémarrez l'imprimante
4. L'imprimante supprime le fichier de récupération, efface les indicateurs de persistance et de débogage,
   marque la configuration étendue pour réinitialisation et redémarre
5. Retirez la clé USB

**Important :** la récupération complète réinitialise TOUTE la configuration étendue (y compris `[remote_access]` `ssh` à `false`) et efface les modifications persistantes et les données de l'imprimante. Ne l'utilisez que lorsqu'une réinitialisation normale par `extended-recover.txt` ne résout pas le problème.

### Réactiver SSH par USB {#re-enabling-ssh-via-usb}

`extended-recover.txt` et `full-recover.txt` réinitialisent tous deux `[remote_access]` `ssh` dans `extended2.cfg` à `false`, ce qui bloque SSH si la configuration initiale ne peut pas se terminer. Pour activer SSH au démarrage sans écran tactile ni interface web :

1. Créez un fichier vide nommé `enable-ssh.txt` sur une clé USB FAT32
   (`enable-ssh.txt.txt` est aussi reconnu sous Windows lorsque les extensions de fichiers sont masquées)
2. Insérez la clé USB dans l'imprimante
3. Redémarrez l'imprimante
4. Au démarrage, `S49extended-config` définit `[remote_access]` `ssh` à `true` dans
   `extended2.cfg`, écrit le résultat et les adresses IPv4 actuelles dans `/mnt/udisk/enable-ssh-log.txt` et ne supprime le fichier déclencheur que si la mise à jour réussit et que la relecture de `[remote_access]` `ssh` donne `true` ; sinon `enable-ssh.txt` reste sur la clé USB et le journal enregistre l'erreur et suggère `extended-recover.txt`.
5. L’imprimante attend en arrière-plan jusqu’à 90 secondes que Dropbear réponde et qu’une adresse IPv4 soit attribuée. Dans le journal, `dropbear` indique si le service répond et `ssh_enable` si le réglage a été appliqué. Patientez 2 minutes complètes avant de retirer la clé USB.

Vous pouvez placer `enable-ssh.txt` à côté de `extended-recover.txt` (ou `full-recover.txt`) sur la même clé USB pour réinitialiser la configuration et garder SSH activé après récupération.

### Extensions personnalisées installées par SSH {#custom-extensions-installed-via-ssh}

Les méthodes de récupération ci-dessus ne réinitialisent que les modifications effectuées via la configuration étendue prise en charge. L'installation d'extensions ou modifications tierces par SSH (par exemple [helixscreen](https://github.com/prestonbrown/helixscreen)) écrit des fichiers hors de ce mécanisme ; ni `extended-recover.txt` ni `full-recover.txt` ne garantit donc leur annulation. Ces modifications peuvent endommager le système et, dans certains cas, rendre la récupération très difficile.

N'installez des extensions personnalisées par SSH que si vous comprenez les risques et savez restaurer l'imprimante. En cas de problème, essayez la récupération dans cet ordre :

1. `extended-recover.txt` — réinitialise uniquement la configuration étendue
2. `full-recover.txt` — efface aussi les modifications persistantes, les données de l'imprimante et l'indicateur de débogage
   puis redémarre
3. Reflashez le firmware d'origine ou ForgeU1 (voir [Guide d'installation](install.md)) si
   aucune des deux méthodes de récupération ne résout le problème

## Documentation associée {#related-documentation}

- [Prise en charge des caméras](camera_support.md) - Fonctions de caméra et flux WebRTC
- [Inclusions personnalisées Klipper et Moonraker](klipper_includes.md) - Ajouter des fichiers de configuration personnalisés
- [Hooks d'impression Klipper](klipper_hooks.md) - Réagir aux événements du cycle de vie d'une impression via des macros de hook
- [Persistance des données](data_persistence.md) - Comprendre le stockage persistant
- [Accès distant VPN](vpn.md) - Accès distant sécurisé via Tailscale
- [Chauffage d'enceinte Panda Breath](panda_breath.md) - Intégration BIQU Panda Breath avec Klipper
