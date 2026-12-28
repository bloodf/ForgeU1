---
title: "Traductions de l’écran tactile"
---

# Traductions de l’écran tactile {#touchscreen-translations}

Choisissez une traduction incluse ou téléversez vos propres textes et messages d’erreur pour l’écran tactile. L’imprimante utilise par défaut ses langues d’origine.

| Option | Langue |
|---|---|
| `stock` | Langues du firmware d’origine (par défaut) |
| `pl-PL` | Polski (polonais) |
| `it-IT` | Italiano (italien) |
| `pt-PT` | Português (portugais du Portugal) |

## Sélectionner une langue {#selecting-a-language}

1. Ouvrez [U1 Studio](firmware_config.md).
2. Sous Snapmaker Components, choisissez la langue dans **Touchscreen Language**.
   L’interface tactile redémarre.
3. Sur l’écran tactile, sélectionnez l’anglais. La langue choisie apparaît alors.

Ou définissez-la manuellement par [SSH](ssh_access.md), dans `extended/extended2.cfg`, puis redémarrez :

```ini
[components]
gui_language: pl-PL
```

## Téléverser une langue {#uploading-a-language}

1. Partez des fichiers anglais d’origine dans `/home/lava/resource/locales/en-GB.json`
   et `/home/lava/resource/text/exception_en-GB.json`. Sélectionnez **Use stock languages** avant de copier les fichiers pour obtenir le texte anglais d’origine.
2. Nommez vos fichiers `<code>.json` et `exception_<code>.json` en utilisant la même
   étiquette de langue dans les deux. Par exemple `cs-CZ` et `sr-Latn-RS`. L’anglais (`en-GB`) et les traductions incluses ne peuvent pas être écrasés. Définissez `language_name` dans le fichier tactile avec le nom affiché dans U1 Studio.
3. Ouvrez **Touchscreen language files** dans les paramètres U1 Studio. Choisissez les deux
   fichiers, sélectionnez **Upload language files**, puis **Enable** pour activer la langue enregistrée. L’écran tactile redémarre. Sélectionnez l’anglais sur l’écran tactile.

Utilisez du JSON UTF-8 avec des clés uniques, les types de valeurs d’origine et le même nombre de paramètres substituables `#` et `%` dans chaque chaîne. Chaque fichier peut atteindre 256 Kio. Fournissez au moins la moitié des entrées de texte d’origine dans chaque fichier. Les entrées manquantes utilisent le texte anglais d’origine actuel. Vous pouvez stocker jusqu’à 32 langues téléversées.

Sélectionnez une autre langue ou **Use stock languages** avant de remplacer un téléversement actif. La suppression d’un téléversement actif rétablit d’abord les langues d’origine. Le réglage **Protect Active Prints** bloque les changements et suppressions de langue pendant une impression ou une pause.

Si vous ne pouvez pas ouvrir U1 Studio, utilisez la procédure USB `extended-recover.txt` ou `full-recover.txt` du [guide d’installation](install.md). La récupération rétablit la sélection des langues d’origine. Les fichiers téléversés restent sur le disque et peuvent être sélectionnés à nouveau plus tard.

## Limites {#limits}

- La langue sélectionnée ne remplace que l’anglais. Les autres langues d’origine sont
  inchangées : sélectionnez donc l’anglais sur l’écran tactile pour la voir.
- Seule l’interface Snapmaker d’origine est traduite, pas
  [HelixScreen](helixscreen.md), les interfaces web ou les autres applications. Rien n’est modifié lorsque HelixScreen est l’interface sélectionnée.
- Les [notifications push](notifications.md) prennent leurs messages d’erreur dans le même
  fichier anglais et sont donc également envoyées dans la langue sélectionnée.
- La plupart des téléversements utilisent les polices Roboto d’origine. Les étiquettes `ar-SA` et `ro-RO` utilisent
  les polices incluses pour l’arabe et le roumain. Les textes utilisant d’autres caractères non pris en charge peuvent s’afficher incorrectement.

## Ajouter une langue {#adding-a-language}

Les traductions sont bienvenues sous forme de pull requests. Le fonctionnement et la procédure d’ajout ou de mise à jour d’une langue figurent dans le [README de l’overlay](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Crédits {#credits}

Le mécanisme et la traduction polonaise sont de xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). Les traductions italienne et portugaise sont de u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). La fonction de téléversement et les polices supplémentaires s’appuient sur [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) upstream.
