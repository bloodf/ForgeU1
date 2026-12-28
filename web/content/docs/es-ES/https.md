<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS está desactivado de forma predeterminada. Actívalo en **Firmware Config → Settings → Remote Access → HTTPS certificate**. HTTPS sirve Fluidd, Mainsail, Firmware Config y sus proxies nginx, incluidas cámaras, Syncthing y AI Assistant. Los ajustes de autenticación web existentes siguen aplicándose.

Cuando HTTPS está activado, abre la impresora en el puerto 443 mediante `https://` y un nombre cubierto por el certificado del servidor. Las solicitudes externas al puerto 80 se redirigen a HTTPS, salvo las solicitudes de desafío ACME. Los servicios locales de la impresora pueden seguir usando HTTP por loopback.

Cambiar los ajustes HTTPS reinicia nginx y puede cerrar la página que envió el cambio. Abre la impresora en su nueva URL si la página se desconecta. Usa **Disabled** para volver a HTTP y desactivar la obligatoriedad de certificados de cliente. Los ajustes y la acción de actualización de certificados se bloquean durante la impresión. Las renovaciones automáticas de ACME recargan el certificado sin reiniciar nginx.

Solo el tráfico gestionado por nginx recibe estas protecciones. Los puertos de servicio directos, como Moonraker en el puerto 7125 y las transmisiones de cámara RTSP, conservan sus protocolos y reglas de acceso existentes. Usa el ajuste **Printer Only** de Moonraker si todos sus clientes pueden conectarse mediante nginx. Actualiza los laminadores y otros clientes para que usen la URL HTTPS y confíen en su certificado.

## Archivos de certificado {#certificate-files}

Usa una sesión SSH autorizada como root para crear el directorio e instalar los archivos que necesite tu modo. Mantén los archivos de claves y credenciales de origen fuera de almacenamiento compartido o sincronizado.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Todos los archivos de entrada bajo `/oem/forgeu1-https` deben ser archivos normales propiedad de root con permisos `0600`. Al crear un archivo JSON directamente en el directorio, establece primero `umask 077`. El directorio también contiene el certificado activo y las claves de cuenta ACME. Mantenlo fuera de almacenamiento compartido y de copias de seguridad que otras personas puedan leer.

### Autofirmado {#self-signed}

Selecciona **Self-signed** para crear un certificado válido durante un año. Cubre el nombre de host de la impresora, su nombre `.local` y loopback. Añade cualquier otro nombre DNS o dirección IP estable que uses a `settings.json` antes de activarlo:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copia el certificado público desde `/oem/forgeu1-https/active/fullchain.pem` mediante tu conexión SSH de confianza e impórtalo al almacén de confianza de tu navegador o dispositivo si es compatible. Puedes comparar su huella SHA-256 con el certificado presentado por el navegador:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Usa **Actions → Services → Update the HTTPS certificate** para regenerarlo después de añadir un nombre o antes de que caduque. Confía en el nuevo certificado en cada cliente.

### Manual {#manual}

Instala `fullchain.pem` con el certificado final seguido de sus certificados intermedios y `key.pem` con la clave PEM sin cifrar correspondiente. Incluye los nombres o direcciones IP que usan los clientes en la extensión Subject Alternative Name del certificado. Enumera los nombres de host personalizados bajo `names` en `settings.json` para que Firmware Config pueda aceptarlos. Selecciona **Manual certificate**. Después de reemplazar los archivos, ejecuta **Update the HTTPS certificate** para cargar el nuevo par.

### ACME {#acme}

Añada un objeto `acme` a `settings.json` y seleccione **ACME**. El directorio predeterminado es Let's Encrypt. La impresora necesita DNS operativo, un reloj correcto y acceso al directorio ACME. Una CA privada puede usar su propia URL de directorio HTTPS. Para una cadena de confianza privada, instale el paquete de CA como `/oem/forgeu1-https/acme-ca.pem` y configure cada cliente para confiar en la CA emisora del certificado del servidor.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01 requiere que la CA pueda acceder al puerto 80 de la impresora mediante todas las direcciones DNS publicadas para el dominio. Use DNS-01 si no se puede acceder mediante HTTP o si el certificado necesita un comodín. Para un certificado comodín, añada el nombre de host exacto de la impresora a la lista `names` de nivel superior para que Firmware Config lo acepte. Para DNS-01, establezca `challenge` en `dns-01` y configure un servidor DNS que acepte actualizaciones RFC 2136. Use una clave TSIG autorizada únicamente para los registros TXT `_acme-challenge` correspondientes. La CA debe poder consultar esos registros. Para configurar una CA privada que requiera External Account Binding (EAB), incluya ambos campos EAB. Guarde los campos correspondientes en `acme-secrets.json`:

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

La renovación se ejecuta dos veces al día. Use **Actualizar el certificado HTTPS** para aplicar los cambios al directorio ACME, los nombres o el desafío antes de que los use la renovación automática. La renovación lee los archivos de credenciales actuales. Si falla la emisión, el certificado activo permanece en su lugar.

## Certificados de cliente {#client-certificates}

mTLS añade a HTTPS de nginx la verificación de certificados de cliente. Obtenga un certificado de cliente y su clave privada de una CA bajo su control. Impórtelos en el navegador o cliente, normalmente como archivo PKCS#12 protegido con contraseña. Instale solo el paquete público de CA en el que nginx debe confiar como `/oem/forgeu1-https/client-ca.pem`.

1. Active HTTPS y confirme que el navegador confía en el certificado del servidor.
2. Seleccione **Certificados de cliente → Comprobación previa**. Abra `https://<printer-name>/https-check` desde el navegador que administrará la impresora. La página redirige al puerto 4443, que solo ofrece la comprobación de verificación.
3. Seleccione su certificado de cliente cuando se le solicite. Continúe solo si la comprobación indica `Client certificate verification: SUCCESS`. Verifique cada navegador o cliente que necesite acceso antes de exigir mTLS.
4. Seleccione **Obligatorio** y vuelva a abrir la URL HTTPS normal. El puerto 4443 se cierra. Los clientes HTTPS necesitan un certificado en el que confíe el paquete de CA validado durante la comprobación previa, además de las credenciales que exijan las reglas de autenticación web existentes.

Para sustituir la CA de cliente, asegúrese de tener una sesión administrativa operativa. Seleccione **Desactivado**, instale el paquete de reemplazo y repita la comprobación previa antes de seleccionar **Obligatorio**.

## Recuperación {#recovery}

Si HTTPS o mTLS bloquea el acceso, coloque un archivo vacío llamado `https-recover.txt` en la raíz de una unidad USB e insértela en la impresora. Si nginx está detenido, reinicie con la unidad insertada. La recuperación desactiva HTTPS y mTLS y restablece HTTP. La impresora elimina el marcador después de aplicar la recuperación. Los archivos del certificado siguen disponibles para el diagnóstico y la reconfiguración.

Con acceso SSH como root puede ejecutar `/usr/local/sbin/forgeu1-https recover` para restablecer HTTP sin una unidad USB.
