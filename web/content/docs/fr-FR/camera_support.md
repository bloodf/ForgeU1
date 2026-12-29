---
title: "Prise en charge des caméras"
---

# Prise en charge des caméras {#camera-support}


ForgeU1 inclut la prise en charge des caméras avec accélération matérielle et diffusion WebRTC.

## Fonctionnalités {#features}

- Système de caméra à accélération matérielle (Rockchip MPP/VPU) avec diffusion WebRTC
- Prise en charge de la caméra interne MIPI CSI et des caméras USB
- Diffusion WebRTC à faible latence (meilleures qualité et performances)
- Détection des caméras USB à chaud
- Préréglages configurables de résolution et de fréquence d’images (service `v4l2-mpp` uniquement)
- Commandes de caméra web avec persistance des paramètres
- Prise en charge facultative de la diffusion RTSP
- Compatible avec la détection par IA et les fonctions Snapmaker Cloud

## Accéder aux caméras {#accessing-cameras}

### Caméra interne {#internal-camera}

Accès à : `http://<printer-ip>/webcam/`

La caméra interne est automatiquement configurée et activée.

### Caméra USB {#usb-camera}

Accès à : `http://<printer-ip>/webcam2/`

Les caméras USB doivent d’abord être activées. Consultez [Configuration d’une caméra USB](#usb-camera-configuration) ci-dessous.

## Commandes de caméra {#camera-controls}

**Remarque : les commandes de caméra et la diffusion RTSP sont disponibles uniquement avec le service de caméra Hardware Accelerated (`v4l2-mpp`).**

Le service de caméra `v4l2-mpp` comprend une interface web permettant de régler les paramètres en temps réel. Les commandes disponibles dépendent des capacités de votre caméra.

### Accéder aux commandes de caméra {#accessing-camera-controls}

Les commandes sont accessibles à :
- Caméra interne : `http://<printer-ip>/webcam/control`
- Caméra USB : `http://<printer-ip>/webcam2/control`

Lorsque la caméra correspondante est réglée sur **Hardware Accelerated (`v4l2-mpp`)** (`paxx12` dans `extended2.cfg`), Firmware Config affiche aussi les liens rapides **Internal Camera Controls** et **USB Camera Controls** à côté des liens de flux.

Pour redémarrer les services de flux caméra `v4l2-mpp` activés (`S99v4l2-mpp-mipi` et `S99v4l2-mpp-usb`) sans redémarrer l’imprimante, lancez **Restart Camera Streams** sous **Actions → Services** dans Firmware Config.

### Persistance des paramètres {#settings-persistence}

Les paramètres de caméra sont automatiquement conservés après redémarrage :
- Caméra interne : `/oem/printer_data/config/extended/camera/case.json`
- Caméra USB : `/oem/printer_data/config/extended/camera/usb.json`

Pour rétablir les paramètres par défaut, supprimez le fichier JSON correspondant et redémarrez l’imprimante.

## Configuration {#configuration}

### Sélection de la caméra interne {#internal-camera-selection}

Par défaut, ForgeU1 utilise un service de caméra personnalisé à accélération matérielle (`paxx12` / `v4l2-mpp`).

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Camera et choisissez votre service de caméra interne ou désactivez-le (les changements de pilote et de mode de flux sont bloqués pendant l’impression) :
- **Hardware Accelerated (`v4l2-mpp`)** (valeur INI `paxx12` pour la compatibilité) arrête `S90lmd`, redémarre `S99v4l2-mpp-mipi`, redémarre `S90lmd` afin que `20-camera-selection.sh` précharge `libv4l2-imposter.so` et maintienne l’écran tactile actif, puis redémarre Moonraker.
- **Snapmaker** (`snapmaker`) arrête `S99v4l2-mpp-mipi`, redémarre `S90lmd` sur le chemin de caméra d’origine, puis redémarre Moonraker afin que `/etc/hooks/moonraker.d/14-internal-camera.sh` efface `[webcam case]` de `02_internal_camera.cfg` au lieu de laisser une entrée de webcam bloquée en connexion.
- **Disabled** (`none`) demande une confirmation, écrit `[camera] internal: none` dans `extended2.cfg`, efface `[webcam case]` de `02_internal_camera.cfg` et arrête `S99v4l2-mpp-mipi` et `S90lmd`. L’arrêt de `lmd` éteint l’écran tactile (y compris HelixScreen) et désactive la détection de défauts par IA après redémarrage jusqu’à la réactivation de la caméra interne.

Lorsque `camera-internal` vaut `paxx12` ou `paxx12-ai`, **Internal Camera Stream Mode** (`camera-internal-stream-mode`) apparaît aussi dans la section Camera avec les options `WebRTC` (par défaut), `H.264` et `MJPEG`. Sa modification enregistre `[camera] internal_stream_mode` dans `extended2.cfg` et redémarre Moonraker afin que `/etc/hooks/moonraker.d/14-internal-camera.sh` mette à jour sur place l’unique entrée `[webcam case]` dans `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` sans créer de webcams en double.

#### Configuration manuelle (avancé) {#manual-setup-advanced}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg`.

Pour passer au service de caméra d’origine Snapmaker :
```ini
[camera]
internal: snapmaker
```

Pour désactiver entièrement la caméra interne (désactive aussi les timelapses) :
```ini
[camera]
internal: none
```

**Étape 2 :** (facultatif) définissez `internal_stream_mode` sous `[camera]` dans `/home/lava/printer_data/config/extended/extended2.cfg` :
```ini
[camera]
internal_stream_mode: webrtc
```

Le hook Moonraker `/etc/hooks/moonraker.d/14-internal-camera.sh` régénère `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` au démarrage de Moonraker avec une seule section `[webcam case]`. Tout fichier préexistant sans `# Managed by ` est sauvegardé une fois dans `02_internal_camera.cfg.bak`.

**Modes de diffusion disponibles :**
- `webrtc` - diffusion WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, par défaut)
- `h264` - diffusion iframe H264/MJPEG (`iframe`, `/webcam/player`)
- `mjpeg` - diffusion MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Étape 3 :** redémarrez l’imprimante pour appliquer les modifications.

