---
title: "Guía de configuración de etiquetas NFC y Spoolman"
---

# Guía de configuración de etiquetas NFC y Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>por [ni4223](https://github.com/ni4223)</sub>

Coloca una etiqueta NFC en una bobina y la impresora la reconocerá en cuanto la cargues, rellenando la marca, el material y el color, mientras [Spoolman](https://github.com/Donkie/Spoolman) descuenta el filamento restante.

**¿Solo quieres que la impresora reconozca tus bobinas?** No necesitas Spoolman. Sigue la sección 1 y después, en la sección 3, establece Filament Detection en OpenRFID y deja Spoolman Integration desactivado. Luego pasa directamente a la [sección 5](#5-writing-tags-without-spoolman).

## Contenido {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Activar Spoolman y la detección de filamento](#3-enable-spoolman-and-filament-detection)
- [4. Escribir etiquetas con la aplicación](#4-writing-tags-with-the-app)
- [5. Escribir etiquetas sin Spoolman](#5-writing-tags-without-spoolman)
- [6. Gestor de filamentos](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Descarga el firmware desde la [página de versiones de ForgeU1](https://github.com/bloodf/ForgeU1/releases). Abre **Assets** y descarga el archivo terminado en `_upgrade.bin`, de unos 260 MB. Ignora los archivos de código fuente.

Para la integración de OrcaSlicer con perfiles RFID y Spoolman, consulta [Complementos y herramientas](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Para esta guía necesitas ForgeU1 (o la versión original v1.6.0 o posterior).***

![Archivos de una versión en GitHub](screenshots/github-releases.png)

### Instalar el firmware {#installing-the-firmware}

Se explica en la [guía de instalación](install.md).

Mientras estás junto a la impresora, activa el modo avanzado. Está desactivado de forma predeterminada y lo necesitarás después para la página de ajustes. En la pantalla táctil, ve a **Settings** y abre **Maintenance**:

![Settings, con Maintenance resaltado](screenshots/advanced-mode-1-maintenance.png)

Después abre **Advanced Mode**, actívalo y reinicia la impresora:

![Maintenance, con Advanced Mode resaltado](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Omite esta sección si solo quieres que la impresora reconozca tus bobinas; consulta la nota al principio.

Spoolman es una base de datos de tu filamento. No forma parte del firmware: debes ejecutarlo por tu cuenta. Yo lo ejecuto en una Raspberry Pi, pero sirve cualquier equipo: un NAS, un portátil antiguo, un mini PC o tu ordenador de sobremesa. El único requisito real es que esté encendido mientras imprimes; de lo contrario, la impresora no tendrá dónde consultar los datos.

Configúralo ahora, antes de continuar, siguiendo la [guía de instalación de Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). Al terminar tendrás una página web en `http://<server-ip>:7912`. Cuando llegues a ese punto, vuelve aquí.

La impresora se comunica con él por tu red, por lo que debe ser accesible desde la impresora, no solo desde tu portátil. Asigna también una IP fija a ese equipo o una reserva en el router, porque si cambia la dirección, la impresora dejará de encontrar las bobinas sin avisar.

## 3. Activar Spoolman y la detección de filamento {#3-enable-spoolman-and-filament-detection}

Abre `http://<printer-ip>/firmware-config/` en un navegador. La IP de la impresora aparece en los ajustes de red de la pantalla táctil y tiene un aspecto similar a `192.168.1.50`. Si la página no carga, el modo avanzado aún no está activado; vuelve a la sección 1.

![Buscar la dirección IP de la impresora](screenshots/printer-ip.png)

En Firmware-config, ve a **Settings** > **Integrations**.

![Ajustes de Firmware Config](screenshots/snapmaker-components.png)

**Filament Detection.** Selecciona **OpenRFID**. Lee muchos más formatos de etiquetas que el lector original, incluidas las etiquetas de fábrica de Bambu, Elegoo, Creality y otras marcas. Encontrarás más información en [Formato RFID y diseño del lector](design/rfid.md).

**AFC Lite via Fluidd/Mainsail.** Selecciona **Enabled**. Esto proporciona las cuatro vías en Fluidd o Mainsail y muestra qué bobina está cargada en cada una. Consulta [AFC-Lite](afc-lite.md).

**Spoolman Integration.** Selecciona **Enabled** e introduce la dirección de Spoolman de la sección 2, con `http://` y el puerto:

```
http://192.168.1.100:7912
```

La impresora comprueba que puede acceder a Spoolman antes de guardar, así que si aparece un error, la dirección es incorrecta o Spoolman no está en ejecución. Cuando se complete, Klipper y Moonraker se reinician y vuelven a estar disponibles en unos segundos. No hace falta reiniciar la impresora.

## 4. Escribir etiquetas con la aplicación {#4-writing-tags-with-the-app}

Compra etiquetas **NTAG215** o **NTAG216**.

***La bobina SnapSpeed incluida con la U1 ya tiene una etiqueta Snapmaker, por lo que puedes comprobar el proceso de lectura y asignación antes de que lleguen las tuyas.***

Los pasos siguientes utilizan mi aplicación [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Otras aplicaciones de la comunidad hacen algo parecido y se enumeran en la [página de aplicaciones de la comunidad](spoolman.md#apps).

### Configurar Spoolman en la aplicación {#point-the-app-at-spoolman}

Abre **Settings**, pega la dirección de Spoolman y pulsa **Save**.

### Etiquetar una bobina nueva {#tag-a-new-spool}

1. Introduce la **marca**, el **material** y el **color**.
2. Acerca una etiqueta vacía al teléfono.

La bobina se crea en Spoolman y la etiqueta se escribe en una sola operación.

### Etiquetar una bobina que ya está en Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. Abre el selector de bobinas y escribe en el cuadro de búsqueda. Puedes buscar por material, marca
   o color.
2. Selecciona la bobina y acerca la etiqueta al teléfono.

| Ajustes | Bobina nueva | Búsqueda |
|---|---|---|
| ![Ajustes de SpoolPainter, URL de Spoolman](screenshots/spoolpainter-settings.png) | ![Pantalla principal de SpoolPainter](screenshots/spoolpainter-main.png) | ![Búsqueda en el selector de bobinas](screenshots/spoolpainter-search.png) |

### Colocar una etiqueta en cada lado {#put-a-tag-on-each-side}

El lector está dentro de la carcasa de la impresora, por lo que solo lee una etiqueta si está orientada hacia él. Después de escribir la primera, la aplicación ofrece vincular otra.

*Las etiquetas se pueden reutilizar; no hace falta desvincularlas primero. Si la etiqueta ya pertenece a otra bobina, la aplicación pregunta al escribirla y la transfiere.*

### Etiquetas de fabricantes {#vendor-tags}

Las etiquetas de Bambu, Snapmaker, QIDI, Anycubic, Elegoo y Creality se leen y rellenan el formulario automáticamente. Se vinculan mediante UID; no se escribe nada en el chip.

Bambu y Creality requieren una configuración inicial por marca en **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. Escribir etiquetas sin Spoolman {#5-writing-tags-without-spoolman}

No necesitas Spoolman para que se reconozcan las bobinas. Deja vacía la dirección de Spoolman en **Settings** y desaparecerán los selectores de bobina y filamento, dejando solo los campos de filamento.

Rellénalos, pulsa **Write to NFC** y acerca una etiqueta al teléfono. La impresora lee los datos del filamento directamente de la etiqueta. Lo que pierdes es Spoolman: el inventario y el seguimiento del peso restante.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. Gestor de filamentos {#6-filament-manager}

Abre `http://<printer-ip>/filament/` para ver lo que la impresora considera cargado. Aparece una tarjeta por extrusor con la marca, el material y el color detectados, y una insignia que indica su origen: la etiqueta, Spoolman o datos introducidos manualmente.

![Gestor de filamentos](screenshots/filament-manager.png)

**Read spool tags** vuelve a leer los cuatro canales, lo que resulta útil después de cambiar una bobina para comprobar que la etiqueta funciona. Si Spoolman está conectado, cada tarjeta también incluye un botón **⊕ Spool** para seleccionar una manualmente.
