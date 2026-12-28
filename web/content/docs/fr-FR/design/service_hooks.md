---
title: "Hooks de service"
---

# Hooks de service {#service-hooks}

Ce contrat d’extension concerne les overlays du micrologiciel. Il remplace les correctifs de fonctionnalités aux scripts d’initialisation des services d’origine par des fichiers de hooks maintenus indépendamment.

Les scripts d’initialisation de Klipper, Moonraker et LMD chargent des hooks shell facultatifs avant de traiter une action de service. Ces hooks offrent un point d’extension stable pour les fonctionnalités du micrologiciel et les overlays locaux, sans ajouter de correctifs aux scripts d’initialisation d’origine.

| Service | Répertoire des hooks |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Chaque fichier `*.sh` lisible est chargé par source dans l’ordre lexical. Un hook reçoit l’action de service dans `$1` : `start`, `stop` ou `restart`. Les hooks partagent l’environnement shell du script d’initialisation et peuvent donc ajuster les variables d’environnement exportées ou les variables de service avant son démarrage.

Utilisez des préfixes numériques dans les noms de fichiers lorsque l’ordre importe. Par exemple, `20-camera-selection.sh` s’exécute après `10-firmware-imposter.sh`.

## Exemple {#example}

Créez `/etc/hooks/moonraker.d/10-example.sh` :

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Les hooks qui doivent empêcher volontairement une action peuvent utiliser `exit 0` ; cela termine avec succès le script d’initialisation appelant. N’utilisez pas `exit` pour une configuration normale, car cela empêche l’exécution des hooks suivants et de l’action de service d’origine.