Remarque : un seul service de caméra et un seul mode de diffusion peuvent fonctionner à la fois pour la caméra interne.

### Configuration d’une caméra USB {#usb-camera-configuration}

La prise en charge des caméras USB est désactivée par défaut (service `v4l2-mpp` uniquement).

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred-1}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Camera et activez la prise en charge des caméras USB. Le service de caméra et les paramètres de diffusion Moonraker seront automatiquement configurés.

#### Configuration manuelle (avancé) {#manual-setup-advanced-1}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` pour activer la caméra USB :
```ini
[camera]
usb: paxx12
```

**Étape 2 :** (facultatif) définissez `usb_stream_mode` sous `[camera]` dans `/home/lava/printer_data/config/extended/extended2.cfg` :
```ini
[camera]
usb_stream_mode: webrtc
```

Le hook Moonraker `/etc/hooks/moonraker.d/15-usb-camera.sh` régénère `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` au démarrage de Moonraker avec une seule section `[webcam usb]`. Tout fichier préexistant sans `# Managed by ` est sauvegardé une fois dans `03_usb_camera.cfg.bak`.

**Modes de diffusion disponibles :**
- `webrtc` - diffusion WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, par défaut)
- `h264` - diffusion iframe H264/MJPEG (`iframe`, `/webcam2/player`)
- `mjpeg` - diffusion MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Étape 3 :** redémarrez l’imprimante pour appliquer les modifications.

Pour désactiver la caméra USB, définissez `usb: none` dans extended2.cfg.

