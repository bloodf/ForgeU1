---
title: "Versions de l’imprimante"
---

# Versions de l’imprimante {#printer-versions}

La U1 existe avec deux cartes mères. `S60klipper` lit le modèle de puce du MCU principal et choisit la configuration Klipper. `S99firmware-config` lit le même modèle et crée un fichier indicateur afin que les fonctionnalités distinguent les cartes mères.

| Indicateur | MCU principal | Configuration Klipper | Pilotes X, Y et Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

La puce est le modèle affiché par `/home/lava/bin/systemUpgrade.sh show-model mcu0`. Il peut différer du nom du fichier de micrologiciel : le fichier d’origine pour `printer-v1` est `at32f403a.bin`, mais il indique `stm32f103xe`.

## Autres modèles {#other-models}

Tout autre modèle ne reçoit aucun indicateur et un avertissement contenant le modèle est consigné. `S60klipper` démarre tout de même Klipper avec `printer.cfg`. Pour prendre en charge une nouvelle carte mère, ajoutez son modèle à `detect_printer_version` dans `S99firmware-config` et au tableau ci-dessus.

## Disponibilité des indicateurs {#when-the-flags-exist}

- `S99firmware-config` crée l’un des indicateurs à chaque démarrage, avant l’interface web. Les indicateurs disparaissent après un redémarrage.
- Si le modèle ne peut pas être lu, par exemple parce que Klipper est arrêté et le MCU éteint, il réessaie pendant environ 5 secondes.
  Il ne réessaie pas pour un modèle non reconnu.
- S’il ne peut pas identifier la carte mère, il consigne un avertissement et conserve l’indicateur d’un démarrage précédent, le cas échéant.
- Sans indicateur, les fonctionnalités propres à une version restent masquées.
- Klipper démarre avant la création des indicateurs ; ne les utilisez donc pas dans les hooks `klipper.d`.

## Marquer une fonctionnalité {#marking-a-feature}

Définissez `if` dans la fonction `firmware-config` pour ne l’afficher que sur une version :

```yaml
if: test -e /var/run/printer-v1
```

Utilisez `printer-v2` pour les fonctionnalités de la carte mère `gd32h757`. Testez toujours l’indicateur qui doit exister, et non l’absence de l’autre. Combinez-le à d’autres conditions dans une liste, ou avec `any`/`all` (voir les [fonctions de Firmware Config](../development.md#firmware-config-functions)).

`if` ne fait que masquer le réglage. Il ne supprime pas les fichiers déjà créés par celui-ci.

## Modifier la configuration Klipper {#changing-the-klipper-config}

Les correctifs de `printer.cfg` ne s’appliquent pas à `printer_v2.cfg`. Corrigez les deux fichiers et utilisez les broches de chaque fichier d’origine. Les fichiers de `extended/klipper/` sont chargés sur les deux cartes ; ils ne doivent donc utiliser que des sections présentes dans les deux, sauf si le réglage qui les crée est limité à une version.
