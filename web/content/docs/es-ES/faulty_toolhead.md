---
title: "Omisión de cabezal defectuoso"
---

# Omisión de cabezal defectuoso {#faulty-toolhead-bypass}

Este firmware añade dos opciones de recuperación en Firmware Config para impresoras Snapmaker U1 con un cabezal dañado:

- **Omitir termistor**: para el error `0003-0523-0000-0002`, cuando el
  MCU de un cabezal funciona y se comunica por USB pero su termistor está averiado. Basado en la guía oficial de Snapmaker: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Omitir MCU (desconectado)**: para cuando el propio MCU de un cabezal está averiado o
  su cable USB está completamente desconectado y Klipper no puede comunicarse con él. Klipper original trata esto como un fallo fatal para toda la impresora: sin esta omisión, una placa de cabezal averiada inutiliza los cuatro. Redirige el `[mcu]` de ese cabezal a un simulador por software (consulta [Simulador de MCU de cabezal](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) en lugar de la placa real, para que Klipper pueda arrancar.

## Advertencia {#warning}

Ambas omisiones solo están destinadas a permitir que la impresora arranque y siga usando los demás cabezales hasta sustituir o reconectar la pieza dañada.

- **Omitir termistor**: no calientes ni imprimas con el cabezal defectuoso mientras
  la omisión esté activada.
- **Omitir MCU (desconectado)**: el motor y el calentador del cabezal están
  completamente inactivos mientras esta omisión esté activada: no puede moverse, extruir ni calentar en absoluto; no se trata solo de "no calentar con él". **Antes de activarla, coloca el cabezal en su estación o retíralo de la impresora. Con esta omisión Klipper siempre lo considera aparcado.**
- Desactiva de nuevo la omisión cuando termine la reparación.

## Configurar {#configure}

1. Activa el modo avanzado en la pantalla de la impresora.
2. Abre `http://<printer-ip>/firmware-config/`.
3. Ve a **Ajustes -> Diagnóstico**.
4. Usa la fila de cada cabezal afectado:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` o `Faulty Toolhead 4`.
5. Cambia esa fila de **Normal** a **Omitir termistor** (MCU operativo,
   termistor averiado) o **Omitir MCU (desconectado)** (MCU averiado o cable desconectado).
6. Firmware Config reiniciará automáticamente el simulador de cabezal (si procede) y
   Klipper.

Para deshacerlo después de sustituir la pieza defectuosa, vuelve a establecer en **Normal** la fila de cada cabezal afectado.

## Qué cambia Omitir termistor {#what-bypass-thermistor-changes}

Para el cabezal seleccionado, la sustitución:

- reasigna la temperatura del extrusor `sensor_pin` a `PC5`
- aumenta el `max_temp` del extrusor a `999`
- establece el `max_power` del extrusor en `0.000001` porque Klipper rechaza `0`
- establece el `heater_temp` del ventilador de refrigeración de boquilla correspondiente en `999`
- establece el `fan_speed` del ventilador de refrigeración de boquilla correspondiente en `0`
- cambia la última entrada `stepped_temp_table` de `260, 0.9` a `260, 0`

Asignación de cabezales:

- Cabezal 1 -> `[extruder]` y `[heater_fan e0_nozzle_fan]`
- Cabezal 2 -> `[extruder1]` y `[heater_fan e1_nozzle_fan]`
- Cabezal 3 -> `[extruder2]` y `[heater_fan e2_nozzle_fan]`
- Cabezal 4 -> `[extruder3]` y `[heater_fan e3_nozzle_fan]`

## Qué cambia Omitir MCU (desconectado) {#what-bypass-mcu-disconnected-changes}

Para el cabezal seleccionado, la sustitución:

- redirige `serial` de `[mcu eN]` a un proceso simulador de MCU ficticio en lugar
  del dispositivo serie USB físico (ausente)
- redirige el sensor de estación `pin` de `[park_detector extruderN]` al simulador,
  para que el cabezal aparezca aparcado incluso si se ha retirado físicamente de la impresora (evita el error "Toolhead Swapping Anomaly ... detached")
- aumenta el `max_temp` del extrusor a `999`
- establece el `max_power` del extrusor en `0.000001` porque Klipper rechaza `0`
- establece el `heater_temp` del ventilador de refrigeración de boquilla correspondiente en `999`
- establece el `fan_speed` del ventilador de refrigeración de boquilla correspondiente en `0`
- cambia la última entrada `stepped_temp_table` de `260, 0.9` a `260, 0`

Asignación de cabezales:

- Cabezal 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Cabezal 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Cabezal 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Cabezal 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Consulta [Simulador de MCU de cabezal](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) para saber cómo funciona el simulador.

## Nota de implementación {#implementation-note}

Deducción a partir de la guía oficial y el `printer.cfg` original de U1:

- La guía oficial indica cambiar el sufijo del pin del sensor de temperatura a `PC5`.
- Las configuraciones originales de U1 usan nombres de pines MCU por cabezal (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Por tanto, este firmware implementa la reasignación como `e0:PC5`, `e1:PC5`,
  `e2:PC5` o `e3:PC5` para el cabezal seleccionado.

La sustitución activa se instala en:

```text
/oem/printer_data/config/extended/klipper/
```

Patrón de nombre de archivo:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Solo hay una sustitución activa por cabezal a la vez: cambiar entre **Omitir termistor** y **Omitir MCU (desconectado)** elimina el archivo marcador de la otra sustitución. Distintos cabezales pueden tener distintas omisiones activadas al mismo tiempo.
