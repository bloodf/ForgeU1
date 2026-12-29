---
title: "Actualizaciones modulares separadas de firmware"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Actualizaciones modulares separadas de firmware {#split-modular-firmware-updates}

ForgeU1 divide las actualizaciones en tres capas. Después de instalar la base `.bin`, puedes actualizar las funciones ampliadas y las aplicaciones incluidas por separado desde [versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Capas {#layers}

| Capa | Artefacto de versión | Tamaño habitual | Cuándo se actualiza |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Actualizaciones del sistema operativo original de Snapmaker, actualizaciones de kernel/módulos, instalación en MCU o cambios en scripts de arranque temprano y recuperación |
| Capa ampliada | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interfaz y backend de Firmware Config, SpoolLink, Filament Manager, configuraciones de OpenRFID, Fluidd/Mainsail, fragmentos de nginx, hooks y archivos Python modificados de Klipper/Moonraker |
| Aplicaciones independientes | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB cada una | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

El manifiesto solo actualiza aplicaciones definidas en la imagen base instalada. [Syncthing](syncthing.md) requiere ForgeU1 Base `v1.1.0` o posterior y MultiACE requiere el perfil `extended-multiace`.

El arranque principal, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` y los scripts de recuperación permanecen siempre en la imagen base SquashFS de solo lectura y una capa modular no puede sobrescribirlos.

## Cómo funciona {#how-it-works}

1. En Firmware Config (**Vista general** o **Actualizaciones y copia de seguridad**), haz clic en **Buscar actualización modular** (usa `[components] fork_upgrade`, predeterminado `auto`).
   - Si la versión incluye `U1_apps_manifest_<version>.json`, `extended-module` verifica el prefijo de URL del repositorio, el tamaño en bytes y el resumen SHA256, valida el nombre de host HTTPS de cada entrada frente a la definición del paquete base y escribe sustituciones de solo datos en `/oem/modules/extended-pkg/<name>.override`.
   - Si la versión incluye `U1_layer_<profile>_<version>.tar.gz` que coincide con `/etc/BUILD_PROFILE` y una versión más reciente, `extended-module` escribe `/run/modular-upgrade/pending-layer.json`.
2. Haz clic en **Instalar capa ampliada modular** para descargar, verificar el tamaño y SHA256, extraer de forma segura en `/oem/modules/extended/layer-<version>`, verificar `manifest.json` (`profile` y `base_version`), actualizar atómicamente los enlaces simbólicos `active`/`previous` y reiniciar.
3. Al arrancar, `S49modular-layer` ejecuta `extended-module boot-activate` después de `S49extended-config` y antes de `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` y `S90lmd`.
   - Los montajes bind de solo lectura sustituyen `bind_dirs` y `bind_files`, salvo `etc/nginx/fluidd.d`, que primero intenta un `overlayfs` escribible respaldado por tmpfs (para que `bespok3d-pkg` pueda colocar enlaces simbólicos `web-location`) y recurre a un montaje bind de solo lectura si `overlayfs` no está disponible.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) intentan primero `overlayfs` escribible respaldado por tmpfs, después `overlayfs` de solo lectura y recurren a montajes bind de solo lectura por archivo si `overlayfs` no está disponible.
4. `S99modular-confirm` consulta en segundo plano (30 intentos, separados 3 s, ~90 s en total) y ejecuta `extended-module confirm-boot` cuando Moonraker responde HTTP `200` o `401` en `http://127.0.0.1:7125/server/info`, Firmware Config responde HTTP `200` en `http://127.0.0.1:9091/api/enabled` (cuando `[web] firmware_config` es `true` y existe `/oem/printer_data/.fluidd`) y Klipper (`klippy.py`) está en ejecución. No requiere Klipper `ready` ni comprueba `S50nginx` ni `S90lmd`; si otro servicio falla mientras pasan esas comprobaciones, usa **Revertir capa modular** o `extended-module rollback` manualmente.

## Seguridad y recuperación {#safety-and-recovery}

- **Bloqueo de versión base:** Las capas requieren una coincidencia exacta con `/etc/BASE_VERSION`. Si instalas un `.bin` completo más reciente con una versión base distinta, `boot-activate` desactiva la capa obsoleta y arranca limpiamente en Base.
- **Protección contra bucle de arranque:** Si dos arranques consecutivos no alcanzan `confirm-boot`, `S49modular-layer` revierte automáticamente `active` a `previous` (o desactiva la capa para arrancar Base cuando no existe `previous`).
- **Reversión manual:** Haz clic en **Revertir capa modular** en Firmware Config o ejecuta `extended-module rollback` mediante SSH.
- **Recuperación USB:** `extended-recover.txt` borra `active`, `.boot-pending` y `/oem/modules/extended-pkg/*.override`. `full-recover.txt` elimina `/oem/modules` por completo.
- **Seguridad de sustituciones:** `extended-pkg` nunca ejecuta `source` sobre archivos `.override`; solo analiza `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 caracteres hexadecimales) y `PKG_STRIP_COMPONENTS` (`0` o `1`).

## Compilar artefactos modulares localmente {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Desactivar actualizaciones modulares {#disabling-modular-updates}

Establece **Integraciones → Actualizaciones modulares (capa y aplicaciones)** en **Desactivado** (`[components] modular_updates: false` en `extended2.cfg`).
