---
title: "Hooks d’impression Klipper"
---

# Hooks d’impression Klipper {#klipper-print-hooks}

ForgeU1 corrige `fluidd.cfg` pour ajouter un système de hooks pour `PRINT_START`, `PRINT_END` et `CANCEL_PRINT`. Les fonctionnalités et macros personnalisées peuvent réagir aux événements du cycle de vie de l’impression sans modifier les macros d’origine.

## Fonctionnement {#how-it-works}

À la fin de `PRINT_START`, dans `PRINT_END` et dans `CANCEL_PRINT`, la macro corrigée appelle `RUN_PRINT_HOOKS` (fourni par `klippy/extras/print_hooks.py`) lorsque `print_hooks` est chargé. Chaque `gcode_macro` correspondant s’exécute isolément : un hook en échec consigne une erreur et affiche un message dans la console sans interrompre les hooks suivants, `TURN_OFF_HEATERS` ou `CANCEL_PRINT_BASE`.

| Événement | Préfixe du hook | Appel |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **après** l’original |
| `PRINT_END` | `_PRINT_END_` | **avant** l’original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **après** `CANCEL_PRINT_BASE`, `M400` et `TURN_OFF_HEATERS` |

`_PRINT_END_` s’exécute avant le stationnement et l’arrêt des chauffages afin que les hooks de nettoyage puissent finir avant l’arrêt. `_CANCEL_PRINT_` s’exécute après `CANCEL_PRINT_BASE`, `M400` et `TURN_OFF_HEATERS` : les chauffages sont donc déjà arrêtés lors de l’exécution des hooks d’annulation.

La fonctionnalité peut être activée ou désactivée dans Firmware Config sous **Tweaks > Klipper Lifecycle Hooks** (`[print_hooks] enabled` dans `extended/klipper/01_print_hooks.cfg`).

## Enregistrer un hook {#registering-a-hook}

Créez un `gcode_macro` avec le préfixe correspondant dans un fichier `.cfg` chargé par Klipper. L’emplacement recommandé est `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Aucune macro existante ne doit être modifiée. Les hooks sont détectés à l’exécution dans la configuration active.

## Ordre des hooks {#hook-ordering}

Les hooks sont détectés par `printer.lookup_objects('gcode_macro')` et exécutés par ordre alphabétique de nom de macro. Si leur ordre importe, utilisez un préfixe numérique dans le nom de la macro (par exemple `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Transmission de paramètres {#passing-parameters}

Les hooks ne reçoivent aucun paramètre. Si un hook a besoin de valeurs fournies par le slicer (par exemple la température du plateau), lisez-les depuis `printer.configfile.settings` ou via une variable `gcode_macro` partagée.

## Exemple : LED de l’enceinte {#example-cavity-led}

Allumez la LED de l’enceinte au début d’une impression et éteignez-la lorsqu’elle se termine ou est annulée.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
