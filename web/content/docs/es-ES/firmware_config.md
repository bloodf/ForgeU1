---
title: "Configuración de firmware"
---

# Configuración de firmware {#firmware-configuration}


> Si aún usas `extended.cfg`, migra tus ajustes a `extended2.cfg` o utiliza Firmware Config. Las actualizaciones desde ForgeU1 1.0.5 conservan el archivo `extended2.cfg` existente.

Puedes configurar ForgeU1 de dos maneras.

1. **Interfaz web Firmware Config** - Herramienta web para gestionar ajustes, actualizaciones de firmware y diagnóstico
2. **extended2.cfg** - Archivo de configuración para personalizar el comportamiento del firmware

## Interfaz web Firmware Config {#firmware-config-web-interface}

Accede a la herramienta Firmware Config en `http://<printer-ip>/firmware-config/` o mediante **Firmware Config** en la barra superior de Fluidd y Mainsail. El botón se abre en una pestaña nueva. Fluidd lo muestra cuando la conexión Moonraker seleccionada usa el mismo nombre de host que esta página, independientemente del puerto, y lo oculta cuando se selecciona otro nombre de host.

La interfaz se organiza en cinco vistas (**Vista general**, **Ajustes**, **Acciones**, **Actualizaciones y copia de seguridad** y **Ayuda y documentación**) en una barra de navegación adaptable (barra inferior en pantallas pequeñas), con búsqueda unificada mediante paleta de comandos (`/` o `Ctrl+K`/`⌘K`), filtros por categoría, un interruptor **Solo modificados** que muestra los ajustes distintos de sus valores predeterminados, marcadores `Idle only` en controles bloqueados durante impresiones, un panel lateral contextual de ayuda (`?` en filas, diálogos y cabecera) y un selector de tema `Auto` / `Dark` / `Light`. Los ajustes con dos opciones usan controles de selección segmentados; los ajustes con tres o más opciones usan listas desplegables. Todos los recursos y la documentación se cargan localmente sin fuentes externas, CDN ni scripts.

