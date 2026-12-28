---
title: "Corrección de la desviación"
---

# Corrección de la desviación {#skew-correction}

La compilación de Klipper de la U1 incluye el módulo `skew_correction` de Klipper (`klippy/extras/skew_correction.py` en [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Con el firmware extendido puedes activarlo desde `extended/klipper/` y cargarlo al inicio de cada impresión con un [gancho de impresión](klipper_hooks.md).

## Medición {#measure}

Crea `extended/klipper/skew_correction.cfg` solo con esta línea y reinicia Klipper:

```cfg
[skew_correction]
```

Esto carga el módulo sin corrección y añade los comandos de desviación. Imprime un cuadrado de calibración y mide las diagonales `AC` y `BD` y el lado `AD` con un calibre, como se describe en la [guía de corrección de desviación](https://www.klipper3d.org/Skew_Correction.html) de Klipper. Después ejecuta esto en la consola con tus medidas en mm:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Muestra la desviación en radianes y grados sin cambiar nada.

## Configurar {#configure}

Añade un perfil con el valor en radianes en `xy_skew` y los ganchos al mismo archivo:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Reinicia Klipper. La corrección está activa desde el final de `PRINT_START` hasta el inicio de `PRINT_END` o `CANCEL_PRINT`. Ejecuta `GET_CURRENT_SKEW` durante una impresión para comprobarla.

## Notas {#notes}

- Usa `SKEW_PROFILE LOAD` en el gancho, no `SET_SKEW XY=...`. En el módulo de la U1, `SET_SKEW XY=...` no restablece la posición de `gcode_move`, por lo que el siguiente movimiento que no indique tanto `X` como `Y` puede desplazar el cabezal en X. `SKEW_PROFILE LOAD` y `SET_SKEW CLEAR=1` sí la restablecen
- Los cambios de herramienta en `extruder.py` mueven el cabezal con `toolhead.manual_move`, que omite las transformaciones de `gcode_move`, por lo que esos movimientos no se corrigen
- Si ocurre un error de impresión, `[virtual_sdcard]` ejecuta `CANCEL_PRINT` (`on_error_gcode` en `fluidd.cfg`), por lo que el gancho de cancelación elimina la corrección. Una impresión en pausa la conserva
- Para volver a medir, elimina la macro `_PRINT_START_SKEW`, reinicia Klipper e imprime el cuadrado

## Véase también {#see-also}

- [Inclusiones personalizadas de Klipper y Moonraker](klipper_includes.md)
- [Ganchos de impresión de Klipper](klipper_hooks.md)
