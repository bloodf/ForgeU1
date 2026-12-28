---
title: "Guía de instalación"
---

# Guía de instalación {#installation-guide}

Instala ForgeU1 en tu Snapmaker U1 desde una unidad USB.

> **Advertencia**: Aunque instalar firmware personalizado no anula automáticamente la garantía del producto, la garantía no cubre los daños causados por la instalación o el uso de firmware personalizado, ni los atribuibles a ellos. Úsalo bajo tu responsabilidad. Consulta los [términos de uso de Snapmaker](https://www.snapmaker.com/terms-of-use) para más detalles.
>
> El firmware personalizado está destinado a usuarios con conocimientos técnicos adecuados. Asegúrate de comprender las implicaciones antes de continuar.

## Requisitos previos {#prerequisites}

- Unidad USB formateada en FAT32
- Archivo de firmware `.bin` descargado de [versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Pasos de instalación {#installation-steps}

1. **Descargar firmware**
   - Obtén el archivo `.bin` más reciente correspondiente a tu perfil desde [versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` para instalaciones estándar
     - `U1_extended-afc_<version>_upgrade.bin` para hardware AFC completo mediante CAN (experimental)
     - `U1_extended-multiace_<version>_upgrade.bin` para Anycubic ACE mediante multiACE (experimental)

2. **Preparar unidad USB**
   - Formatea una unidad USB en FAT32
   - Copia el archivo `.bin` descargado a la raíz de la unidad USB

3. **Instalar en la impresora**
   - Inserta la unidad USB en la impresora
   - En la pantalla táctil de la impresora, navega a: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Selecciona el archivo `.bin` de la unidad USB
   - Confirma la instalación
   - Espera a que termine la actualización (la impresora se reiniciará)

## Después de la instalación {#post-installation}

Después de la instalación, la impresora se reiniciará automáticamente.

**Pasos siguientes:**
- [Acceso SSH](ssh_access.md) - Accede a la impresora mediante SSH
- [Configuración de firmware](firmware_config.md) - Personaliza ForgeU1 en U1 Studio o `extended2.cfg`
- [Actualizaciones modulares separadas](modular_updates.md) - Aplica actualizaciones de capa más pequeñas después de instalar la base `.bin` inicial
- [Compatibilidad de cámaras](camera_support.md) - Configura la transmisión de cámara WebRTC
- [Pantalla remota](remote_screen.md) - Activa el acceso a la pantalla remota y el modo de solo visualización
- [Guía de configuración de etiquetas NFC y Spoolman](nfc_spoolman_setup.md) - Etiqueta tus bobinas y síguelas en Spoolman
- [Complementos y herramientas asociados](plugins.md) - Configura `u1control`, `spooler` y otras herramientas asociadas

## Actualizar instalaciones existentes {#updating-existing-installations}

Las compilaciones de ForgeU1 incluyen `https://github.com/bloodf/ForgeU1` en `/etc/FIRMWARE_SOURCE_URL` y bloquean las comprobaciones OTA de Snapmaker y `paxx12` originales. Las impresoras existentes instaladas con la URL heredada `bloodf/SnapmakerU1-Extended-Firmware` también pueden descargar archivos de versión `bloodf/ForgeU1`. Para actualizar desde Firmware Config:

1. Abre `http://<printer-ip>/firmware-config/` y ve a **Vista general** o **Actualizaciones y copia de seguridad**.
2. Haz clic en **Buscar actualización modular** para actualizaciones de capa de ~8–15 MB sobre el mismo sistema operativo base, o en **Buscar actualización de firmware** para una imagen completa `.bin` (usa `auto` por defecto: `stable` en compilaciones de versión, `rolling` en compilaciones continuas).
3. Si aparece una actualización para tu perfil de compilación, haz clic en **Instalar capa ampliada modular** o **Instalar actualización de firmware**. El actualizador verifica el prefijo del repositorio, el tamaño del archivo y SHA256 antes de instalar.

La actualización local por USB también sigue disponible usando el archivo `.bin` correspondiente de [versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Volver al firmware original {#reverting-to-stock-firmware}

Si necesitas volver al firmware original de Snapmaker:

1. Descarga el archivo oficial `.bin` del [wiki de Snapmaker U1](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Sigue los mismos pasos de instalación anteriores

## Recuperación mediante instalación directa {#flash-recovery}

Si ninguna de las opciones de recuperación mencionadas anteriormente funciona y la impresora queda en un estado inoperativo debido a un fallo (por ejemplo, si queda bloqueada en la pantalla de configuración, como se menciona en [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), puedes instalar el firmware directamente en la placa base de la impresora siguiendo el procedimiento de [recuperación de firmware U1](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Esto solo debe hacerse después de agotar todas las demás soluciones posibles, incluido el contacto con el equipo de atención al cliente de Snapmaker.

**Nota**: La recuperación mediante instalación directa conlleva un mayor riesgo de dañar la impresora, por daños físicos en la placa base o por una manipulación incorrecta durante el proceso. Los usuarios que instalen un archivo `.bin` directamente en la placa base actúan fuera de los procedimientos y guías de diagnóstico documentados por Snapmaker. Úsalo bajo tu responsabilidad.

## Diagnóstico {#troubleshooting}

- **La actualización falla**: Asegúrate de que la unidad USB esté formateada en FAT32
- **Archivo no encontrado**: Asegúrate de que el archivo `.bin` esté en el directorio raíz de la unidad USB
- **La impresora no arranca**: Intenta volver al firmware original
- **Klipper no pudo iniciarse**: Abre Firmware Config en `http://IP/firmware-config`, ve a **Acciones** / **Recuperación** y selecciona **Restablecer ajustes ampliados**. Esto restablece los ajustes ampliados y reinicia la impresora.
- **Sin acceso a la interfaz web o bloqueado en la configuración**: Coloca un archivo de activación vacío en una unidad USB FAT32 y reinicia la impresora (consulta [Recuperación y restablecimiento](firmware_config.md#recovery--reset) en [Configuración de firmware](firmware_config.md)):
  - `extended-recover.txt` — restablece la configuración ampliada a sus valores predeterminados
  - `full-recover.txt` — también borra `/oem/.printer_data` y `/oem/.debug` y reinicia cuando `extended-recover.txt` no es suficiente
  - `enable-ssh.txt` — vuelve a activar `[remote_access]` `ssh` al arrancar (se puede combinar con `extended-recover.txt` o `full-recover.txt`)
- **Problemas con la interfaz web o la conexión Wi-Fi**: En los ajustes Wi-Fi originales de la impresora en la pantalla táctil, activa **Enable Maximum Compatibility** y vuelve a conectar
- Para obtener más ayuda, abre una incidencia en el [repositorio de ForgeU1 en GitHub](https://github.com/bloodf/ForgeU1/issues)
