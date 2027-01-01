---
title: "Compilar desde el código fuente"
---

# Compilar desde el código fuente {#building-from-source}

## Comprender las capas superpuestas {#understanding-overlays}

ForgeU1 modifica el firmware original de Snapmaker mediante capas superpuestas. Cada capa puede realizar una o varias de estas tareas.

- Añadir parches para modificar archivos existentes del firmware
- Copiar archivos adicionales al sistema de archivos raíz del firmware
- Ejecutar scripts durante la compilación para instalar componentes
- Activar funciones sin cambiar el código fuente del firmware base

Cada capa es independiente y está numerada para controlar el orden de aplicación. Este enfoque modular facilita:
- Activar o desactivar funciones incluyendo o excluyendo capas
- Añadir modificaciones personalizadas sin conflictos

Para componentes externos de terceros, consulte [Integraciones de terceros](design/third_party.md).

Para detalles de la API RFID externa y su asignación, consulte [Compatibilidad con RFID externo](design/filament_detect.md).

Para funciones que dependen de la placa principal, consulte [Versiones de impresora](design/printer_versions.md).

## Requisitos previos {#prerequisites}

- Git con compatibilidad con submódulos
- Docker con su servicio en ejecución

El script `./dev.sh` compila y ejecuta un contenedor Debian Trixie con las herramientas de compilación nativas y los compiladores cruzados ARM64 utilizados para compilar el firmware. No ejecuta un sistema Debian ARM64.

En Windows, use WSL2 con la integración de Docker Desktop y mantenga el repositorio en el sistema de archivos Linux de WSL, por ejemplo en `~/src`. El lanzador `./dev.sh` comprueba el tipo de sistema de archivos del repositorio y se detiene antes de iniciar Docker si WSL usa un sistema de archivos montado desde Windows (`drvfs` o `9p`). Mueva el repositorio al sistema de archivos Linux de WSL y vuelva a ejecutar el comando. Git extrae los archivos de texto con finales de línea LF, incluidos los scripts sin extensión. Antes de crear la imagen squashfs, el compilador se detiene si un script preparado tiene un shebang con CRLF o si no puede terminar de examinar el sistema de archivos.

## Repositorio de código fuente {#source-repository}