Firmware Config y Filament Manager siguen de forma predeterminada el idioma del navegador. Usa el selector de idioma para elegir otro. Ambas páginas comparten la preferencia (`u1-locale`) en este navegador y en el mismo origen. El hebreo utiliza una disposición de derecha a izquierda. Las traducciones ausentes y las guías sin conexión usan inglés. Lee las guías traducidas en el [sitio web de ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config en la barra superior de Fluidd](screenshots/firmware-config-topbar.png) | ![Firmware Config en la barra superior de Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Nota:** La interfaz Firmware Config solo está disponible cuando el modo avanzado está activado. En la pantalla táctil de la impresora, ve a **Settings > Maintenance > Advanced Mode**, actívalo y reinicia la impresora.

![Vista general de Firmware Config](screenshots/firmware-config.png)

### Estado {#status}

Muestra información del sistema, incluidos:
- Versión de firmware base
- Versión y perfil de compilación
- Ranura de firmware activa (A/B)
- Nombre del dispositivo

### Enlaces rápidos {#quick-links}

Enlaces dinámicos según los ajustes actuales:
- **Interfaz web** - Abre Fluidd/Mainsail
- **Cámara interna** - Transmisión de cámara (cuando está activado el servicio `v4l2-mpp` acelerado por hardware)
- **Cámara USB** - Transmisión de cámara USB (cuando está activada)
- **Pantalla remota** - Acceso a pantalla remota (cuando está activado)
- **Notificaciones push** - Ajustes de notificaciones ([Notificaciones push](notifications.md))

### Ajustes {#settings}

Después de guardar, el diálogo espera los ajustes actualizados. Si se guardaron correctamente pero la página no pudo recargarlos, cierra el diálogo y elige **Actualizar** en lugar de repetir el cambio. Las solicitudes de actualización agotan el tiempo de espera después de 30 segundos. Las acciones están disponibles a medida que se carga cada lista con sus confirmaciones.

Cambia ajustes directamente desde la interfaz web:

| Ajuste | Opciones | Descripción |
|---------|---------|-------------|
| Interfaz | Fluidd, Mainsail | Cambia entre interfaces web |
| Tema web | Snapmaker U1 Dark, Snapmaker U1 Light, Stock | Elige el tema Snapmaker U1 Studio para Fluidd y Mainsail (`[web] theme`, predeterminado `u1-dark`). Recarga Fluidd o Mainsail después del cambio; **Stock** restaura las preferencias nativas de la aplicación |
| Exigir inicio de sesión (solo Fluidd) | Activado, desactivado | Exige inicio de sesión para acceder a la API de Moonraker |
| Reglas de dispositivos USB | Desactivadas, Activadas | Aplicar [permisos de puertos serie USB o ajustes de alimentación del concentrador](data_persistence.md#usb-device-rules) al arrancar sin activar el modo de depuración de la pantalla táctil |
| Certificado HTTPS | Desactivado, Autofirmado, Manual, ACME | Configurar [HTTPS y certificados de cliente opcionales](https.md) |
| Syncthing | Desactivado, Activado | [Sincronizar carpetas seleccionadas](syncthing.md) con dispositivos emparejados |
| Preguntar a la IA | Desactivado, Activado | Mostrar el [asistente de solo lectura del navegador](assistant.md) |
| Exposición de la cámara interna | Automática, Manual | Seleccionar el control de exposición de la cámara interna acelerada por hardware |
| Cámara interna | Aceleración por hardware (v4l2-mpp), Snapmaker, desactivado | Selecciona el servicio de cámara (el valor INI `paxx12` se conserva por compatibilidad) |
| Resolución de cámara interna | 1080p30, 1080p25, 1080p15, 1080p5 | Frecuencia de fotogramas de la cámara interna (solo servicio `v4l2-mpp`; la resolución está fijada en 1080p para detección con IA) |
| Transmisión RTSP de cámara | Activado, desactivado | Activa la transmisión RTSP |
| Cámara USB | Activado, desactivado | Activa la compatibilidad con cámara USB |
| Resolución de cámara USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Resolución y frecuencia de fotogramas de la cámara USB (solo servicio `v4l2-mpp`) |
| Pantalla remota | Activado, desactivado | Activa el acceso a pantalla remota |
| Proteger impresiones activas | Activado, desactivado | Rechaza cambios de Firmware Config y solicitudes de reinicio o apagado del host desde Fluidd/Mainsail que detendrían una impresión activa ([detalles](#protect-active-prints)) |
| Restauración de configuración ampliada | Activado, desactivado | Muestra la sección de copia de seguridad y restauración ([detalles](#backup-and-restore)) |
| Reinicio y apagado del host desde Fluidd | Activado, desactivado | Permite los botones de reinicio y apagado del host de Fluidd y Mainsail mediante el auxiliar `sudo` autorizado |
| Proteger transmisiones de cámara | Activado, desactivado | Exige iniciar sesión en Moonraker para `/webcam/` a `/webcam4/` (solo Fluidd; RTSP `:8554`/`:8555` no pasa por nginx) |
| Exportador de métricas de Klipper | Activado, desactivado | Activa las métricas de Prometheus |
| Proveedor de VPN | Ninguno, Tailscale | Activa el acceso remoto por VPN (experimental), con URL opcional de servidor de control personalizado (Headscale) |
| Nube | Ninguno, OctoEverywhere | Activa el acceso remoto en la nube (experimental); funciona junto con la autenticación web |
| Red | Nombre de host, alias mDNS de nombre de host | Configura el nombre de host DHCP/sistema ([nombre de host](hostname.md)) y el anuncio `<mdns_hostname>.local` |
| Componentes Snapmaker | Detección de filamento, escritor de etiquetas RFID, borrar bobina sin etiqueta, tipo de cama caliente, alimentadores de filamento, interfaz táctil (experimental), idioma de pantalla táctil | Selecciona componentes integrados de hardware e interfaz Snapmaker ([traducciones](touchscreen_translations.md)) |
| Integraciones | Actualización de firmware, omitir actualización de MCU actualizados, AFC Lite mediante Fluidd/Mainsail, integración de Spoolman, almacenamiento de etiquetas de Spoolman, limpieza de caché de tarjetas de Spoolman, conservar subtipo de etiqueta, asignar bobina seleccionada en Fluidd, calentador de cámara PandaBreath / DragonBreath (más interruptor de espera de enfriamiento) | Integraciones opcionales de accesorios y servicios |
| Preferencias de impresión | Forzar calibración de malla de cama, procesamiento de objetos para malla adaptativa, forzar timelapse, pausa segura para impresión por objeto, calibración inteligente de flujo, bloqueo manual del ventilador de extracción, velocidad mínima del ventilador de extracción | Preferencias de comportamiento de impresión ([ajustes](tweaks.md)) |
| Ajustes | Velocidad máxima, TMC AutoTune, corriente reducida de TMC, potencia del lector RFID (ranuras 3 y 4), sensor de temperatura de placa base, aceleración Z, tiempo de inactividad, resolución de arco, gráficos de Input Shaper, hooks del ciclo de vida de Klipper, desactivar ahorro de energía de Wi-Fi | Ajustes experimentales de Klipper ([ajustes](tweaks.md)) |
| Diagnóstico | Omisión de cabezal defectuoso | Omisión temporal del termistor de un cabezal para poder seguir usando los demás ([faulty_toolhead](faulty_toolhead.md)) |

![Ajustes de Firmware Config](screenshots/firmware-config-settings.png)

Los cambios se aplican inmediatamente y se reinician los servicios pertinentes.

Firmware Config ejecuta un cambio cada vez. Un cambio iniciado mientras se ejecuta otro se rechaza con `Another operation is already in progress`. Un cambio iniciado se ejecuta hasta el final, aunque cierres la página.

### Proteger impresiones activas {#protect-active-prints}

Mientras una impresión está en curso o pausada, Firmware Config y Moonraker rechazan:

- Actualizaciones de firmware desde una URL o un archivo
- Restauración de una copia de seguridad de configuración ampliada
- **Reiniciar Klipper** y **Reiniciar sistema**
- Solicitudes de reinicio y apagado del host de Fluidd y Mainsail (Moonraker devuelve HTTP `409`)
- **Restablecer ajustes ampliados**, **Restablecer ajustes ampliados y firmware de respaldo** y **Cambiar al firmware de respaldo**
- Otros ajustes y acciones marcados con `block_while_printing: true` en su archivo YAML

Los ajustes sin esa marca siguen reiniciando servicios durante una impresión. Firmware Config consulta el estado de impresión a Moonraker. Si Moonraker no responde en 2 segundos, se permite el cambio para que puedas reparar una impresora con la configuración dañada.

Para hacer estos cambios durante una impresión de todos modos, establece **Proteger impresiones activas** en **Desactivado**.

### Potencia del lector RFID (ranuras 3 y 4) {#rfid-reader-power-slots-3-and-4}

Mantén **Stock** si todas tus etiquetas se leen correctamente. Las ranuras 3 y 4 comparten un lector y, con una bobina etiquetada en la ranura 4, puede que la ranura 3 no se lea o muestre el filamento de la ranura 4. En ese caso elige **Reducida**, que baja la potencia del lector de las ranuras 3 y 4 aproximadamente a una cuarta parte. Ambas cambian juntas porque al reducir solo la ranura 3, la ranura 4 dejó de leer para un usuario. Las ranuras 1 y 2 nunca se cambian.

Si entonces una ranura deja de leer su propia etiqueta, vuelve a **Stock** y comprueba la colocación de la etiqueta.

Para comprobar un cambio:

1. Carga una bobina etiquetada tanto en la ranura 3 como en la 4.
2. Abre la página de filamento y pulsa **Leer etiquetas de bobina** varias veces. Cambiar el ajuste reinicia los lectores, por lo que las etiquetas deben leerse de nuevo.
3. Repite con solo la bobina de la ranura 3 y después con solo la de la ranura 4.

Cada ranura debería mostrar siempre su propio filamento. Detalles: [Potencia del lector RFID](design/rfid.md#rfid-reader-power).

### Diagnóstico {#troubleshooting}

Acciones disponibles:
- **Mostrar versión de MCU** - Muestra las versiones de firmware de los microcontroladores
- **Recopilar registros del sistema** - Genera y descarga registros del sistema para depuración
- **Exportar copia de seguridad de configuración ampliada** - Descarga la configuración ampliada ([detalles](#backup-and-restore))
- **Reiniciar Klipper** - Reinicia el servicio Klipper
- **Reiniciar Moonraker** - Reinicia el servicio Moonraker
- **Reiniciar sistema** - Reinicia la impresora
- **Revertir cambios** - Elimina cambios de configuración y desactiva la persistencia de datos
- **Recuperar firmware de respaldo** - Restaura la versión anterior del firmware

### Atajos de teclado {#keyboard-shortcuts}

Cuando el foco está fuera de campos de texto, selectores y composición IME:

| Atajo | Acción |
| --- | --- |
| `/` o `Ctrl+K` / `⌘K` | Abre la búsqueda unificada de ajustes, acciones y documentación |
| `?` | Abre el panel contextual de ayuda para la página actual |
| `ArrowUp` / `ArrowDown` | Recorre los resultados de búsqueda de la paleta de comandos |
| `Home` / `End` | Salta al primer o último resultado de búsqueda |
| `Enter` | Abre el resultado de búsqueda seleccionado |
| `Escape` | Cierra el panel, diálogo o paleta de comandos situado más arriba |

### Copia de seguridad y restauración {#backup-and-restore}

**Exportar** descarga `extended-config-backup.tar.gz`, una copia de la carpeta `extended` con `extended2.cfg` y los archivos de `klipper/` y `moonraker/`. Contiene las contraseñas y los tokens guardados en estos archivos, así que no la compartas públicamente. Los ajustes que son enlaces a archivos del firmware se guardan como copias. Después de restaurarlos permanecen como estaban en la copia de seguridad y las actualizaciones de firmware ya no los actualizan. Para volver a vincular uno de esos ajustes, desactívalo y actívalo. La copia de seguridad omite los enlaces simbólicos que no apunten a archivos de `extended/` o `/usr/local/share/`, y los enlaces duros a archivos que pertenezcan a otro usuario.

Para restaurar una copia de seguridad:

1. Selecciona el archivo `.tar.gz` y pulsa **Restaurar**
2. La carpeta `extended` actual cambia de nombre a `extended.backup.N` y la copia de seguridad ocupa su lugar
3. Reinicia la impresora

El archivo puede ocupar hasta 10 MB, y hasta 10 MB al descomprimirse, con un máximo de 500 entradas y 2 MB por archivo. Se rechazan archivos con enlaces, archivos de dispositivo o rutas fuera de la carpeta, y la configuración actual permanece intacta.

Establece **Restauración de configuración ampliada** en **Desactivado** para ocultar la sección y rechazar las cargas de restauración.

### Actualización de firmware {#firmware-upgrade}

Actualiza el firmware mediante uno de estos dos métodos:

**Descargar desde URL:**
1. Introduce una URL de firmware
2. Haz clic en "Descargar y actualizar"
3. El sistema descarga e instala el firmware

**Subir archivo:**
1. Selecciona o arrastra un archivo de firmware
2. Haz clic en "Subir y actualizar"
3. El archivo se sube y se instala

El sistema se reinicia automáticamente después de una actualización satisfactoria.

## Archivo de configuración (extended2.cfg) {#configuration-file-extended2cfg}

Para la configuración avanzada, edita directamente el archivo de configuración.

### Ubicación del archivo {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Editar el archivo de configuración {#editing-the-configuration-file}

El archivo `extended2.cfg` se crea automáticamente mediante el firmware.

Algunas opciones de Firmware Config, como ajustes y utilidades de diagnóstico, instalan archivos en `extended/klipper/` o `extended/moonraker/` en lugar de escribir en `extended2.cfg`.

#### Mediante Fluidd/Mainsail {#via-fluiddmainsail}

1. En la impresora, ve a **Settings > Maintenance > Advanced Mode** y actívalo
2. Abre Fluidd o Mainsail en el navegador web (`http://<printer-ip>`)
3. Ve a la pestaña **Configuration**
4. Navega al directorio `extended` y abre `extended2.cfg`
5. Añade o modifica tus opciones de configuración (ver más abajo)
6. Guarda el archivo
7. Reinicia la impresora

#### Mediante SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Después de guardar, reinicia la impresora.

### Opciones de configuración {#configuration-options}

#### [web] {#web}

**frontend** - Selección de interfaz web (solo puede haber una activa)
- `fluidd` (predeterminado) - Interfaz web Fluidd
- `mainsail` - Interfaz web Mainsail

**firmware_config** - Activa o desactiva la interfaz web Firmware Config
- `true` (predeterminado) - Firmware Config disponible en `/firmware-config/` cuando el modo avanzado está activado
- `false` - Firmware Config desactivado incluso cuando el modo avanzado está activado

**remote_screen** - Activa el acceso a pantalla remota en `http://<printer-ip>/screen/`
- `true` - Activa la visualización y el control táctil de pantalla remota en el navegador web
- `false` (predeterminado) - Acceso a pantalla remota desactivado

Nota: La pantalla remota requiere configuración adicional de Moonraker. Consulta [Acceso a pantalla remota](remote_screen.md) para la configuración completa.

**protect_active_print** - Rechaza cambios de Firmware Config que detendrían una impresión activa
- `true` (predeterminado) - Consulta [Proteger impresiones activas](#protect-active-prints)
- `false` - Permitirlos

**config_restore** - Restaura una copia de seguridad de configuración ampliada en Firmware Config
- `true` (predeterminado) - Consulta [Copia de seguridad y restauración](#backup-and-restore)
- `false` - Oculta la sección y rechaza las cargas de restauración

**host_power_actions** - Permite acciones de reinicio y apagado del host de Fluidd y Mainsail
- `true` (predeterminado) - Crea `/run/host-power-actions.enabled` para que `/usr/bin/sudo` permita `reboot`, `poweroff` y `halt` autorizados
- `false` - Elimina el archivo de control para que el auxiliar rechace comandos de alimentación del host

**protect_cameras** - Exige inicio de sesión en Moonraker para `/webcam/` a `/webcam4/`
- `true` - Aplica `auth_request /webcam_auth_check;` a las ubicaciones de webcam en el sitio nginx activo (solo Fluidd; RTSP en `:8554` y `:8555` no pasa por nginx)
- `false` (predeterminado) - Mantiene los puntos HTTP de webcam accesibles sin iniciar sesión

#### [camera] {#camera}

**internal** - Selección de servicio de cámara interna (solo puede haber uno activo)
- `paxx12` (predeterminado) - Servicio de cámara v4l2-mpp acelerado por hardware con WebRTC y timelapse
- `snapmaker` - Servicio de cámara nativo de Snapmaker
- `none` - Desactiva la cámara interna

**internal_resolution** - Frecuencia de fotogramas de cámara interna (solo servicio `v4l2-mpp`; la resolución está fijada en 1080p para detección con IA)
- `1080p30`, `1080p25` (predeterminado), `1080p15`, `1080p5`

**usb** - Selección de servicio de cámara USB
- `paxx12` - Activa la cámara USB con el servicio `v4l2-mpp` acelerado por hardware en `http://<printer-ip>/webcam2/`
- `none` (predeterminado) - Cámara USB desactivada

**usb_resolution** - Resolución y frecuencia de fotogramas de cámara USB (solo servicio `v4l2-mpp`)
- `1080p30`, `1080p25` (predeterminado), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Activa la compatibilidad con transmisión RTSP (solo servicio `v4l2-mpp`)
- `true` - Activa la transmisión RTSP en `rtsp://<printer-ip>:8554/stream` (interna) y `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (predeterminado) - Transmisión RTSP desactivada

**logs** - Destino de registros del servicio de cámara
- `syslog` - Activa el registro en `/var/log/messages`

#### [components] {#components}

**rfid** - Sistema de detección de etiquetas de filamento
- `snapmaker` (predeterminado) - Lector RFID integrado de Snapmaker
- `external` - Desactiva lectores integrados (útil para lectores externos)
- `openrfid` - Detección alternativa con compatibilidad ampliada con bobinas y etiquetas
- `openrfid-generic` - Igual que openrfid, identifica todos los fabricantes de bobinas como genéricos

Consulta [Detección alternativa de filamento](design/rfid.md#enabling-openrfid) para las instrucciones de configuración.

**rfid_tag_writer** - Activa los comandos del escritor de etiquetas OpenSpool NTAG215/216 (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Carga `filament_tag_writer` en Klipper
- `false` (predeterminado) - Mantiene el escritor de etiquetas desactivado

**rfid_clear_stale** - Borra la información guardada de bobina cuando ninguna etiqueta responde al cargar o iniciar Klipper
- `true` - Trata `FM175XX_CARD_ACTIVATE_ERR` al cargar o arrancar como borrado (las ediciones manuales se conservan)
- `false` (predeterminado) - Conserva la información de bobina guardada anteriormente

**skip_current_mcu_flash** - Omite la instalación en MCU que ya ejecutan la versión objetivo del firmware durante `upgrade_all`
- `true` - Omite la instalación en MCU principal y de cabezales cuando `get_mcu_version` coincide con `MCU_DESC` (consulta [Canales de actualización de firmware](firmware_upgrade.md))
- `false` (predeterminado) - Actualiza todos los MCU como el firmware original

**gui_language** - Idioma de la interfaz táctil original
- `stock` (predeterminado) - Idiomas del firmware original
- `pl-PL`, `it-IT`, `pt-PT` - Traducción incluida que se muestra en lugar del inglés; consulta [Traducciones de pantalla táctil](touchscreen_translations.md)

También puedes [cargar un idioma personalizado para la pantalla táctil](touchscreen_translations.md#uploading-a-language). El idioma de la pantalla táctil es independiente de la preferencia del navegador.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Cabezal de reserva](backup_toolhead.md) cuando una bobina se atasca o se agota
- `none` - Comportamiento original (predeterminado)
- `auto` - Cambia a un cabezal con filamento compatible
- `screen` - Además, permite elegir una reserva en la pantalla táctil

#### [rfid_power] {#rfid_power}

**slot34** - Potencia del lector RFID de las ranuras 3 y 4
- `stock` (predeterminado) - Potencia de la configuración original (`medium` para la ranura 3 en algunas placas; en caso contrario, potencia completa)
- `reduced` - Aproximadamente el 25 % de la potencia original para las ranuras 3 y 4

Consulta [Potencia del lector RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Activa el acceso remoto SSH mediante dropbear
- `true` - Activa el acceso SSH (inicio de sesión con contraseña y clave pública)
- `pubkey_only` - Activa el acceso SSH, solo inicio de sesión con clave pública (contraseña desactivada)
- `false` (predeterminado) - SSH desactivado

Consulta [Acceso SSH](ssh_access.md) para detalles sobre claves autorizadas y claves de host.

**vpn** - Proveedor de VPN para acceso remoto (solo puede haber uno activo)
- `none` (predeterminado) - VPN desactivada
- `tailscale` - Conéctate a tu Tailnet mediante [Tailscale](https://tailscale.com)

**vpn_login_server** - URL opcional de servidor de control Tailscale personalizado (por ejemplo Headscale), pasada como `--login-server` a `tailscale up`

Consulta [Acceso remoto por VPN](vpn.md) para las instrucciones de configuración.

**cloud**
- `none` (predeterminado) - Ningún proveedor de nube activado.
- `octoeverywhere` - Acceso remoto [OctoEverywhere.com](https://octoeverywhere.com) (lee la clave API de Moonraker mediante `moonraker.sock` cuando la autenticación web está activada)

Consulta [Nubes de impresión 3D](cloud.md) para las instrucciones de configuración.

#### [network] {#network}

**wlan_powersave_disable** - Desactiva el ahorro de energía de Wi-Fi
- `true` (predeterminado) - Desactiva el ahorro de energía de Wi-Fi
- `false` - Mantiene el comportamiento original de ahorro de energía de Wi-Fi

**hostname_mode** - Modo de nombre de host DHCP y del sistema (consulta [Nombre de host de impresora](hostname.md))
- `stock` (predeterminado) - Conserva el nombre de host original `U1` y no ejecuta el supervisor de cambios de nombre
- `auto` - Sincroniza el nombre de host con el nombre de impresora
- `custom` - Usa `[network] hostname`

**hostname** - Nombre de host RFC 1123 personalizado (1–63 caracteres) utilizado cuando `hostname_mode` es `custom`

**mdns_hostname_alias** - Anuncia también `<mdns_hostname>.local` como servicio mDNS `_http._tcp` junto al registro mDNS de número de serie
- `true` (predeterminado) - Anuncia el alias cuando es válido y diferente del nombre de número de serie
- `false` - Anuncia solo el registro original de número de serie

#### [runtime] {#runtime}

**service_supervisor** - Reinicia los servicios de ForgeU1 cuando fallan
- `true` (predeterminado) - Ejecuta Firmware Config y otros servicios compatibles bajo `fake-service`
- `false` - Los inicia directamente

#### [monitoring] {#monitoring}

**klipper_exporter** - Activa el exportador de métricas Prometheus para Klipper
- `:9101` - Activa las métricas en `http://<printer-ip>:9101/metrics`
- Formato personalizado: `[host]:port` (por ejemplo, `127.0.0.1:9101`, `:8080`)
- Sin establecer (predeterminado) - Exportador de Klipper desactivado

Consulta [Supervisión](monitoring.md) para la integración con Grafana, Home Assistant o DataDog.

#### [spoolman] {#spoolman}

Gestionado por Firmware Config en **Ajustes → Integraciones**. Las claves opcionales incluyen `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` y `fluidd_assign`. Consulta [Integración de Spoolman](spoolman.md) para más detalles.

### Ejemplo de configuración {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Identificar ajustes personalizados {#identifying-customized-settings}

Al modificar un archivo de configuración, el sistema crea automáticamente un archivo `.default` junto a él con los valores predeterminados originales. Por ejemplo, si personalizas `extended2.cfg`, encontrarás `extended2.cfg.default` en el mismo directorio.

Esto facilita:
- Ver qué archivos has personalizado
- Comparar tus cambios con los valores predeterminados
- Restaurar los valores predeterminados si es necesario

Los archivos `.default` se actualizan en cada arranque para reflejar los valores predeterminados del firmware actual.

## Notas importantes {#important-notes}

- Después de cambiar `extended2.cfg`, reinicia la impresora para que los cambios surtan efecto
- El archivo utiliza formato INI con secciones como `[camera]` y `[web]`
- Las líneas que comienzan por `#` son comentarios y se ignoran
- Si `extended2.cfg` contiene una línea que no se puede analizar, los servicios usan sus ajustes predeterminados hasta que se corrija
- Solo puede haber un servicio de cámara activo a la vez para la cámara interna
- Solo puede haber una interfaz web activa a la vez
- Muchos ajustes de Firmware Config actualizan `extended2.cfg`, pero algunas opciones también
  gestionan archivos en `extended/klipper/` o `extended/moonraker/`

## Recuperación y restablecimiento {#recovery--reset}

### Restablecer la configuración predeterminada {#reset-to-default-configuration}

Para restaurar la configuración ampliada predeterminada, elimina o cambia el nombre de la carpeta `extended` en la pestaña Configuration de Fluidd/Mainsail y reinicia.

### Recuperación de contraseña {#password-recovery}

Si olvidas tu contraseña de administrador de Moonraker cuando Exigir inicio de sesión/contraseña (solo Fluidd) está activado:

1. Crea un archivo vacío llamado `extended-recover.txt` en una unidad USB
2. Inserta la unidad USB en la impresora
3. Reinicia la impresora
4. Se hará una copia de seguridad de la configuración ampliada (incluidos los ajustes de autenticación) y se restablecerá
5. Retira la unidad USB
6. Vuelve a activar Exigir inicio de sesión/contraseña (solo Fluidd) en Firmware Config para generar una nueva contraseña de administrador

**Importante:** El método `extended-recover.txt` restablece TODA la configuración ampliada, no solo la autenticación. Tus demás ajustes (cámara, VPN, etc.) también volverán a sus valores predeterminados.

### Recuperación de problemas de configuración {#recovery-from-configuration-issues}

Si una configuración no válida impide que Moonraker funcione (la impresora no se conecta a WiFi):

1. Crea un archivo vacío llamado `extended-recover.txt` en una unidad USB
2. Inserta la unidad USB en la impresora
3. Reinicia la impresora
4. Se hará una copia de seguridad de la configuración ampliada en `extended.backup.N` y se restablecerán los valores predeterminados
5. Retira la unidad USB (el archivo de recuperación se eliminará automáticamente)

En Windows con "Ocultar las extensiones de archivo para tipos de archivo conocidos" activado, el archivo puede guardarse como `extended-recover.txt.txt`. Se reconocen ambos nombres.

La impresora debe poder eliminar `extended-recover.txt` y `full-recover.txt`. Si la unidad USB está protegida contra escritura, se omite la recuperación porque se repetiría en cada arranque.

**Importante:** Tanto `extended-recover.txt` como `full-recover.txt` restablecen `[remote_access]` `ssh` a `false`. Si no se puede completar la configuración inicial, SSH queda inaccesible salvo que también coloques `enable-ssh.txt` en la unidad USB (consulta [Reactivar SSH mediante USB](#re-enabling-ssh-via-usb)).

### Recuperación completa {#full-recovery}

Si el restablecimiento ampliado anterior no es suficiente —por ejemplo, si un cambio persistente o el indicador `/oem/.debug` mantiene un estado dañado entre reinicios— usa la recuperación completa. Además de restablecer la configuración ampliada, elimina `/oem/.printer_data` y `/oem/.debug` y después reinicia para que la superposición (`S01aoverlayfs`) y los datos de la impresora (`S48setup-lava-env`) se reconstruyan con los valores predeterminados en el siguiente arranque.

1. Crea un archivo vacío llamado `full-recover.txt` en una unidad USB
   (también se reconoce `full-recover.txt.txt`)
2. Inserta la unidad USB en la impresora
3. Reinicia la impresora
4. La impresora elimina el archivo de recuperación, borra los indicadores de persistencia y depuración,
   marca la configuración ampliada para restablecerla y reinicia
5. Retira la unidad USB

**Importante:** La recuperación completa restablece TODA la configuración ampliada (incluido `[remote_access]` `ssh` a `false`) y borra los cambios persistentes y los datos de la impresora. Úsala solo cuando un restablecimiento normal de `extended-recover.txt` no resuelva el problema.

### Reactivar SSH mediante USB {#re-enabling-ssh-via-usb}

Tanto `extended-recover.txt` como `full-recover.txt` restablecen `[remote_access]` `ssh` en `extended2.cfg` a `false`, lo que impide el acceso SSH si la configuración inicial no puede terminar. Para activar SSH al arrancar sin la pantalla táctil ni la interfaz web:

1. Crea un archivo vacío llamado `enable-ssh.txt` en una unidad USB FAT32
   (también se reconoce `enable-ssh.txt.txt` en Windows con extensiones de archivo ocultas)
2. Inserta la unidad USB en la impresora
3. Reinicia la impresora
4. Durante el arranque, `S49extended-config` establece `[remote_access]` `ssh` en `true` en
   `extended2.cfg`, escribe `/mnt/udisk/enable-ssh-log.txt` con el resultado y las direcciones IPv4 actuales, y elimina el archivo de activación solo si la actualización tiene éxito y `[remote_access]` `ssh` se vuelve a leer como `true`; de lo contrario, `enable-ssh.txt` permanece en la unidad USB y el registro anota el error y sugiere `extended-recover.txt`.
5. La impresora espera en segundo plano hasta 90 segundos a que Dropbear responda y se asigne una dirección IPv4. En el registro, `dropbear` indica si el servicio responde y `ssh_enable` si se aplicó la configuración. Espera 2 minutos completos antes de retirar la unidad USB.

Puedes colocar `enable-ssh.txt` junto a `extended-recover.txt` (o `full-recover.txt`) en la misma unidad USB para restablecer la configuración y mantener SSH activado después de la recuperación.

### Extensiones personalizadas instaladas mediante SSH {#custom-extensions-installed-via-ssh}

Los métodos de recuperación anteriores solo restablecen cambios realizados mediante la configuración ampliada compatible. Instalar extensiones o modificaciones de terceros mediante SSH (por ejemplo [helixscreen](https://github.com/prestonbrown/helixscreen)) escribe archivos fuera de ese mecanismo, por lo que no se garantiza que `extended-recover.txt` ni `full-recover.txt` las deshagan. Esos cambios pueden dañar el sistema y, en algunos casos, dificultar mucho su recuperación.

Instala extensiones personalizadas mediante SSH solo si comprendes los riesgos y sabes restaurar la impresora. Si algo falla, intenta la recuperación en este orden:

1. `extended-recover.txt` — restablece solo la configuración ampliada
2. `full-recover.txt` — también borra los cambios persistentes, los datos de impresora y el indicador de
   depuración y después reinicia
3. Reinstala el firmware original o ForgeU1 (consulta [Guía de instalación](install.md)) si
   ninguno de los métodos de recuperación soluciona el problema

## Documentación relacionada {#related-documentation}

- [Compatibilidad de cámaras](camera_support.md) - Funciones de cámara y transmisión WebRTC
- [Inclusiones personalizadas de Klipper y Moonraker](klipper_includes.md) - Añade archivos de configuración personalizados
- [Hooks de impresión de Klipper](klipper_hooks.md) - Responde a eventos del ciclo de impresión mediante macros de hook
- [Persistencia de datos](data_persistence.md) - Comprender el almacenamiento persistente
- [Acceso remoto por VPN](vpn.md) - Acceso remoto seguro mediante Tailscale
- [Calentador de cámara Panda Breath](panda_breath.md) - Integración de BIQU Panda Breath con Klipper
