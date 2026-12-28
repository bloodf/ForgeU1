---
title: "Accès à l’écran à distance"
---

# Accès à l’écran à distance {#remote-screen-access}


Affichez et contrôlez à distance l’écran tactile de votre imprimante depuis tout navigateur web.

## Fonctionnalités {#features}

- Miroir plein écran avec contrôle tactile
- Fonctionne dans les navigateurs sur ordinateur, tablette et téléphone
- Authentification héritée de Fluidd/Mainsail
- Prise en charge des applications web progressives (PWA)

## Accès {#access}

Une fois activé : `http://<printer-ip>/screen/`

## Activer l’écran à distance {#enabling-remote-screen}

L’écran à distance est désactivé par défaut.

### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Web et activez Remote Screen Access.

### Configuration manuelle (avancé) {#manual-setup-advanced}

**Étape 1 :** modifiez `/home/lava/printer_data/config/extended/extended2.cfg` et définissez remote_screen sur true :
```ini
[web]
remote_screen: true
```

**Étape 2 :** modifiez `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` et définissez enabled sur true :
```ini
[webcam gui]
enabled: true
```

**Étape 3 :** redémarrez l’imprimante pour appliquer les modifications.

**Modification via Fluidd/Mainsail :**
1. Activez **Advanced Mode** dans les paramètres de l’imprimante
2. Ouvrez l’onglet Configuration de Fluidd/Mainsail
3. Modifiez les fichiers de configuration
4. Enregistrez et redémarrez

**Modification par SSH :**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Dépannage {#troubleshooting}

**Écran à distance inaccessible :**
- Vérifiez qu’il est activé dans les deux fichiers de configuration
- Redémarrez l’imprimante après l’activation
- Vérifiez que les interfaces web Fluidd/Mainsail fonctionnent normalement

**L’écran semble figé :**
- Actualisez la page du navigateur
- Vérifiez que l’écran physique de l’imprimante répond
- Redémarrez le service : `ssh lava@<printer-ip>` puis `sudo /etc/init.d/S99fb-http restart`

## Mode consultation seule {#view-only-mode}

Modifiez **Remote Screen Mode** dans [firmware-config](firmware_config.md), sous **Web**, pour passer de `Control (Touch Enabled)` à `View Only (Touch Blocked)`. Le réglage persiste dans `[web] remote_screen_view_only` de `extended2.cfg` et contrôle `/run/remote-screen-view-only` :

- `GET /screen/mode` renvoie `{"view_only":true}` ou `{"view_only":false}` (authentifié).
- En mode consultation seule, `/screen/touch` renvoie `403` tandis que `/screen/snapshot` et `/screen/stream` continuent de servir les images.

## Détails techniques {#technical-details}

L’écran à distance utilise un serveur HTTP Python léger (`fb-http.py`) qui capture des images du framebuffer et traite les entrées tactiles, servi via nginx. Pour les détails d’implémentation, voir le [README de l’overlay](../overlays/firmware-extended/61-app-remote-screen/README.md).
