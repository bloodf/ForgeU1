---
title: "Nombre de host de la impresora"
---

# Nombre de host de la impresora {#printer-hostname}

La impresora puede enviar a tu router el nombre de host original (`U1`), el nombre de impresora configurado o un nombre personalizado al solicitar una dirección IP (DHCP). La mayoría de routers domésticos añaden ese nombre de host al DNS local, de modo que puedes acceder a la impresora mediante una dirección como `http://workshop-u1.home.lan` en lugar de su dirección IP.

De forma predeterminada, esta bifurcación utiliza **Stock (U1)** para que el comportamiento coincida con el firmware original hasta que actives nombres de host automáticos o personalizados en Firmware Config.

## Modos {#modes}

Configura el modo en [Firmware Config](firmware_config.md), en **Settings > Network > Hostname**, o en `extended/extended2.cfg` bajo `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Stock (U1)** (`stock`, predeterminado): mantiene el nombre de host del sistema como `U1` y no ejecuta el proceso de vigilancia de cambios de nombre en segundo plano. Al volver desde `auto` o `custom`, restaura `U1` y renueva la concesión DHCP.
- **Automatic (Printer Name)** (`auto`): convierte el nombre de impresora establecido en la pantalla táctil o en Fluidd en un nombre de host válido y vigila sus cambios. Pocos segundos después de cambiarlo, se actualiza el nombre de host y la impresora renueva su concesión DHCP.
- **Custom…** (`custom`): utiliza el nombre de host fijo almacenado en `[network] hostname` (de 1 a 63 letras, números o guiones).

## Cambiar el nombre de la impresora {#renaming-the-printer}

Cuando se selecciona **Automatic (Printer Name)**, el nombre de impresora se convierte en una etiqueta de nombre de host conforme a RFC 1123:

- las letras se convierten en minúsculas
- se eliminan los apóstrofos
- los espacios y otros caracteres se convierten en `-`
- los caracteres `-` repetidos se reducen a uno y se eliminan los caracteres `-` iniciales y finales
- el resultado se recorta a 63 caracteres

| Nombre de impresora | Nombre de host |
|--------------|----------|
| `U1` (predeterminado) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (no queda ningún carácter utilizable) |

## Configuración en Firmware Config {#configuring-in-firmware-config}

1. Abre [Firmware Config](firmware_config.md).
2. Ve a **Settings > Network > Hostname** y elige **Stock (U1)**, **Automatic (Printer Name)** o **Custom…**.
3. Para **Custom…**, introduce un nombre de host de 1 a 63 letras, números o guiones.

![Ajuste del nombre de host en Firmware Config](screenshots/hostname-setting.png)

![Introducción de un nombre de host personalizado](screenshots/hostname-custom.png)

Para cambiar un nombre de host personalizado existente, selecciona **Stock (U1)** o **Automatic (Printer Name)** y después vuelve a seleccionar **Custom…**.

La sección **Network** de la parte superior de Firmware Config muestra el nombre de host actual, con el dominio DNS del router añadido si este lo proporciona. Por ejemplo: `workshop-u1.home.lan`.

![Nombre de host actual en la sección de estado de red](screenshots/hostname-status.png)

Si el nombre no se resuelve, comprueba la configuración del router. Algunos routers no registran los nombres de host DHCP en DNS o requieren activar «DHCP hostname registration» o «Local DNS».
