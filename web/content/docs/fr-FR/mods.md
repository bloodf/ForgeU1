---
title: "Mods"
---

# Mods {#mods}

`overlays/mods/<name>/` accueille des overlays personnels et expérimentaux qui ne font pas partie de la compilation `firmware-extended` maintenue. Les personnes qui maintiennent leur propre fork ou ensemble de fonctionnalités peuvent ainsi regrouper leur travail dans un répertoire d’overlay composable au lieu de conserver un fork distinct complet.

## Nommage {#naming}

Pour les mods personnels, nommez le répertoire d’après votre nom d’utilisateur GitHub, et non d’après la fonctionnalité ajoutée :

```text
overlays/mods/<username>/
```

Cela évite les collisions de noms entre mods personnels et indique clairement leur responsable. Les mods maintenus par le projet peuvent porter le nom d’une fonctionnalité lorsque le projet publie un profil spécifique. Il s’agit actuellement de `devel`, `qemu`, `afc` et `multiace`.

## Ajouter un mod {#adding-a-mod}

1. Créez `overlays/mods/<username>/` avec vos propres overlays numérotés
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`), en suivant la même structure que les autres catégories d’overlays — voir [Structure des overlays](development.md#overlay-structure).
2. Compilez votre propre micrologiciel avec ce mod :
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Les mods sont composables et appliqués dans l’ordre indiqué ; ils peuvent donc être enchaînés
   entre eux et avec les mods maintenus, par exemple `extended-<username>-devel`.

### Organisation des répertoires {#directory-layout}

Un mod est un répertoire d’overlays numérotés sous votre nom d’utilisateur, comme toute autre catégorie d’overlays. Par exemple, un mod nommé `alice` qui ajoute un MOTD personnalisé et désactive un service d’origine pourrait se présenter ainsi :

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Chaque répertoire numéroté (`01-custom-motd/`) est appliqué dans cet ordre : `pre-scripts/` d’abord, puis `patches/`, ensuite `root/` est copié et enfin `scripts/` est exécuté. Pour plusieurs répertoires numérotés du même mod, cette séquence se répète par ordre numérique.

### Correctifs {#patches}

Les fichiers sous `patches/` sont des diffs unifiés (format `diff -u` / `git diff`), appliqués avec `patch -p1` depuis la racine du micrologiciel. Le chemin dans `patches/` correspond au chemin dans le micrologiciel ; ainsi `patches/etc/init.d/S50motd.patch` corrige `$ROOTFS_DIR/etc/init.d/S50motd` :

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Générez-en un à partir du fichier d’origine (par exemple depuis `./dev.sh make extract`, voir [Extraire le micrologiciel](development.md#extract-firmware)), puis ne conservez que les blocs nécessaires.

### Fichiers racine {#root-files}

Les fichiers sous `root/` sont copiés tels quels dans le système de fichiers racine du micrologiciel, en conservant leur chemin et leurs permissions ; par exemple `root/etc/motd` devient `$ROOTFS_DIR/etc/motd`. Utilisez cette méthode pour les nouveaux fichiers et `patches/` pour modifier les fichiers déjà présents dans le micrologiciel d’origine. Avant la copie, vérifiez que tout script d’initialisation ou binaire a déjà les permissions `chmod 755` dans l’arborescence `root/` du mod et qu’il a été commité ainsi : la copie ne corrige pas les permissions.

### Scripts {#scripts}

Les fichiers sous `scripts/` (et `pre-scripts/`, exécutés avant l’application de `patches/` et `root/`) sont des scripts shell exécutables lancés dans l’environnement `create_firmware.sh`, qui exporte `$ROOTFS_DIR` :

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

Utilisez `scripts/` pour ce qu’une simple copie ou un correctif ne peut pas exprimer : valeurs connues seulement à la compilation, téléchargement et compilation d’une dépendance dans le système racine, ou installation d’un paquet. Un fichier statique doit être placé dans `root/`.

## Règles {#rules}

- Les mods personnels ne sont pas maintenus par ce projet. Leur auteur doit
  assurer leur fonctionnement avec le micrologiciel le plus récent.
- La compatibilité entre mods n’est pas garantie. Si leur association provoque
  un problème, les responsables des mods concernés doivent le résoudre, pas ce dépôt.
- Les mods sont exclus par défaut des versions stables. Les profils maintenus
  `afc` et `multiace` sont fournis dans les versions stables et les compilations continues sous forme d’images de micrologiciel expérimentales distinctes.
- Un mod suffisamment mature peut être promu dans
  `overlays/firmware-extended/` par une PR ordinaire.
