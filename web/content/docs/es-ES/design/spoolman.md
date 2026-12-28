---
title: "Diseño de integración de Spoolman"
---

# Diseño de integración de Spoolman {#spoolman-integration-design}

# Campos personalizados de Spoolman {#spoolman-custom-fields}

| Entidad | Clave | Propósito |
|--------|-----|---------|
| `spool` | `card_uids` | UID NFC hexadecimales en mayúsculas asociados a la bobina, separados por comas |
| `filament` | `variant` | Subtipo / variante de filamento (por ejemplo, "Silk", "Matte") |

Ambos campos usan la convención de cadenas doblemente serializadas de Spoolman: el valor interno se codifica en JSON antes de guardarlo, por lo que un único UID `"AABBCCDD"` se guarda como `"\"AABBCCDD\""`. `spoollink` los decodifica al leer y los vuelve a codificar al escribir.

## Campo personalizado `card_uids` {#card_uids-custom-field}

Los UID de etiquetas NFC se guardan en un campo personalizado de Spoolman llamado `card_uids` en la entidad de bobina.

### Definición del campo (creada en la primera prueba de conexión) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### Formato de transmisión {#wire-format}

El valor `extra.card_uids` es una **cadena codificada en JSON**: el cliente encierra el propio valor de cadena entre comillas JSON antes de enviarlo, de modo que llega como una cadena JSON que contiene otra cadena JSON:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Una vez decodificada, la cadena interna es una lista de UID hexadecimales en mayúsculas separados por comas:

```
AABBCCDD,11223344
```

### Regla de codificación {#encoding-rule}

