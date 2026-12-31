---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Última versión](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Versión preliminar](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) es firmware personalizado modular de código abierto para la impresora 3D Snapmaker U1 de 4 cabezales, basado en `2.2.0.262` original. La documentación está disponible en [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 es una bifurcación de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) con licencia `GPL-3.0-or-later`. ForgeU1 es independiente y no está afiliado a Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Advertencia**: Aunque instalar firmware personalizado no anula automáticamente la garantía del producto, la garantía no cubre los daños causados por la instalación o el uso de firmware personalizado, ni los atribuibles a ellos. Úsalo bajo tu responsabilidad. Consulta los [términos de uso de Snapmaker](https://www.snapmaker.com/terms-of-use) para más detalles.
>
> El firmware personalizado está destinado a usuarios con conocimientos técnicos adecuados. Asegúrate de comprender las implicaciones antes de continuar.

## Primeros pasos {#getting-started}

### Instalación {#installation}

Descarga el firmware desde [versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases). Lee las [notas de versión](https://github.com/bloodf/ForgeU1/releases/latest) y sigue la [guía de instalación](install.md).

Abre **Help & Docs** en [Firmware Config](firmware_config.md) para leer las guías en inglés sin conexión. El sitio web, Firmware Config y Filament Manager admiten 15 idiomas.

### Complementos asociados {#companion-plugins}

Combina ForgeU1 con [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) y [PeekForge](https://github.com/bloodf/peekforge). Consulta [Complementos y herramientas asociados](plugins.md).

### Compilación desde el código fuente {#building-from-source}

Consulta la [guía de compilación](development.md) para ver las instrucciones de Docker. El sitio de documentación Next.js para Vercel utiliza `web/`.

## Comunidad {#community}

Únete al [Discord de Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) y visita el canal **#u1-printer** para conectar con otros usuarios de ForgeU1, compartir experiencias y obtener ayuda.

## Funciones {#features}

**Web, API y configuración:**

- [Configuración de firmware](firmware_config.md) - Personaliza ForgeU1 mediante la interfaz web U1 Studio, la documentación sin conexión o `extended2.cfg`
- [API y contratos de ForgeU1](u1_apis.md) - Negociación de capacidades, API de RFID/cámara/estado/IA, programador de impresión, estabilización térmica, modo silencioso y comprobaciones previas
- [Actualizaciones modulares separadas](modular_updates.md) - Actualiza capas ampliadas (~8–15 MB) y aplicaciones independientes sin reinstalar la base `.bin`
- [Fluidd o Mainsail](firmware_config.md#web) (seleccionable) - Elige tu interfaz web preferida con los temas Snapmaker U1 Studio
- [Canales de actualización de firmware](firmware_upgrade.md) - Actualiza directamente desde las versiones de ForgeU1 en GitHub con verificación SHA-256
- [Nombre de host de impresora](hostname.md) - Establece el nombre de host DHCP y DNS local a partir del nombre de impresora o de un valor personalizado
- [Complementos y herramientas asociados](plugins.md) - Complementos de OrcaSlicer y herramientas de hardware y escritorio para ForgeU1

**Cámara y contenido multimedia:**

- [Compatibilidad de cámaras](camera_support.md) - Sistema de cámara acelerado por hardware con transmisión WebRTC para cámaras internas y USB
- [Pantalla remota](remote_screen.md) - Visualiza y controla la pantalla de la impresora de forma remota, con modo opcional de solo visualización
- [Interfaz táctil HelixScreen](helixscreen.md) - Sustituye la interfaz táctil original por la interfaz Klipper de terceros HelixScreen
- [Traducciones de la pantalla táctil](touchscreen_translations.md) - Elige polaco, italiano o portugués, o carga una traducción personalizada
- [HTTPS](https.md) - Configura certificados de servidor y autenticación opcional de clientes
- [Syncthing](syncthing.md) - Sincroniza carpetas seleccionadas con dispositivos de confianza
- [Ask AI](assistant.md) - Comprueba el estado de la impresora y busca guías locales con un modelo de navegador opcional
- Compatibilidad con timelapse - Graba timelapses de impresión con limpieza automática
- [Herramienta de recuperación de timelapse](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Recupera vídeos de timelapse que no se pueden reproducir

**Personalización de Klipper:**

- [Inclusiones personalizadas de Klipper y Moonraker](klipper_includes.md) - Añade archivos de configuración personalizados mediante Fluidd/Mainsail
- [Hooks de impresión de Klipper](klipper_hooks.md) - Responde a `PRINT_START`, `PRINT_END` y `CANCEL_PRINT` sin modificar las macros originales
- [Corrección de escuadra](skew_correction.md) - Corrige un marco XY descuadrado con `skew_correction` de Klipper y un hook de impresión
- [Ajustes de Klipper](tweaks.md) - [Optimizaciones de controladores TMC](tweaks.md#tmc-autotune), [corriente reducida](tweaks.md#tmc-reduced-current), [selección de cama caliente](tweaks.md#heated-bed-type) y [procesamiento de objetos para malla adaptativa](tweaks.md#object-processing-for-adaptive-mesh) experimentales
- [Stub de AFC-Lite](afc-lite.md) - Capa experimental de compatibilidad de interfaz AFC para Fluidd/Mainsail
- [Anycubic ACE mediante multiACE](multiace.md) - Compatibilidad experimental con Anycubic ACE en el perfil de versión `extended-multiace`
- [Calentador de cámara Panda Breath](panda_breath.md) - Integración del calentador de cámara y filtro de aire BIQU Panda Breath de 300 W mediante `heater_generic` de Klipper
- [Alimentadores de filamento](filament_feeders.md) - Selección de configuración de alimentadores, incluida una precarga de filamento más larga para [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) sin editar manualmente `filament_feed.py` ni `printer.cfg`
- [Omisión de cabezal defectuoso](faulty_toolhead.md) - Omisión temporal del termistor de un cabezal averiado para poder seguir usando los demás
- [Cambiar de cabezal durante la impresión](switch_print_extruder.md) - Pase manualmente una impresión en curso a otro cabezal con `SWITCH_PRINT_EXTRUDER`
- [Cabezal de reserva](backup_toolhead.md) - Continúe una impresión con otro cabezal cuando una bobina se atasca o se agota
- [Compatibilidad con etiquetas RFID de filamento](design/rfid.md) - Compatibilidad con NTAG213/215/216 para el [formato OpenSpool](design/openspool.md)
- [Detección alternativa de filamento](design/rfid.md#enabling-openrfid) - Implementaciones alternativas de detección con compatibilidad ampliada con bobinas y etiquetas de Bambu, Creality, Anycubic y otros
- [Integración de Spoolman](spoolman.md) - Sincronización automática de metadatos de filamento y seguimiento de bobinas mediante Spoolman, identificando bobinas por ID o UID de tarjeta RFID, con [aplicaciones asociadas de la comunidad](spoolman.md#apps) para etiquetar y vincular bobinas
- [Guía de configuración de etiquetas NFC y Spoolman](nfc_spoolman_setup.md) - Guía paso a paso para etiquetar bobinas y seguirlas en Spoolman

**Supervisión y notificaciones:**

- [Supervisión](monitoring.md) - Integración con Prometheus, Home Assistant, DataDog y otros sistemas de supervisión
- [Notificaciones push](notifications.md) - Notificaciones de impresión, progreso y errores con capturas de cámara y códigos de error mediante [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, correo electrónico o webhook, configuradas en Firmware Config
- Notificaciones de Moonraker Apprise - Envía notificaciones de impresión a Discord, Telegram, Slack y más de 90 servicios ([notificadores personalizados](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Acceso remoto:**

- [Acceso remoto por VPN](vpn.md) - Acceso remoto seguro mediante Tailscale
- [Acceso remoto en la nube](cloud.md) - Servicio de acceso remoto en la nube para impresoras 3D

## Soporte {#support}

Comunica los [problemas de ForgeU1](https://github.com/bloodf/ForgeU1/issues) en GitHub. Consulta [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) para ver los colaboradores de la versión.