Une fois activées, les caméras USB sont accessibles à `http://<printer-ip>/webcam2/` et `03_usb_camera.cfg` de Moonraker est automatiquement synchronisé par `/etc/hooks/moonraker.d/15-usb-camera.sh` à partir de `[camera] usb` et `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), en réutilisant toujours l’unique section `[webcam usb]`. Lorsque `[camera] usb_stream_mode` n’est pas défini, le hook migre toute ancienne entrée `h264` ou `mjpeg` de `03_usb_camera.cfg` et la conserve dans `extended2.cfg`.

Les API JSON de contrôle des caméras sont disponibles à `/webcam/api/controls` (interne) et `/webcam2/api/controls` (USB), avec `/server/camera_controls/*` comme backend (voir [API et contrats U1 Extended](u1_apis.md)).

Remarque : un seul mode de diffusion peut être actif par caméra.

### Résolution et fréquence d’images {#resolution--framerate}

Disponible uniquement pour le service de caméra Hardware Accelerated (`v4l2-mpp`).

La caméra interne est fixée à 1080p (nécessaire à la détection par IA) ; seule la fréquence d’images peut être réduite. Pour la caméra USB, la résolution et la fréquence d’images peuvent toutes deux être réduites afin de diminuer l’usage de la bande passante et du processeur.

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred-2}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Camera et sélectionnez **Internal Camera Resolution** et/ou **USB Camera Resolution**. **Internal Camera Resolution** apparaît lorsque la caméra interne est réglée sur `paxx12` ou `paxx12-ai` ; **USB Camera Resolution** apparaît lorsque la caméra USB est réglée sur `paxx12`.

#### Configuration manuelle (avancé) {#manual-setup-advanced-2}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` :
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Options de la caméra interne : `1080p30`, `1080p25` (par défaut), `1080p15`, `1080p5`.

Options de la caméra USB : `1080p30`, `1080p25` (par défaut), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Étape 2 :** redémarrez le service de caméra concerné (`S99v4l2-mpp-mipi` ou `S99v4l2-mpp-usb`) ou l’imprimante pour appliquer les modifications.

### Exposition de la caméra interne {#internal-camera-exposure}

L’exposition manuelle nécessite l’image de base de ForgeU1 `1.1.0`. La caméra interne `paxx12` utilise l’exposition automatique par défaut. Sélectionnez **Internal Camera Exposure** dans firmware-config pour conserver `exposure` et `analogue_gain` des commandes de caméra, ou définissez `internal_exposure: manual` sous `[camera]` dans `extended2.cfg`. Redémarrez pour appliquer le réglage. L’exposition manuelle affecte aussi l’image utilisée pour la détection par IA et le timelapse. Réglez l’exposition selon l’éclairage.

Le réglage ne s’applique pas à `snapmaker` ni à `paxx12-ai`. Lorsque `manual` est sélectionné, modifier le mode de caméra interne dans firmware-config redémarre l’imprimante pour appliquer les bons réglages. Si vous modifiez le mode dans le fichier de configuration, redémarrez ensuite.

### Diffusion RTSP {#rtsp-streaming}

La diffusion RTSP est désactivée par défaut (service `v4l2-mpp` uniquement).

Avec la Base `1.1.0`, chaque client RTSP dispose de sa propre file d’attente. Si elle est pleine, ce client reprend la lecture à la prochaine image clé H.264 (IDR) contenant les paramètres SPS et PPS. La diffusion HTTP reste inchangée.

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred-3}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Camera et activez la diffusion RTSP.

#### Configuration manuelle (avancé) {#manual-setup-advanced-3}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` pour activer RTSP :
```ini
[camera]
rtsp: true
```

**Étape 2 :** redémarrez l’imprimante pour appliquer les modifications.

Les flux RTSP seront disponibles à :
- Caméra interne : `rtsp://<printer-ip>:8554/stream`
- Caméra USB : `rtsp://<printer-ip>:8555/stream`

### Modifications de la caméra Fluidd {#fluidd-camera-mods}

Ajouts facultatifs aux vues de caméra Fluidd, désactivés par défaut :
- **Zoom** - faites défiler pour agrandir la caméra jusqu’à 8×, faites glisser pour déplacer la vue et double-cliquez pour réinitialiser
- **Zoom + Overlay** - zoom et panneau d’état sur la caméra : état de l’impression, fichier, progression, temps restant et heure estimée (estimation du slicer combinée à la progression), températures de la buse, du plateau et de l’enceinte, outils avec leurs couleurs de filament et outil actif indiqué, interrupteur de lumière, FPS et bouton d’arrêt

Ces fonctions concernent uniquement Fluidd ; Mainsail reste inchangé.

#### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred-4}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Web et sélectionnez **Fluidd Camera Mods**. Rechargez Fluidd (Ctrl+F5) pour appliquer.

#### Configuration manuelle (avancé) {#manual-setup-advanced-4}

Modifiez `/home/lava/printer_data/config/extended/extended2.cfg` :
```ini
[web]
camera_mods: overlay
```

Options : `off` (par défaut), `zoom`, `overlay`. Rechargez Fluidd pour appliquer.

### Journalisation de la caméra {#camera-logging}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` pour activer la journalisation :
```ini
[camera]
logs: syslog
```

**Étape 2 :** redémarrez l’imprimante pour appliquer les modifications.

Les journaux sont disponibles dans `/var/log/messages`.

## Prise en charge du timelapse {#timelapse-support}

Activez le timelapse dans les préférences d’impression de Snapmaker. Le micrologiciel d’origine enregistre avec la caméra interne. Le flux vidéo USB ne la remplace pas. Si Fluidd affiche un écran noir, vérifiez le flux séparément sur `/webcam/`.

Le module de compatibilité de Moonraker expose le dossier de la caméra sous le nom `timelapse` dans Fluidd et Mainsail. Il renvoie toujours `enabled: false` et ne conserve aucun réglage. Vérifiez le G-code du slicer dans les [réglages d’impression](tweaks.md).

Si un MP4 est illisible, essayez `fix_timelapse broken.mp4 recovered.mp4` via SSH. Seules les images existantes peuvent être récupérées.
