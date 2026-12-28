---
title: "Ganchos de impresión de Klipper"
---

# Ganchos de impresión de Klipper {#klipper-print-hooks}

ForgeU1 aplica un parche a `fluidd.cfg` para añadir un sistema de ganchos para `PRINT_START`, `PRINT_END` y `CANCEL_PRINT`. Las funciones y macros personalizadas pueden reaccionar a eventos del ciclo de impresión sin modificar ninguna macro original.

## Cómo funciona {#how-it-works}

Al final de `PRINT_START`, en `PRINT_END` y en `CANCEL_PRINT`, la macro modificada llama a `RUN_PRINT_HOOKS` (proporcionado por `klippy/extras/print_hooks.py`) cuando `print_hooks` está cargado. Cada `gcode_macro` coincidente se ejecuta de forma aislada: si falla un gancho, se registra un error y se muestra un mensaje en la consola sin cancelar los ganchos posteriores, `TURN_OFF_HEATERS` ni `CANCEL_PRINT_BASE`.

| Evento | Prefijo del gancho | Momento de ejecución |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **después** del original |
| `PRINT_END` | `_PRINT_END_` | **antes** del original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **después** de `CANCEL_PRINT_BASE`, `M400` y `TURN_OFF_HEATERS` |

`_PRINT_END_` se ejecuta antes de aparcar y apagar los calentadores para que los ganchos de limpieza puedan terminar antes del apagado. `_CANCEL_PRINT_` se ejecuta después de `CANCEL_PRINT_BASE`, `M400` y `TURN_OFF_HEATERS` para que los calentadores ya estén apagados al ejecutar los ganchos de cancelación.

La función se puede activar o desactivar en Firmware Config, en **Tweaks > Klipper Lifecycle Hooks** (`[print_hooks] enabled` en `extended/klipper/01_print_hooks.cfg`).

## Registrar un gancho {#registering-a-hook}

Crea un `gcode_macro` con el prefijo correspondiente en cualquier archivo `.cfg` cargado por Klipper. Se recomienda colocarlo en `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

No es necesario modificar ninguna macro existente. Los ganchos se detectan durante la ejecución a partir de la configuración activa.

## Orden de los ganchos {#hook-ordering}

Los ganchos se detectan mediante `printer.lookup_objects('gcode_macro')` y se ejecutan en orden alfabético por nombre de macro. Si el orden importa, utiliza un prefijo numérico en el nombre de la macro (por ejemplo, `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Pasar parámetros {#passing-parameters}

Los ganchos no reciben parámetros. Si un gancho necesita valores proporcionados por el laminador (por ejemplo, la temperatura de la cama), léelos desde `printer.configfile.settings` o mediante una variable `gcode_macro` compartida.

## Ejemplo: LED de la cavidad {#example-cavity-led}

Enciende el LED de la cavidad al comenzar una impresión y apágalo cuando termine o se cancele.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
