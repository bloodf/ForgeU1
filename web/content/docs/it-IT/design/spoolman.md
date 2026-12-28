---
title: "Progettazione dell'integrazione Spoolman"
---

# Progettazione dell'integrazione Spoolman {#spoolman-integration-design}

# Campi personalizzati Spoolman {#spoolman-custom-fields}

| Entità | Chiave | Scopo |
|--------|-----|---------|
| `spool` | `card_uids` | UID NFC esadecimali maiuscoli separati da virgole associati alla bobina |
| `filament` | `variant` | Sottotipo / variante del filamento (per esempio "Silk", "Matte") |

Entrambi i campi usano la convenzione Spoolman delle stringhe serializzate due volte: il valore interno viene codificato in JSON prima del salvataggio, quindi un singolo UID `"AABBCCDD"` viene salvato come `"\"AABBCCDD\""`. `spoollink` li decodifica in lettura e li ricodifica in scrittura.

## Campo personalizzato `card_uids` {#card_uids-custom-field}

Gli UID dei tag NFC vengono salvati in un campo personalizzato Spoolman chiamato `card_uids` nell'entità bobina.

### Definizione del campo (creata al primo test di connessione) {#field-definition-created-on-first-connection-test}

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

### Formato di trasmissione {#wire-format}

Il valore `extra.card_uids` è una **stringa codificata in JSON**: il valore della stringa viene racchiuso tra virgolette JSON dal client prima dell'invio, quindi arriva come stringa JSON contenente un'altra stringa JSON:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Una volta decodificata, la stringa interna è un elenco di UID esadecimali maiuscoli separati da virgole:

```
AABBCCDD,11223344
```

### Regola di codifica {#encoding-rule}

