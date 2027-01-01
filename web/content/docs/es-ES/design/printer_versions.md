---
title: "Versiones de impresora"
---

# Versiones de impresora {#printer-versions}

La U1 tiene dos placas principales. `S60klipper` lee el modelo de chip de la MCU principal y selecciona la configuración de Klipper. `S99firmware-config` lee el mismo modelo y crea un archivo indicador para que las funciones puedan distinguir las placas.

| Indicador | MCU principal | Configuración de Klipper | Controladores X, Y y Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

El chip es el modelo que muestra `/home/lava/bin/systemUpgrade.sh show-model mcu0`. Puede diferir del nombre del archivo de firmware: el archivo original para `printer-v1` es `at32f403a.bin`, pero informa `stm32f103xe`.

## Otros modelos {#other-models}

Cualquier otro modelo no recibe indicador y se registra una advertencia con el modelo. `S60klipper` sigue iniciando Klipper con `printer.cfg`. Para admitir una placa nueva, añada su modelo a `detect_printer_version` en `S99firmware-config` y a la tabla anterior.

## Cuándo existen los indicadores {#when-the-flags-exist}

- `S99firmware-config` crea uno de ellos cada vez que arranca, antes de la interfaz web. Los indicadores desaparecen tras un reinicio.
- Si no se puede leer el modelo, por ejemplo porque Klipper está detenido y la MCU apagada, reintenta durante unos 5 segundos.
  No reintenta para un modelo que no reconoce.
- Si no puede identificar la placa, registra una advertencia y conserva el indicador de un inicio anterior, si existe.
- Sin indicador, las funciones de una sola versión permanecen ocultas.
- Klipper arranca antes de que existan los indicadores, así que no los use en hooks `klipper.d`.

## Marcar una función {#marking-a-feature}

Establezca `if` en la función `firmware-config` para mostrarla solo en una versión:

```yaml
if: test -e /var/run/printer-v1
```

Use `printer-v2` para las funciones de la placa `gd32h757`. Compruebe siempre el indicador que debe existir, no la ausencia del otro. Combínelo con otras condiciones en una lista o con `any`/`all` (consulte [funciones de Firmware Config](../development.md#firmware-config-functions)).

`if` solo oculta el ajuste. No elimina los archivos que el ajuste ya haya creado.

## Cambiar la configuración de Klipper {#changing-the-klipper-config}

Los parches de `printer.cfg` no se aplican a `printer_v2.cfg`. Aplique parches a ambos archivos y tome los pines de cada archivo original. Los archivos de `extended/klipper/` se cargan en ambos, por lo que solo deben usar secciones que existan en ambos, salvo que el ajuste que los crea esté limitado a una versión.
