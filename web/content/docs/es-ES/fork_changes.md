---
title: "Cambios de la bifurcación"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Cambios de la bifurcación {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) es una bifurcación `GPL-3.0-or-later` de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Combina el firmware original de Snapmaker U1 `2.2.0.262` con parches de la comunidad y adaptaciones de `Snapmaker/u1-klipper` y `Snapmaker/u1-moonraker`. ForgeU1 no está afiliado a Snapmaker.

## Identidad de la bifurcación y configuración de compilación {#fork-identity-and-build-configuration}

- **Repositorio**: `bloodf/ForgeU1` (renombrado de `bloodf/SnapmakerU1-Extended-Firmware`; avisos en [README.md](../README.md), [RELEASE.md](../RELEASE.md) y [RELEASE.dev.md](../RELEASE.dev.md)).
- **Base original**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configurada en [vars.mk](../vars.mk)).
- **Esquema de versiones**: Las versiones siguen el control de versiones semántico (`vMAJOR.MINOR.PATCH`, comenzando en `v1.0.0`, predeterminado en `FORGEU1_VERSION` de [vars.mk](../vars.mk)) mediante [`scripts/next_version.sh`](../scripts/next_version.sh) y [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), e ignoran las etiquetas antiguas `*-paxx12-*` del proyecto original. Las versiones preliminares rolling manuales usan `v<next>-develop-<sha>` y las solicitudes de incorporación usan `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` conserva `"fork": "bloodf"` y `"codename": "bloodf"` para la compatibilidad con `u1control`.
- **Actualizaciones OTA**: Cada compilación incorpora `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` en [vars.mk](../vars.mk)) en `/etc/FIRMWARE_SOURCE_URL` y rechaza los espejos de actualización `paxx12` del proyecto original durante la compilación y el arranque. Las impresoras existentes flasheadas con `bloodf/SnapmakerU1-Extended-Firmware` pueden seguir descargando los archivos de publicación de `bloodf/ForgeU1`. **Canal de actualización de firmware** en Firmware Config usa `auto` de forma predeterminada (`stable` en compilaciones de publicación, `rolling` en compilaciones rolling), admite `testing` y `none`, verifica el prefijo del repositorio, el perfil de compilación, el tamaño y la suma SHA-256 antes de flashear, y usa `/usr/local/bin/curl` con redirecciones solo HTTPS. La actualización local por USB de la [Guía de instalación](install.md) sigue disponible.
- **Protección de Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) está limitado a `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` para que los envíos de la bifurcación no ejecuten los despliegues de documentación del proyecto original.
- **Modelo de sincronización con el proyecto original**: Los cambios originales se integran mediante `git merge upstream/develop`, manteniendo los archivos de identidad de la bifurcación y las ramas de solicitudes incorporadas sobre los commits originales.

## ForgeU1 develop {#forgeu1-develop}

- En `64-app-openrfid`, OpenRFID reconoce el código de material `01004` de Creality como Hyper Stardust PLA. Indica `0` tanto en la temperatura como en el tiempo de secado porque el perfil no especifica datos de secado.
- HelixScreen se actualiza de `1.1.6` a `1.1.7`. La nueva versión incluye correcciones del proyecto original para las pantallas de input shaper y tornillos de la cama de la U1, e impide mover el cabezal desde la pantalla de movimiento durante una impresión. Si HelixScreen ya está instalado, ejecuta **Actualizar HelixScreen** en Firmware Config después de actualizar el firmware. No se ha probado en una U1 física.
- Pushraker `0.4.10` sustituye a la `0.4.9`, limita la memoria de las plantillas de notificación y envía las notificaciones de archivos G-code con duración, peso o nombre inusuales.

## ForgeU1 1.3.0 {#forgeu1-130}

Instala el archivo Base `.bin` completo de tu perfil para actualizar el lector de manifiestos de `extended-module`. Esta versión aún no se ha probado en una U1 física.

- El perfil experimental `extended-multiace` ahora usa multiACE `2.02`. Firmware Config y el instalador ignoran las versiones anteriores fijadas localmente, como la `2.01.1`. Actualiza el paquete por separado con la impresora en reposo. La impresora se reiniciará.
- En `64-app-openrfid`, OpenRFID reconoce ahora 72 ID de marca de TigerTag más (210 en total) y la plantilla `vendor` muestra los nombres correspondientes. El `unique_id` cambia para estas 72 marcas antes desconocidas, algo relevante para los exportadores personalizados.
- El ID de material 10222 (MABS) de TigerTag ahora se reconoce y se notifica como `ABS`. Las demás asignaciones de materiales no cambian. Las temperaturas siguen procediendo de la etiqueta. MABS y ABS ahora tienen valores de `unique_id` distintos.
- En `64-app-openrfid`, `headers` en `[webhook_exporter]` de `openrfid_user.cfg` ahora acepta un objeto JSON con nombres y valores de texto, como `headers = {"X-Source": "OpenRFID"}`. Sin cabeceras, omite la opción o usa `{}`. Una opción vacía, `null` u otro valor no válido impide solo ese envío y el servicio sigue activo. Los errores de envío se registran sin la URL.
- En `64-app-openrfid`, OpenRFID conserva ahora el modo de color (`MULTI_MODE`) de las etiquetas Snapmaker M1, para que los degradados no se muestren como colores segmentados.
- En `64-app-openrfid`, OpenRFID indica ahora un subtipo vacío para las etiquetas Snapmaker M1 con el código de subtipo 0, igual que el firmware original, en lugar de `Reserved`. El `unique_id` no cambia.
- En Firmware Config, un ajuste guardado se confirma en cuanto se recargan los ajustes, sin esperar a las consultas de estado o actualizaciones más lentas.

## ForgeU1 1.2.0 {#forgeu1-120}

Instala la imagen Base completa (`.bin`) de tu perfil para actualizar SSH, los scripts de arranque, los binarios de la cámara, el exportador de Prometheus, las herramientas HTTPS y `rsync`. Esta versión aún no se ha probado en una U1 física.