Prima della scrittura, la stringa di UID separati da virgole deve essere codificata in JSON:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Regola di decodifica {#decoding-rule}

In lettura, rimuovi le virgolette JSON esterne se presenti; gestisci sia il formato codificato sia quello grezzo:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### Corpo PATCH per `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## Formato UID {#uid-format}

Gli UID dei tag NFC sono formattati come **esadecimali maiuscoli senza separatori**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Logica di sincronizzazione ("Aggiungi alla corrente, rimuovi dalle altre") {#sync-logic-add-to-current-remove-from-others}

Quando un tag NFC viene scansionato o assegnato a una bobina:

1. **Recupera** la bobina destinazione tramite `GET api/v1/spool/{id}`.
2. **Aggiungi** l'UID del tag a `extra.card_uids` se non è già presente.
3. **Scrivi** l'elenco UID aggiornato tramite `PATCH api/v1/spool/{id}`.
4. **Cerca** altre bobine attive che contengono lo stesso UID. Recupera le bobine in
   pagine da 1.000 usando `limit` e `offset`, quindi filtra su `card_uids`. Una pagina incompleta termina la ricerca. Un ID bobina ripetuto invalida il risultato.
5. **Rimuovi** l'UID da `card_uids` di ogni altra bobina e riscrivi tramite `PATCH`.

La riconciliazione della cache usa la stessa istantanea paginata e lascia intatta la cache se una pagina fallisce. Anche Filament Manager scorre le bobine attive per pagine e mostra ogni ID bobina una sola volta. Lo strumento di migrazione include le bobine archiviate.

---

## Campo personalizzato `variant` (filamento) {#variant-custom-field-filament}

La variante del filamento (per esempio "Silk", "Matte") viene salvata in un campo personalizzato Spoolman chiamato `variant` nell'entità filamento.

### Definizione del campo (creata al primo test di connessione) {#field-definition-created-on-first-connection-test-1}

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

Il valore segue la stessa convenzione delle stringhe codificate in JSON di `card_uids`:

```
extra.variant = "\"Silk\""
```

### Corpo della creazione del filamento con variante {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Tag nativi Spoolman {#spoolman-native-tags}

Spoolman v0.27.0 ha aggiunto tag NFC/RFID indicizzati sull'UID hardware ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Un tag appartiene a una sola bobina o filamento e il suo UID è normalizzato in esadecimale maiuscolo senza separatori, nello stesso formato usato da `card_uids`.

| Operazione | Richiesta |
|-----------|---------|
| Ricerca | `GET api/v1/spool?tag={uid}` |
| Collegamento | `POST api/v1/spool/{id}/tag` con `{"uid": "{uid}"}`; `409` con `spool_id` se appartiene a un'altra bobina |
| Scollegamento | `DELETE api/v1/spool/{id}/tag/{uid}` |

Le risposte delle bobine contengono i tag collegati come `tags: [{"uid": ...}]`.

## Scelta dell'archivio {#choosing-the-store}

SpoolLink e Filament Manager usano esattamente un archivio, impostato da `tag_store` nella sezione `[spoolman]` di `extended2.cfg` e riportato nella sezione Moonraker `[spoollink]`:

- `card_uids` (predefinito) - il campo personalizzato `card_uids`, su ogni versione Spoolman.
- `native` (sperimentale) - tag nativi. SpoolLink controlla `GET api/v1/info` all'avvio e prima di ogni
  risoluzione della scheda finché non riporta `0.27.0` o versione successiva; su un server precedente la risoluzione fallisce con un errore anziché usare un fallback.

## Cambio e migrazione {#switching-and-migration}

L'impostazione **Spoolman Tag Storage** in firmware-config cambia archivio. Arresta Moonraker, esegue `spoollink_migrate.py --host {url} {store}`, imposta `tag_store` solo se la migrazione riesce e riavvia Moonraker. Lo script elenca tutte le bobine (`limit=1000&offset=...&allow_archived=true`, su tutte le pagine) e sposta ogni collegamento nell'archivio selezionato.

Verso `native`, per ogni voce `card_uids`:

- la collega come tag nativo, quindi la rimuove da `card_uids`;
- la elimina da `card_uids` senza collegarla se un'altra bobina possiede già il tag
  (`409`), poiché il tag è il collegamento più recente;
- la lascia in `card_uids` e la segnala quando lo stesso UID si trova su più bobine o
  il collegamento fallisce.

Verso `card_uids`, per ogni tag bobina: lo aggiunge a `card_uids` (creando il campo se manca), rimuove l'UID da `card_uids` di ogni altra bobina, quindi scollega il tag. Su Spoolman precedente a `0.27.0` non ci sono tag e non viene spostato nulla.

L'azione **Retry Spoolman Tag Migration** (Troubleshooting in firmware-config) esegue di nuovo lo script per l'archivio corrente, riprovando ciò che è rimasto in posizione.

# Flusso del componente `spoollink` {#spoollink-component-flow}

`spoollink` è un componente Moonraker (`moonraker/components/spoollink.py`), caricato quando una sezione `[spoollink]` è presente nella configurazione Moonraker. Viene eseguito nel ciclo eventi di Moonraker e usa direttamente i componenti integrati `http_client`, `klippy_apis` e `spoolman`, quindi non mantiene una propria connessione WebSocket.

1. Alla creazione, `spoollink` chiama `server.register_remote_method("spoollink_resolve_spool", ...)`;
   Moonraker lo registra nuovamente con Klipper a ogni `ready` di Klippy, quindi il collegamento sopravvive ai riavvii di Klipper.
2. All'avvio (`component_init`), `spoollink` chiama `GET api/v1/field/spool` e
   `GET api/v1/field/filament` per verificare che esistano i campi personalizzati `card_uids` e `variant`, creandoli tramite `POST api/v1/field/{entity}/{key}` se mancanti (`card_uids` solo quando è l'[archivio UID delle schede](#choosing-the-store)). Con `tag_store: native` controlla prima `GET api/v1/info` per il supporto dei tag nativi.
3. Klipper (o AFC) chiama `spoollink_resolve_spool` con `channel`, `spool_id` e/o `card_uid`.
   `POST /server/spoollink/assign` esegue direttamente lo stesso passaggio, senza G-code. Con `spool_id: 0` chiama invece `spoollink/set` con `status: "clear"` e scollega la scheda.
4. `spoollink` risolve la bobina da Spoolman:
   - Per ID: `GET api/v1/spool/{id}`
   - Per UID della scheda: `GET api/v1/spool?tag={uid}` con tag nativi, altrimenti
     `GET api/v1/spool?limit=1000` filtrato dal client su `extra.card_uids`
     (UID esadecimali maiuscoli separati da virgole e codificati in JSON).
5. Se vengono forniti sia `spool_id` sia `card_uid`, qualsiasi altra bobina che contiene lo stesso
   UID lo perde prima: un UID può appartenere a una sola bobina alla volta. Quindi, se la scheda non è ancora sulla bobina, `spoollink` la collega: `POST api/v1/spool/{id}/tag` con tag nativi, altrimenti `PATCH api/v1/spool/{id}` con `{"extra": {"card_uids": "\"UID1,UID2\""}}` (stringa codificata in JSON, come richiesto dall'API dei campi personalizzati Spoolman).
6. In caso di successo, `spoollink` invia a Klipper le informazioni del filamento risolto chiamando
   l'endpoint `spoollink/set` (registrato dal router Klipper `[spoollink]`), che le unisce a `filament_protocol.FILAMENT_INFO_STRUCT` e le applica a `print_task_config`.
7. Quando SpoolLink `force_generic_vendor` è abilitato, i metadati dei filamenti non Snapmaker
   inviati a Klipper usano `Generic` come fornitore e cancellano la variante. L'oggetto Spoolman risolto, ID bobina, UID scheda, dati della cache, tracciamento della bobina attiva e segnalazione dei consumi rimangono invariati.
8. Klipper salva i metadati in `print_task_config` e notifica gli iscritti.
   `AFC_lane.get_status()` espone `spool_id` a Fluidd/Mainsail.
9. Quando `clear_missing_card` è abilitato (impostazione predefinita), un aggiornamento `filament_detect`
   con `CARD_EVENT_TIME` più recente, senza `CARD_UID`, senza `CARD_TYPE` e con `OFFICIAL` falso è una lettura che non ha trovato una scheda. Se la bobina del canale è stata applicata da `spoollink` tramite lettura di una scheda e `print_task_config` contiene ancora quell'ID bobina, `spoollink` cancella il canale tramite `spoollink/set` con informazioni vuote (serializzato sul blocco del canale), come fa Klipper originale quando il filamento viene rimosso. La bobina non viene modificata in Spoolman e la scheda resta collegata, quindi la lettura successiva la ricarica. Nulla viene cancellato per una bobina applicata senza scheda (`SET_SPOOL_ID` su un canale vuoto), per un tag che ha risposto ma non è stato letto (`CARD_TYPE` impostato), dopo che la bobina del canale è stata cambiata altrove, dopo una cancellazione diretta tramite `/server/spoollink/assign` o alla prima lettura dopo il riavvio di Klipper, poiché la scheda che ha impostato la bobina viene tracciata solo nella memoria di Moonraker.


# Test {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` esegue `spoolman_test.py` su un nuovo container `ghcr.io/donkie/spoolman` per versione (`0.27.0` e `0.26.1` per impostazione predefinita, oppure le versioni indicate). Il test carica il componente reale `spoollink` con parti Moonraker simulate ed esegue `spoollink_migrate.py` e i comandi firmware-config su un `extended2.cfg` temporaneo. Copre entrambi gli archivi UID delle schede, la migrazione in entrambe le direzioni e il rifiuto dei tag nativi su uno Spoolman precedente. Richiede Docker e Python 3, e PyYAML per i controlli firmware-config.

`spoollink_assign_test.py`, nella stessa directory, testa `/server/spoollink/assign` e la cancellazione `spoollink/set` senza Docker, con uno Spoolman in memoria.
