---
title: "Tête de secours"
---

# Tête de secours {#backup-toolhead}

Poursuit une impression avec une autre tête quand une bobine se bloque ou se vide.

Le firmware d’origine ne change de tête de lui-même que lorsqu’une bobine est vide, et seulement vers un filament compatible. Quand une bobine s’emmêle, il met en pause et attend. Cette fonction couvre aussi la bobine emmêlée et permet de choisir un secours d’une autre couleur ou marque.

Elle est désactivée par défaut.

## Configuration {#setup}

1. Sur l’écran tactile, activez **Auto-Refill** et **Air Printing Detection**
2. Chargez une bobine de secours et définissez son filament sur l’écran tactile
3. Dans Firmware Config, ouvrez **Snapmaker Components → Backup Toolhead** et choisissez un mode

![Backup Toolhead dans les réglages de Firmware Config](images/backup_toolhead_setting.png)

| Mode | Effet |
|---|---|
| Disabled | Comportement d’origine |
| Automatic | Passe à une tête avec la même marque, le même type et le même sous-type. La même couleur est préférée. Une autre couleur n’est utilisée que si le réglage de recharge automatique d’origine l’autorise |
| Touchscreen | Comme ci-dessus, et demande un secours sur l’écran tactile quand aucune bobine identique n’existe |

## Choisir sur l’écran tactile {#choosing-on-the-touchscreen}

Le chiffre dans un cercle est le numéro de la tête, et la couleur est celle du filament chargé. Le texte est dans la langue choisie sur l’écran tactile.

![Deux têtes impriment, un secours est choisi pour chacune](images/backup_toolhead_start.png)

- **Au démarrage d’une impression**, chaque ligne montre une tête qui imprime et celles qui peuvent la remplacer. Si l’une est déjà marquée, c’est elle qui prend le relais sans appui : la recharge automatique d’origine la choisirait. Touchez pour la confirmer ou en choisir une autre. L’impression n’attend pas la réponse, et la question se ferme au bout d’une minute. Elle n’est pas posée pour une tête qui a une bobine identique chargée en secours
- **Quand vous mettez une impression en pause**, les autres têtes sont proposées pendant 20 secondes. Touchez-en une pour continuer avec elle, ou attendez pour laisser l’impression en pause. La nouvelle tête reprend aussi le secours choisi au démarrage

  ![L’impression est en pause, le blanc de la tête 2 est sélectionné](images/backup_toolhead_pause.png)

- **Quand une bobine s’arrête et qu’aucun secours n’est connu**, l’impression est mise en pause et la question reste ouverte pendant 10 minutes
- **Pendant un changement**, l’écran indique quelle tête prend le relais. Touchez pour le fermer

  ![La tête 2 s’est arrêtée, passage à la tête 4](images/backup_toolhead_switch.png)

Le secours doit avoir le même type de filament (par exemple PLA et PLA) et la même buse. Le choix s’applique uniquement à l’impression en cours.

L’interface tactile d’origine est arrêtée tant que la question est affichée et reprend ensuite. Ses fichiers ne sont pas modifiés. La question n’est pas disponible avec [HelixScreen](helixscreen.md) ; la fonction s’y comporte comme en mode automatique.

## Bon à savoir {#good-to-know}

> Les têtes se mettent à bouger d’elles-mêmes après la pause. Gardez les mains hors de l’imprimante.

- Une bobine emmêlée peut laisser une marque sur l’impression. L’imprimante la détecte après environ 6 mm de filament, les dernières lignes avant le changement peuvent donc être fines ou présenter un vide
- Une tête qui s’est arrêtée n’est plus utilisée comme secours pendant la même impression
- Le message d’emmêlement peut rester sur l’écran tactile pendant que l’impression continue

## Avec `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) déplace une impression vers une autre tête depuis la console. Les deux peuvent être utilisés ensemble :

- La pause provoquée par la commande n’ouvre pas la question sur l’écran tactile
- Si la commande est envoyée pendant qu’une question est ouverte, un appui ne change plus de tête une fois que la commande a commencé
- Le secours choisi au démarrage reste avec l’ancienne tête. Si la nouvelle s’arrête, une tête compatible est utilisée, ou la question vous est posée en mode Touchscreen
- Backup Toolhead ne propose que le même type de filament. Pour continuer avec un autre type, utilisez la commande avec `FORCE=1`

## Vérifier le fonctionnement {#checking-that-it-works}

Le journal se trouve dans `/var/run/backup-toolhead.log`. Par SSH, cette commande traite la tête en cours d’impression comme emmêlée sans toucher à une bobine :

```bash
/etc/init.d/S99backup-toolhead test
```

L’imprimante met en pause, passe au secours et continue.
