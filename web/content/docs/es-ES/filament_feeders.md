---
title: "Alimentadores de filamento"
---

# Alimentadores de filamento {#filament-feeders}

Selecciona la configuración de alimentación de filamento que utiliza la U1. La principal diferencia entre configuraciones es la **longitud de precarga**: la distancia que los alimentadores empujan el filamento hacia el cabezal al insertarlo. El valor original es 950 mm, adecuado para los alimentadores integrados de la U1. Las configuraciones que alejan los alimentadores del cabezal necesitan una precarga mayor; de lo contrario, el filamento se detiene antes de llegar al cabezal.

Para admitir recorridos más largos, el límite superior de `preload_length` en `klippy/extras/filament_feed.py` aumenta de 1500 mm a 2500 mm. Esto se aplica siempre. El valor original predeterminado de 950 mm no cambia, por lo que no tiene efecto hasta que se configure un valor mayor.

## Configuración {#configuration}

Selecciona la configuración de alimentadores en la interfaz web de Firmware Config, bajo **Snapmaker Components → Filament Feeders**:

| Opción | Longitud de precarga | Uso |
|---|---|---|
| Default | 950 mm (original) | Ubicación de los alimentadores integrados de la U1 |
| BIQU PopStation mini | 2000 mm | Alimentadores instalados en una [BIQU PopStation mini](#biqu-popstation-mini) |

Al seleccionar una opción distinta de **Default**, se enlaza un archivo de configuración en `extended/klipper/` que sustituye `preload_length` tanto para `[filament_feed left]` como para `[filament_feed right]` y después se reinicia Klipper. `printer.cfg` no se modifica. Si vuelves a un firmware sin esta función, el enlace se elimina automáticamente en el siguiente arranque.

> **Selecciona una opción distinta de la predeterminada solo si está instalado el hardware correspondiente.**
> Con la ubicación original del alimentador, una precarga mayor puede empujar con fuerza el filamento
> contra el cabezal.

## BIQU PopStation mini {#biqu-popstation-mini}

La [BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) es una estación de almacenamiento y alimentación de filamento situada bajo la U1, cuyos alimentadores se trasladan al cajón de la estación.

La guía de configuración de BIQU indica conectarse por SSH, ejecutar `touch /oem/.debug`, aumentar el límite de `filament_feed.py` a 2500 y establecer `preload_length: 2000` en `printer.cfg`. Las actualizaciones del firmware original sobrescriben estos cambios. Con ForgeU1, omite todos esos pasos y selecciona **Snapmaker Components → Filament Feeders → BIQU PopStation mini**.

## Longitud de precarga personalizada {#custom-preload-length}

Si ninguna opción se ajusta a tu recorrido de filamento, deja **Filament Feeders** en **Default** y crea tu propio archivo en `extended/klipper/` mediante Fluidd/Mainsail (consulta [Inclusiones personalizadas de Klipper](klipper_includes.md)):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Se aceptan valores entre 600 y 2500. Reinicia Klipper después de guardar.

## Diagnóstico {#troubleshooting}

**El filamento se detiene antes de llegar al cabezal:** comprueba que **Filament Feeders** corresponda a tu hardware. Si usas un archivo personalizado, comprueba que esté en `extended/klipper/` y tenga la extensión `.cfg`.

**Klipper no se inicia y muestra un error `preload_length`:** el valor está fuera del intervalo de 600 a 2500 mm.
