---
title: "Inclusions personnalisées pour Klipper et Moonraker"
---

# Inclusions personnalisées pour Klipper et Moonraker {#klipper-and-moonraker-custom-includes}


Ajoutez des fichiers de configuration Klipper et Moonraker personnalisés depuis l’interface web Fluidd/Mainsail.

Les fichiers de configuration sont automatiquement inclus depuis :
- Klipper : `extended/klipper/*.cfg`
- Moonraker : `extended/moonraker/*.cfg`

## Utilisation {#usage}

1. Ouvrez Fluidd ou Mainsail (`http://<printer-ip>`)
2. Ouvrez l’onglet **Configuration**
3. Accédez au dossier **extended/klipper/** ou **extended/moonraker/**
4. Créez des fichiers `.cfg` avec votre configuration personnalisée
5. Redémarrez le service concerné après les modifications

### Exemple : macro Klipper personnalisée {#example-custom-klipper-macro}

Créez `extended/klipper/custom-macros.cfg` :

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Pour des exemples de configuration de caméra, consultez [Prise en charge des caméras](camera_support.md#configuration).

## Remarques importantes {#important-notes}

- Tous les fichiers `.cfg` dans `extended/klipper/` et `extended/moonraker/` sont automatiquement inclus
- Les fichiers de configuration persistent après un redémarrage
- Ne modifiez pas et ne supprimez pas les fichiers de remplacement `00_keep.cfg`
- Une configuration invalide empêche Klipper/Moonraker de démarrer
- Testez soigneusement les modifications avant d’imprimer

## Récupération de la configuration {#configuration-recovery}

Si une configuration invalide empêche Moonraker de fonctionner (l’imprimante ne se connecte plus au Wi-Fi), consultez [Configuration du firmware - Récupération et réinitialisation](firmware_config.md#recovery--reset) pour les instructions de récupération.

## Voir aussi {#see-also}

- [Hooks d’impression Klipper](klipper_hooks.md) - Réagissez aux événements `PRINT_START`, `PRINT_END` et `CANCEL_PRINT` depuis vos inclusions personnalisées
