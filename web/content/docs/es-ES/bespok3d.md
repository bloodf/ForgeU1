---
title: "Complementos Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Complementos Bespok3d {#bespok3d-plugins}

ForgeU1 incluye `bespok3d-pkg`, un gestor de paquetes GPL-3.0 desarrollado sin reutilizar código que permite explorar e instalar complementos `.b3` compatibles de la comunidad desde el catálogo de [Bespok3d](https://github.com/Bespok3d) sin salir de Firmware Config.

El formato y el índice `.b3` son mantenidos por los colaboradores de Bespok3d bajo `AGPL-3.0-or-later`. ForgeU1 no incluye código fuente de Bespok3d ni archivos `.b3`; los paquetes se descargan bajo demanda mediante HTTPS desde la impresora.

## Cómo funciona en ForgeU1 {#how-it-works-on-forgeu1}

Abre **Actualizaciones y complementos** en [Firmware Config](firmware_config.md) y selecciona la sección **Bespok3d**:

1. Haz clic en **Actualizar catálogo** para obtener `index.json` desde `Bespok3d/main-index`.
2. Explora las entradas marcadas como **Compatible**, como `panda-pwr`, `u1-audio` o `layer-intervalometer`.
3. Instala, actualiza, controla servicios (`start`, `stop`, `restart`) o desinstala directamente desde la interfaz web.

ForgeU1 conserva intacto el `S90lmd` original y ejecuta los servicios de complementos en segundo plano bajo `S99bespok3d-plugins` con un límite de memoria cgroup de `96M` y supervisión opcional `fake-service`.

## Protección contra conflictos y verificación {#conflict-guards-and-verification}

Antes de instalar cualquier archivo `.b3`, `bespok3d-pkg`:

- Rechaza complementos ya integrados en ForgeU1 (incluidos `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` y `rfid-*`).
- Rechaza diferencias `install.instrument`, ubicaciones `kernel-module` y colisiones de archivos con rutas que no le pertenecen.
- Rechaza URL que no son HTTPS, archivos demasiado grandes (`> 48 MB`), rutas absolutas, recorridos `..`, enlaces simbólicos ZIP y archivos no incluidos en `manifest.json["files"]` (excepto `manifest.json` y `manifest.json.sig`).
- Comprueba el resumen `fingerprint` del catálogo para detectar cambios (cuando existe) y verifica cada entrada `sha256` incluida en `manifest.json["files"]`. Las firmas GPG separadas (`manifest.json.sig`) aún no se verifican.

Cada archivo instalado y descriptor de servicio se registra en `/oem/bespok3d/installed/<name>.json` para que la desinstalación elimine limpiamente todos los enlaces simbólicos y descriptores colocados.

## Requisito de capa modular activa y comprobaciones nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Superposiciones rootfs escribibles:** Las ubicaciones dirigidas a `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) o `/home/lava/moonraker/moonraker/components` (`moonraker-component`) requieren una [capa ampliada modular](modular_updates.md) activa para que `extended-module boot-activate` monte esos directorios con un `overlayfs` escribible respaldado por tmpfs. En un arranque SquashFS base sin capa modular activa, esos directorios siguen siendo de solo lectura y `bespok3d-pkg` rechaza la instalación durante la comprobación previa de escritura.
- **Validación de nginx:** `bespok3d-pkg` valida la configuración de nginx con `nginx -t` al instalar y actualizar (revierte si hay error) y durante `S49zbespok3d-relink` en el arranque (crea `/var/log/nginx` y `/var/cache/nginx` si faltan y desvincula los fragmentos `bespok3d-*` si falla la validación para que `S50nginx` pueda arrancar). No recarga automáticamente un `nginx` en ejecución después de instalar o desinstalar; recarga `S50nginx` o reinicia para activar las rutas nuevas o eliminadas.

## Configuración {#configuration}

Activa o desactiva la compatibilidad con complementos Bespok3d en **Ajustes → Integraciones → Complementos Bespok3d (.b3)** o en `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

Comandos CLI en la impresora:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
