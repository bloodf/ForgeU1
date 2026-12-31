---
title: "Changer de tête pendant l’impression"
---

# Changer de tête pendant l’impression {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER` transfère à la main une impression en cours vers une autre tête, par exemple pour terminer une impression en PETG blanc avec une deuxième bobine de PETG blanc avant que la première soit vide.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Envoyez-la depuis la console de Fluidd ou Mainsail pendant que l’impression est en cours ou en pause. La commande :

1. Met l’impression en pause si elle est en cours. La pause gare la tête comme une pause normale.
2. Donne à la nouvelle tête la température de l’ancienne et éteint l’ancienne.
3. Associe à la nouvelle tête toutes les couleurs imprimées par l’ancienne, pour le reste de l’impression.
4. Reprend comme le fait la recharge automatique d’origine après une fin de filament : elle change de tête, charge et purge le filament, essuie la buse et continue.

Elle suit les mêmes étapes que la recharge automatique d’origine (`INNER_AUTO_REPLENISH_FILAMENT`), avec la tête indiquée au lieu d’être choisie selon le filament et la couleur.

## Paramètres {#parameters}

| Paramètre | Description |
|-----------|-------------|
| `EXTRUDER` | La tête sur laquelle continuer, de `0` à `3` (T1 à T4 à l’écran) |
| `FORCE` | `1` autorise une tête avec un type ou sous-type de filament différent ou non défini. La nouvelle tête reçoit tout de même la température de l’ancienne |

## Cas de refus {#when-it-refuses}

La commande ne change rien et signale une erreur quand :

- aucune impression n’est en cours, ou l’impression se termine
- du filament est en cours de chargement ou de déchargement
- la tête est celle qui imprime déjà
- la tête a un autre diamètre ou type de buse
- la tête n’a pas de filament, ou son filament n’est pas chargé
- le type ou sous-type de filament diffère ou n’est pas défini, et `FORCE=1` n’est pas indiqué
- la commande est envoyée depuis un fichier G-code au lieu de la console
- l’impression ne se met pas en pause, par exemple dans un objet exclu
