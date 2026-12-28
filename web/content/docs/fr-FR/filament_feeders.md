---
title: "Alimentateurs de filament"
---

# Alimentateurs de filament {#filament-feeders}

Sélectionne la configuration des chargeurs de filament utilisée par l’U1. La principale différence entre les configurations est la **longueur de préchargement** : la distance sur laquelle les chargeurs poussent le filament vers la tête lors de son insertion. La valeur d’origine est de 950 mm, adaptée aux chargeurs intégrés de l’U1. Les configurations qui éloignent les chargeurs de la tête nécessitent un préchargement plus long, sinon le filament s’arrête avant la tête.

Pour prendre en charge des trajets plus longs, la limite supérieure `preload_length` dans `klippy/extras/filament_feed.py` passe de 1500 mm à 2500 mm. Cette modification est toujours appliquée. La valeur par défaut d’origine de 950 mm reste inchangée ; il n’y a donc aucun effet tant qu’une valeur supérieure n’est pas configurée.

## Configuration {#configuration}

Sélectionnez la configuration des chargeurs dans l’interface web Firmware Config sous **Snapmaker Components → Filament Feeders** :

| Option | Longueur de préchargement | Utilisation |
|---|---|---|
| Default | 950 mm (origine) | Emplacement des chargeurs intégrés de l’U1 |
| BIQU PopStation mini | 2000 mm | Chargeurs installés dans une [BIQU PopStation mini](#biqu-popstation-mini) |

Sélectionner une option autre que **Default** lie un fichier de configuration dans `extended/klipper/` qui remplace `preload_length` pour `[filament_feed left]` et `[filament_feed right]`, puis redémarre Klipper. `printer.cfg` n’est pas modifié. Si vous revenez à un firmware sans cette fonction, le lien est automatiquement supprimé au prochain démarrage.

> **Ne sélectionnez une option autre que celle par défaut que si le matériel correspondant est installé.**
> Avec les chargeurs à leur emplacement d’origine, un préchargement plus long peut pousser fortement le filament
> dans la tête d’outil.

## BIQU PopStation mini {#biqu-popstation-mini}

La [BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) est une station de stockage et d’alimentation de filament placée sous l’U1, dont les chargeurs sont déplacés dans le tiroir de la station.

Le guide de BIQU demande une connexion SSH, `touch /oem/.debug`, de porter la limite dans `filament_feed.py` à 2500 et de définir `preload_length: 2000` dans `printer.cfg`. Les mises à jour du firmware d’origine écrasent ces modifications. Avec ForgeU1, ignorez toutes ces étapes et sélectionnez **Snapmaker Components → Filament Feeders → BIQU PopStation mini**.

## Longueur de préchargement personnalisée {#custom-preload-length}

Si aucune option ne convient au trajet de votre filament, laissez **Filament Feeders** sur **Default** et créez votre propre fichier dans `extended/klipper/` via Fluidd/Mainsail (voir [Inclusions personnalisées Klipper](klipper_includes.md)) :

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Les valeurs de 600 à 2500 sont acceptées. Redémarrez Klipper après l’enregistrement.

## Dépannage {#troubleshooting}

**Le filament s’arrête avant d’atteindre la tête :** vérifiez que **Filament Feeders** correspond à votre matériel. Si vous utilisez un fichier personnalisé, vérifiez qu’il se trouve dans `extended/klipper/` et porte l’extension `.cfg`.

**Klipper ne démarre pas et affiche une erreur `preload_length` :** la valeur est en dehors de la plage 600–2500 mm.
