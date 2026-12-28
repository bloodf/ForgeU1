---
title: "Anycubic ACE mediante multiACE"
---

# Anycubic ACE mediante multiACE {#anycubic-ace-via-multiace}

Esta integración experimental se distribuye en el perfil ForgeU1 `extended-multiace` (incluido en las versiones de ForgeU1 y en las compilaciones `rolling`). El paquete del proveedor multiACE solo se descarga al seleccionarlo en Firmware Config; no se incluye en la imagen de firmware.

Esta integración empaqueta [multiACE](https://github.com/decay71/multiACE), la implementación original de Anycubic ACE creada por [Decay (@decay71)](https://github.com/decay71) y desarrollada con sus colaboradores. El empaquetado original para U1 fue creado por `@paxx12`; la implementación ACE original es obra de los autores de multiACE.

Esta integración fija una versión publicada de multiACE para la validación de hardware en la imagen `extended-multiace`. Las pruebas iniciales en impresora confirmaron que un ACE 2 Pro puede alcanzar el estado listo después de corregir un problema de permisos del dispositivo serie; las operaciones de filamento y el comportamiento de reconexión aún se están probando. La integración sigue siendo experimental aunque la versión del proveedor sea una versión normal.

multiACE sigue el mismo modelo general que otras aplicaciones opcionales de terceros en ForgeU1: la versión del proveedor se fija en el código fuente del firmware, se descarga a demanda y se verifica mediante una suma SHA256.

## Activación {#enable-it}

1. Instala la imagen `extended-multiace` desde [Versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases).
2. Abre **Firmware Config** y después **Integrations**.
3. Establece **multiACE Integration** en **Enabled**.
4. Confirma la acción y permite que la impresora se reinicie.

Los canales ForgeU1 `stable` y `rolling` incluyen una imagen `extended-multiace` correspondiente.

Elimina cualquier copia de multiACE instalada por separado o iniciada manualmente antes de activar esta opción. No debe haber dos copias activas al mismo tiempo: ambas pueden intentar proporcionar los mismos módulos de Klipper o el mismo puerto web.

Para el adaptador probado con ACE 2 Pro (ID USB `1a86:7523`), añade `v2_extra_usb_ids: 1a86:7523` bajo la sección `[ace]` existente de `/home/lava/printer_data/config/extended/ace.cfg`. El valor predeterminado no acepta intencionadamente cualquier adaptador serie genérico como ACE. ForgeU1 instala una regla udev persistente para este ID USB exacto, de modo que la cuenta `lava` pueda abrir el dispositivo serie después del arranque y de reconectar USB. La misma regla también cubre el adaptador CH9104 de cuatro puertos (ID USB `1a86:55d5`) usado en conexiones en cadena. Comprueba ese comportamiento después de instalar este cambio; la impresora de pruebas necesitó anteriormente una corrección manual de permisos puntual antes de que ACE alcanzara el estado listo.

Al activar multiACE, ForgeU1 comprueba si el paquete instalado difiere de la versión fijada y revisada del firmware y lo actualiza cuando es necesario. Si multiACE ya está activado, la acción rápida **Upgrade pinned multiACE package** realiza la misma actualización y reinicia después.

La primera instalación también instala las dependencias web con versiones restringidas del proveedor en el paquete MultiACE versionado. Puede tardar más que los inicios posteriores y requiere que la impresora pueda descargar el paquete y las dependencias. Por tanto, las dependencias sobreviven al reinicio sin requerir el modo de persistencia de depuración del firmware.

## Qué gestiona ForgeU1 {#what-forgeu1-manages}

El firmware controla los límites de la integración, mientras que el proveedor controla el comportamiento de ACE:

- La URL exacta de la versión del proveedor y su suma SHA256 están fijadas en la
  definición del paquete de firmware.
- La versión se instala en `/oem/apps/multiace/` con un enlace `latest`.
- Los módulos Klipper del proveedor se montan como solo lectura sobre sus rutas originales solo
  cuando se selecciona `components ace: multiace`.
- Los archivos originales no se sobrescriben. Al desactivar el componente se eliminan los
  montajes y se restauran las rutas originales en el siguiente inicio de Klipper.
- La configuración persistente se conserva en
  `/home/lava/printer_data/config/extended/multiace/`.
- La configuración del proveedor se enlaza al directorio normal de inclusiones
  extendidas de Klipper solo mientras la integración gestionada está activada.
- La interfaz web se sirve mediante el origen autenticado de Fluidd o Mainsail en
  `/multiace/`; su servidor solo escucha en localhost.
- El paquete gestionado del proveedor desactiva la instalación y desinstalación independientes,
  la actualización automática y el cambio de modo mediante copia de archivos. Los cambios de modo de ejecución entre multiACE y el cabezal siguen disponibles. ForgeU1 gestiona las actualizaciones del paquete mediante la versión y suma de comprobación fijadas y revisadas.
- ForgeU1 conserva una limpieza idempotente de macros obsoletas de envoltura de actualización en
  configuraciones persistentes creadas por el archivo de prueba anterior; no pasa la antigua variable de entorno para desactivar actualizaciones. El paquete gestionado del proveedor se distribuye sin esas envolturas y aplica por sí mismo el modo gestionado.

La integración utiliza el marcador independiente de plataforma `.multiace-managed` en su directorio de estado persistente. El PR de paquete gestionado de Decay define este contrato del proveedor:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (el directorio que contiene `printer.cfg`,
  `/home/lava/printer_data/config` en la U1)
- `MULTIACE_PRINTER_DATA`

El marcador y las rutas permiten que multiACE distinga una instalación gestionada por la plataforma de su instalación independiente sin acoplar el código del proveedor a rutas o nombres específicos del firmware. ForgeU1 pasa el contrato de cinco variables al servicio web gestionado y conserva las rutas U1 predeterminadas del proveedor para Klipper.

## Desactivar o eliminar {#disable-or-remove-it}

En Firmware Config, establece **multiACE Integration** en **Disabled** y confirma el reinicio. El servicio de ForgeU1 detiene la interfaz web, elimina los montajes del proveedor y elimina el paquete descargado. La configuración persistente de ACE se conserva intencionadamente para poder inspeccionarla o reutilizarla si la integración se vuelve a activar.

Si hay un paquete presente pero no se puede activar, el proceso de activación falla de forma segura: desmonta cualquier montaje parcial del proveedor y deja disponibles las rutas originales de Klipper. Un archivo en conflicto o un puerto web del proveedor ya ocupado se trata como error en lugar de sustituir silenciosamente otra instalación.

## Versión fijada y alcance actuales {#current-pin-and-scope}

ForgeU1 fija la versión `2.01.1` de multiACE de la [versión preliminar `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (corrección urgente desde `release1.99`), compilada a partir del commit de código fuente [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). La URL exacta del archivo gestionado y su SHA256 están fijados en la definición del paquete; el instalador no sigue una versión `latest` cambiante ni una rama sin verificar. Esta versión incluye el túnel Gen 1, la herramienta de comprobación previa web y los módulos Klipper separados (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` y otros) como archivos obligatorios del paquete gestionado. ForgeU1 monta cada uno de ellos en el árbol `extras` de Klipper.

Mientras multiACE está activado, `filament_feed_ace.py` y `extruder_ace.py` sustituyen a `filament_feed.py` y `extruder.py`, por lo que estos parches de ForgeU1 están inactivos:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (solo el bloque `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- el límite superior de `preload_length` de `39-feature-filament-feeders`

El archivo gestionado `v2.01.1` incluye `tools/merge_ace_cfg.py`, por lo que ForgeU1 invoca la herramienta del proveedor durante la actualización del paquete para fusionar nuevas opciones de plantilla en un `ace.cfg` de usuario existente.

Esta es una integración preliminar para pruebas de hardware. Se han comprobado la estructura del paquete, la verificación de suma, la sintaxis de shell y las pruebas del proveedor sobre los límites de gestión; la carga y descarga de ACE, los cambios de herramienta, la recuperación y el comportamiento en impresiones largas aún requieren pruebas en una impresora conectada.

Notifica los problemas del protocolo ACE, la detección de dispositivos y el comportamiento de la interfaz multiACE en el gestor de incidencias de multiACE en https://github.com/decay71/multiACE/issues. Notifica los problemas de empaquetado del firmware, selección de componentes, permisos de dispositivos y activación en el gestor de incidencias de ForgeU1 en https://github.com/bloodf/ForgeU1/issues.

La imagen `extended-multiace` está separada del perfil AFC; ninguna imagen combina ambos.
