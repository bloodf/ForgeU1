---
title: "Persistencia de datos"
---

# Persistencia de datos {#data-persistence}

Por defecto, el firmware de Snapmaker restablece todos los cambios del sistema al reiniciar para mantener la estabilidad.

## Reglas de dispositivos USB {#usb-device-rules}

Para un concentrador USB o adaptador serie, deja desactivadas la persistencia del sistema y el modo de depuración de la pantalla táctil. Crea `/oem/printer_data/config/extended/udev.d/` y guarda allí un archivo de texto sin formato terminado en `.rules`. Usa una o ambas líneas siguientes. Sustituye `2148` y `7022` por los identificadores de fabricante y producto de tu concentrador, en hexadecimal de cuatro dígitos y minúsculas.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

La primera línea desactiva la suspensión automática de los dispositivos USB coincidentes. La segunda concede al grupo `lava` acceso de lectura y escritura a los puertos serie USB. Conserva exactamente los espacios, el orden de los campos y las comillas. Se permiten líneas vacías y comentarios que comiencen por `#`. Usa como máximo 16 archivos normales de 4096 bytes cada uno y 16 reglas distintas en total. Los enlaces, comandos ejecutables y otras reglas hacen que se omita todo el conjunto.

Activa **Settings > Tweaks > USB device rules** en Firmware Config mientras la impresora está inactiva y reinicia. El ajuste está desactivado de forma predeterminada. Al activarlo se comprueban los archivos y se establece `/oem/.persist_udev`. En cada arranque se vuelven a comprobar antes de iniciar Klipper y las reglas se escriben en `/run/udev/rules.d/`. Los cambios y la desactivación se aplican al reiniciar. La recuperación por USB y las acciones de restablecimiento para solucionar problemas eliminan el indicador.

## Activar persistencia del sistema {#enable-system-persistence}

Para conservar cambios de nivel de sistema en `/etc` (contraseñas SSH, claves autorizadas, etc.):

```bash
touch /oem/.debug
```

Para restaurar el estado original del sistema:

```bash
rm /oem/.debug
reboot
```

## Datos de impresora {#printer-data}

El directorio `/home/lava/printer_data` siempre persiste, independientemente de `/oem/.debug`.

## Claves SSH {#ssh-keys}

Las claves SSH persisten entre reinicios y actualizaciones de firmware, independientemente de `/oem/.debug`:

- `/oem/dropbear/` contiene las claves autorizadas de `root` y la clave de host ed25519. Solo `root` puede abrirlo
- `/oem/printer_data/dropbear/authorized_keys_lava` contiene las claves autorizadas de `lava`

Las versiones anteriores las guardaban todas en `/oem/printer_data/dropbear/`. Las claves de `root` y la clave de host se mueven a `/oem/dropbear/` una sola vez, la primera vez que se inicia SSH tras la actualización. Consulta [Acceso SSH](ssh_access.md#authorized-keys).

## Actualizaciones de firmware {#firmware-upgrades}

**Las actualizaciones del firmware borran la superposición del sistema y eliminan `/oem/.debug`.**

Después de actualizar, puedes volver a activar la persistencia si es necesario:

```bash
touch /oem/.debug
```