Antes de escribir, la cadena de UID separados por comas debe codificarse en JSON:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Regla de decodificación {#decoding-rule}

Al leer, elimine las comillas JSON exteriores si existen; gestione tanto la forma codificada como la forma sin procesar:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### Cuerpo PATCH para `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## Formato de UID {#uid-format}

Los UID de etiquetas NFC se formatean como **hexadecimal en mayúsculas sin separadores**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Lógica de sincronización ("Añadir a la actual, eliminar de las demás") {#sync-logic-add-to-current-remove-from-others}

Cuando se escanea o asigna una etiqueta NFC a una bobina:

1. **Obtenga** la bobina de destino mediante `GET api/v1/spool/{id}`.
2. **Añada** el UID de la etiqueta a `extra.card_uids` si aún no está presente.
3. **Escriba** la lista de UID actualizada mediante `PATCH api/v1/spool/{id}`.
4. **Busque** otras bobinas activas que contengan el mismo UID. Obtenga las bobinas en
   páginas de 1000 mediante `limit` y `offset`, y luego filtre por `card_uids`. Una página corta termina la búsqueda. Un ID de bobina repetido invalida el resultado.
5. **Elimine** el UID de `card_uids` de cada una de las demás bobinas y vuelva a escribir mediante `PATCH`.

La reconciliación de caché usa la misma instantánea paginada y deja intacta la caché si falla una página. Filament Manager también pagina las bobinas activas y muestra cada ID de bobina una vez. La herramienta de migración incluye bobinas archivadas.

---

## Campo personalizado `variant` (filamento) {#variant-custom-field-filament}

La variante de filamento (por ejemplo, "Silk", "Matte") se guarda en un campo personalizado de Spoolman llamado `variant` en la entidad de filamento.

### Definición del campo (creada en la primera prueba de conexión) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

El valor sigue la misma convención de cadenas codificadas en JSON que `card_uids`:

```
extra.variant = "\"Silk\""
```

### Cuerpo de creación de filamento con variante {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Etiquetas nativas de Spoolman {#spoolman-native-tags}

Spoolman v0.27.0 añadió etiquetas NFC/RFID identificadas por el UID de hardware ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Una etiqueta pertenece exactamente a una bobina o filamento, y su UID se normaliza a hexadecimal en mayúsculas sin separadores, la misma forma que usa `card_uids`.

| Operación | Solicitud |
|-----------|---------|
| Buscar | `GET api/v1/spool?tag={uid}` |
| Vincular | `POST api/v1/spool/{id}/tag` con `{"uid": "{uid}"}`; `409` con `spool_id` si otra bobina la tiene |
| Desvincular | `DELETE api/v1/spool/{id}/tag/{uid}` |

Las respuestas de bobina incluyen las etiquetas vinculadas como `tags: [{"uid": ...}]`.

## Elegir el almacén {#choosing-the-store}

SpoolLink y Filament Manager usan exactamente un almacén, establecido mediante `tag_store` en la sección `[spoolman]` de `extended2.cfg` y generado en la sección `[spoollink]` de Moonraker:

- `card_uids` (predeterminado) - el campo personalizado `card_uids`, en todas las versiones de Spoolman.
- `native` (experimental) - etiquetas nativas. SpoolLink comprueba `GET api/v1/info` al arrancar y antes de cada
  resolución de tarjeta hasta que informe `0.27.0` o posterior; en un servidor más antiguo, las resoluciones de tarjetas fallan con un error en lugar de usar una alternativa.

## Cambio y migración {#switching-and-migration}

El ajuste **Almacenamiento de etiquetas Spoolman** en firmware-config cambia el almacén. Detiene Moonraker, ejecuta `spoollink_migrate.py --host {url} {store}`, establece `tag_store` solo si la migración tuvo éxito y vuelve a iniciar Moonraker. El script enumera todas las bobinas (`limit=1000&offset=...&allow_archived=true`, paginado en todas las páginas) y mueve cada vínculo al almacén seleccionado.

A `native`, para cada entrada `card_uids`:

- la vincula como etiqueta nativa y después la elimina de `card_uids`;
- la elimina de `card_uids` sin vincularla si otra bobina ya tiene la etiqueta
  (`409`), ya que la etiqueta es el vínculo más reciente;
- la deja en `card_uids` e informa de ella cuando el mismo UID está en varias bobinas o
  falla la vinculación.

A `card_uids`, para cada etiqueta de bobina: la añade a `card_uids` (creando el campo si falta), elimina el UID de `card_uids` de cualquier otra bobina y después desvincula la etiqueta. En un Spoolman anterior a `0.27.0` no hay etiquetas y no se mueve nada.

La acción **Reintentar migración de etiquetas Spoolman** (Solución de problemas de firmware-config) vuelve a ejecutar el script para el almacén actual y reintenta lo que quedó pendiente.

# Flujo del componente `spoollink` {#spoollink-component-flow}

`spoollink` es un componente de Moonraker (`moonraker/components/spoollink.py`), cargado cuando hay una sección `[spoollink]` en la configuración de Moonraker. Se ejecuta en el bucle de eventos de Moonraker y usa directamente los componentes integrados `http_client`, `klippy_apis` y `spoolman`, por lo que no mantiene su propia conexión WebSocket.

1. Al construirse, `spoollink` llama a `server.register_remote_method("spoollink_resolve_spool", ...)`;
   Moonraker vuelve a registrarlo con Klipper en cada `ready` de Klippy, por lo que la asociación sobrevive a los reinicios de Klipper.
2. Al arrancar (`component_init`), `spoollink` llama a `GET api/v1/field/spool` y
   `GET api/v1/field/filament` para verificar que existen los campos personalizados `card_uids` y `variant`, creándolos mediante `POST api/v1/field/{entity}/{key}` si faltan (`card_uids` solo cuando es el [almacén de UID de tarjeta](#choosing-the-store)). Con `tag_store: native` primero comprueba `GET api/v1/info` para la compatibilidad con etiquetas nativas.
3. Klipper (o AFC) llama a `spoollink_resolve_spool` con `channel`, `spool_id` y/o `card_uid`.
   `POST /server/spoollink/assign` ejecuta el mismo paso directamente, sin G-code. Con `spool_id: 0` llama en su lugar a `spoollink/set` con `status: "clear"` y desvincula la tarjeta.
4. `spoollink` resuelve la bobina desde Spoolman:
   - Por ID: `GET api/v1/spool/{id}`
   - Por UID de tarjeta: `GET api/v1/spool?tag={uid}` con etiquetas nativas, en caso contrario
     `GET api/v1/spool?limit=1000` filtrado en el cliente por `extra.card_uids`
     (UID hexadecimales en mayúsculas, codificados en JSON y separados por comas).
5. Si se proporcionan tanto `spool_id` como `card_uid`, primero se elimina de cualquier otra bobina que tenga el mismo
   UID: un UID solo puede pertenecer a una bobina a la vez. Después, si la tarjeta aún no está en la bobina, `spoollink` la vincula: `POST api/v1/spool/{id}/tag` con etiquetas nativas, en caso contrario `PATCH api/v1/spool/{id}` con `{"extra": {"card_uids": "\"UID1,UID2\""}}` (cadena codificada en JSON, como requiere la API de campos personalizados de Spoolman).
6. Si tiene éxito, `spoollink` envía la información de filamento resuelta a Klipper llamando al
   punto de acceso `spoollink/set` (registrado por el enrutador `[spoollink]` de Klipper), que la fusiona en `filament_protocol.FILAMENT_INFO_STRUCT` y la aplica a `print_task_config`.
7. Cuando `force_generic_vendor` de SpoolLink está activado, los metadatos de filamento que no es Snapmaker
   enviados a Klipper usan `Generic` como proveedor y borran la variante. El objeto Spoolman resuelto, el ID de bobina, el UID de tarjeta, los datos de caché, el seguimiento de bobina activa y los informes de uso permanecen sin cambios.
8. Klipper guarda los metadatos en `print_task_config` y notifica a los suscriptores.
   `AFC_lane.get_status()` expone `spool_id` a Fluidd/Mainsail.
9. Cuando `clear_missing_card` está activado (valor predeterminado), una actualización `filament_detect`
   con un `CARD_EVENT_TIME` más reciente, sin `CARD_UID`, sin `CARD_TYPE` y con `OFFICIAL` falso es una lectura que no encontró tarjeta. Si la bobina del canal fue aplicada por `spoollink` desde una lectura de tarjeta y `print_task_config` aún contiene ese ID de bobina, `spoollink` borra el canal mediante `spoollink/set` con información vacía (serializado en el bloqueo del canal), como hace Klipper original al retirar el filamento. La bobina no se modifica en Spoolman y la tarjeta sigue vinculada, por lo que la próxima lectura de la tarjeta vuelve a cargarla. No se borra nada para una bobina aplicada sin tarjeta (`SET_SPOOL_ID` en un canal vacío), una etiqueta que respondió pero no pudo leerse (`CARD_TYPE` establecido), después de cambiar la bobina del canal en otro lugar, después de un borrado directo mediante `/server/spoollink/assign` o en la primera lectura tras reiniciar Klipper, ya que la tarjeta que estableció la bobina solo se registra en la memoria de Moonraker.


# Pruebas {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` ejecuta `spoolman_test.py` contra un contenedor `ghcr.io/donkie/spoolman` nuevo por versión (`0.27.0` y `0.26.1` de forma predeterminada, o las versiones indicadas). La prueba carga el componente `spoollink` real con partes simuladas de Moonraker y ejecuta `spoollink_migrate.py` y los comandos firmware-config contra un `extended2.cfg` temporal. Cubre ambos almacenes de UID de tarjetas, la migración en ambos sentidos y el rechazo de etiquetas nativas en un Spoolman anterior. Necesita Docker y Python 3, y PyYAML para las comprobaciones de firmware-config.

`spoollink_assign_test.py`, en el mismo directorio, prueba `/server/spoollink/assign` y el borrado `spoollink/set` sin Docker, contra un Spoolman en memoria.
