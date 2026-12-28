---
title: "Traducciones de la pantalla táctil"
---

# Traducciones de la pantalla táctil {#touchscreen-translations}

Elige una traducción incluida o carga tus propios textos y mensajes de error para la pantalla táctil. La impresora utiliza sus idiomas originales de forma predeterminada.

| Opción | Idioma |
|---|---|
| `stock` | Idiomas del firmware original (predeterminado) |
| `pl-PL` | Polski (polaco) |
| `it-IT` | Italiano (italiano) |
| `pt-PT` | Português (portugués de Portugal) |

## Seleccionar un idioma {#selecting-a-language}

1. Abre [U1 Studio](firmware_config.md).
2. En Snapmaker Components, elige el idioma en **Touchscreen Language**.
   La interfaz de la pantalla táctil se reinicia.
3. En la pantalla táctil, selecciona inglés. Ahora muestra el idioma seleccionado.

También puedes establecerlo manualmente mediante [SSH](ssh_access.md), en `extended/extended2.cfg`, y reiniciar:

```ini
[components]
gui_language: pl-PL
```

## Cargar un idioma {#uploading-a-language}

1. Parte de los archivos originales en inglés de `/home/lava/resource/locales/en-GB.json`
   y `/home/lava/resource/text/exception_en-GB.json`. Selecciona **Use stock languages** antes de copiar los archivos para obtener el texto original en inglés.
2. Nombra tus archivos `<code>.json` y `exception_<code>.json` usando la misma
   etiqueta de idioma en ambos. Por ejemplo, `cs-CZ` y `sr-Latn-RS`. No se pueden sobrescribir el inglés (`en-GB`) ni las traducciones incluidas. Establece `language_name` en el archivo de pantalla táctil con el nombre que se muestra en U1 Studio.
3. Abre **Touchscreen language files** en los ajustes de U1 Studio. Elige ambos
   archivos, selecciona **Upload language files** y después **Enable** para el idioma guardado. La pantalla táctil se reinicia. Selecciona inglés en la pantalla táctil.

Usa JSON UTF-8 con claves únicas, los tipos de valor originales y el mismo número de marcadores `#` y `%` en cada cadena. Cada archivo puede ocupar hasta 256 KiB. Proporciona al menos la mitad de las entradas de texto originales en cada archivo. Las entradas ausentes usan el texto original en inglés actual. Puedes guardar hasta 32 idiomas cargados.

Selecciona otro idioma o **Use stock languages** antes de reemplazar una carga activa. Al eliminar una carga activa se vuelve primero a los idiomas originales. El ajuste **Protect Active Prints** bloquea los cambios y eliminaciones de idioma durante una impresión o pausa.

Si no puedes abrir U1 Studio, utiliza el procedimiento USB `extended-recover.txt` o `full-recover.txt` de la [guía de instalación](install.md). La recuperación restablece la selección a los idiomas originales. Los archivos cargados permanecen en disco y pueden volver a seleccionarse más adelante.

## Límites {#limits}

- El idioma seleccionado solo sustituye al inglés. Los demás idiomas originales no cambian,
  por lo que debes seleccionar inglés en la pantalla táctil para verlo.
- Solo se traduce la interfaz original de Snapmaker, no
  [HelixScreen](helixscreen.md), las interfaces web ni otras aplicaciones. Nada cambia mientras HelixScreen sea la interfaz seleccionada.
- Las [notificaciones push](notifications.md) toman los mensajes de error del mismo
  archivo inglés, por lo que también se envían en el idioma seleccionado.
- La mayoría de las cargas usan las fuentes originales Roboto. Las etiquetas `ar-SA` y `ro-RO` usan
  fuentes incluidas para árabe y rumano. El texto que utilice otros caracteres no compatibles puede mostrarse incorrectamente.

## Añadir un idioma {#adding-a-language}

Las traducciones son bienvenidas como solicitudes de extracción. El [README de la superposición](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md) explica cómo funciona la función y cómo añadir o actualizar un idioma.

## Créditos {#credits}

El mecanismo y la traducción al polaco son de xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). Las traducciones al italiano y portugués son de u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). La función de carga y las fuentes adicionales se basan en [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) del proyecto original.
