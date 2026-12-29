---
title: "Compatibilidad de cámaras"
---

# Compatibilidad de cámaras {#camera-support}


ForgeU1 incluye compatibilidad de cámara acelerada por hardware con transmisión WebRTC.

## Funciones {#features}

- Sistema de cámara acelerado por hardware (Rockchip MPP/VPU) con transmisión WebRTC
- Compatibilidad con cámara interna MIPI CSI y cámaras USB
- Transmisión WebRTC de baja latencia (mejor calidad y rendimiento)
- Detección de conexión en caliente para cámaras USB
- Valores predefinidos configurables de resolución y frecuencia de imágenes (solo servicio `v4l2-mpp`)
- Controles de cámara web con persistencia de ajustes
- Compatibilidad opcional con transmisión RTSP
- Compatible con funciones de detección por IA y Snapmaker Cloud

## Acceder a las cámaras {#accessing-cameras}

### Cámara interna {#internal-camera}

Accede en: `http://<printer-ip>/webcam/`

La cámara interna se configura y activa automáticamente.

### Cámara USB {#usb-camera}

Accede en: `http://<printer-ip>/webcam2/`

Las cámaras USB deben activarse primero. Consulta [Configuración de cámara USB](#usb-camera-configuration) más abajo para obtener instrucciones.

## Controles de cámara {#camera-controls}

**Nota: Los controles de cámara y la transmisión RTSP solo están disponibles con el servicio de cámara Hardware Accelerated (`v4l2-mpp`).**

El servicio de cámara `v4l2-mpp` incluye una interfaz web para ajustar los parámetros de la cámara en tiempo real. Los controles disponibles dependen de las capacidades del hardware de tu cámara.

### Acceder a los controles de cámara {#accessing-camera-controls}

Los controles de cámara están disponibles en:
- Cámara interna: `http://<printer-ip>/webcam/control`
- Cámara USB: `http://<printer-ip>/webcam2/control`

Cuando la cámara correspondiente está configurada como **Hardware Accelerated (`v4l2-mpp`)** (`paxx12` en `extended2.cfg`), Firmware Config también muestra enlaces rápidos **Internal Camera Controls** y **USB Camera Controls** junto a los enlaces de transmisión de cámara.

Para reiniciar los servicios de transmisión de cámara `v4l2-mpp` activados (`S99v4l2-mpp-mipi` y `S99v4l2-mpp-usb`) sin reiniciar la impresora, ejecuta **Restart Camera Streams** en **Actions → Services** en Firmware Config.

### Persistencia de ajustes {#settings-persistence}

Los ajustes de cámara se guardan automáticamente entre reinicios:
- Cámara interna: `/oem/printer_data/config/extended/camera/case.json`
- Cámara USB: `/oem/printer_data/config/extended/camera/usb.json`

Para restablecer los ajustes de cámara a sus valores predeterminados, elimina el archivo JSON correspondiente y reinicia la impresora.

## Configuración {#configuration}

### Selección de cámara interna {#internal-camera-selection}

De forma predeterminada, ForgeU1 usa un servicio de cámara personalizado acelerado por hardware (`paxx12` / `v4l2-mpp`).

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Camera y selecciona tu servicio de cámara interna preferido o desactívalo (los cambios de controlador de cámara y modo de transmisión se bloquean durante la impresión):
- **Hardware Accelerated (`v4l2-mpp`)** (valor INI `paxx12` por compatibilidad) detiene `S90lmd`, reinicia `S99v4l2-mpp-mipi`, vuelve a iniciar `S90lmd` para que `20-camera-selection.sh` precargue `libv4l2-imposter.so` y mantenga activa la pantalla táctil, y reinicia Moonraker.
- **Snapmaker** (`snapmaker`) detiene `S99v4l2-mpp-mipi`, reinicia `S90lmd` en la ruta de cámara original y reinicia Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` elimine `[webcam case]` de `02_internal_camera.cfg` en lugar de dejar una entrada de cámara inservible intentando conectar.
- **Disabled** (`none`) solicita confirmación, escribe `[camera] internal: none` en `extended2.cfg`, elimina `[webcam case]` de `02_internal_camera.cfg` y detiene tanto `S99v4l2-mpp-mipi` como `S90lmd`. Detener `lmd` apaga la pantalla táctil (incluido HelixScreen) y la detección de defectos por IA incluso después de reiniciar, hasta que se reactive la cámara interna.

Cuando `camera-internal` está en `paxx12` o `paxx12-ai`, también aparece **Internal Camera Stream Mode** (`camera-internal-stream-mode`) en la sección Camera con las opciones `WebRTC` (predeterminada), `H.264` y `MJPEG`. Al cambiarlo se guarda `[camera] internal_stream_mode` en `extended2.cfg` y se reinicia Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` actualice la única entrada `[webcam case]` en `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` sin crear cámaras duplicadas.

#### Configuración manual (avanzada) {#manual-setup-advanced}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg`.

Para cambiar al servicio de cámara original de Snapmaker:
```ini
[camera]
internal: snapmaker
```

Para desactivar por completo la cámara interna (también desactiva las capturas a intervalos):
```ini
[camera]
internal: none
```

**Paso 2:** (Opcional) Establece `internal_stream_mode` bajo `[camera]` en `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

El gancho de Moonraker `/etc/hooks/moonraker.d/14-internal-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` al iniciar Moonraker con una única sección `[webcam case]`. Cualquier archivo preexistente sin `# Managed by ` se respalda una vez en `02_internal_camera.cfg.bak`.

**Modos de transmisión disponibles:**
- `webrtc` - Transmisión WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, predeterminada)
- `h264` - Transmisión H264/MJPEG mediante iframe (`iframe`, `/webcam/player`)
- `mjpeg` - Transmisión MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Paso 3:** Reinicia la impresora para que los cambios surtan efecto.

