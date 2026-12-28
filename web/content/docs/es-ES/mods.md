---
title: "Mods"
---

# Mods {#mods}

`overlays/mods/<name>/` es un espacio para capas personales y experimentales que no forman parte de la compilación mantenida `firmware-extended`. Permite a quienes mantienen su propia bifurcación o conjunto de funciones guardar ese trabajo como un único directorio de capas combinables en lugar de mantener una bifurcación independiente completa.

## Nombres {#naming}

Para mods personales, nombre el directorio con su nombre de usuario de GitHub, no con la función que añade:

```text
overlays/mods/<username>/
```

Esto evita que los mods personales coincidan en el nombre y deja clara su autoría. Los mods mantenidos por el proyecto pueden usar un nombre de función cuando el proyecto publica un perfil específico para ellos. Actualmente incluyen `devel`, `qemu`, `afc` y `multiace`.

## Añadir un mod {#adding-a-mod}

1. Cree `overlays/mods/<username>/` con sus propias capas numeradas
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`), siguiendo la misma estructura que cualquier otra categoría de capas; consulte [Estructura de capas](development.md#overlay-structure).
2. Compile su propio firmware con él:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Los mods se pueden combinar y se aplican en el orden indicado, por lo que pueden encadenarse
   entre sí y con mods mantenidos, por ejemplo `extended-<username>-devel`.

### Estructura de directorios {#directory-layout}

Un mod es un directorio de capas numeradas bajo su nombre de usuario, igual que cualquier otra categoría de capas. Por ejemplo, un mod llamado `alice` que añade un MOTD personalizado y desactiva un servicio original podría tener este aspecto:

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

Cada directorio numerado (`01-custom-motd/`) se aplica en este orden: primero `pre-scripts/`, después `patches/`, luego se copia `root/` y por último se ejecuta `scripts/`. Si hay varios directorios numerados en el mismo mod, toda esa secuencia se repite en orden numérico.

### Parches {#patches}

Los archivos de `patches/` son diffs unificados (formato `diff -u` / `git diff`), aplicados con `patch -p1` desde la raíz del firmware. La ruta dentro de `patches/` refleja la ruta del firmware, por lo que `patches/etc/init.d/S50motd.patch` aplica parches a `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Genere uno a partir del archivo original (por ejemplo de `./dev.sh make extract`, consulte [Extraer el firmware](development.md#extract-firmware)) y después redúzcalo a los fragmentos necesarios.

### Archivos raíz {#root-files}

Los archivos de `root/` se copian tal cual al sistema de archivos raíz del firmware, conservando la ruta y los permisos; por ejemplo, `root/etc/motd` se convierte en `$ROOTFS_DIR/etc/motd`. Úselo para archivos nuevos; use `patches/` para modificar archivos que ya existen en el firmware original. Asegúrese de que cualquier script de inicio o binario ya tenga `chmod 755` en el árbol `root/` del mod (y se haya guardado así en el repositorio) antes de copiarlo: la copia no corrige los permisos.

### Scripts {#scripts}

Los archivos de `scripts/` (y `pre-scripts/`, que se ejecutan antes de aplicar `patches/` y `root/`) son scripts de shell ejecutables que se ejecutan en el entorno `create_firmware.sh`, que exporta `$ROOTFS_DIR`:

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

Use `scripts/` para todo lo que una copia de archivo o un parche no pueda expresar, por ejemplo valores que solo se conocen durante la compilación, descargar y compilar una dependencia en el rootfs o instalar un paquete; no para colocar un archivo estático, que debe ir en `root/`.

## Reglas {#rules}

- Los mods personales no los mantiene este proyecto. Mantenerlos funcionales
  con el firmware más reciente es responsabilidad del autor del mod.
- No se garantiza que los mods funcionen juntos. Si combinar dos mods rompe
  algo, corresponde resolverlo a los mods implicados, no a este repositorio.
- Los mods se excluyen de las versiones estables de forma predeterminada. Los perfiles mantenidos
  `afc` y `multiace` se distribuyen en versiones estables y compilaciones rolling como imágenes de firmware experimentales separadas.
- Un mod que alcance suficiente madurez puede promoverse a
  `overlays/firmware-extended/` mediante una solicitud de incorporación normal.
