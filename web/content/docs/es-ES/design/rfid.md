---
title: "Formato RFID y diseño del lector"
---

# Formato RFID y diseño del lector {#rfid-format--reader-design}

La Snapmaker U1 detecta automáticamente las propiedades del filamento leyendo las etiquetas RFID de las bobinas. Las etiquetas se leen cuando se carga filamento en el alimentador y los datos se borran cuando se retira.

**Compatibilidad del firmware:**
- **Original:** Mifare Classic 1K con formato propietario de Snapmaker
- **Extendido:** Admite etiquetas personalizadas mediante OpenSpool, OpenRFID o lectores externos

Para el formato de carga útil de OpenSpool y la referencia de campos, consulta [Diseño del formato OpenSpool](openspool.md).

## Lectores {#readers}

Lo que puede identificar cada sistema de detección o lector de hardware.

| Lector | Autor | Hardware | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Apoyo |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (integrado, predeterminado) | [Snapmaker](https://github.com/Snapmaker) | Interno | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Interno | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Externo — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Externo — ESP32-C3 + PN532, instalable desde el navegador, [carcasa imprimible](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Notas:**

- **SpoolLink** significa que el lector comunica el UID de una etiqueta a la impresora incluso cuando
  no puede analizar su contenido (formato desconocido, cifrado o vacío), de modo que la bobina aún puede identificarse mediante la vinculación por UID de [SpoolLink](../spoolman.md#apps).
- Bambu y Creality requieren proporcionar claves de cifrado (consulta
  [Configuración de bobinas Bambu / Creality](#enabling-openrfid) más abajo).
- Los lectores externos se sitúan fuera de la impresora, por ejemplo en una caja seca, y
  envían etiquetas a la U1 por la red. Para usar uno, establece el sistema de detección RFID en **External**. Licencias: wasikuss MIT, baze CC BY-NC 4.0.

## Aplicaciones {#apps}

Aplicaciones de la comunidad que crean y escriben etiquetas de filamento. La forma más rápida de escribir una etiqueta es PrintTag-Web: ábrelo en Chrome en Android, introduce los datos del filamento y acerca una etiqueta NTAG215/216 al teléfono. También funciona cualquier aplicación que escriba NDEF con JSON (tipo MIME `application/json`).

| Aplicación | Autor | Plataforma | Lee | Escribe | Etiquetas de fabricantes | Código fuente | Apoyo |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, incluidos todos los campos extendidos de U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (código fuente) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de referencia de Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta de TestFlight](https://testflight.apple.com/join/Y4BmejQk); compilación desde el código fuente) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; solo UID para Mifare Classic y etiquetas no reconocidas | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [Aplicación OpenSpool](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (campos básicos) | OpenSpool (campos básicos) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (código fuente) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (código fuente) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, cualquier NDEF | OpenPrintTag, OpenTag3D, OpenSpool, cualquier NDEF | – | Código cerrado | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (escritorio, se recomienda lector USB NFC ACR122U) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Código cerrado | — |
| [Aplicación iOS SpoolSense](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Código cerrado | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Código cerrado | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (incluidos `spool_id` y `subtype`) | – | Código cerrado | — |

**Notas:**

- Las etiquetas personalizadas solo se pueden leer en la U1 con ForgeU1 (o el firmware extendido original).
- PrintTag-Web requiere Chrome en Android (API Web NFC); no puede leer ni
  escribir etiquetas en iOS, Chrome de escritorio u otros navegadores.
- Usa **NFC Tools** para inspeccionar el tipo y los registros NDEF de una etiqueta existente.
- Las aplicaciones que también vinculan etiquetas a bobinas de Spoolman se enumeran en
  [Integración de Spoolman](../spoolman.md#apps).

## Activar OpenRFID {#enabling-openrfid}

El sistema de detección OpenRFID es una alternativa a la detección de etiquetas de filamento integrada de Snapmaker, basada en el proyecto [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Añade compatibilidad con bobinas etiquetadas de varios fabricantes.

Para activarlo, abre la interfaz web de [firmware-config](../firmware_config.md), ve a **Snapmaker Components > Filament Detection** y selecciona **OpenRFID** u **OpenRFID (force generic vendor)**.

- **OpenRFID**: el filamento se identifica por marca y tipo. Las bobinas que Snapmaker Orca no reconoce se ocultan en Snapmaker Orca.
- **OpenRFID (force generic vendor)**: igual que OpenRFID, pero las bobinas se etiquetan como Generic para que siempre aparezcan en Snapmaker Orca.
- **External**: desactiva completamente los lectores integrados; resulta útil para [lectores externos](#readers).

| Sistema | Activado de forma predeterminada | Observaciones |
|--------|-------------------|---------|
| Bambu | No | Requiere configuración adicional (ver más abajo) |
| Creality | No | Requiere configuración adicional (ver más abajo) |
| Anycubic | Sí | - |
| Snapmaker | Sí | - |
| Elegoo | No | Las bobinas Elegoo con RFID se leen de forma poco fiable |
| [OpenSpool](https://openspool.io/) | Sí | - |
| [OpenTag3D](https://opentag3d.info/) | Sí | - |
| TigerTag | Sí | Implementación completamente sin conexión |
| Qidi | Sí | - |
| [SpoolEase](https://spoolease.io/) | No | Etiquetas NTAG NDEF; activa el procesador para usarlas |

**Configuración de bobinas Bambu / Creality**

Las bobinas etiquetadas de Bambu y Creality requieren claves de autenticación. Añádelas al archivo de configuración de usuario de OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Para bobinas **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Las bobinas «Support» de Bambu se cargan con el material base indicado en la etiqueta (`PETG`, `ABS`, `PA` o `PLA`) y el subtipo `Support`. Sin nombre, es `PLA`.

Para bobinas **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Después de editar, reinicia la impresora.

**Activar sistemas de etiquetas desactivados de forma predeterminada**

Algunos formatos de etiquetas están desactivados de forma predeterminada, por ejemplo porque no se leen de forma fiable. Actívalos en `/oem/printer_data/config/extended/openrfid_user.cfg` eliminando el prefijo `#` del procesador de etiquetas:

```
# [elegoo_tag_processor]
```

También se admiten etiquetas [SpoolEase](https://spoolease.io/) (NTAG NDEF), pero no están activadas de forma predeterminada. Añade el procesador al mismo archivo para usarlas:

```ini
[spoolease_tag_processor]
```

## Asignación de soportes RFID {#rfid-holder-mapping}

En **Filament Detection**, los cuatro cuadros muestran los soportes físicos de bobina vistos desde el frente (lado de la pantalla táctil) y sus cabezales asignados. Selecciona dos soportes para previsualizar las nuevas asignaciones y después elige **Apply swap**. Cada cabezal está asignado exactamente a un soporte. Los controles permanecen desactivados hasta que la página vuelva a leer la asignación. Si el registro indica que el ajuste se guardó pero un servicio no pudo reiniciarse, actualiza la página y reinicia la impresora antes de imprimir. Repetir el intercambio lo desharía.

La asignación se guarda en `extended2.cfg` y es independiente del proveedor de detección seleccionado y del modo multiACE.

- **Snapmaker:** una solicitud de un cabezal lee su soporte físico asignado y
  el resultado se almacena bajo ese cabezal.
- **OpenRFID:** los ajustes generados de ranuras de lector dirigen la antena física
  seleccionada al cabezal asignado. Se cargan después de `openrfid_user.cfg`, por lo que la asignación de Firmware Config prevalece sobre las secciones personalizadas de `slot_0_reader` a `slot_3_reader` de ese archivo. Las demás opciones de OpenRFID, como las claves del procesador de etiquetas, no se ven afectadas.
- **External:** la opción **External Reader Channels** solo aparece cuando se selecciona
  la detección externa. Los lectores externos normalmente envían el cabezal de destino en el campo `channel` de la API, por lo que el valor predeterminado conserva ese comportamiento. Selecciona **Physical holder (apply mapping)** solo si el lector externo envía el índice del soporte.

Cambiar una asignación la guarda y reinicia Klipper; OpenRFID también se reinicia si está activo. Aplica los cambios solo cuando no haya una impresión en curso.

## Potencia del lector RFID {#rfid-reader-power}

Para elegir el ajuste, consulta las [indicaciones](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Las ranuras 3 y 4 comparten un chip lector, al igual que las ranuras 1 y 2. Solo cambia la selección de bobina, por lo que, con la ranura 3 seleccionada, la bobina de la ranura 4 aún puede activar su etiqueta, que entonces colisiona con la etiqueta correcta o responde en su lugar. En [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792), una bobina etiquetada en la ranura 4 afectó a la ranura 3 con etiquetas NTAG, Mifare Classic (Bambu Lab) y Snapmaker. No se observó lo contrario con la etiqueta en el lado del buje de la bobina, pero con una bobina Snapmaker en la ranura 3, reducir solo la ranura 3 hizo que la ranura 4 dejara de leer, por lo que ambas se reducen juntas. Solo se notificaron las ranuras 3 y 4.

`reduced` establece la opción original `rf_power` de las ranuras 3 y 4 en `low` (aproximadamente una cuarta parte de la potencia máxima: CWGsP 0x10, CWGsN 0x4, los valores comunicados como funcionales en hardware); `stock` no cambia nada. Se aplica a la detección Snapmaker y OpenRFID y se guarda en `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Los valores ausentes o no válidos equivalen a `stock` (se registra una advertencia). Cada vez que se inicia Klipper, `extended/klipper/rfid_slot34_reduced.cfg` se enlaza a la configuración guardada de potencia reducida (solo detección Snapmaker) o se elimina. Cuando se reduce la potencia, OpenRFID aplica los ajustes de potencia a los cabezales asignados a los soportes físicos 3 y 4, incluso tras un intercambio entre lados. Carga estos ajustes antes de `openrfid_user.cfg` para que los valores de potencia personalizados sigan teniendo prioridad.

Desde el firmware 2.2.0, `[fm175xx_reader]` de Klipper tiene opciones `rf_power` por canal (`max`, `high`, `medium`, `low`). `reduced` establece `soc_ch_2_rf_power` (ranura 3) y `soc_ch_1_rf_power` (ranura 4) en `low`. Las configuraciones originales establecen todos los canales en `max`, salvo `printer_v2.cfg`, que establece la ranura 3 en `medium`. Por tanto, en esas placas `stock` significa `medium` para la ranura 3 con detección Snapmaker. El lector OpenRFID no lee estas opciones y usa la potencia máxima para `stock`.

Avanzado: para la detección Snapmaker, un archivo propio en `extended/klipper/` cuyo nombre se ordene después de `rfid_slot34_reduced.cfg` puede sustituir valores individuales, por ejemplo `soc_ch_2_rf_power: medium` bajo `[fm175xx_reader]`. Para OpenRFID, establece `cw_gsp` / `cw_gsn` en `[gpio_enabled_rfid_reader slot_N_reader]` dentro de `openrfid_user.cfg`.

## Comandos manuales {#manual-commands}

- Leer etiqueta: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Borrar datos de etiqueta: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Comprobar etiqueta actual: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Identificar o escribir una etiqueta: consulta [Escribir etiquetas](#writing-tags)

## Vaciar una bobina sin etiqueta {#clearing-a-spool-without-a-tag}

Cuando se carga filamento y no se encuentra ninguna etiqueta, la ranura conserva la bobina que tenía de una etiqueta anterior o de Spoolman. Establece **Clear Spool Without Tag** en **Enabled** bajo **Snapmaker Components > Filament Detection** para vaciar la ranura en su lugar. El ajuste es `rfid_clear_stale` bajo `[components]` en `extended2.cfg` y está desactivado de forma predeterminada.

- Se aplica a la detección Snapmaker cuando se carga filamento y en cada inicio de Klipper.
  Por tanto, una bobina sin etiqueta asignada mediante Spoolman se elimina en cada inicio de Klipper
- Una etiqueta que responde pero no se puede leer no vacía la ranura
- Se conserva el filamento definido por el usuario

## Escribir etiquetas {#writing-tags}

Los comandos siguientes están desactivados de forma predeterminada. Establece **RFID Tag Writer** en **Enabled** en [firmware-config](../firmware_config.md), bajo **Snapmaker Components > Filament Detection**; Klipper se reinicia. El ajuste es `rfid_tag_writer` bajo `[components]` en `extended2.cfg`.

Con la detección Snapmaker, la impresora escribe etiquetas OpenSpool en NTAG215 y NTAG216 mediante su propio lector. No está disponible con detección OpenRFID o External, donde el lector de Klipper está desactivado; entonces los comandos responden `built-in RFID reader is disabled`. `CHANNEL` va de `0` a `3`, el mismo canal que `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` informa del `UID` de la etiqueta, su tipo, su
  contenido (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` o `other data`) y si se puede escribir. El lector lo detiene después de 60 s. Si no hay etiqueta en el canal, responde `channel <n>: no tag`. La ausencia de etiqueta, una lectura fallida y el límite de tiempo se comunican en la consola, no como errores de comando, porque un error de comando provoca una excepción de máquina en la pantalla de la U1. Solo un comando rechazado, como por un lector ocupado o una impresión en curso, es un error de comando
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` escribe
  un registro OpenSpool. Opcionales: `BRAND` (predeterminado `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (de 0 a 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (hasta 4, `RRGGBB` separados por comas), `OVERWRITE=1`. `UID` y los colores solo aceptan dígitos hexadecimales; los colores admiten un `#` opcional y `UID` admite separadores `:` opcionales. El comando retorna cuando se superan las comprobaciones de la etiqueta y comienzan las escrituras de páginas, con `writing tag <UID> (<n> pages)`, o con el rechazo. Su único resultado se imprime en la consola cuando termina. Si las comprobaciones tardan más de 30 s, retorna con `checking tag <UID>` y el resultado aparece después de la misma forma. El lector detiene una escritura en su siguiente paso tras 120 s y esta falla; una escritura cuya última página ya se ha escrito termina como escrita. Una inspección o escritura detenida por su límite de tiempo termina con `state` `failed`
- `FILAMENT_TAG_CANCEL` detiene una escritura en curso antes de su siguiente página. Una inspección
  no se puede cancelar: ocupa la cola de G-code hasta terminar

Se rechaza un comando nuevo hasta que el lector haya terminado el trabajo anterior, incluso después de un tiempo de espera agotado.

El progreso está en el objeto de impresora `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` y `message`.

La etiqueta escrita no se carga en la ranura de filamento. Ejecuta `FILAMENT_DT_UPDATE CHANNEL=<n>` para leerla como una etiqueta normal.

Reglas:

- Los comandos se rechazan salvo que `print_stats` indique `standby`, `complete`,
  `cancelled` o `error`. El estado, el límite de tiempo y `FILAMENT_TAG_CANCEL` se comprueban al ejecutar el comando, antes de cada selección de etiqueta y cada lectura de la inspección, y justo antes de cada escritura de página. Es una medida de mejor esfuerzo, sin bloqueo de inicio de impresión: una impresión que comienza durante la escritura de una página se detecta antes de la siguiente, por lo que una escritura de página, incluida la última escritura de la página 4, puede solaparse con el inicio de una impresión
- `UID` debe ser el comunicado por `FILAMENT_TAG_PEEK`. Solo una activación que termina
  por el temporizador del chip lector sin respuesta ni error cuenta como ausencia de etiqueta. Una colisión, incluso si se señala junto con el temporizador, una activación que termina por el límite de tiempo del propio host, un tiempo agotado después de que una etiqueta respondiera a la activación o cualquier otro error terminan el trabajo sin reintento
- Una escritura de página o su lectura de comprobación se reintenta tras un NAK, ausencia de respuesta o
  datos de lectura incorrectos. Una colisión o cualquier otro error en ese punto termina el trabajo sin reintento, con la etiqueta en el estado descrito más abajo
- Los canales `0` y `1` comparten un chip lector, al igual que `2` y `3`. El otro
  canal del par no debe responder o debe dar el `UID` de otra etiqueta; se rechaza la misma etiqueta, una colisión o un error en ese canal
- Solo se escriben NTAG215 y NTAG216: `GET_VERSION` debe ser
  `0004040201001103` o `0004040201001303`, y el contenedor de capacidades `E1 10 3E 00` o `E1 10 6D 00`. Se rechazan NTAG213, otras etiquetas similares a NTAG, MIFARE Classic, etiquetas con bits de bloqueo establecidos, protección por contraseña que comienza dentro del área de datos del contenedor de capacidades (antes de la página 128 en NTAG215, antes de la página 222 en NTAG216), espejo de UID o contador activado, páginas de configuración ilegibles o un `UID` que comienza por `E1`
- Cuando se reintenta una escritura, se vuelve a seleccionar la etiqueta, se comprueba de nuevo el otro canal
  y `GET_VERSION`, las páginas 0 a 3, el bloqueo y las páginas de configuración deben coincidir con la primera inspección. El área de datos debe contener los datos inspeccionados con las páginas escritas hasta ese momento, y la página reintentada sus datos antiguos o nuevos; cualquier otra cosa indica otra etiqueta
- Solo se escriben las páginas 4 a 127, lo que limita el registro a 496 bytes en ambos
  tipos. Las páginas 0 a 3, los bytes de bloqueo y las páginas de configuración y contraseña nunca se escriben
- Se rechaza una etiqueta que ya contiene datos sin `OVERWRITE=1`. Vacía significa
  que los TLV hasta el terminador son solo TLV NULL, TLV de control de bloqueo y memoria con longitud de 3 en un byte, y TLV de mensaje NDEF vacíos, y que la etiqueta no se analiza como OpenSpool. La inspección lee toda el área de datos indicada en el contenedor de capacidades, 496 bytes en NTAG215 y 872 en NTAG216, aunque solo se escriben las páginas 4 a 127
- Antes de la primera escritura, el nuevo registro se analiza junto con las
  páginas 0 a 3 de la etiqueta y los datos posteriores. Primero se vacía la página 4, luego se escriben las páginas desde la 5 y después la página 4. Para cada escritura de página de ese plan, se analiza cada mezcla de bytes antiguos y nuevos de la página como lo haría un escaneo normal (páginas 0 a 134), y debe dar el contenido antiguo, nada o el nuevo registro. La página 4 se vacía con `03 00 FE 00`, o `FE 00 00 00`, o `FE FE FE FE`, o se deja como está hasta el final, eligiendo la primera opción que pase la comprobación. Si el nuevo registro no se analiza o ninguna opción de vaciado pasa, el trabajo se detiene sin modificar la etiqueta
- Cada página se vuelve a leer después de escribirse, y al final se vuelve a leer y analizar
  todo el registro. Una escritura que se detiene a mitad, incluso con una página escrita a medias, deja una etiqueta que se lee como antes, como vacía o como el nuevo registro. `filament_protocol_ndef` lee el contenedor de capacidades en la página 3 de una imagen completa de etiqueta, por lo que se omiten los bytes `UID` que se parecen a uno. Se detiene ante un tipo TLV reservado o un TLV de control de bloqueo o memoria cuya longitud no sea 3, y rechaza un mensaje NDEF que sobrepase el área de datos indicada en el contenedor de capacidades. Un mensaje NDEF dentro de esa área pero más allá de los datos leídos, más de 520 bytes en un NTAG216 en un escaneo normal, proporciona sus registros completos
- Una trama WRITE espera 25 ms la respuesta de la etiqueta, más de los 10 ms que puede tardar
  una escritura en la EEPROM de NTAG
- El acceso a la etiqueta se ejecuta en el hilo del lector entre lecturas normales. No
  cambia la ranura de filamento ni `CARD_EVENT_TIME`

## Diagnóstico {#troubleshooting}

**Etiqueta no detectada:**
- Comprueba que la etiqueta sea NTAG213/215/216 o Mifare Classic 1K: las etiquetas ISO15693
  (OpenPrintTag) no son compatibles con el hardware de la U1
- Coloca la etiqueta a 1-3 cm de la antena del lector
- Asegúrate de colocar la etiqueta en el lado próximo a la carcasa de la U1, que depende del lado de la impresora por el que cargues la bobina
- Si hay una etiqueta del fabricante, por ejemplo en filamentos Bambu Lab, normalmente interferirá con la lectura de una etiqueta proporcionada por el usuario (puedes cubrir la etiqueta del fabricante con cinta de aluminio)
- Lee la etiqueta manualmente: `FILAMENT_DT_UPDATE CHANNEL=<n>` y después `FILAMENT_DT_QUERY CHANNEL=<n>`
- Para problemas de OpenRFID, abre **Logs** en Fluidd y descarga `openrfid.log`

**No se leen las etiquetas NTAG:**
- La compatibilidad con NTAG213/215/216 requiere ForgeU1; el firmware original solo
  admite Mifare Classic 1K con el formato propietario de Snapmaker
- Una NTAG213 tiene un área de datos de 144 bytes. Si no contiene ningún registro que la impresora
  pueda leer, la etiqueta sigue comunicando su `CARD_UID`
