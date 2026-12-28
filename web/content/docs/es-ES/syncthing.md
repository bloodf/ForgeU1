---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing comparte archivos como G-code entre dispositivos de confianza. Es experimental, está desactivado de forma predeterminada y requiere el firmware Base de ForgeU1 v1.1.0. ForgeU1 descarga la versión estable fijada para Linux arm64 al activarlo.

## Configurar Syncthing {#set-up-syncthing}

1. Active la autenticación web en [Firmware Config](firmware_config.md) e inicie sesión en Fluidd o Mainsail. Use una red de confianza.
2. Con la impresora inactiva, abra **Integraciones** en Firmware Config y active **Syncthing**. La descarga necesita conexión a Internet.
3. Abra el enlace **Syncthing** o visite `/syncthing/` en la misma dirección de la impresora. En **Acciones → Configuración → Interfaz gráfica**, establezca inmediatamente un usuario y contraseña para la interfaz. Syncthing se inicia sin credenciales propias para la interfaz. Cuando la autenticación web está desactivada, los clientes de confianza de Moonraker pueden acceder a la interfaz antes de que establezca una contraseña.
4. Añada cada dispositivo por su ID y elija una carpeta dedicada para compartir. Mantenga la configuración de la impresora, las credenciales y los archivos necesarios para una impresión activa fuera de las carpetas compartidas. Vincule solo dispositivos de confianza.

La interfaz escucha en `127.0.0.1:8384`. Fluidd y Mainsail actúan como proxy de `/syncthing/` y comprueban la autorización de Moonraker. Con la autenticación web activada, el navegador necesita una sesión válida de Moonraker además de las credenciales de la interfaz de Syncthing que configure. Los cambios de servicio en Firmware Config respetan **Proteger impresiones activas**.

## Uso de recursos y recuperación {#resource-use-and-recovery}

Syncthing se ejecuta como `lava`, con afinidad a una sola CPU, `nice 10` y un límite de memoria de cgroup de `192 MiB` en la impresora. ForgeU1 gestiona las actualizaciones. Los análisis y transferencias grandes siguen usando CPU, almacenamiento y ancho de banda de red.

El estado se guarda en `/oem/printer_data/syncthing/` e incluye claves de dispositivos, configuración, base de datos y registros. Al desactivar Syncthing se elimina el programa descargado y se conservan el estado y los archivos compartidos. Si Syncthing está activado y falta el programa al arrancar, ForgeU1 intenta restaurarlo en segundo plano. Consulte `/run/syncthing-download.log` para ver errores de descarga.

Ambos mecanismos de recuperación por USB devuelven Syncthing a su estado predeterminado desactivado. `extended-recover.txt` también conserva el estado y los archivos compartidos de Syncthing. Haga una copia de seguridad de sus datos antes de usar `full-recover.txt`.

## Seguridad de la versión {#release-security}

ForgeU1 fija actualmente `2.2.0`. La corrección del aislamiento del sistema de archivos de Syncthing registrada en [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) no está incluida en esta versión. ForgeU1 usa versiones estables. Limite la sincronización a carpetas dedicadas y dispositivos de confianza mientras la corrección no esté disponible en una versión estable.
