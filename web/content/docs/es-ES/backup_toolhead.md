---
title: "Cabezal de reserva"
---

# Cabezal de reserva {#backup-toolhead}

Continúa una impresión con otro cabezal cuando una bobina se atasca o se agota.

El firmware original solo cambia por sí mismo cuando una bobina se agota, y solo a un filamento compatible. Cuando una bobina se enreda, pausa y espera. Esta función cubre también la bobina enredada y permite elegir una reserva de otro color o marca.

Está desactivada de forma predeterminada.

## Configuración {#setup}

1. En la pantalla táctil, active **Auto-Refill** y **Air Printing Detection**
2. Cargue una bobina de reserva y defina su filamento en la pantalla táctil
3. En Firmware Config, abra **Snapmaker Components → Backup Toolhead** y seleccione un modo

![Backup Toolhead en los ajustes de Firmware Config](images/backup_toolhead_setting.png)

| Modo | Qué hace |
|---|---|
| Disabled | Comportamiento original |
| Automatic | Cambia a un cabezal con la misma marca, tipo y subtipo. Se prefiere el mismo color. Solo se usa otro color si el ajuste de recarga automática original lo permite |
| Touchscreen | Como el anterior, y pide una reserva en la pantalla táctil cuando no hay una bobina idéntica |

## Elegir en la pantalla táctil {#choosing-on-the-touchscreen}

El número dentro del círculo es el número del cabezal, y el color es el del filamento cargado en él. El texto aparece en el idioma seleccionado en la pantalla táctil.

![Dos cabezales están imprimiendo y cada uno tiene una reserva seleccionada](images/backup_toolhead_start.png)

- **Al iniciar una impresión**, cada fila muestra un cabezal que imprime y los que pueden sustituirlo. Si uno ya está marcado, es el que lo sustituye sin tocar nada: la recarga automática original lo elegiría. Toque para confirmarlo o elegir otro. La impresión no espera la respuesta, y la pregunta se cierra al cabo de un minuto. No se pregunta por un cabezal que tenga una bobina idéntica cargada como reserva
- **Al pausar una impresión**, se ofrecen los demás cabezales durante 20 segundos. Toque uno para continuar con él, o espere para mantener la impresión en pausa. El nuevo cabezal también hereda la reserva que eligió al inicio

  ![La impresión está en pausa y se ha seleccionado el blanco del cabezal 2](images/backup_toolhead_pause.png)

- **Cuando una bobina se detiene y no se conoce ninguna reserva**, la impresión se pausa y la pregunta permanece abierta durante 10 minutos
- **Durante un cambio**, la pantalla muestra qué cabezal toma el relevo. Toque para cerrarla

  ![El cabezal 2 se detuvo, cambiando al cabezal 4](images/backup_toolhead_switch.png)

La reserva necesita el mismo tipo de filamento (por ejemplo, PLA y PLA) y la misma boquilla. La elección se aplica solo a la impresión actual.

La interfaz táctil original se detiene mientras se muestra la pregunta y continúa después. Sus archivos no se modifican. La pregunta no está disponible con [HelixScreen](helixscreen.md); allí la función se comporta como en el modo automático.

## Conviene saber {#good-to-know}

> Los cabezales empiezan a moverse solos después de la pausa. Mantenga las manos fuera de la impresora.

- Una bobina enredada puede dejar una marca en la impresión. La impresora lo detecta tras unos 6 mm de filamento, por lo que las últimas líneas antes del cambio pueden quedar finas o tener un hueco
- Un cabezal que se detuvo no se vuelve a usar como reserva en la misma impresión
- El mensaje de filamento enredado puede permanecer en la pantalla táctil mientras la impresión continúa

## Con `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) mueve una impresión a otro cabezal desde la consola. Ambos se pueden usar juntos:

- La pausa que provoca el comando no abre la pregunta en la pantalla táctil
- Si se envía el comando mientras hay una pregunta abierta, tocar la pantalla ya no cambia de cabezal una vez que el comando ha comenzado
- La reserva elegida al inicio se queda con el cabezal anterior. Si el nuevo se detiene, se usa un cabezal compatible, o se le pregunta en el modo Touchscreen
- Backup Toolhead solo ofrece el mismo tipo de filamento. Para continuar con otro tipo, use el comando con `FORCE=1`

## Comprobar que funciona {#checking-that-it-works}

El registro está en `/var/run/backup-toolhead.log`. Por SSH, este comando trata el cabezal que está imprimiendo como enredado sin tocar ninguna bobina:

```bash
/etc/init.d/S99backup-toolhead test
```

La impresora pausa, cambia a la reserva y continúa.