- `64-app-openrfid` incorpora `OpenRFID#40` (el diseño de OpenTag3D 2.004, por lo que las etiquetas 2.004 ya no registran un aviso de versión más reciente) y `OpenRFID#31` (una actualización de la base de datos de TigerTag que añade 17 materiales y 20 marcas).
- Los hooks de servicios que se ejecutan como root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) y la persistencia de Wi-Fi (`49-feature-wifi-persistence`) preparan los archivos temporales en `/oem/.hook-tmp` (`0700`), accesible solo para root y fuera de los directorios propiedad de `lava`. Los hooks de cámara fijan una configuración existente con un enlace duro antes de copiar las copias de seguridad `.bak`.
- `S49extended-config` y `S49modular-layer` sincronizan los archivos predeterminados con `sync-extended-config` y omiten las rutas en las que `printer_data`, `config`, `extended` o una subcarpeta sean un enlace simbólico, y la recuperación omite cualquier entrada `extended.backup.N` existente, incluidos los enlaces simbólicos. La restauración de la configuración en `firmware-config.py` prepara los archivos en `/oem/.firmware-config-restore` (`0700`), accesible solo para root, usa `lchown` y rechaza enlaces simbólicos en los destinos de preparación o de intercambio. Cuando se ejecuta como root, `extended-config.py` rechaza configuraciones que sean enlaces simbólicos y solo llama a `fchown` en los archivos de bloqueo que crea en exclusiva. Además, rechaza archivos no regulares, como los FIFO, al leer o bloquear. La CI de las pull requests ejecuta `test_extended_config_sync.py`.
- `67-app-monitoring` actualiza `prometheus-klipper-exporter` a `v0.19.0`, que ya incluye upstream los recopiladores de la U1, y mantiene la validación hexadecimal del color del filamento de ForgeU1. Exporta las demás lecturas de un extrusor aunque `temperature` falte o sea `null`, omite los campos ausentes y conserva los ceros notificados.
- `60-app-camera` descarta los fotogramas V4L2 sobrantes antes de codificar, de modo que las transmisiones de la cámara interna mantienen la frecuencia de fotogramas solicitada.
- Los scripts de inicio de la pantalla remota, OpenRFID, la nube, la VPN y el exportador de Prometheus indican `FAIL` cuando no se puede lanzar el demonio, y `extended-pkg` informa de un error cuando no puede eliminar un paquete.
- `30-feature-ssh` guarda `authorized_keys_root` y `dropbear_ed25519_host_key` en `/oem/dropbear/` (`0700`), accesible solo para root y fuera de `/oem/printer_data/`, que pertenece a `lava`. Migra una sola vez los archivos existentes y redirige los enlaces simbólicos antiguos de `/root/.ssh/authorized_keys`. `authorized_keys_lava` sigue en `/oem/printer_data/dropbear/`. Se rechazan los almacenes de claves que no sean archivos regulares, como FIFO o directorios, para que `S50dropbear` no pueda quedarse bloqueado en el arranque. [Acceso SSH](ssh_access.md) explica cómo regenerar una clave de host migrada.
- Los hooks de servicios que se ejecutan como root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` y `69-app-helixscreen`) comprueban si hay enlaces simbólicos en las rutas de `printer_data` y escriben los archivos de configuración de forma atómica mediante archivos temporales, lo que evita la sobrescritura a través de enlaces simbólicos y que un `chown` recursivo salga del árbol.
- El `18_firmware_upgrade.yaml` heredado guarda el estado de la actualización pendiente en `/run/firmware-upgrade` (`0700`), accesible solo para root, en vez de `/tmp`. `export-extended-config` crea las copias de seguridad con `tarfile` de Python y omite los enlaces duros entre distintos propietarios y los enlaces simbólicos que apuntan fuera de `extended/` y `/usr/local/share/`.
- La CI de las solicitudes de incorporación de cambios ejecuta `test_init_launch.py`, `test_dropbear_keys.py` (también contra el `S50dropbear` original), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` y las suites `#941` de miniaturas de Moonraker en subdirectorios (`test_metadata_thumbnails_941.py` y `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` incorpora `OpenRFID#28`, la corrección de la temperatura de la cama de `OpenRFID#32` y las mejoras en el manejo de varios colores de `OpenRFID#37`. Si no se ha definido `bed_temp`, OpenTag3D recurre a `min_bed_temp` o `max_bed_temp`. TigerTag indica la temperatura de la cama registrada en la etiqueta en vez de `0`. OpenSpool ignora los valores de `additional_color_hexes` que no sean listas e incluye todos los colores decodificados al calcular el hash de `unique_id`.
- La CI de las solicitudes de incorporación de cambios ejecuta `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` y `test_multiace_config_sanitizer.sh`. El bucle de pruebas del paquete OpenRFID instalado omite la prueba independiente del wrapper.
- `48-feature-https` actualiza `acme.sh` a `3.1.8` y `dnspython` a `2.9.2`. `forgeu1-https` solicita claves `ec-384` y usa la rotación gradual de claves de `acme.sh` durante `--issue` para que las renovaciones programadas migren los certificados `ec-256` existentes sin `--force`.
- `01-system-utils` compila `rsync` `3.2.9` (3.2 LTS) desde el código fuente contra OpenSSL 3, incorporando las correcciones de seguridad e integridad de datos de `3.2.8` y `3.2.9` sin cambiar el protocolo 31.

- `octoeverywhered` lee la clave de API de Moonraker en el propio servicio. Así no aparece en los argumentos JSON de inicio, el entorno, los registros de inicio ni `syslog`. Si falta `octoeverywhere.conf`, lo crea con permisos `0600`. Rechaza enlaces simbólicos y cancela el inicio si no puede guardar la configuración del servicio auxiliar. Si usaste OctoEverywhere con la autenticación de Moonraker activada, renueva la clave de API de Moonraker tras actualizar.
- `15_settings_security.yaml` pasa la nueva contraseña de `admin` de Moonraker a `curl` por la entrada estándar (`--data-binary @-`) en lugar de la línea de órdenes. `extended-config.py` abre los archivos de bloqueo con `O_NOFOLLOW` y cierra el descriptor si hay un error. `S49extended-config` elimina los enlaces simbólicos rotos antes de copiar los archivos predeterminados y restaura así `extended2.cfg` antes de la recuperación de SSH por USB.
- `30-helixscreen.sh` comprueba si `/oem/printer_data/gui/wpa_supplicant.conf` o sus directorios superiores son enlaces simbólicos antes de acceder al archivo. Asigna permisos `0600` a la configuración Wi-Fi guardada y no reinicia `wpa_supplicant` si falla `chmod` o `chown`.
- `S99openrfid` pasa la ruta `/var/run/openrfid.cfg` a `openrfid.py`, que escribe la configuración combinada con `O_NOFOLLOW` y fija los permisos en `0600`. Abre el directorio de registros con `O_DIRECTORY | O_NOFOLLOW`, comprueba `openrfid.log` con `fstat` y evita los enlaces simbólicos al rotar los registros a medianoche y eliminar copias antiguas. Si se rechaza el registro en archivo, sigue enviando los mensajes a `syslog` y `stderr`.
- `OpenRFID#47` OpenRFID repite la lectura si el UID está vacío, hasta el límite habitual. Las solicitudes recibidas durante la lectura conservan todos sus intentos.
- `#725` SpoolLink registra los milímetros consumidos por bobina en el historial de trabajos de Moonraker (`spool_usage`). Moonraker usa la estrategia `basic` para el seguimiento de este campo del historial.
- `#1031` El diagnóstico de SSH por USB espera en segundo plano hasta 90 segundos a que Dropbear envíe su mensaje de identificación y `eth0` o `wlan0` tenga una dirección IPv4 de alcance global (por DHCP o estática).
- `#1023` `#981` Firmware Config evalúa `if_config` en su propio proceso y usa como máximo dos hilos de lectura.
- `stream-webrtc` incluye `"iceServers": []` en las ofertas para que Fluidd `v1.39.0` reenvíe los candidatos ICE que llegan más tarde.
- `#553` `#1029` Las guías cubren los cinco paquetes independientes, incluido Syncthing `v2.2.0`. Explican cómo la U1 graba vídeos a intervalos con la cámara interna y cómo `fix_timelapse` puede recuperar fotogramas existentes.
- Todos los clientes de actualización conservan todas las secciones `## Notice`. El cliente OTA antiguo comprueba la URL de origen del firmware antes de descargarlo.
- El paquete independiente de OctoEverywhere pasa de `5.4.1` a `5.5.2`.
- `OpenRFID#36` OpenRFID lee el segundo y el tercer color de las etiquetas TigerTag.
- `OpenRFID#42` OpenRFID reconoce los 18 tipos de material de serie de Snapmaker, incluidos `PEBA` y `TPE`.
- `#1034` Las pruebas de SpoolLink exigen una búsqueda estricta de componentes y comprueban que volver a leer la tarjeta recarga la bobina sin el componente `spoolman` de Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 incorpora los cambios de `upstream/develop` hasta `cf0fc0d8`. Conserva HelixScreen `1.1.6` y su propio asistente en lugar de `#1026`.
- La Base `1.1.0` permite recuperar la transmisión RTSP por cliente y añade métricas de Prometheus para los cuatro hotends, la herramienta activa y los canales de los alimentadores.
- Firmware Config y Filament Manager comparten un ajuste de idioma del navegador. Los paneles web y el sitio web admiten 15 idiomas, incluido el hebreo. Las [guías sin conexión](firmware_config.md) permanecen en inglés. Las [traducciones personalizadas de pantalla táctil](touchscreen_translations.md) siguen `#1032` del proyecto original.
- SpoolLink y Filament Manager paginan los resultados de Spoolman más allá de 1000 bobinas. OpenRFID lee el segundo color de las etiquetas Bambu de dos colores en el orden correcto de bytes (`OpenRFID#50`).
- Un cambio de herramienta fallido borra el temporizador. La [purga inteligente en el cambio de herramienta](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), el aumento del ventilador del controlador (`#932`) y el enfriamiento rápido de la boquilla (`#903`) son opcionales. Compruebe la compatibilidad de la placa y el comportamiento de impresión antes de usarlos.
- Las [reglas de dispositivos USB](data_persistence.md#usb-device-rules) usan una activación independiente y un formato de reglas restringido (`#1046`, `#1047`). Las redes Wi-Fi guardadas persisten tras los reinicios (`#592`). Los diagnósticos ocultan los valores de `psk`. La exposición de la cámara interna es automática de forma predeterminada (`#862`).
- Instale la nueva imagen Base para [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) y Pushraker `0.4.9` (`#1048`). HTTPS y Syncthing están desactivados de forma predeterminada. Pushraker limita el uso de memoria al leer archivos de impresión grandes.
- La exposición manual de la cámara, la conservación de las redes Wi-Fi y Ask AI también requieren la imagen base `1.1.0`. Con bases anteriores, recopila los diagnósticos en Firmware Config. La línea de comandos aún usa el filtro antiguo.
- [Ask AI](assistant.md) es una implementación independiente de solo lectura. Usa guías locales y un modelo opcional en el navegador. No ejecuta ningún modelo en la impresora ni incluye código de `paxx12/ai-assistant`.
- El empaquetador de recursos del host gestiona enteros con el bit alto activado y nombres de archivo cortos. Las comprobaciones de solicitudes de incorporación también compilan `extended-paxx12`.

## Solicitudes de incorporación integradas del proyecto original {#integrated-upstream-pull-requests}

Estas solicitudes de incorporación del proyecto original están integradas en la bifurcación `develop`. Todos los parches de Klipper, `fluidd.cfg` y Moonraker se verificaron en una ejecución de prueba contra las fuentes originales `2.2.0`. Antes de su uso habitual aún se necesitan pruebas en la impresora.

| PR | Título | Notas |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | En [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID reintenta su suscripción a Moonraker al arrancar. |
| `#827` | `Remote screen: proxy /screen/stream` | Consulte [Acceso remoto a la pantalla](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Compara nombres de host sin puertos en `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Con pruebas unitarias. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Conserva las confirmaciones de acción durante la actualización y agota el tiempo de espera de lecturas bloqueadas. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Ampliado a `printer_v2.cfg` (`gd32h757`), con pruebas unitarias. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Consulte [Integración de Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Mejor gestión de errores HTTP y recuperación del canal cuando Spoolman vuelve a conectarse. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Sustituye la ubicación al cargar; borra solo `<printer> T<n>` al descargar. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Solo cherry-pick: códigos de subtipo OpenRFID 9–18 y alternativa para subtipos desconocidos, además de `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Un `SKU` estable distinto de cero, para que `print_task_config` no descarte los cambios de OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Asignación de soportes, bloqueo de vista previa de cambio y notificación de fallos de reinicio. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`; conserva la velocidad sin escalar entre cambios de herramienta. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Trasladado a `11-patch-klipper` como `11_purifier_startup_detection.patch`; el `2.2.0` original sigue teniendo el error. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Solo parche de Moonraker, sin el cambio de Klipper `toolchange_guard.cfg`. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | También actualiza el parche de miniaturas `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Las claves de `root` y la clave de host se guardan en `/oem/dropbear/` (migradas desde `/oem/printer_data/dropbear/`); las claves de `lava` siguen en `/oem/printer_data/dropbear/`. Consulte [Acceso SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Rebasado sobre el contexto de `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), que también desactiva el sondeo de conectores DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Consulte [Compatibilidad de cámaras](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Consulte [Compilar desde el código fuente](development.md). |
| `#1010` | `Update multiACE to v2.01` | Consulte [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Adaptado de nuevo al `2.2.0` `fluidd.cfg` original: `INNER_PAUSE` evita objetos terminados más altos y `INNER_RESUME` mueve primero `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Consulte [Corrección de inclinación](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Los tres ajustes se bloquean durante una impresión. Consulte [Pasos al iniciar la impresión](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Nuevo overlay `43-feature-switch-print-extruder`. Se omitió el commit del PR que fija Pushraker (el fork ya incluye `0.4.10`). Consulte [Cambiar de cabezal durante la impresión](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Nuevo overlay `44-feature-backup-toolhead`, desactivado de forma predeterminada. El fork ignora la pausa de `SWITCH_PRINT_EXTRUDER` y protege el archivo de restauración. Consulte [Cabezal de reserva](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, rebasado sobre el parche de gradiente `05`. |

## Correcciones destinadas al proyecto original (`wave-3`) {#upstream-targeted-fixes-wave-3}

Estas ramas se basan directamente en `upstream/develop` (`7a94b56a`) y están integradas en la bifurcación `develop`:

| Incidencia / Rama | Resumen | Notas de integración |
|---|---|---|
| `chore/helixscreen-1.1.4` | Actualizar HelixScreen incluido de `1.1.3` a `1.1.4` | SHA-256 y estructura del archivo verificados en `69-app-helixscreen` `extended-pkg/helixscreen` (relacionado con `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Aumentar el límite de cgroup de OctoEverywhere a `128M` y supervisarlo con `fake-service --retry 5` | Protege la rotación de registros, elimina el filtro `-u lava` defectuoso de `S99cloud` y corrige la gestión de `$DIR`/`$STATE_DIR` en `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Admitir `enable-ssh.txt` y el disparador USB `enable-ssh.txt.txt` en `S49extended-config` | Reactiva `[remote_access] ssh = true` antes de iniciar `S50dropbear` y documenta la recuperación en [Configuración del firmware](firmware_config.md) y [Acceso SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Añadir `POST /server/spoollink/assign` (`server.spoollink.assign`) y Klipper `status: "clear"` | Omite la cola G-code desde Filament Manager (recurre a `SET_SPOOL_ID` solo en `-32601`). No ejecuta `FLOW_RESET_K` al borrar. |

Resuelto en `wave-4`: SpoolLink admite ahora los valores especiales `-` y `none` en el campo `variant` de Spoolman para indicar un subtipo explícitamente vacío, y conserva la alternativa `Basic` de Snapmaker cuando el formulario deja `variant` vacío o `'""'`.

## Refuerzo, correcciones e interruptores de Firmware Config de la fase 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config**: `extended-config.py` usa un analizador tolerante, bloqueo de archivos y escrituras atómicas. El backend web añade comprobaciones CSRF del mismo origen, una acción a la vez (`409`), protección de impresión activa, entradas opcionales y copia y restauración de configuración como `.tar.gz`. Las acciones se ejecutan en su propio cgroup y continúan tras una desconexión del cliente. `S49extended-config` ya no se reinicia en bucle con una unidad USB de solo lectura, y los archivos de ajustes v1 se eliminan en `gd32h757`.
- **Ejecución y diagnóstico**: `fake-service` reinicia servicios con espera exponencial y restablecimiento tras 60 s de estabilidad. Supervisa los servicios de VPN, nube, pantalla remota y exportador Prometheus. Añade el archivo tar `extended-diag` con datos ocultos y un panel de estado de memoria y cgroups, hace atómico `extended-pkg` con tiempos de espera de descarga y rechaza almacenes de claves SSH enlazados simbólicamente.
- **Moonraker, OTA y cámara**: corrige la condición de carrera `notify_klippy_ready` / `_klippy_started` y la búsqueda de miniaturas en subcarpetas (también para `extended-afc`), añade `fork-firmware-upgrade.py` (GitHub Releases con verificación SHA-256) y añade un modo de transmisión de cámara interna y enlaces de control de cámara.
- **SpoolLink y RFID**: limita los colores a 5, transmite `SKU` de la etiqueta, serializa la duplicación de ubicación por canal y la repite al reconectar, y deja de bloquear el arranque de Moonraker. Añade protección contra UID duplicados (`#694`), colores degradados y alfa (`#818`), diagnósticos de descarte de ID de bobina (`#1003`), valores especiales `variant` (`#897`) y conservación de `CARD_UID` (`#847`). Incorpora el exportador de socket Unix de la PR `#45` de OpenRFID. Filament Manager sanea los argumentos G-code y pausa el sondeo en pestañas ocultas.
- **Seguridad de Klipper**: permite configurar la pausa segura de impresión por objeto, añade hooks de ciclo de vida con aislamiento de errores (`print_hooks.py`), ejecuta `_CANCEL_PRINT_` después de `TURN_OFF_HEATERS` y elimina ajustes de controladores TMC sin usar de `tmc_autotune.cfg`.
- **CI y compilación**: corrige la coincidencia de etiquetas del registro de cambios, las notas de versiones rolling y las claves de caché, resuelve comentarios de PR por SHA de commit, ejecuta más pruebas unitarias en solicitudes de incorporación, fija `AFC-Klipper-Add-On` y añade `scripts/check_patches.sh` y `upstream_sync_check.yaml`.

### Nuevas páginas e interruptores de Firmware Config {#new-firmware-config-pages-and-toggles}

| Sección | Clave / ID | Control | Valor predeterminado |
|---|---|---|---|
| Web | `protect_active_print` | Proteger impresiones activas (`true` / `false`) | `true` |
| Web | `config_restore` | Restauración de configuración extendida (`true` / `false`) | `true` |
| Recuperación (acción) | `export-extended-config` | Exportar copia de configuración extendida (`tarfile`) | — |
| Cámara | `camera-internal-stream-mode` | Modo de transmisión de cámara interna (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Cámara (enlaces) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Servicios (acción) | `restart-cameras` | Reiniciar transmisiones de cámara | — |
| Integraciones | `fork-firmware-upgrade` | Actualizaciones del firmware de la bifurcación (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Actualizaciones (acciones) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Buscar e instalar actualización de GitHub Releases | — |
| Integraciones | `spoolman_mirror_location` | Reflejar ubicación de Spoolman (ahora visible, `PRINTER_NAME` opcional) | `disabled` |
| Integraciones | `spoolman_duplicate_uid_guard` | Protección contra UID duplicados (`#694`) | `true` |
| Integraciones | `spoolman_extended_colors` | Metadatos de color extendidos (`#818`) | `true` |
| Integraciones | `spoolman_drop_logging` | Diagnósticos de descarte de ID de bobina (`#1003`) | `false` |
| Componentes de Snapmaker | `openrfid_transport` | Transporte Moonraker de OpenRFID (`socket` / `http`) | `socket` |
| Preferencias de impresión | `pbo_safe_pause` | Pausa segura de impresión por objeto (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Ajustes | `klipper_hooks` | Hooks de ciclo de vida de Klipper (`enabled` / `disabled`) | `enabled` |
| Ajustes | `wlan_powersave_disable` | Desactivar ahorro de energía Wi-Fi (`true` / `false`) | `true` |
| Supervisión y depuración | `service_supervisor` | Supervisor de reinicio automático de servicios (`true` / `false`) | `true` |
| Supervisión y depuración | `memory_status` | Panel de estado de memoria extendido (`true` / `false`) | `true` |
| Estado | `memory` | Panel de memoria y cgroups (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Solución de problemas (acción) | `collect-extended-diag` | Recopilar diagnósticos extendidos (archivo tar con datos ocultos) | — |

## Contratos `u1control` de la fase 7, independencia de la pantalla AI y API modulares {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Consulte [API y contratos de ForgeU1](u1_apis.md) para los esquemas de solicitudes y respuestas y los objetos de estado de Klipper. Todas las adiciones de la fase 7 permanecen dentro de rutas `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Contratos**: nginx `auth_request` con `X-Api-Key`, JWT, cookie o token de un solo uso; `block_while_printing: true` en cada ajuste y acción que reinicie Klipper o la impresora; estado del extractor del purificador; estado de SpoolLink; y `GET /firmware-config/api/capabilities`.
- **API**: RFID con lecturas exploratorias de solo lectura de NTAG213, programador de impresión, resumen y artefactos de calibración, telemetría de estado, controles de cámara y comprobación previa de impresión.
- **Objetos y ajustes de Klipper**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` y los opcionales `phase_stepping_unlocked` y `adaptive_pa_coil`.
- **Detección de defectos con AI**: funciona con ambas pantallas (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Correcciones adaptadas de Snapmaker `u1-klipper` y `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| PR original | Parche | Resumen |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Cambia `max(1.0, duty + 0.05)` a `min(1.0, duty + 0.05)` para que los reintentos de carga de la fase 3 aumenten `0.85` progresivamente hasta `1.0` en lugar de saltar a `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Conserva la temperatura de boquilla validada del archivo G-code en `FLOW_CALIBRATE` aunque se rechace otro campo de velocidad. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Informa de `max_z_velocity` y `max_z_accel` en el estado de `toolhead` cuando están definidos en `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Eleva Z antes del primer desplazamiento XY tras salir de un objeto omitido (apilado sobre `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Conserva el factor de flujo medido cuando se vuelve a alimentar el mismo filamento durante una pausa por agotamiento. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copia `result.get("print_stats", {})` con `dict(...)` para que se activen eventos de pausa y cancelación sin un cliente WebSocket conectado. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Añade los cinco stubs faltantes del analizador `BaseSlicer` U1 para que los laminadores que no son Orca (como Cura) no generen `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Añade `X-Request-Id` a `Access-Control-Allow-Headers` en las respuestas CORS de Moonraker. |

Omitidos del proyecto original de Snapmaker: `u1-fluidd` (`1.36.2`, anterior a `v1.39.0` de ForgeU1), `u1-moonraker#12` (entra en conflicto con `extended-afc`; `01_fix_unescaped_quotes.patch` ya elimina las comillas), `u1-moonraker#11` (ya incluido en el `2.2.0` original), `u1-klipper#19` y `u1-moonraker#16` (marcados solo para revisión), `u1-klipper#26` (PR masiva de 198 archivos) y `u1-klipper#16` (reintento de estacionamiento sin probar con nueva búsqueda de origen XY).

Las páginas estáticas de Filament Manager no tienen `auth_request` de nginx porque las cargas de página no envían un token Bearer y devolverían `401` con `force_logins`. Sus datos siguen usando el WebSocket autenticado de Moonraker.

## Actualizaciones de aplicaciones y preparación de publicación de la fase 5 {#wave-5-application-updates-and-release-readiness}

| Componente | Anterior | Actualizado | Notas |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` acepta la nueva navegación `allowlist` exclusiva de root. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Versión preliminar de corrección urgente del commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Establece `GOTOOLCHAIN=auto` porque `go.mod` necesita `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatible con `v1.0.3` y `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR solo de documentación `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) se ejecuta con etiquetas de control de versiones semántico o mediante ejecución manual. Compila `extended`, `extended-afc` y `extended-multiace`, adjunta las capas modulares y el manifiesto de aplicaciones, y redacta las notas de versión a partir de [CHANGELOG.md](../CHANGELOG.md) con sumas de verificación.
- `extended-config.py` conserva sus archivos de bloqueo como archivos ocultos, invisibles en Fluidd.
- `extended-diag` también oculta claves `auth` y credenciales dentro de las URL.
- `S99cloud` termina el cgroup de OctoEverywhere si no finaliza en 10 s.
- `01-check-ssh-config.patch` rechaza directorios `.ssh` enlazados simbólicamente.

También resueltos: `#981` (memoria agotada en Firmware Config: grupo de lectura, límite de cgroup `64M` y `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (códigos de subtipo `#999`) y `#792` (interruptor **Alimentación del lector RFID (ranuras 3 y 4)**).

## Incorporaciones del proyecto original, correcciones e interruptores de Firmware Config de la fase 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Compilación y documentación**: compila `rsync 3.2.7` desde el código fuente con OpenSSL 3 (`#970`, `#632`), añade comprobaciones de shebang, finales de línea y entorno de compilación, y almacenamiento atómico de descargas en caché (`#801`), y documenta AllMyPrinters (`#1011`), archivos de recuperación (`#926`) y compatibilidad Wi-Fi (`#877`).
- **Klipper**: bloqueo de avance de presión por extrusor (`#745`), anchuras de línea porcentuales en calibración de flujo y tareas de impresión (`#824`), tiempo de espera de arranque del purificador (`#989`), bloqueo manual y velocidad mínima del extractor (`#851`, `#895`), espera opcional de enfriamiento de Panda Breath (`#708`, `#552`) y ajustes de `#842`, `#766`, `#735` y `#913`. `14_resonance_tester_debug_shapers.patch` corrige un `TEST_RESONANCES` `TypeError`. La calibración inteligente de flujo (`#906`, `#556`) se ha rediseñado y comparte `[save_variables]` con `multiACE`.
- **Moonraker, autenticación y cámara**: compatibilidad con metadatos `#824`, alias de nombre de host mDNS (`#975`) y reinicio y apagado del host desde Fluidd mediante la capa `sudo` de Desterly (`#783`), que se rechaza con `409` durante una impresión. OctoEverywhere funciona con autenticación web (`#752`). Las transmisiones de cámara pueden requerir inicio de sesión (`#653`); RTSP en `:8554` y `:8555` permanece abierto.
- **SpoolLink y RFID**: corrige la colisión `SET_SPOOL_ID` en `extended-afc` y recorta los nombres de material y proveedor (`#617`), actualiza las tarjetas en caché desde Spoolman (`#902`), conserva el subtipo de etiqueta (`#366`), puede asignar la bobina seleccionada en Fluidd (`#617`) y documenta `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID incorpora colores degradados OpenSpool (`#818`), materiales de soporte Bambu (`#762`) y el borrado opcional de una bobina sin etiqueta (`#999`). Un escritor opcional gestiona etiquetas OpenSpool NTAG215 y NTAG216 (`#1030`).
- **Sistema**: nombre de host del dispositivo (`#979`), omisión del flasheo de MCU actualizadas (`#1024`), servidor de control Tailscale personalizado como Headscale (`#517`) y registro de diagnóstico SSH en USB (`#1031`).
- **Idiomas de pantalla táctil**: polaco, italiano y portugués europeo (`#1007`, `#917`), sin cambios en el binario original `gui`.

### Nuevos ajustes de Firmware Config de la fase 6 {#new-wave-6-firmware-config-settings}

| Sección | Clave / ID | Control | Valor predeterminado |
|---|---|---|---|
| Web | `host_power_actions` | Reinicio y apagado del host desde Fluidd (`true` / `false`) | `true` |
| Acceso remoto | `protect_cameras` | Proteger transmisiones de cámara (`true` / `false`) | `false` |
| Acceso remoto | `vpn_login_server` | URL opcional del servidor de control Tailscale (`LOGIN_SERVER`) | — |
| Red | `hostname_mode` / `hostname` | Nombre de host (`stock` / `auto` / `override`) | `stock` |
| Red | `mdns_hostname_alias` | Alias de nombre de host mDNS (`true` / `false`) | `true` |
| Detección de filamento | `rfid_tag_writer` | Escritor de etiquetas RFID (`true` / `false`) | `false` |
| Detección de filamento | `rfid_clear_stale` | Borrar bobina sin etiqueta (`true` / `false`) | `false` |
| Componentes de Snapmaker | `gui_language` | Idioma de pantalla táctil (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integraciones | `skip_current_mcu_flash` | Omitir flasheo de MCU actualizadas (`true` / `false`) | `false` |
| Integraciones | `spoolman_cache_reconcile` | Limpieza de caché de tarjetas Spoolman (`true` / `false`) | `true` |
| Integraciones | `spoolman_keep_tag_subtype` | Conservar subtipo de etiqueta (`true` / `false`) | `true` |
| Integraciones | `spoolman_fluidd_assign` | Asignar bobina seleccionada en Fluidd (`true` / `false`) | `false` |
| Integraciones | `panda_wait_cooldown` | Espera de enfriamiento de Panda Breath (`enabled` / `disabled`) | `enabled` |
| Preferencias de impresión | `smart_flow_calibration` | Calibración inteligente de flujo (`disabled` / `enabled`) | `disabled` |
| Preferencias de impresión | `exhaust_manual_lock` | Bloqueo manual del extractor (`disabled` / `enabled`) | `disabled` |
| Preferencias de impresión | `exhaust_min_speed` | Velocidad mínima del extractor (`0` / `10` / `20` / `30`) | `0` |
| Ajustes | `host_temperature_sensor` | Sensor de temperatura de placa principal (`disabled` / `enabled`) | `disabled` |
| Ajustes | `z_accel` | Aceleración Z (`stock` / `300` / `200` / `100`) | `stock` |
| Ajustes | `idle_timeout` | Tiempo de inactividad (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Ajustes | `gcode_arcs` | Resolución de arcos (`stock` / `fine`) | `stock` |
| Ajustes | `shaper_graphs` | Gráficos de Input Shaper (`disabled` / `enabled`) | `disabled` |

### Pulido de la fase 6.1 y verificación del `2.2.0.262` original {#wave-61-polish-and-stock-220262-verification}

- **Protección de alimentación (`08-guard-power-during-print.patch`)**: `/machine/reboot` y `/machine/shutdown` devuelven `409` mientras se ejecuta `systemUpgrade.sh` o `rk_ota`, incluso si Klipper no está disponible o `protect_active_print` está desactivado.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)**: no registra `U1.local` en el modo de nombre de host `stock`, por lo que varias impresoras no entran en conflicto. En otros modos, el `U1` original se resuelve al nombre de host del sistema. Los valores personalizados `mdns_hostname` siempre se registran.
- **Calibración inteligente de flujo (`15_flow_calibrator_end_result.patch`)**: omite la calibración solo cuando el extrusor de destino tiene un `current_k` y registra el valor aplicado.
- **Análisis NDEF (`12-add-ntag-raw-tag-access.patch`)**: solo es estricto con `[components] rfid_tag_writer` activado, por lo que las etiquetas antiguas y clonadas siguen siendo legibles sin él.
- **Verificado contra el rootfs original `2.2.0.262` (Docker, sin impresora)**: archivos de nombre de host, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` con las cuatro ubicaciones de cámara protegidas, la compilación `rsync 3.2.7` bajo el cargador original y los parches `41-feature-generic-purifier` en `printer.cfg` y `printer_v2.cfg`.

## Sincronización con el proyecto original (`5f58921a`) y actualizaciones de aplicaciones incluidas {#upstream-sync-5f58921a-and-bundled-app-updates}

- **Integrado `upstream/develop` (`5f58921a`)**: incluye `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (después de `1.1.5`): añade correcciones de agotamiento U1, selector de herramientas de pantalla principal, malla de cama larga y reintentos de reconexión.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): añade el módulo opcional `snapmaker_purifier` para métricas de la cubierta superior.
- **Mainsail `v2.20.0` (`#1039`)**: incorpora mediante cherry-pick `1f26f66b`.
- **DragonBreath `v1.1.22`**: restaura la curva de temperatura NTC original (corrige el desfase de ~2 °C) y filtra picos aislados del ADC PTC con una mediana de 3 muestras.
- **Informes del escritor de etiquetas RFID (`#1030`)**: incorpora mediante cherry-pick `01f49801`. `FILAMENT_TAG_PEEK` informa de etiquetas ausentes y errores de lectura en la consola, no como excepciones en la pantalla U1, y `FILAMENT_TAG_WRITE` espera hasta `30 s` para las comprobaciones de etiquetas.
- **Compatibilidad de lectura NTAG213 (`#1033`)**: `13-read-ntag213.patch` se detiene en la página 45 salvo que la etiqueta indique NTAG215 o NTAG216. Consulte [Compatibilidad RFID](design/rfid.md).
- **Borrado de etiqueta ausente de SpoolLink (`#1034`)**: **Borrar bobina cuando falta la etiqueta** (`[spoolman] clear_missing_card`, predeterminado `true`).
- **Documentación de recuperación del flasheo (`#1037`)**: incorpora mediante cherry-pick `37437566` en la [Guía de instalación](install.md).
- **Claves de host SSH (`30-feature-ssh`)**: rechaza una clave de host Ed25519 enlazada simbólicamente y exige `root:root` y `0600`.
- **Actualizaciones de firmware exclusivas de la bifurcación**: las compilaciones y el hook de arranque rechazan los espejos del proyecto original y `fork_upgrade` usa `auto` de forma predeterminada. Consulte [Actualización de firmware](firmware_upgrade.md).
- **Actualizaciones de firmware modular dividido (`04-modular-updates`)**: montajes de capas de solo lectura en un `BASE_VERSION` exacto, sustituciones de aplicaciones solo de datos, reversión tras 2 arranques sin confirmar y limpieza de recuperación USB. Consulte [Actualizaciones de firmware modular dividido](modular_updates.md).

## Interfaz Snapmaker U1 Studio, documentación de ayuda sin conexión y temas Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Configuración del firmware](firmware_config.md) rediseñada con la paleta U1 Studio Dark y Light, barra de navegación adaptable, paleta de comandos (`/` o `Ctrl+K`/`⌘K`), tarjetas de telemetría (sistema, red, desgaste eMMC, memoria), filtros de elementos modificados y categoría, diagrama `T0–T3` de intercambio de soportes RFID y panel de ejecución con temporizador y registro en directo.
- Se añadió documentación sin conexión, empaquetada por `scripts/build_docs_bundle.py` en `docs-bundle.json` (documentación de usuario e índice completo) y `docs-reference.json` (documentación de desarrollo y diseño, cargada bajo demanda). Un renderizador Markdown basado solo en DOM y protegido contra XSS la muestra en una vista de **Ayuda y documentación** y un panel de ayuda contextual.
- Se añadieron temas U1 Studio para Fluidd y Mainsail (`[web] theme`: `u1-dark`, `u1-light` o `stock`, predeterminado `u1-dark`). La parada de emergencia conserva su color carmesí de alto contraste, las personalizaciones `.theme/` y `.fluidd-theme/` del usuario siguen aplicándose y ambas aplicaciones reciben el logotipo `u1.svg` de 4 cabezales.

## Problemas conocidos de `2.2.0` en el proyecto original {#known-220-upstream-issues}

- **Pérdida de conexión de HelixScreen (`#1012`, `#1021`)**: Las incidencias abiertas del proyecto original informan de que HelixScreen pierde conexiones (`disconnected`) o no logra conectarse y actualizarse en compilaciones rolling `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). La fase 4 añade `03-fix-klippy-ready-state.patch` en `12-patch-moonraker` para corregir la condición de carrera `notify_klippy_ready` / `_klippy_started` que exponía `startup` durante las notificaciones de disponibilidad; verifique HelixScreen en una impresora antes de activar `gui: helixscreen`.
- **Cortes de red intermitentes (informes de `#973`)**: Varios usuarios informaron de desconexiones Wi-Fi o de red cada 2–3 minutos y picos de ping superiores a `3000 ms` en compilaciones `2.2.0.262`, mientras que otros usuarios informaron de conectividad normal. Verifique la estabilidad de la conexión en la impresora de destino antes de impresiones largas.
- **Ajustes TMC frente a compensación de vibraciones del motor (sin probar)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` y `tmc_current.cfg`) sustituye parámetros de controladores TMC2240/TMC2209 en placas principales equipadas con TMC (oculto en placas `gd32h757`; consulte [Ajustes de Klipper](tweaks.md) y [Versiones de impresora](design/printer_versions.md)). La interacción entre esas sustituciones y la compensación de vibraciones del motor `2.2.0` no se ha verificado en hardware.
- **Detección de acumulaciones con `[camera] internal: paxx12` (sin probar)**: Cuando `[camera] internal` es `paxx12`, `60-app-camera` inicia `lmd` con `libv4l2-imposter.so` (NV12 `1920x1080` mediante `/tmp/capture-mipi-raw.sock` y `/dev/video11`). La detección de acumulaciones original `2.2.0` no se ha verificado bajo el servicio de sustitución de cámara `paxx12`.

## Lista de comprobación de seguridad de la impresora {#printer-safety-verification-checklist}

Complete estas comprobaciones en una impresora de prueba antes de usar una compilación de la bifurcación a diario.

### Comprobaciones pendientes de 1.2.0 {#pending-120-checks}

- Comprueba la migración de las claves SSH y el acceso tras reiniciar. Antes de volver a `1.1.0`, prepara otra forma de acceso porque esa versión busca las claves en la ubicación anterior.
- Mide la frecuencia de fotogramas de la cámara interna. Tras guardar la configuración wifi, comprueba que solo `root` pueda acceder a `/oem/.hook-tmp` y que la red vuelva a conectarse después de reiniciar.

### Comprobaciones pendientes de 1.1.0 {#pending-110-checks}

Estas comprobaciones requieren autorización del operador y una impresora física. Las pruebas locales y la emulación no pueden confirmarlas.

- Compruebe el inicio de sesión de Fluidd, las cámaras protegidas, la pantalla remota y Firmware Config con Moonraker en marcha y detenido. Confirme la recuperación HTTPS y la autenticación de cliente.
- Instale una actualización modular sobre una Base anterior. Compruebe la confirmación, la reversión tras un arranque fallido, la recuperación USB, la reconexión Wi-Fi y los permisos de dispositivos USB.
- Compare los tiempos de cambio de herramienta tras un cambio fallido. Compruebe la purga inicial, la temperatura de búsqueda precisa del origen Z, la limpieza, la purga, la calibración inteligente de flujo y la restauración del ventilador tras completar y cancelar.
- Compruebe la refrigeración del controlador en placas compatibles, la exposición manual de la cámara, la detección de acumulaciones en la boquilla, los idiomas de pantalla táctil y la reconexión de HelixScreen.
- Registre los picos de memoria en reposo y durante la impresión mientras Syncthing transfiere datos. Compare la memoria de la impresora con Ask AI activado y desactivado. Mida la memoria del navegador por separado.

### Flasheo de MCU {#mcu-flashing}

- Confirme que el perfil de destino se compila sin errores, sin tolerancia de parches ni rechazos (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`, además de cualquier perfil de mod).
- Conserve una imagen original o `.bin` anterior que funcione en una unidad USB FAT32 para la recuperación.
- Después de la actualización local por USB, verifique que `mcu0` y todas las MCU de cabezales conectadas (`head0`–`head3`) indiquen las versiones esperadas y que Klipper alcance `ready` sin fallos `check-restore` durante el arranque.

### Movimiento {#motion}

- Verifique la búsqueda de origen `G28` y las transiciones de acoplamiento y desacoplamiento de los cuatro cabezales, comprobando que no haya fallos falsos del detector de estacionamiento (`#938`).
- Ejecute una prueba de pausa y reanudación con objeto omitido (`#869`) y una prueba de distancia libre de pausa y reanudación de impresión por objeto con un objeto alto ya impreso (`#763`).
- En placas TMC, si activa `tmc_autotune.cfg` o `tmc_current.cfg`, pruebe impresiones cortas para detectar pérdida de pasos, desplazamientos de capa y ruidos o calentamiento anormales de motores con la compensación de vibraciones `2.2.0`. Confirme que las placas `gd32h757` no cargan configuraciones TMC.

### Temperatura y ventiladores {#thermal-and-fans}

- Verifique que las temperaturas de la cama y del hotend se lean correctamente a temperatura ambiente y en el punto de ajuste, y confirme que `Heated Bed Type` (`Stock` frente a `R3men Graphite Bed`) corresponda al hardware instalado.
- Verifique las transiciones de velocidad del ventilador de capa y los tiempos de `M106`/`M107` durante los cambios de herramienta (`#787`).
- Verifique `[fan_generic exhaust_fan]` y `[fan_generic circulation_fan]` (`#963`) y la detección de presencia de la cubierta superior tras reinicios de Klipper (`#989`).

### Comprobaciones de inicio de impresión {#print-start-gating}

- Suba archivos G-code en subdirectorios (incluidos archivos con comillas en metadatos de filamento del laminador y miniaturas UFP) y verifique que las miniaturas y los parámetros de inicio se analicen correctamente (`#750`, `#960`, `#971`).
- Verifique las comprobaciones de boquillas mixtas (`#929`) y la admisión de PCTG de `0.2 mm` (`#930`) frente a las asignaciones de herramientas esperadas.
- Confirme que `afc-lite` y el mod completo `afc` no se pueden activar juntos (`#962`) y verifique que los [hooks de impresión de Klipper](klipper_hooks.md) se ejecuten en `PRINT_START`, `PRINT_END` y `CANCEL_PRINT`.

### Bloqueo de acceso SSH {#ssh-lockout}

- Verifique que el inicio de sesión SSH root existente funcione y que las claves públicas se guarden de forma persistente antes de cambiar al modo `pubkey_only` (`#937`).
- Pruebe el inicio de sesión con clave en una sesión de terminal nueva antes de cerrar una sesión root activa.
- Confirme que [Configuración del firmware](firmware_config.md) siga accesible mediante HTTP por si se necesita `Reset Extended to Defaults`.

### Pantalla {#display}

- Deje que la pantalla táctil original entre en suspensión y se reactive durante varios ciclos para confirmar que la pantalla LCD física se recupera sin errores DRM/IOMMU de pantalla negra (`#896`).
- Verifique que [Acceso remoto a la pantalla](remote_screen.md) (`/screen/stream`, `#827`) muestre y actualice fotogramas tanto con la retroiluminación física encendida como apagada.
- Si prueba HelixScreen, supervise el estado de conexión de Moonraker y Klipper durante reinicios y periodos de inactividad (`#1012`, `#1021`), y mantenga `[camera] internal` establecido en `paxx12` o `snapmaker` para que arranque `lmd`.

### Identidad del filamento {#filament-identity}

- Verifique que las cuatro ranuras del alimentador detecten etiquetas originales Snapmaker y etiquetas OpenRFID después del arranque y del reinicio de Klipper (`#1025`), y compruebe el orden físico de los soportes y el comportamiento de intercambio (`#942`).
- Verifique la decodificación de subtipos de Snapmaker (códigos `#999` 9–18, `Gradient` = 19 y alternativa `Basic` para subtipos desconocidos).
- Si usa Spoolman, verifique la caducidad de la caché de tarjetas a los 14 días (`#1013`), la recuperación después de un reinicio de Spoolman (`#748`) y la duplicación de ubicación de la bobina cargada (`#987`).
