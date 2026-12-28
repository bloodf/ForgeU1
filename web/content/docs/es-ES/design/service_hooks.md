---
title: "Hooks de servicio"
---

# Hooks de servicio {#service-hooks}

Este es el contrato de extensión para las capas de firmware. Sustituye los parches de funciones a los scripts de inicio de servicios originales por archivos de hooks de propiedad independiente.

Los scripts de inicio de Klipper, Moonraker y LMD cargan hooks de shell opcionales antes de gestionar una acción de servicio. Los hooks proporcionan un punto de extensión estable para funciones de firmware y capas locales sin añadir más parches a los scripts de inicio originales.

| Servicio | Directorio de hooks |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Cada archivo `*.sh` legible se carga en orden lexicográfico. Un hook recibe la acción de servicio como `$1`: `start`, `stop` o `restart`. Los hooks comparten el entorno de shell del script de inicio, por lo que pueden ajustar variables de entorno exportadas o variables del servicio antes de iniciarlo.

Use prefijos numéricos en los nombres de archivo cuando importe el orden. Por ejemplo, `20-camera-selection.sh` se ejecuta después de `10-firmware-imposter.sh`.

## Ejemplo {#example}

Crea `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Los hooks que deben impedir una acción intencionadamente pueden usar `exit 0`; esto termina correctamente el script de inicio que los invocó. No use `exit` para la configuración normal, porque impide la ejecución de hooks posteriores y de la acción de servicio original.
