---
title: "Acceso remoto a la pantalla"
---

# Acceso remoto a la pantalla {#remote-screen-access}


Visualiza y controla a distancia la pantalla táctil de la impresora desde cualquier navegador web.

## Funciones {#features}

- Duplicación de pantalla completa con control táctil
- Funciona en navegadores de ordenadores, tabletas y teléfonos
- Autenticación heredada de Fluidd/Mainsail
- Compatibilidad con aplicación web progresiva (PWA)

## Acceso {#access}

Una vez activado: `http://<printer-ip>/screen/`

## Activar la pantalla remota {#enabling-remote-screen}

La pantalla remota está desactivada de forma predeterminada.

### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Web y activa Remote Screen Access.

### Configuración manual (avanzada) {#manual-setup-advanced}

**Paso 1:** Edita `/home/lava/printer_data/config/extended/extended2.cfg` y establece remote_screen en true:
```ini
[web]
remote_screen: true
```

**Paso 2:** Edita `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` y establece enabled en true:
```ini
[webcam gui]
enabled: true
```

**Paso 3:** Reinicia la impresora para que los cambios surtan efecto.

**Edición mediante Fluidd/Mainsail:**
1. Activa **Advanced Mode** en los ajustes de la impresora
2. Abre la pestaña Configuration de Fluidd/Mainsail
3. Edita los archivos de configuración
4. Guarda y reinicia

**Edición mediante SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Diagnóstico {#troubleshooting}

**No se puede acceder a la pantalla remota:**
- Comprueba que la pantalla remota esté activada en ambos archivos de configuración
- Reinicia la impresora después de activarla
- Comprueba que las interfaces web de Fluidd/Mainsail funcionen con normalidad

**La pantalla parece congelada:**
- Actualiza la página del navegador
- Comprueba si la pantalla física de la impresora responde
- Reinicia el servicio: `ssh lava@<printer-ip>` y después `sudo /etc/init.d/S99fb-http restart`

## Modo de solo visualización {#view-only-mode}

Cambia **Remote Screen Mode** en [firmware-config](firmware_config.md), bajo **Web**, para alternar entre `Control (Touch Enabled)` y `View Only (Touch Blocked)`. El ajuste se conserva en `[web] remote_screen_view_only` dentro de `extended2.cfg` y controla `/run/remote-screen-view-only`:

- `GET /screen/mode` devuelve `{"view_only":true}` o `{"view_only":false}` (con autenticación).
- En el modo de solo visualización, `/screen/touch` devuelve `403` mientras `/screen/snapshot` y `/screen/stream` siguen sirviendo imágenes.

## Detalles técnicos {#technical-details}

La pantalla remota utiliza un servidor HTTP ligero de Python (`fb-http.py`) que captura imágenes del búfer de pantalla y procesa la entrada táctil, servido a través de nginx. Para detalles de implementación, consulta el [README de la superposición](../overlays/firmware-extended/61-app-remote-screen/README.md).