Compile desde el [repositorio de ForgeU1](https://github.com/bloodf/ForgeU1). El sitio Next.js para Vercel usa `web/` y se despliega en [forgeu1.vercel.app](https://forgeu1.vercel.app). Los paquetes sin conexión de **Ayuda y documentación** de la impresora proceden de `docs/` mediante `scripts/build_docs_bundle.py`.

### Usar el espejo de Codeberg {#using-codeberg-mirror}

Para obtener las dependencias de cámara y pantalla de terceros `paxx12` desde [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configure Git para reescribir el prefijo de URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Este ajuste global afecta a todos los repositorios que usan el prefijo indicado.

## Inicio rápido {#quick-start}

Compile las herramientas y descargue el firmware:

```bash
./dev.sh make tools
./dev.sh make firmware
```

La compilación verifica las descargas frente a valores SHA256 fijados. Solo sustituye una descarga en caché después de que la sustituta supere la verificación.

Compile el perfil `extended` de ForgeU1.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Los flujos de publicación establecen `FIRMWARE_SOURCE_URL` con la URL del repositorio donde se ejecutan y la imagen la guarda en `/etc/FIRMWARE_SOURCE_URL`. Otras compilaciones no tienen este archivo.

Abra una shell en el entorno de desarrollo:

```bash
./dev.sh bash
```

## Pruebas {#tests}

Ejecute las pruebas de descarga y caché sin descargar el firmware original:

```bash
./dev.sh make test-downloads
```

Ejecute el conjunto completo de pruebas:

```bash
./dev.sh make test
```

El objetivo completo ejecuta las pruebas de regresión de descarga, caché y protección de compilación, compila las herramientas de firmware y verifica que la imagen original fijada se mantiene idéntica byte por byte tras desempaquetarla y volver a empaquetarla. Descarga la imagen original si aún no está en caché. Las pruebas de protección cubren el rechazo del sistema de archivos WSL y la detección de shebangs con CRLF en archivos preparados.

La integración continua de solicitudes de incorporación ejecuta este conjunto antes de compilar los perfiles rolling actuales. Una ejecución más reciente de la misma solicitud cancela la ejecución anterior; las solicitudes separadas se ejecutan de forma independiente.

## Mods {#mods}

El argumento `PROFILE` se interpreta como `<firmware>[-<mod>]*`: un único nombre de firmware obligatorio seguido de cero o más nombres de mods opcionales, cada uno unido mediante `-`. El nombre del firmware selecciona las capas de `overlays/firmware-<firmware>/` y cada nombre de mod añade capas de `overlays/mods/<mod>/`. Los mods se pueden combinar libremente, por ejemplo `extended-devel`, `extended-qemu` o `extended-devel-qemu`.

Ejecute `make mods` para listar los firmwares y mods disponibles actualmente.

Consulte [Mods](mods.md) para conocer las convenciones de nombres y las reglas para aportar su propio mod.

## Capas superpuestas {#overlays}

Las capas se organizan en categorías según su alcance y los mods de compilación. Cada capa está numerada para indicar el orden de aplicación dentro de su categoría.

### Categorías de capas {#overlay-categories}

- **common/** - Modificaciones principales aplicadas a todas las compilaciones de firmware
- **firmware-\<name\>/** - Modificaciones específicas de un firmware, por ejemplo `firmware-extended/`
- **mods/\<name\>/** - Capas opcionales y combinables activadas al añadir `-<name>` a `PROFILE`, por ejemplo `mods/devel/`

## Opciones de compilación {#build-options}

- `extended-devel` - Añade las capas del mod `devel` desde `overlays/mods/devel/`
  - por ejemplo `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - Añade las capas del mod `qemu` desde `overlays/mods/qemu/` (conexión en caliente de eth0 y asignación hwdb de virtio-touch para el entorno de desarrollo QEMU)
  - por ejemplo `./dev.sh make build PROFILE=extended-qemu`
  - Los perfiles QEMU usan gzip para SquashFS porque el kernel fijado del emulador no puede montar imágenes Zstandard. Los perfiles de impresora siguen usando Zstandard.
  - QEMU conserva la hora del equipo anfitrión mediante el reloj virtual para que el navegador acepte los nuevos inicios de sesión.
- `extended-afc` - **Experimental; incluido en las versiones de ForgeU1.** Añade las capas del mod `afc` desde `overlays/mods/afc/` e integra el [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) completo para hardware AFC físico (concentradores, búferes, control de canales) mediante bus CAN. Consulte [Mod AFC experimental](#experimental-afc-mod) más abajo.
  - por ejemplo `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Experimental; incluido en las versiones de ForgeU1.** Añade el mod `multiace` mantenido desde `overlays/mods/multiace/` para compatibilidad con Anycubic ACE. Es un perfil distinto de `extended-afc`.
  - por ejemplo `./dev.sh make build PROFILE=extended-multiace`

### Funciones del mod devel {#devel-mod-features}

Al ejecutar firmware compilado con el mod `devel`, hay disponibles herramientas de desarrollo adicionales:

**Gestor de paquetes Entware**

> Entware se considera un componente poco fiable,
> y podría eliminarse en cualquier momento sin previo aviso.

El mod devel incluye compatibilidad con Entware para instalar paquetes adicionales. Después de iniciar el firmware devel, inicialice Entware:

```bash
entware-ctrl init
```

Esto configura el entorno de Entware en `/userdata/extended/entware` e instala los paquetes iniciales.

Otros comandos de entware-ctrl:

- `entware-ctrl start` - Activar Entware (montar /opt)
- `entware-ctrl stop` - Desactivar Entware (desmontar /opt)
- `entware-ctrl nuke` - Eliminar por completo la instalación de Entware

Una vez inicializado, use `opkg` para instalar paquetes desde el repositorio de Entware.

### Mod AFC experimental {#experimental-afc-mod}

> **Experimental**: El mod `afc` no lo mantiene ForgeU1 (consulte
> [Mods](mods.md#rules)) y puede fallar o eliminarse en cualquier momento sin previo
> aviso. Se distribuye en las versiones de ForgeU1 como perfil opcional y permanece
> desactivado en Firmware Config hasta que se active explícitamente.

A diferencia de [AFC-Lite Stub](afc-lite.md), una capa de compatibilidad que solo informa del estado y está incluida en la compilación normal `extended`, el mod `afc` añade el [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) **real** para quienes tienen hardware AFC físico (concentradores, búferes, control de canales) conectado mediante bus CAN. Este mod:

- Clona `AFC-Klipper-Add-On` desde el repositorio original durante la compilación en
  `/home/lava/AFC-Klipper-Add-On`.
- Añade reglas udev que activan el chip CAN integrado a 1 Mbps para que se pueda acceder
  a las MCU AFC; consulte [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) para instrucciones de cableado y flasheo de MCU.
- Aplica parches al analizador de metadatos G-code de Moonraker y a la gestión de extrusores de Klipper
  para que sean compatibles con los extrusores de canales virtuales de AFC.
- Expone un interruptor **Activar complemento AFC-Klipper-Add-On** en
  **Integraciones** de la configuración de firmware de Fluidd/Mainsail, que ejecuta el instalador propio de AFC-Klipper-Add-On para integrarlo en Klipper. Está desactivado de forma predeterminada incluso en compilaciones `extended-afc`. AFC Lite y el complemento completo son mutuamente excluyentes: activar el complemento completo elimina la configuración de AFC Lite y se rechaza la activación de AFC Lite mientras el complemento completo esté activo; desactive primero el complemento completo.

### Estructura de directorios {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Estructura de capas {#overlay-structure}

Cada directorio de capa puede contener:

- `patches/` - Archivos de parches aplicados al firmware extraído
- `root/` - Archivos copiados al sistema de archivos raíz del firmware
- `scripts/` - Scripts ejecutados durante la compilación del firmware
- `pre-scripts/` - Scripts ejecutados antes del proceso principal de compilación

### Orden de aplicación {#application-order}

Las capas se aplican en este orden:

1. Todas las capas de `common/` (en orden numérico)
1. Las capas específicas del firmware de `firmware-${firmware}/` (en orden numérico)
1. Las capas específicas de mods de `mods/${mod}/` (en orden numérico), para cada `-${mod}` de `PROFILE`, en el orden indicado

### Funciones de Firmware Config {#firmware-config-functions}

Las capas añaden entradas a la página de Firmware Config mediante archivos YAML en `/usr/local/share/firmware-config/functions/`. Cada carga de la página evalúa `get_cmd` e `if` de cada entrada, y Firmware Config se ejecuta con un límite de memoria de 96 MB, así que prefiera las formas que no inician un proceso:

- Un `get_cmd` que sea exactamente `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` se lee dentro del propio proceso (mismo analizador y mismos valores predeterminados que el script).
- Un `if` que usa `config` compara un valor de `extended2.cfg` sin ejecutar ningún comando.

Las secciones de estado, los ajustes, las acciones, las acciones rápidas y los enlaces solo se muestran cuando se cumple su `if` opcional. Una condición es una de las siguientes:

```yaml
# Un comando de shell, verdadero cuando termina con 0
if: test -e /var/run/printer-v1

# Un valor de configuración. `default` se aplica cuando la clave no está definida (vacío si se omite),
# `file` lee un archivo de configuración distinto de extended2.cfg y debe ser una ruta absoluta
if: {config: [components, upgrade], default: none, is: stable}

# `is` coincide con cualquier valor de una lista, `not` con ninguno de ellos
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: se cumplen todas las condiciones de la lista. `all:` hace lo mismo que una lista simple
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: se cumple al menos una. `any` y `all` se pueden anidar
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` y `all` se detienen en la primera condición que decide el resultado, así que ponga las comprobaciones de configuración antes que los comandos. Una lista simple solo se permite en el nivel superior; dentro de `any` o `all`, use `all:`.

Los valores se comparan como texto. Los booleanos de YAML se convierten en `true` y `false`, así que escriba `yes`, `no`, `on` y `off` entre comillas cuando el archivo de configuración contenga esas palabras.

Una entrada se oculta, y se registra el motivo, cuando su condición no es válida o no se puede evaluar; por ejemplo, ante una clave desconocida, una lista vacía, un comando que tarda más de 5 segundos o un archivo de configuración que no se puede analizar. Una sección de estado con `if` también se oculta mientras ninguno de sus elementos tenga un valor.

La condición se vuelve a comprobar antes de ejecutar un ajuste o una acción, por lo que una página abierta no puede ejecutar una entrada que ya no está disponible. `if` sustituye a `if_cmd`, `if_config` y al `condition` de los enlaces. Una entrada que todavía tenga una de estas claves se oculta y se registra.

### Integrar parches de Klipper del proyecto original {#integrating-upstream-klipper-patches}

La capa `11-patch-klipper` en `firmware-extended/` adapta commits de Klipper del proyecto original. Para añadir parches nuevos:

1. **Descargue el commit como parche desde GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub ofrece cualquier commit como parche si se añade `.patch` a la URL del commit.

2. **Asigne un nombre con el prefijo de orden y el hash del commit:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Colóquelo en la ruta de destino dentro de la capa:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   El directorio `patches/` corresponde a la raíz del firmware, por lo que `patches/home/lava/klipper/` aplica parches a `/home/lava/klipper/`, donde está instalado Klipper.

4. **Edite el parche para eliminar los fragmentos irrelevantes:**
   Los commits originales suelen incluir cambios en `docs/` y en la configuración que no son aplicables. Elimine esos fragmentos y conserve solo los cambios de código Python en `klippy/`.

5. **Documéntelo en el README de la capa:**
   Actualice `11-patch-klipper/README.md` con enlaces a los commits originales.

## Estructura del proyecto {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Configuración {#configuration}

Edite `vars.mk` para configurar el firmware base y el kernel.

## Extraer el firmware {#extract-firmware}

Para extraer y examinar el firmware base:

```bash
./dev.sh make extract
```

Salida: `tmp/extracted-<version>/` (el `FIRMWARE_VERSION` de `vars.mk`)

## Actualizar el firmware {#upgrade-firmware}

Para compilar y desplegar el firmware directamente en una impresora conectada:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Ejemplo:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

De forma predeterminada, el script usa `snapmaker` como contraseña SSH. Para usar otra contraseña:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Proceso de publicación {#release-process}

El proyecto usa GitHub Actions y control de versiones semántico (`vMAJOR.MINOR.PATCH`) para las versiones:

1. Añada una sección para la versión en [CHANGELOG.md](../CHANGELOG.md) (o permita que `scripts/generate_changelog.py` clasifique los commits desde la etiqueta SemVer anterior)
2. Envíe una etiqueta de versión como `v1.0.0` en `main` (o ejecute `.github/workflows/release.yaml` manualmente)
3. Se compilan los perfiles de ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), las capas modulares y el manifiesto de aplicaciones
4. Se generan notas de versión clasificadas y sumas de verificación, y se publican en GitHub Releases

## Herramientas {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Herramienta de paquetes de firmware Android
- `img_maker` - Crear imágenes Rockchip
- `img_unpack` - Desempaquetar imágenes Rockchip
- `mkkrnlimg` - Crear imágenes de kernel

### upfile {#upfile}

Utilidad para desempaquetar firmware de archivos de actualización de Snapmaker.
