---
title: "Implementación simulada de AFC-Lite"
---

# Implementación simulada de AFC-Lite {#afc-lite-stub-implementation}

**EXPERIMENTAL**: Esta función es experimental y puede eliminarse en cualquier momento sin previo aviso.

## Vista general {#overview}

Capa de compatibilidad ligera que simula [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) para activar los paneles AFC en Fluidd/Mainsail. Solo es una implementación simulada de informes de estado y no controla el hardware AFC real.

## Por qué existe {#why-this-exists}

Para permitir la gestión de extrusores de la U1 mediante la interfaz `Fluidd/Mainsail`.

## Funciones {#what-it-provides}

**Integración de estado:**

- Puntos de estado compatibles con AFC para la interfaz Fluidd/Mainsail
- Asigna los 4 extrusores de la U1 a vías AFC (E0-E3)
- Muestra información de filamento de `print_task_config`
- Cuadro de inicio de impresión de Fluidd con selección de vía por herramienta (Moonraker informa
  de los metadatos `filament_weights` y `filament_colors`; vuelve a analizar los metadatos de los archivos subidos antes de la actualización)

**Macros:**

- `CHANGE_TOOL` - envuelve `AUTO_FEEDING`
- `LANE_UNLOAD` - envuelve `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - envuelve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - envuelve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - envuelve `SET_PRINT_EXTRUDER_MAP`

## Limitaciones {#limitations}

**No compatible:**

- Integración con Spoolman (prevista para una versión futura)
- Seguimiento y bases de datos de filamento
- Configuración de vías de agotamiento
- Asignación de un extrusor a varias herramientas lógicas
- Hardware AFC (concentradores, búferes, dispositivos físicos)

**Limitaciones técnicas:**

- Ningún ajuste de configuración de AFC.cfg se aplica a AFC-Lite
- No se admite cambiar mediante AFC el filamento cargado por RFID (color, material, etc.) y se producirá un error
- No se admite cambiar el peso; está fijado en 1000 g
- No se admite cambiar la vía de agotamiento
- Todas las operaciones de filamento utilizan el `AUTO_FEEDING` nativo de la U1
- Solo informa del estado, sin control AFC real

## Activación y desactivación {#enablingdisabling}

> **AFC Lite y el AFC-Klipper-Add-On completo no se pueden activar al
> mismo tiempo.** Al activar el complemento completo, primero se desactiva AFC Lite;
> se rechaza activar AFC Lite mientras el complemento completo está activo:
> desactiva primero el complemento completo.

Actívalo en los ajustes de Fluidd/Mainsail, bajo **Integrations > AFC Lite via Fluidd/Mainsail**, o manualmente:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Para desactivarlo:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Ejemplos {#examples}

**Sincronización con Snapmaker Orca:**

![Sincronización de AFC con Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Reasignación de herramientas:**

![Reasignación de herramientas AFC](images/afc_tools.gif)

## Véase también {#see-also}

- [Integración de Spoolman](spoolman.md): búsqueda automática de bobinas, vinculación por UID de tarjeta y seguimiento de la bobina activa mediante el componente SpoolLink
