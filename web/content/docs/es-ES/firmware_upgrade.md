---
title: "Canales de actualización de firmware"
---

# Canales de actualización de firmware {#firmware-upgrade-channels}

ForgeU1 actualiza directamente desde las versiones de [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) en GitHub mediante Firmware Config y bloquea las comprobaciones OTA de Snapmaker y `paxx12` originales.

## Actualizaciones de versiones de ForgeU1 en GitHub {#forgeu1-github-releases-updates}

Cada compilación de `bloodf/ForgeU1` (local, pull request, continua y de versión) incluye `https://github.com/bloodf/ForgeU1` en `/etc/FIRMWARE_SOURCE_URL`, omite `/etc/FIRMWARE_UPGRADE_URL` y rechaza las URL de réplica `paxx12` originales durante la compilación (`01_store_version.sh`) y el arranque (`10-firmware-imposter.sh`). Las impresoras existentes instaladas con la URL de origen heredada `bloodf/SnapmakerU1-Extended-Firmware` aún pueden descargar archivos de versión verificados desde `bloodf/ForgeU1`.

Configura el canal en **Integraciones → Canal de actualización de firmware** en Firmware Config; se guarda en `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (predeterminado) — comprueba `rolling` cuando `/etc/FULLVERSION` contiene `-develop-` y `stable` en compilaciones de versión.
- **stable** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/latest` para la compilación no preliminar más reciente.
- **testing** — consulta `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` y elige la versión más reciente que no sea borrador ni `rolling`.
- **rolling** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` para la compilación continua `develop`.
- **none** — desactiva las comprobaciones de actualización de ForgeU1 y oculta **Buscar actualización de firmware**.

Este actualizador se ejecuta desde Firmware Config (`fork-firmware-upgrade.py`) usando `/usr/local/bin/curl` (si está instalado) con `--proto =https --proto-redir =https`, y no requiere Snapmaker Cloud ni reiniciar al cambiar de canal:

1. **Buscar actualización de firmware** lee `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` o `extended-multiace`) y `/etc/FULLVERSION`, busca el archivo `U1_<profile>_*_upgrade.bin` correspondiente al perfil actual, verifica que la URL de descarga coincida con el prefijo `bloodf/ForgeU1` permitido (o con el prefijo de repositorio GitHub configurado en el dispositivo), extrae su tamaño en bytes y resumen SHA256 de la tabla `## Checksums` de las notas de versión, compara la versión con `/etc/FULLVERSION` y escribe `/run/fork-upgrade/pending.json` (en un directorio con modo `0700`) cuando hay una actualización disponible.
2. **Instalar actualización de firmware** aparece cuando existe `/run/fork-upgrade/pending.json`, verifica que `pending.json` coincida con `/etc/BUILD_PROFILE` y con el prefijo `releases/download/` del repositorio permitido en `github.com`, descarga el archivo `.bin` correspondiente solo mediante HTTPS, verifica el tamaño exacto en bytes y el resumen SHA256 frente a los metadatos comprobados de la versión (elimina el archivo temporal y cancela ante cualquier discrepancia) y ejecuta `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

Firmware Config y la API de actualización de la pantalla táctil muestran los párrafos y las viñetas de `## Notice` antes de los cambios de la versión. Lee estas advertencias antes de instalar una imagen base o una capa modular.

En las versiones que conservan la acción antigua **Instalar actualización de firmware**, la impresora comprueba la URL de descarga guardada antes de ejecutar `curl`. Solo acepta archivos de versiones publicados en el repositorio de GitHub indicado en `/etc/FIRMWARE_SOURCE_URL` y descargados por HTTPS. Si falta el archivo de configuración, usa `bloodf/ForgeU1`.

Tanto `firmware-upgrade-install` como `fork-firmware-upgrade-install` establecen `block_while_printing: true` para que Firmware Config rechace iniciar una actualización mientras hay una impresión activa.

Consulta [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) para la implementación.

Para actualizaciones más ligeras de ~8–15 MB sin reinstalar la imagen completa `.bin`, consulta [Actualizaciones modulares separadas de firmware](modular_updates.md).

## Firmware de MCU {#mcu-firmware}

El firmware original actualiza el MCU principal y cada MCU de cabezal en cada actualización. Cuando **Integraciones → Omitir actualización de MCU actualizados** está activado (`[components] skip_current_mcu_flash: true` en `extended/extended2.cfg`), `systemUpgrade.sh` lee primero la versión en ejecución de cada MCU y omite los que ya ejecutan la versión del archivo de actualización. Esto acelera las actualizaciones entre compilaciones de la misma base original y sigue actualizando los MCU que difieren o no se pueden leer.

Por defecto (`skip_current_mcu_flash: false`), `systemUpgrade.sh` actualiza todos los MCU igual que el firmware original.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

La actualización la realiza el firmware desde el que se actualiza, por lo que activar la opción surte efecto a partir de la siguiente actualización.

Consulta [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) para la implementación.

## Punto OTA de la interfaz táctil {#touchscreen-gui-ota-endpoint}

El firmware original consulta periódicamente a `https://id.snapmaker.com/api/device/firmware/latest` si hay una nueva compilación disponible mientras se ha iniciado sesión en Snapmaker Cloud.

ForgeU1 redirige las comprobaciones de actualización de `unisrv` mediante `libfirmware-imposter.so` (`10-firmware-imposter.sh`) a `https://forgeu1.vercel.app/api/device/firmware/latest` (salvo que `[components] fork_upgrade` sea `none`), enviando solo parámetros de compilación no personales: `channel`, `version`, `fullversion` (base `/etc/FULLVERSION`), `build_version` y `build_profile`. `libfirmware-imposter.so` elimina la cabecera `Authorization` tanto en la solicitud `/latest` reescrita como en las solicitudes posteriores al mismo origen (como `/api/device/firmware/upgrade_desc` y `/api/device/firmware/current`).

ForgeU1 omite `/etc/FIRMWARE_UPGRADE_URL`, oculta el `components.upgrade` heredado en Firmware Config y rechaza las URL de réplica `paxx12` / `snapmakeru1-extended-firmware.pages.dev` tanto en compilación como en arranque.
