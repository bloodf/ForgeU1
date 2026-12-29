---
title: "Integración de Spoolman"
---

# Integración de Spoolman {#spoolman-integration}

Sincronización automática de metadatos de filamento y seguimiento de bobinas mediante [Spoolman](https://github.com/Donkie/Spoolman).

> ¿Es la primera vez que lo configuras? Consulta la
> [guía de configuración de etiquetas NFC y Spoolman](nfc_spoolman_setup.md).

## Funciones {#what-it-provides}

- Busca una bobina de Spoolman por ID o UID de tarjeta RFID y aplica sus
  metadatos (fabricante, material, variante y color) al canal del extrusor.
- Asocia automáticamente los UID de tarjetas RFID con bobinas, de modo que al escanear una
  tarjeta conocida se carga su filamento sin intervención manual.
- Elimina una bobina cargada desde una tarjeta cuando una lectura posterior de ese canal
  no encuentra ninguna etiqueta, para que la pantalla y la bobina activa no conserven una bobina que ya no está. Se conserva una bobina asignada con `SET_SPOOL_ID` cuando no había tarjeta en el canal, al igual que una bobina cuya etiqueta respondió pero no pudo leerse. Se controla mediante **Clear Spool When Tag Missing** (`clear_missing_card` bajo `[spoolman]` en `extended2.cfg`, activado de forma predeterminada).
- Hace seguimiento de la bobina activa en Moonraker para que Spoolman pueda actualizar el peso
  de filamento restante mientras imprimes.
- Registra el consumo en milímetros por ID de bobina en el historial de trabajos de Moonraker (`spool_usage` en `auxiliary_data`). Omite los canales sin bobina asignada. Este registro no vuelve a descontar filamento en Spoolman.

## Capturas de pantalla {#screenshots}

**Filament Manager** (`/filament/`) concilia cada canal entre los datos de etiquetas oficiales, el filamento definido por el usuario, la bobina activa de Spoolman y la etiqueta RFID sin procesar:

![Gestor de filamentos](screenshots/filament-manager.png)

## Activación {#enabling}

Actívalo en la interfaz web de [firmware-config](firmware_config.md), en **Settings > Integrations > Spoolman Integration**, e introduce la URL de Spoolman con el esquema y el puerto (por ejemplo, `http://192.168.1.100:7912`). Selecciona **Disabled** en el mismo ajuste para desactivarlo.

## Crear una bobina {#creating-a-spool}

La pestaña **Create** del cuadro de diálogo **Spoolman** crea una bobina nueva para la etiqueta detectada y la asigna. Está disponible en cualquier canal sin bobina asignada cuya etiqueta informe de un UID; en un canal que ya tenga una, asigna una bobina en su lugar. El formulario se rellena inicialmente con el fabricante, el material, el color y otros datos de la etiqueta cuando los contiene; una etiqueta vacía o de terceros parte de los valores predeterminados de la paleta y se rellena a mano, y después se vincula a la nueva bobina por su UID. El nombre y la densidad del filamento siguen el material, subtipo y color elegidos hasta que se editan. El formulario utiliza las mismas paletas que **User**, con diámetro, densidad y temperaturas en **Advanced**.

![Pestaña Create, rellenada con los datos de la etiqueta detectada](screenshots/filament-manager-spoolman-create-spool.png)

Al enviar se vuelve a comprobar la titularidad del UID: si la etiqueta ya pertenece a una bobina, se asigna esa bobina en lugar de crear un duplicado. Con [etiquetas nativas](#card-uid-storage), la etiqueta se vincula a la nueva bobina justo después de crearla; de lo contrario, se almacena en `card_uids`.

## Asignar una bobina {#assigning-a-spool}

La pestaña **Assign**, que se abre con el botón **Spoolman** de la tarjeta, enumera los UID de tarjetas almacenados de cada bobina. Primero aparece la bobina ya asignada a ese extrusor y después, en **Suggested spools**, las que tienen el mismo filamento que la etiqueta detectada: mismo fabricante, material, variante y color. Úsala para guardar la segunda etiqueta de una bobina o para vincular una etiqueta vacía a una bobina existente. Al pasar el cursor por la insignia Spoolman de la tarjeta se muestran los UID almacenados de la bobina.

![Pestaña Assign, con la bobina sugerida en primer lugar](screenshots/filament-manager-spoolman-suggested-spools.png)

## Almacenamiento de UID de tarjetas {#card-uid-storage}

SpoolLink registra la relación entre cada tarjeta RFID y su bobina en uno de dos almacenes, elegido en **Spoolman Tag Storage** en firmware-config. El ajuste aparece cuando se activa Spoolman Integration. Las etiquetas nativas son experimentales.

- **Card UIDs** (predeterminado): el campo adicional de bobina `card_uids`. Funciona con todas las
  versiones de Spoolman y todas las aplicaciones enumeradas [más abajo](#apps).
- **Spoolman native tags**: las etiquetas NFC/RFID de Spoolman, visibles en la sección
  **Tags** de la bobina. Requiere Spoolman v0.27.0 o posterior y una aplicación compatible con etiquetas nativas; las [aplicaciones no compatibles](#not-supported-apps) dejan de encontrar bobinas.

Al cambiar, se trasladan todos los vínculos existentes al nuevo almacén y se eliminan del anterior, con Moonraker detenido durante el proceso. Las tarjetas que figuran en más de una bobina o que no se pudieron trasladar permanecen donde estaban y se notifican; corrígelas en Spoolman y ejecuta **Retry Spoolman Tag Migration** en Troubleshooting, en firmware-config. Al pasar a etiquetas nativas se elimina una entrada `card_uids` de una tarjeta ya etiquetada en otra bobina, puesto que esa etiqueta es el vínculo más reciente. Filament Manager utiliza el mismo almacén.

El ajuste se guarda como `tag_store` (`card_uids` o `native`) en la sección `[spoolman]` de `extended2.cfg`. Editarlo manualmente cambia el almacén sin trasladar los vínculos.

## Caché de tarjetas {#card-cache}

SpoolLink conserva la última bobina identificada de cada tarjeta escaneada en `/oem/printer_data/config/extended/spoollink/<UID>.json`. La caché solo se utiliza cuando no se puede acceder a Spoolman al escanear una tarjeta.

Las entradas caducan para que las tarjetas que ya no se usan no permanezcan indefinidamente. Una entrada se elimina cuando no se ha escrito durante 14 días.

**La antigüedad se mide con el reloj de Spoolman, no con el de la impresora.** El reloj de la impresora puede ser incorrecto o estar sin sincronizar (NTP inaccesible, reloj sin batería), lo que eliminaría entradas demasiado pronto o las conservaría indefinidamente. Cada respuesta de Spoolman incluye su hora en la cabecera `Date`, y SpoolLink la utiliza:

- cada escaneo correcto sobrescribe la entrada de esa tarjeta y establece la hora de
  modificación del archivo (`mtime`) con la hora de Spoolman de esa respuesta. La escritura de la entrada no depende de esto; si falla el ajuste de la hora, la entrada se escribe igualmente
- la primera respuesta de Spoolman de un nuevo día (según el calendario de Spoolman, UTC) inicia una
  operación de caducidad que elimina las entradas de más de 14 días. Cuando Klippy está listo, SpoolLink solicita la hora a Spoolman (`GET /api/v1/info`) para que la primera operación no tenga que esperar a un escaneo. Después, el primer escaneo que llega a Spoolman después de medianoche inicia la siguiente operación, de modo que también se limpia una impresora que permanece encendida durante días
- una operación no espera a Spoolman ni a un escaneo, y no puede intercalarse con
  la escritura de una entrada de caché. No se elimina nada mientras no se pueda acceder a Spoolman. Si Spoolman no está disponible cuando Klippy está listo, la primera operación comienza con el primer escaneo que llega a él
- la primera operación después de una actualización solo establece el `mtime` de las entradas existentes con
  la hora de Spoolman, por lo que sus 14 días comienzan entonces. El archivo marcador `.spoolman-time` del directorio de caché registra que esto ha ocurrido. Una entrada cuyo `mtime` no se puede establecer se omite con una advertencia sin detener las demás
- sin una cabecera `Date` utilizable en las respuestas (por ejemplo, detrás de un proxy
  que la elimina), ninguna entrada caduca y la caché permanece como está

Con **Spoolman Card Cache Cleanup** activado (valor predeterminado), SpoolLink también compara la caché con Spoolman cada vez que Klipper está listo. Se reescriben las entradas cuya bobina ha cambiado. Se eliminan las entradas de tarjetas que ya no tiene ninguna bobina activa, por ejemplo, después de archivar la bobina o trasladar la etiqueta, para evitar que una tarjeta así se resuelva a una bobina antigua mientras Spoolman no está disponible. Una tarjeta presente en varias bobinas se deja como está. No se cambia nada cuando Spoolman no se puede leer o devuelve 1000 bobinas o más. El ajuste es `cache_reconcile` en la sección `[spoolman]` de `extended2.cfg`.

Una tarjeta que no se ha escaneado durante 14 días deja de estar en la caché. Si Spoolman no está disponible la próxima vez que se escanee, no se podrá identificar sin conexión.

## Datos del filamento {#filament-data}

SpoolLink aplica el fabricante, material, variante y colores del filamento de Spoolman al canal del extrusor.

### Variante {#variant}

El campo adicional de filamento `variant` establece el subtipo. Si está vacío, el subtipo es `Basic` para filamentos Snapmaker y queda vacío para los demás fabricantes. Introduce `-` o `none` para dejar también vacío el subtipo de un filamento Snapmaker.

Con **Keep Tag Subtype** activado (valor predeterminado), un `variant` vacío usa el subtipo almacenado en la etiqueta escaneada, si lo tiene. `variant`, `-` y `none` siguen teniendo prioridad. El ajuste es `keep_tag_subtype` en la sección `[spoolman]` de `extended2.cfg`.

### Colores {#colors}

La impresora almacena hasta 5 colores. Los colores adicionales de un filamento de Spoolman se omiten.

Con **Spoolman Transparency and Gradients** activado (valor predeterminado), se aplican otros dos valores:

- **Transparencia.** Spoolman almacena un color como `RRGGBB` o `RRGGBBAA`, con
  el valor alfa en los dos últimos dígitos. Se aplica como `ALPHA`. Un color de 6 dígitos es opaco (`0xFF`). La impresora tiene un valor alfa por filamento, por lo que un filamento multicolor utiliza el alfa de su primer color.
- **Dirección multicolor.** El campo `multi_color_direction` de Spoolman establece
  `MULTI_MODE`: `1` (degradado) para `coaxial`, `0` (segmento) para `longitudinal` o cuando no se establece.

Cuando está desactivado, `ALPHA` es `0xFF` y `MULTI_MODE` es `0`. El ajuste es `extended_colors` en la sección `[spoolman]` de `extended2.cfg`.

## Protección contra etiquetas duplicadas {#duplicate-tag-guard}

Un lector RFID puede captar la etiqueta de la bobina de la ranura vecina. Con **Spoolman Duplicate Tag Guard** activado (valor predeterminado), SpoolLink ignora una etiqueta que ya está en otro cabezal y registra una advertencia, para que la bobina del primero no se asigne dos veces. Después de mover una bobina, su etiqueta se identifica una vez liberado el cabezal anterior. La asignación manual de bobinas nunca se bloquea.

La protección cubre lo que asigna SpoolLink. Los datos de filamento almacenados en la propia etiqueta los aplica Klipper y no se filtran.

Desactívala para asignar una bobina a varios cabezales mediante la misma etiqueta. El ajuste es `duplicate_uid_guard` en la sección `[spoolman]` de `extended2.cfg`.

## Seleccionar una bobina en Fluidd {#selecting-a-spool-in-fluidd}

Al seleccionar una bobina en el panel Spoolman de Fluidd o Mainsail se establece la bobina activa de Moonraker. De forma predeterminada, SpoolLink la vuelve a establecer en la bobina del cabezal activo.

Con **Assign Spool Selected in Fluidd** activado (desactivado de forma predeterminada), la bobina seleccionada se asigna al cabezal activo, igual que con `SET_SPOOL_ID`: se aplican los datos del filamento y se vincula la etiqueta de ese cabezal a la bobina.

- Una bobina que ya está en un cabezal no se asigna a otro
- Al borrar la bobina activa no se libera el cabezal. Usa
  `SET_SPOOL_ID SPOOL_ID=0` o Filament Manager
- Si no se puede asignar la bobina, la bobina activa vuelve a ser la del
  cabezal y el error aparece en `moonraker.log`

El ajuste es `fluidd_assign` en la sección `[spoolman]` de `extended2.cfg`.

## Sincronización de ubicación {#location-mirroring}

Cuando **Mirror Spoolman Location** está activado (en **Settings > Integrations**, desactivado de forma predeterminada), SpoolLink mantiene sincronizada la ubicación de cada bobina en Spoolman con el cabezal donde está cargada:

- Al cargar una bobina en el extrusor `T<n>`, su ubicación en Spoolman se establece en
  `<printer> T<n>` (sustituyendo cualquier ubicación anterior, incluida una establecida manualmente), de modo que la columna de ubicación de Spoolman y cualquier aplicación de Spoolman muestran dónde está físicamente la bobina, incluso cuando OrcaSlicer está cerrado y se escanea una etiqueta directamente en la impresora.
- Al descargar una bobina se borra su ubicación, pero solo cuando la ubicación sigue
  indicando ese cabezal (`<printer> T<n>`). Las ubicaciones establecidas manualmente (como «Cajón», una estantería o la ranura de otra impresora) se conservan al descargar.
- `print_task_config.filament_spool_id` sigue siendo la fuente de referencia para
  saber qué bobina hay en cada cabezal; esto solo escribe la columna de ubicación de Spoolman. Todas las escrituras en Spoolman se intentan sin garantizar el éxito: los fallos se registran y nunca interrumpen una vinculación.
- Cuando vuelve la conexión con Spoolman, se vuelven a escribir las ubicaciones de las bobinas
  cargadas. Una bobina descargada entretanto conserva su ubicación anterior.

El nombre de impresora predeterminado es el nombre de host de la impresora. Introduce otro al activar el ajuste o déjalo vacío para volver al nombre de host. Se guarda como `printer_name` bajo `[spoolman]` en `extended2.cfg`. Como esto se ejecuta dentro de Moonraker en la impresora, cubre los escaneos RFID, `SET_SPOOL_ID` y las vinculaciones de OrcaSlicer por igual; el complemento u1control de OrcaSlicer ofrece la misma opción voluntaria ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), pero solo actúa mientras OrcaSlicer está abierto.

## Aplicaciones {#apps}

Para complementos de OrcaSlicer y hardware adicional que funcionan con ForgeU1 y Spoolman (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`), consulta [Complementos y herramientas](plugins.md).

Aplicaciones de la comunidad compatibles con SpoolLink, de modo que al escanear una etiqueta se identifica automáticamente su bobina al cargar el filamento. Las aplicaciones sin etiquetas nativas de Spoolman se enumeran aparte como [no compatibles](#not-supported-apps).

| Aplicación | Autor | Plataforma | Lectura | Compatibilidad con SpoolLink | Bobinas antiguas | Etiquetas Spoolman | Código fuente | Apoyar al autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([versiones](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest); o compilación desde el código fuente) | OpenSpool; cualquier etiqueta por UID (NTAG, Mifare Classic) | Implementación de referencia: vincula etiquetas a bobinas por UID y rellena datos desde etiquetas OpenSpool | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS (IPA de [versiones](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest): instalación lateral mediante AltStore o similar; compilar desde el código fuente requiere una cuenta Apple Developer de pago para el permiso NFC) | OpenSpool; cualquier etiqueta por UID (solo NTAG: iOS no admite Mifare Classic) | Implementación de referencia: vincula etiquetas a bobinas por UID y rellena datos desde etiquetas OpenSpool | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool; Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (decodificación y relleno de datos del fabricante; Bambu Lab y Creality requieren una clave por marca); cualquier etiqueta por UID para vincular | Vincula etiquetas a bobinas; crea y vincula bobinas, vincula varias etiquetas y etiquetas de fabricantes | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de referencia de Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta de TestFlight](https://testflight.apple.com/join/Y4BmejQk); o compilación desde el código fuente) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; cualquier otra etiqueta por UID (incluida Mifare Classic) | Vincula UID de etiquetas a bobinas, incluida la vinculación solo por UID para Mifare Classic y otras etiquetas que no puede leer de otro modo | – | ✅ (ver notas) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, ver notas) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([versiones](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool; Bambu Lab (con clave proporcionada por el usuario); etiquetas antiguas de Spool Studio (para convertir); cualquier etiqueta por UID | Vincula etiquetas a bobinas mediante UID de tarjeta NFC; escribe etiquetas OpenSpool compatibles con Paxx12 y muestra el estado de los cabezales informado por la impresora | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Vincula etiquetas a bobinas por UID al escribir y al leer, en `card_uids` y, con Spoolman 0.27.0 o posterior, como etiquetas nativas de Spoolman; escribe etiquetas OpenSpool compatibles con Paxx12; varias etiquetas por bobina; reutilizar una etiqueta para otra bobina traslada su UID | ✅ (ver notas) | ✅ según su autor (ver notas) | Código cerrado | — |

### Aplicaciones no compatibles {#not-supported-apps}

Estas aplicaciones no son compatibles con etiquetas nativas de Spoolman y solo almacenan vínculos en `card_uids`. Solo funcionan mientras [Almacenamiento de UID de tarjetas](#card-uid-storage) esté en **Card UIDs** (valor predeterminado) y dejan de encontrar bobinas al cambiarlo a **Spoolman native tags**.

| Aplicación | Autor | Plataforma | Lectura | Compatibilidad con SpoolLink | Bobinas antiguas | Etiquetas Spoolman | Código fuente | Apoyar al autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (escritorio, lector USB NFC ACR122U; [versiones](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG); Mifare Classic solo por UID | Vincula etiquetas a bobinas (hasta 2 etiquetas por bobina) | ✅ (ver notas) | **No compatible**: solo `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Alojamiento propio (Windows; [versiones](https://github.com/MKloberg/3dmrp/releases/latest)), teléfono mediante Chrome en Android | Cualquier etiqueta por UID (escaneo Web NFC para seleccionar; sin análisis del contenido) | Gestor de granja de impresión: vincula etiquetas a bobinas y permite seleccionar mediante escaneo NFC; también controla vías AFC y refleja la pantalla táctil de U1 | – (ver notas) | **No compatible**: solo `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (código fuente, sin licencia) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Notas sobre aplicaciones {#app-notes}

- **Legacy Spools** significa que la aplicación convierte una etiqueta antigua en un vínculo
  de SpoolLink para que las bobinas etiquetadas antes de SpoolLink sigan identificándose:
  - **Aplicaciones SpoolLink** (Android e iOS): una etiqueta escaneada que contiene un
    `spool_id` de OpenSpool se vincula automáticamente a esa bobina.
  - **SpoolPainter**: una etiqueta escaneada que contiene un `spool_id` de OpenSpool
    identifica su bobina y ofrece volver a vincularla.
  - **SpoolTagger**: migra toda la biblioteca de Spoolman de una sola vez al
    iniciarse.
  - **FilaSpool**: lee etiquetas OpenSpool, OpenPrintTag y OpenTag3D; una
    etiqueta escaneada con un `spool_id` que pertenece a una de sus
    bobinas vinculadas a Spoolman registra su UID en esa bobina, por lo que las etiquetas
    escritas anteriormente no necesitan volver a escribirse. Las etiquetas sin `spool_id`
    (incluidas las OpenTag3D) se leen para obtener datos de filamento, pero no se vinculan.
  - **3DMRP**: escribe la convención actual desde la v0.8.1; los vínculos anteriores
    se actualizan en el siguiente escaneo.
  - **Spool Studio**: la v3 convierte las etiquetas escritas en su antiguo
    formato de ID de bobina (anterior a SpoolLink) tras confirmación; la v2 estable sigue
    disponible para firmware anterior a SpoolLink.
- **Spoolman tags** significa que la aplicación lee y escribe etiquetas NFC/RFID nativas
  de Spoolman (Spoolman v0.27.0 o posterior), por lo que sigue funcionando cuando [Almacenamiento de UID de tarjetas](#card-uid-storage) está en **Spoolman native tags**. Salvo indicación contraria, configura la aplicación con el mismo almacén que la impresora: la impresora solo lee uno.
  - **Aplicaciones SpoolLink** (Android e iOS): desde la v0.2.0, **Settings → Tag
    Storage** permite elegir **Card UIDs** (predeterminado) o **Spoolman native tags**;
    solo se lee y escribe el almacén seleccionado.
  - **SpoolPainter**: desde la v2.5.0, **Settings → Spoolman tag storage** permite elegir
    **Card UIDs** (predeterminado) o **Spoolman native tags**; solo se lee y escribe
    el almacén seleccionado. Al cambiar se copian los vínculos al nuevo almacén y
    se conservan los anteriores.
  - **SpoolKid**: desde la v0.24, con interruptores independientes para ambos almacenes; una
    etiqueta nativa tiene prioridad al leer, y Settings puede copiar vínculos entre ellos. Desde
    la v0.37 activa el almacén que lee la impresora y copia los vínculos en él.
  - **Spool Studio**: desde la v3.1.0. Desde la v3.1.3, un ajuste por servidor permite elegir
    ambos almacenes (valor predeterminado, donde una etiqueta nativa tiene prioridad al leer), solo
    `card_uids` o solo etiquetas nativas. Settings también puede copiar vínculos `card_uids`
    a etiquetas nativas.
  - **FilaSpool**: con Spoolman v0.27.0 o posterior, escribe en ambos almacenes, por lo que
    funciona con cualquiera de los ajustes de la impresora. Esta es la afirmación de su autor;
    la aplicación es de código cerrado y no se pudo comprobar.
- **Código fuente**: salvo FilaSpool, la última versión de cada aplicación tiene
  código fuente público.
  - **SpoolKid**: código abierto bajo MIT hasta la v0.9, después se desarrolló de forma privada.
    El código vuelve a ser público desde la v0.34 (noviembre de 2026), ahora bajo AGPL-3.0.
  - **3DMRP**: el repositorio es público, pero no tiene archivo de licencia.
- La compatibilidad de 3DMRP con Android corresponde a su cliente NFC móvil basado en Chrome (API
  Web NFC); el servidor de granja de impresión solo se ejecuta en Windows.
- Las aplicaciones que escriben datos de filamento (material, color, temperaturas) en etiquetas
  se enumeran en [Formato RFID y diseño del lector](design/rfid.md#apps).

## Lectores externos {#external-readers}

Los lectores de hardware de la comunidad envían las etiquetas detectadas al mismo webhook `filament_detect/set` que usan los lectores integrados de la impresora. Para que una etiqueta identifique una bobina de Spoolman por UID, el lector debe comunicar el UID de cada etiqueta detectada, incluso si no puede leerla de otro modo, igual que [OpenRFID](design/rfid.md#enabling-openrfid) recurre a informar solo del UID cuando no puede analizar una etiqueta. Una llamada sin `info` conserva la tarjeta que ya tiene la ranura. Para vaciarla, envía `info` y `"clear": 1` vacíos; consulta [Semántica de asignación](design/filament_detect.md#set-semantics).

| Proyecto | Autor | Compatibilidad con SpoolLink | Código fuente | Apoyar al autor |
|---------|--------|--------------------|--------|---------------------|
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Parcial: solo comunica una etiqueta cuando su contenido se valida como JSON de OpenSpool; nunca comunica etiquetas ilegibles, vacías o con formato de fabricante, por lo que esas bobinas no se pueden identificar por UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Completa: comunica el UID de cada etiqueta detectada de forma predeterminada (modo «solo UID»); opcionalmente puede cambiarse a un modo de lectura completa que también envía metadatos OpenSpool, pero entonces omite las etiquetas que no son OpenSpool válido | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Los detalles de hardware y configuración de ambos lectores están en [Formato RFID y diseño del lector](design/rfid.md#readers).

## Comandos G-code {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Asigna una bobina de Spoolman a un canal de extrusor. Lee el UID de la tarjeta RFID del canal, lo vincula a la bobina (para que un escaneo posterior la identifique automáticamente) y aplica los metadatos de filamento al canal:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parámetro | Valor predeterminado | Descripción |
|-----------|---------|-------------|
| `LANE` | — | Nombre de la vía (por ejemplo, `E0`); se resuelve mediante [AFC-Lite](afc-lite.md) cuando está activado, o a partir del propio nombre en caso contrario |
| `CHANNEL` | — | Índice del canal de extrusor (`0`-`3`), utilizado en lugar de `LANE` |
| `SPOOL_ID` | `0` | ID de bobina de Spoolman; `0` borra la asignación y desvincula de Spoolman la tarjeta del canal, para que el siguiente escaneo no la vuelva a asignar |

La propia integración de Spoolman proporciona la macro, por lo que está disponible siempre que Spoolman esté activado, con o sin AFC-Lite. Se omite cuando está instalado AFC-Klipper-Add-On (`AFC_utils.py` en `extras` de Klipper), que tiene su propio `SET_SPOOL_ID`.

Como G-code, espera a que terminen los comandos que siguen ejecutándose, como una carga de filamento. El [punto de asignación](#assign-endpoint) no espera.

## Punto de asignación {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) hace lo mismo que `SET_SPOOL_ID` sin G-code, por lo que también funciona mientras un extrusor está cargando. Filament Manager lo utiliza.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parámetro | Valor predeterminado | Descripción |
|-----------|---------|-------------|
| `channel` | — | Índice del canal de extrusor (`0`-`3`) |
| `spool_id` | — | ID de bobina de Spoolman; `0` borra la asignación y desvincula la tarjeta |
| `card_uid` | `""` | UID de tarjeta RFID en hexadecimal; si está vacío, se usa la tarjeta del canal |

Responde con `channel`, `spool_id` y el `card_uid` utilizado una vez aplicada la bobina, o con un error. A diferencia de `SET_SPOOL_ID SPOOL_ID=0`, el borrado no restablece la calibración de flujo del extrusor.

La bobina debe existir: cuando Spoolman no devuelve la bobina solicitada, no se aplica nada, tampoco si la tarjeta está vinculada a otra bobina.

## Registro de pérdidas de bobinas {#spool-drop-log}

Para averiguar por qué un cabezal pierde su bobina, activa **Log Spoolman Spool Drops** (`log_spool_drops` en la sección `[spoolman]` de `extended2.cfg`, desactivado de forma predeterminada). Cada vez que el ID de bobina de un cabezal cambia a `0`, incluso tras reiniciar Klipper, se escribe una línea en `moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` es el canal (`0`-`3`) y `spool_id` la bobina que tenía. Los demás valores corresponden al momento de la pérdida.

## Diagnóstico {#troubleshooting}

### Las actualizaciones en directo de Spoolman no funcionan en Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd informa «Live updates from Spoolman aren't working» y Spoolman registra `Refused a websocket handshake from an untrusted origin`. El navegador se conecta directamente a Spoolman para estas actualizaciones y Spoolman rechaza las páginas servidas desde otra dirección.

Establece `SPOOLMAN_CORS_ORIGIN` en el entorno de Spoolman con la dirección que usas para abrir Fluidd o Mainsail, incluido `http://`, y reinicia Spoolman. Separa varias direcciones con comas:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` permite cualquier dirección, lo que permite que cualquier sitio web que visites lea y modifique tus datos de Spoolman. Úsalo solo en una red de confianza. Consulta [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Conflictos conocidos {#known-conflicts}

- **Macros antiguas de Spoolman anteriores a SpoolLink.** Si Spoolman se había
  configurado previamente a mano (por ejemplo, una inclusión de Klipper de la comunidad de tipo `spoolman_multi_tool` con `CHANGE_SPOOL` y macros relacionadas) antes de cambiar a SpoolLink, ese archivo entra en conflicto con la integración y puede impedir el inicio de Klipper con un error como:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Cambia el nombre o elimina la inclusión antigua (por ejemplo, añade el sufijo `.bak`) antes de activar Spoolman aquí. Consulta [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) para ver un caso notificado y su solución.

## Limitaciones {#limitations}

- La impresora debe poder acceder a Spoolman mediante HTTP.
- La creación y asignación RFID requieren la API v1 actual de Spoolman.
- Las comprobaciones de titularidad de UID usan el mismo límite de 1000 bobinas candidatas que SpoolLink.
- Una tarjeta escaneada que no está vinculada a una bobina solo se indica en
  `moonraker.log`, no en la consola de Klipper.

Para el formato de transmisión, los campos personalizados y el flujo de componentes, consulta las [notas de diseño](design/spoolman.md). Para el estado de vías AFC que muestra `spool_id`, consulta [AFC-Lite](afc-lite.md).