Nota: Solo puede estar operativo un servicio de cámara y un modo de transmisión a la vez para la cámara interna.

### Configuración de cámara USB {#usb-camera-configuration}

La compatibilidad con cámara USB está desactivada de forma predeterminada (solo servicio `v4l2-mpp`).

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred-1}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Camera y activa la compatibilidad con cámara USB. Esto configurará automáticamente tanto el servicio de cámara como los ajustes de transmisión de Moonraker.

#### Configuración manual (avanzada) {#manual-setup-advanced-1}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg` para activar la cámara USB:
```ini
[camera]
usb: paxx12
```

**Paso 2:** (Opcional) Establece `usb_stream_mode` bajo `[camera]` en `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

El gancho de Moonraker `/etc/hooks/moonraker.d/15-usb-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` al iniciar Moonraker con una única sección `[webcam usb]`. Cualquier archivo preexistente sin `# Managed by ` se respalda una vez en `03_usb_camera.cfg.bak`.

**Modos de transmisión disponibles:**
- `webrtc` - Transmisión WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, predeterminada)
- `h264` - Transmisión H264/MJPEG mediante iframe (`iframe`, `/webcam2/player`)
- `mjpeg` - Transmisión MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Paso 3:** Reinicia la impresora para que los cambios surtan efecto.

Para desactivar la cámara USB, establece `usb: none` en extended2.cfg.

