---
title: "Inclusiones personalizadas de Klipper y Moonraker"
---

# Inclusiones personalizadas de Klipper y Moonraker {#klipper-and-moonraker-custom-includes}


Añade archivos de configuración personalizados de Klipper y Moonraker desde la interfaz web de Fluidd o Mainsail.

Los archivos de configuración se incluyen automáticamente desde:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Uso {#usage}

1. Abre Fluidd o Mainsail (`http://<printer-ip>`)
2. Ve a la pestaña **Configuration**
3. Ve a la carpeta **extended/klipper/** o **extended/moonraker/**
4. Crea archivos `.cfg` con tu configuración personalizada
5. Reinicia el servicio correspondiente después de hacer cambios

### Ejemplo: macro personalizada de Klipper {#example-custom-klipper-macro}

Crea `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Para ver ejemplos de configuración de cámaras, consulta [Compatibilidad con cámaras](camera_support.md#configuration).

## Notas importantes {#important-notes}

- Todos los archivos `.cfg` de `extended/klipper/` y `extended/moonraker/` se incluyen automáticamente
- Los archivos de configuración se conservan tras los reinicios
- No modifiques ni elimines los archivos de marcador `00_keep.cfg`
- Una configuración no válida impedirá que Klipper o Moonraker se inicien
- Comprueba los cambios con cuidado antes de imprimir

## Recuperación de la configuración {#configuration-recovery}

Si una configuración no válida impide que Moonraker funcione (la impresora no se conecta a WiFi), consulta [Configuración del firmware: recuperación y restablecimiento](firmware_config.md#recovery--reset) para obtener instrucciones de recuperación.

## Véase también {#see-also}

- [Ganchos de impresión de Klipper](klipper_hooks.md) - Reacciona a eventos `PRINT_START`, `PRINT_END` y `CANCEL_PRINT` desde tus inclusiones personalizadas
