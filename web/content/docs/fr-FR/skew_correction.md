---
title: "Correction du dévers"
---

# Correction du dévers {#skew-correction}

La version Klipper de l’U1 inclut le module `skew_correction` de Klipper (`klippy/extras/skew_correction.py` dans [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Avec le firmware étendu, vous pouvez l’activer depuis `extended/klipper/` et le charger au début de chaque impression avec un [hook d’impression](klipper_hooks.md).

## Mesure {#measure}

Créez `extended/klipper/skew_correction.cfg` avec cette seule ligne et redémarrez Klipper :

```cfg
[skew_correction]
```

Cela charge le module sans correction et ajoute les commandes de dévers. Imprimez un carré de calibration du dévers et mesurez les diagonales `AC` et `BD` et le côté `AD` au pied à coulisse, comme décrit dans le [guide de correction du dévers](https://www.klipper3d.org/Skew_Correction.html) de Klipper. Exécutez ensuite cette commande dans la console avec vos mesures en mm :

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Elle affiche le dévers en radians et en degrés et ne modifie rien.

## Configuration {#configure}

Ajoutez un profil avec la valeur en radians dans `xy_skew`, ainsi que les hooks, au même fichier :

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Redémarrez Klipper. La correction est active de la fin de `PRINT_START` au début de `PRINT_END` ou `CANCEL_PRINT`. Exécutez `GET_CURRENT_SKEW` pendant une impression pour la vérifier.

## Remarques {#notes}

- Utilisez `SKEW_PROFILE LOAD` dans le hook, pas `SET_SKEW XY=...`. Dans le module U1, `SET_SKEW XY=...` ne réinitialise pas la position `gcode_move` ; le prochain déplacement qui ne spécifie pas à la fois `X` et `Y` peut donc décaler la tête en X. `SKEW_PROFILE LOAD` et `SET_SKEW CLEAR=1` la réinitialisent
- Les changements d’outil dans `extruder.py` déplacent la tête avec `toolhead.manual_move`, qui ignore les transformations `gcode_move` ; ces déplacements ne sont donc pas corrigés
- En cas d’erreur d’impression, `[virtual_sdcard]` exécute `CANCEL_PRINT` (`on_error_gcode` dans `fluidd.cfg`), donc le hook d’annulation efface la correction. Une impression en pause la conserve
- Pour mesurer à nouveau, supprimez la macro `_PRINT_START_SKEW`, redémarrez Klipper et imprimez le carré

## Voir aussi {#see-also}

- [Inclusions personnalisées pour Klipper et Moonraker](klipper_includes.md)
- [Hooks d’impression Klipper](klipper_hooks.md)