Al activarlas, se puede acceder a las cámaras USB en `http://<printer-ip>/webcam2/`, y `/etc/hooks/moonraker.d/15-usb-camera.sh` sincroniza automáticamente `03_usb_camera.cfg` de Moonraker a partir de `[camera] usb` y `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), reutilizando siempre la única sección `[webcam usb]`. Cuando `[camera] usb_stream_mode` no está establecido, el gancho migra cualquier entrada antigua `h264` o `mjpeg` de `03_usb_camera.cfg` y la guarda en `extended2.cfg`.

Las API JSON de control de cámara están disponibles en `/webcam/api/controls` (interna) y `/webcam2/api/controls` (USB), respaldadas por `/server/camera_controls/*` (consulta [API y contratos de U1 Extended](u1_apis.md)).

Nota: Solo puede estar activo un modo de transmisión por cámara.

### Resolución y frecuencia de imágenes {#resolution--framerate}

Disponible solo para el servicio de cámara Hardware Accelerated (`v4l2-mpp`).

La cámara interna está fijada a 1080p (necesario para la detección por IA); solo se puede reducir la frecuencia de imágenes. En la cámara USB se pueden reducir tanto la resolución como la frecuencia de imágenes para disminuir el uso de ancho de banda y CPU.

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred-2}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Camera y selecciona **Internal Camera Resolution** o **USB Camera Resolution**, o ambas. **Internal Camera Resolution** aparece cuando la cámara interna está en `paxx12` o `paxx12-ai`; **USB Camera Resolution** aparece cuando la cámara USB está en `paxx12`.

#### Configuración manual (avanzada) {#manual-setup-advanced-2}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Opciones de cámara interna: `1080p30`, `1080p25` (predeterminada), `1080p15`, `1080p5`.

Opciones de cámara USB: `1080p30`, `1080p25` (predeterminada), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Paso 2:** Reinicia el servicio de cámara correspondiente (`S99v4l2-mpp-mipi` o `S99v4l2-mpp-usb`) o reinicia la impresora para que los cambios surtan efecto.

### Exposición de la cámara interna {#internal-camera-exposure}

La exposición manual requiere la imagen base de ForgeU1 `1.1.0`. La cámara interna `paxx12` utiliza exposición automática de forma predeterminada. Selecciona **Internal Camera Exposure** en firmware-config para conservar `exposure` y `analogue_gain` de los controles de cámara, o establece `internal_exposure: manual` bajo `[camera]` en `extended2.cfg`. Reinicia para aplicar el ajuste. La exposición manual también afecta a la imagen utilizada para la detección por IA y las capturas a intervalos. Ajusta la exposición a las condiciones de iluminación.

El ajuste no se aplica a `snapmaker` ni a `paxx12-ai`. Cuando se selecciona `manual`, cambiar el modo de cámara interna en firmware-config reinicia la impresora para aplicar los ajustes correctos. Si cambias el modo editando el archivo de configuración, reinicia después.

### Transmisión RTSP {#rtsp-streaming}

La transmisión RTSP está desactivada de forma predeterminada (solo servicio `v4l2-mpp`).

En la Base `1.1.0`, cada cliente RTSP tiene su propia cola. Si se llena, ese cliente reanuda la transmisión en el siguiente fotograma clave H.264 (IDR) con SPS y PPS. La transmisión HTTP sigue igual.

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred-3}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Camera y activa la transmisión RTSP.

#### Configuración manual (avanzada) {#manual-setup-advanced-3}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg` para activar RTSP:
```ini
[camera]
rtsp: true
```

**Paso 2:** Reinicia la impresora para que los cambios surtan efecto.

Las transmisiones RTSP estarán disponibles en:
- Cámara interna: `rtsp://<printer-ip>:8554/stream`
- Cámara USB: `rtsp://<printer-ip>:8555/stream`

### Modificaciones de cámara de Fluidd {#fluidd-camera-mods}

Añadidos opcionales a las vistas de cámara de Fluidd, desactivados de forma predeterminada:
- **Zoom** - desplaza la rueda para ampliar la cámara hasta 8x, arrastra para desplazar y haz doble clic para restablecer
- **Zoom + Overlay** - ampliación y panel de estado sobre la cámara: estado de impresión, archivo, progreso, tiempo restante y hora estimada de finalización (estimación del laminador combinada con el progreso), temperaturas de boquilla, cama y cámara, herramientas con sus colores de filamento y la activa marcada, interruptor de luz, FPS y botón de parada

Solo están disponibles en Fluidd; Mainsail no cambia.

#### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred-4}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Web y selecciona **Fluidd Camera Mods**. Vuelve a cargar Fluidd (Ctrl+F5) para aplicarlo.

#### Configuración manual (avanzada) {#manual-setup-advanced-4}

Edita `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Opciones: `off` (predeterminada), `zoom`, `overlay`. Vuelve a cargar Fluidd para aplicarlo.

### Registro de cámara {#camera-logging}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg` para activar el registro:
```ini
[camera]
logs: syslog
```

**Paso 2:** Reinicia la impresora para que los cambios surtan efecto.

Los registros están disponibles en `/var/log/messages`.

## Compatibilidad con capturas a intervalos {#timelapse-support}

Activa las capturas a intervalos en las preferencias de impresión de Snapmaker. El firmware original usa la cámara interna. La vista en directo por USB no la sustituye. Si Fluidd muestra una pantalla negra, comprueba la transmisión por separado en `/webcam/`.

El módulo de compatibilidad de Moonraker muestra la carpeta de la cámara como `timelapse` en Fluidd y Mainsail. Siempre devuelve `enabled: false` y no guarda ajustes. Comprueba el G-code del laminador en [Ajustes de impresión](tweaks.md).

Si un MP4 no se reproduce, prueba `fix_timelapse broken.mp4 recovered.mp4` por SSH. Solo se pueden recuperar fotogramas existentes.
