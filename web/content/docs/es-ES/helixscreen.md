---
title: "Interfaz táctil HelixScreen (experimental)"
---

# Interfaz táctil HelixScreen (experimental) {#helixscreen-touchscreen-gui-experimental}

Sustituye la interfaz táctil original de Snapmaker por [HelixScreen](https://github.com/prestonbrown/helixscreen), una interfaz táctil de terceros para Klipper.

> **Nota**: HelixScreen se descarga a demanda cuando lo selecciona el usuario. Consulta
> [diseño de integración de terceros](design/third_party.md) para obtener detalles sobre cómo
> se gestionan los componentes externos.

> **Advertencia**: Esta función es experimental y sustituye completamente la interfaz original.
> Las funciones de la pantalla Snapmaker que no forman parte de HelixScreen no están disponibles
> mientras esté seleccionado. Volver a la interfaz original requiere cambiar un solo ajuste.

## Opciones {#options}

- **snapmaker** - Interfaz táctil original de Snapmaker (predeterminada)
- **helixscreen** - HelixScreen

## Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Snapmaker Components y selecciona HelixScreen bajo Touchscreen GUI. Esto descarga e instala HelixScreen (unos 46 MB en `/oem/apps/helixscreen`) y después reinicia la impresora para aplicarlo; la interfaz solo se sustituye mientras se inicia `lmd`.

Al volver a seleccionar Snapmaker se elimina `/oem/apps/helixscreen` y se reinicia, por lo que volver a HelixScreen lo descarga de nuevo.

## Configuración manual (avanzada) {#manual-setup-advanced}

Requiere [acceso SSH](ssh_access.md) a la impresora.

**Paso 1:** Descarga HelixScreen (requiere conexión a internet):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Paso 2:** Edita `extended/extended2.cfg` y establece `gui`:

```ini
[components]
gui: helixscreen
```

**Paso 3:** Reinicia.

## Cómo funciona {#how-it-works}

La interfaz original es `/usr/bin/gui`, iniciada y supervisada por `/usr/bin/lmd` desde una ruta compilada en el binario; no hay script de inicio ni lanzador que redirigir. Por ello, el gancho `/etc/hooks/lmd.d/30-helixscreen.sh` monta el binario `helix-screen` sobre `/usr/bin/gui` antes de que se inicie `lmd`, para que `lmd` ejecute y supervise HelixScreen exactamente como haría con la interfaz original. El binario original nunca se inicia, por lo que nunca toma el control maestro de DRM y la pantalla se transfiere limpiamente.

El montaje se aplica en cada inicio de `lmd` y solo existe en memoria, por lo que seleccionar `snapmaker` (o reiniciar sin el ajuste) restaura el comportamiento original sin tener que deshacer nada en disco.

[Pantalla remota](remote_screen.md) sigue funcionando: HelixScreen renderiza mediante DRM y nunca escribe en el búfer de pantalla que captura `fb-http`, por lo que se le pide que duplique cada imagen renderizada en `/dev/fb0`.

## Ajustes {#settings}

HelixScreen escribe sus ajustes, temas y asignaciones de bobinas en `printer_data/config/extended/helixscreen/`, para que sobrevivan tanto a un reinicio como a una actualización de firmware. De forma predeterminada los conservaría en su propio directorio de instalación, que se sustituye cada vez que se descarga una nueva versión.

`extended-recover` aparta el directorio y `full-recover` lo elimina junto con el resto de la configuración extendida; consulta [Persistencia de datos](data_persistence.md).

## Detección de defectos por IA {#ai-defect-detection}

La detección de defectos por IA integrada (`defect_detection.py` y el servidor de cámara `lmd`) permanece activa cuando se selecciona `gui: helixscreen`. Como HelixScreen no incluye el menú original de ajustes de IA, activa o desactiva la detección general, la detección de espagueti, las comprobaciones de la placa y la detección de acumulación en la boquilla desde Firmware Config (**AI Defect Detection**) o mediante `/server/ai_detection/status` y `/server/ai_detection/config` (consulta [API y contratos de U1 Extended](u1_apis.md)).

## Limitaciones conocidas {#known-limitations}

- **La cámara no debe estar en Disabled.** En ese caso `lmd` no se inicia
  y es el encargado de iniciar la interfaz; esto también se aplica a la interfaz original.
