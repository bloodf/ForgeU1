---
title: "Acceso SSH"
---

# Acceso SSH {#ssh-access}

A partir de v1.2.0, el acceso SSH es compatible de forma nativa mediante la interfaz de la impresora.

Navega a `Settings` > `Maintenance` > `Root Access` > Agree (desplázate hacia abajo para aceptar) > `Open`.

Activa o desactiva SSH desde la interfaz web de la impresora:

1. Abre `http://<printer-ip>/firmware-config/` en un navegador.
2. Desplázate hasta la sección de acceso SSH y elige una de estas opciones:
   - `Enabled` - inicio de sesión con contraseña y clave pública
   - `Enabled (Public key only)` - solo inicio de sesión con clave pública, contraseña desactivada
   - `Disabled`

## Activar SSH mediante USB {#enabling-ssh-via-usb}

Si no puedes completar la configuración inicial o acceder a la pantalla táctil o la interfaz web —por ejemplo después de usar `extended-recover.txt` o `full-recover.txt`, que restablecen `[remote_access]` `ssh` a `false`— puedes activar SSH al arrancar con una unidad USB FAT32:

1. Crea un archivo vacío llamado `enable-ssh.txt` en una unidad USB FAT32
   (también se reconoce `enable-ssh.txt.txt` en Windows con extensiones de archivo ocultas).
2. Inserta la unidad USB en la impresora y reiníciala.
3. Durante el arranque, `S49extended-config` establece `[remote_access]` `ssh` en `true` en
   `extended2.cfg`, elimina el archivo de activación solo si `[remote_access]` `ssh` se vuelve a leer como `true`, escribe un registro de diagnóstico en `enable-ssh-log.txt` en la unidad USB (marca de tiempo UTC, resultado de activación de SSH y direcciones IPv4 en `eth0` y `wlan0`) y sincroniza la unidad. Si `extended2.cfg` no se puede analizar o `ssh` no se vuelve a leer como `true`, `enable-ssh.txt` permanece en la unidad USB y `enable-ssh-log.txt` registra el error y sugiere `extended-recover.txt`.
4. La impresora espera en segundo plano hasta 90 segundos a que Dropbear responda y se asigne una dirección IPv4. En el registro, `dropbear` indica si el servicio responde y `ssh_enable` si se aplicó la configuración. Espera 2 minutos completos antes de retirar la unidad USB.
5. Retira la unidad USB y comprueba `enable-ssh-log.txt` si necesitas confirmar
   el resultado o buscar la dirección IP de la impresora.

`enable-ssh.txt` siempre establece `ssh` en `true`. Si `ssh` era `pubkey_only`, el activador lo sustituye y el inicio de sesión con contraseña vuelve a funcionar hasta que establezcas `Enabled (Public key only)` de nuevo en la interfaz web.

Puedes colocar `enable-ssh.txt` junto a `extended-recover.txt` en la misma unidad USB para restablecer la configuración sin perder el acceso SSH. Consulta [Reactivar SSH mediante USB](firmware_config.md#re-enabling-ssh-via-usb) para más detalles.

## Credenciales {#credentials}

- Usuario: `root` / Contraseña: `snapmaker`
- Usuario: `lava` / Contraseña: `snapmaker`

Con `Enabled (Public key only)`, estas contraseñas no se aceptan; inicia sesión con una clave.

## Configurar inicio de sesión con clave pública {#setting-up-public-key-login}

Se requiere inicio de sesión con contraseña para subir tu clave pública, así que hazlo antes de cambiar a `Enabled (Public key only)`:

1. Establece SSH en `Enabled` en la interfaz web.
2. Copia tu clave pública a la impresora para cada usuario que necesites usando la contraseña anterior:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` añade la clave a `~/.ssh/authorized_keys` en la impresora, que enlaza a un archivo en almacenamiento persistente (consulta [Claves autorizadas](#authorized-keys)).
3. Inicia sesión con la clave para confirmar que funciona:

   ```bash
   ssh root@<printer-ip>
   ```

4. Establece SSH en `Enabled (Public key only)` en la interfaz web.

Si cambias a `Enabled (Public key only)` antes de subir una clave, ya no podrás iniciar sesión por SSH. Usa la interfaz web para volver a establecer SSH en `Enabled` y sube una clave.

## Conexión {#connecting}

```bash
ssh root@<printer-ip>
```

Sustituye `<printer-ip>` por la dirección IP de tu impresora.

## Claves autorizadas {#authorized-keys}

Las claves públicas se guardan en un directorio distinto para cada usuario:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

Solo `root` puede abrir `/oem/dropbear/`. El firmware original entrega a `lava` todo lo que hay en `/oem/printer_data/` en cada arranque, por eso las claves de `root` se guardan fuera.

La primera vez que se inicia SSH, se crea el `~/.ssh/authorized_keys` de cada usuario como enlace simbólico a su archivo anterior, para que las claves añadidas allí persistan entre reinicios. Si `~/.ssh/authorized_keys` ya existe como archivo normal, se deja sin cambios y no se mueve a `/oem`.

Las versiones anteriores guardaban las claves de `root` en `authorized_keys_root`, dentro de `/oem/printer_data/dropbear/`. La primera vez que se inicia SSH tras la actualización, ese archivo se mueve a `/oem/dropbear/`, y un enlace simbólico `/root/.ssh/authorized_keys` a la ruta antigua se sustituye por uno a la nueva. El traslado se hace una sola vez. `lava` podía escribir en el archivo antiguo, así que comprueba que `/oem/dropbear/authorized_keys_root` solo contenga claves que reconozcas.

La configuración de SSH omite los archivos o directorios de claves que sean enlaces simbólicos y registra la ruta.

## Clave de host {#host-key}

La clave de host ed25519 se guarda en `/oem/dropbear/dropbear_ed25519_host_key`, que solo `root` puede leer. Si no existe, se genera con `dropbearkey`. Una clave `dropbear_ed25519_host_key` que estuviera antes en `/oem/printer_data/dropbear/` se mueve allí una sola vez, la primera vez que se inicia SSH tras la actualización. Si no hay ninguna, se mueve en su lugar la clave de `/etc/dropbear/dropbear_ed25519_host_key`. En ambos casos la impresora conserva la misma clave de host y los clientes SSH no muestran una advertencia de clave cambiada.

En las actualizaciones desde compilaciones anteriores, la clave de host migrada estaba guardada en `/oem/printer_data/dropbear/`, donde `lava` podía leerla. Para generar una clave nueva, elimina `/oem/dropbear/dropbear_ed25519_host_key`, y `/etc/dropbear/dropbear_ed25519_host_key` si existe, y reinicia SSH. Los clientes SSH mostrarán entonces una advertencia de clave cambiada.

## Cambiar contraseñas {#changing-passwords}

Para conservar los cambios de contraseña entre reinicios, activa la persistencia de datos. Consulta [Persistencia de datos](data_persistence.md).

## Consideraciones de seguridad {#security-considerations}

- SSH proporciona acceso completo al sistema de la impresora
- Activa SSH solo en redes de confianza
- Considera desactivar SSH cuando no lo necesites
- Cambia las credenciales predeterminadas después del primer inicio de sesión o usa autenticación con clave pública
