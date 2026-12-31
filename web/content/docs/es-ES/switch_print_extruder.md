---
title: "Cambiar de cabezal durante la impresión"
---

# Cambiar de cabezal durante la impresión {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER` pasa manualmente una impresión en curso a otro cabezal, por ejemplo para terminar una impresión en PETG blanco con una segunda bobina de PETG blanco antes de que se acabe la primera.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Envíelo desde la consola de Fluidd o Mainsail mientras la impresión está en curso o en pausa. El comando:

1. Pone la impresión en pausa si está en curso. La pausa aparca el cabezal como lo hace una pausa normal.
2. Da al cabezal nuevo la temperatura del anterior y apaga el anterior.
3. Asigna al cabezal nuevo todos los colores que imprimía el anterior, durante el resto de la impresión.
4. Reanuda igual que la recarga automática de fábrica tras quedarse sin filamento: cambia de cabezal, carga y purga el filamento, limpia la boquilla y continúa.

Usa los mismos pasos que la recarga automática de fábrica (`INNER_AUTO_REPLENISH_FILAMENT`), con el cabezal indicado en lugar de elegido por filamento y color.

## Parámetros {#parameters}

| Parámetro | Descripción |
|-----------|-------------|
| `EXTRUDER` | El cabezal en el que continuar, de `0` a `3` (T1 a T4 en la pantalla) |
| `FORCE` | `1` permite un cabezal con un tipo o subtipo de filamento distinto o sin definir. El cabezal nuevo recibe igualmente la temperatura del anterior |

## Cuándo se rechaza {#when-it-refuses}

El comando no cambia nada e informa de un error cuando:

- no hay ninguna impresión en curso, o la impresión está terminando
- se está cargando o descargando filamento
- el cabezal es el que ya está imprimiendo
- el cabezal tiene otro diámetro o tipo de boquilla
- el cabezal no tiene filamento, o su filamento no está cargado
- el tipo o subtipo de filamento es distinto o no está definido, y no se indica `FORCE=1`
- se envía desde un archivo G-code en lugar de desde la consola
- la impresión no se pone en pausa, por ejemplo dentro de un objeto excluido
