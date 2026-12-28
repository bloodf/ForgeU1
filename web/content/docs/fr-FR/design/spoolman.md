---
title: "Conception de l’intégration Spoolman"
---

# Conception de l’intégration Spoolman {#spoolman-integration-design}

# Champs personnalisés Spoolman {#spoolman-custom-fields}

| Entité | Clé | Rôle |
|--------|-----|---------|
| `spool` | `card_uids` | UID NFC hexadécimaux en majuscules associés à la bobine, séparés par des virgules |
| `filament` | `variant` | Sous-type ou variante du filament (par exemple « Silk », « Matte ») |

Les deux champs utilisent la convention de chaîne doublement sérialisée de Spoolman : la valeur interne est encodée en JSON avant stockage ; ainsi un UID unique `"AABBCCDD"` est stocké comme `"\"AABBCCDD\""`. `spoollink` les décode à la lecture et les réencode à l’écriture.

## Champ personnalisé `card_uids` {#card_uids-custom-field}

Les UID des tags NFC sont stockés dans un champ personnalisé Spoolman nommé `card_uids` sur l’entité bobine.

### Définition du champ (créé au premier test de connexion) {#field-definition-created-on-first-connection-test}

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

### Format transmis {#wire-format}

La valeur `extra.card_uids` est une **chaîne encodée en JSON** : le client entoure la valeur de guillemets JSON avant l’envoi, de sorte qu’elle arrive comme une chaîne JSON contenant une autre chaîne JSON :

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Une fois décodée, la chaîne interne est une liste d’UID hexadécimaux en majuscules séparés par des virgules :

```
AABBCCDD,11223344
```

### Règle d’encodage {#encoding-rule}

Avant l’écriture, la chaîne d’UID séparés par des virgules doit être encodée en JSON :

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Règle de décodage {#decoding-rule}

À la lecture, retirez les guillemets JSON externes s’ils sont présents ; gérez les formes encodée et brute :

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### Corps PATCH pour `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## Format des UID {#uid-format}

Les UID des tags NFC sont au format **hexadécimal majuscule sans séparateur** :

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Logique de synchronisation (« Ajouter à la bobine courante, retirer des autres ») {#sync-logic-add-to-current-remove-from-others}

Lorsqu’un tag NFC est scanné ou affecté à une bobine :

1. **Récupérer** la bobine cible via `GET api/v1/spool/{id}`.
2. **Ajouter** l’UID du tag à `extra.card_uids` s’il n’y figure pas déjà.
3. **Écrire** la liste d’UID mise à jour via `PATCH api/v1/spool/{id}`.
4. **Rechercher** les autres bobines actives contenant le même UID. Récupérer les bobines par
   pages de 1 000 avec `limit` et `offset`, puis filtrer sur `card_uids`. Une page incomplète termine la recherche. Un ID de bobine répété invalide le résultat.
5. **Retirer** l’UID de `card_uids` de chaque autre bobine et enregistrer via `PATCH`.

La réconciliation du cache utilise le même instantané paginé et laisse le cache intact si une page échoue. Filament Manager parcourt également les bobines actives par pages et affiche chaque ID de bobine une seule fois. L’outil de migration inclut les bobines archivées.

---

## Champ personnalisé `variant` (filament) {#variant-custom-field-filament}

La variante du filament (par exemple « Silk », « Matte ») est stockée dans un champ personnalisé Spoolman nommé `variant` sur l’entité filament.

### Définition du champ (créé au premier test de connexion) {#field-definition-created-on-first-connection-test-1}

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

La valeur suit la même convention de chaîne encodée en JSON que `card_uids` :

```
extra.variant = "\"Silk\""
```

### Corps de création de filament avec variante {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Tags natifs Spoolman {#spoolman-native-tags}

Spoolman v0.27.0 a ajouté des tags NFC/RFID indexés par UID matériel ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Un tag appartient à une seule bobine ou un seul filament, et son UID est normalisé en hexadécimal majuscule sans séparateur, comme dans `card_uids`.

| Opération | Requête |
|-----------|---------|
| Rechercher | `GET api/v1/spool?tag={uid}` |
| Lier | `POST api/v1/spool/{id}/tag` avec `{"uid": "{uid}"}` ; `409` avec `spool_id` si une autre bobine le possède |
| Délier | `DELETE api/v1/spool/{id}/tag/{uid}` |

Les réponses de bobine contiennent les tags liés sous `tags: [{"uid": ...}]`.

## Choisir le stockage {#choosing-the-store}

SpoolLink et Filament Manager utilisent un seul stockage, défini par `tag_store` dans la section `[spoolman]` de `extended2.cfg` et reporté dans la section Moonraker `[spoollink]` :

- `card_uids` (par défaut) - le champ personnalisé `card_uids`, sur toutes les versions de Spoolman.
- `native` (expérimental) - les tags natifs. SpoolLink vérifie `GET api/v1/info` au démarrage et avant chaque
  résolution de fiche jusqu’à ce qu’il indique `0.27.0` ou une version ultérieure ; sur un serveur plus ancien, la résolution échoue avec une erreur sans solution de repli.

## Changement et migration {#switching-and-migration}

Le réglage **Spoolman Tag Storage** dans firmware-config change le stockage. Il arrête Moonraker, exécute `spoollink_migrate.py --host {url} {store}`, définit `tag_store` uniquement si la migration a réussi, puis redémarre Moonraker. Le script liste toutes les bobines (`limit=1000&offset=...&allow_archived=true`, sur toutes les pages) et déplace chaque lien vers le stockage sélectionné.

Vers `native`, pour chaque entrée `card_uids` :

- la lie comme tag natif, puis la retire de `card_uids` ;
- la retire de `card_uids` sans liaison si une autre bobine possède déjà le tag
  (`409`), car le tag est le lien le plus récent ;
- la laisse dans `card_uids` et la signale si le même UID figure sur plusieurs bobines ou si
  la liaison échoue.

Vers `card_uids`, pour chaque tag de bobine : l’ajoute à `card_uids` (en créant le champ s’il manque), retire l’UID de `card_uids` de toute autre bobine, puis délie le tag. Sur un Spoolman antérieur à `0.27.0`, il n’y a pas de tags et rien n’est déplacé.

L’action **Retry Spoolman Tag Migration** (dépannage de firmware-config) relance le script pour le stockage actuel et réessaie les éléments laissés en place.

# Fonctionnement du composant `spoollink` {#spoollink-component-flow}

`spoollink` est un composant Moonraker (`moonraker/components/spoollink.py`), chargé lorsqu’une section `[spoollink]` est présente dans la configuration Moonraker. Il s’exécute dans la boucle d’événements de Moonraker et utilise directement les composants intégrés `http_client`, `klippy_apis` et `spoolman`, sans maintenir sa propre connexion WebSocket.

1. À sa construction, `spoollink` appelle `server.register_remote_method("spoollink_resolve_spool", ...)` ;
   Moonraker le réenregistre auprès de Klipper à chaque `ready` de Klippy, afin que la liaison survive aux redémarrages de Klipper.
2. Au démarrage (`component_init`), `spoollink` appelle `GET api/v1/field/spool` et
   `GET api/v1/field/filament` pour vérifier l’existence des champs personnalisés `card_uids` et `variant`, en les créant via `POST api/v1/field/{entity}/{key}` si nécessaire (`card_uids` uniquement lorsqu’il s’agit du [stockage des UID de carte](#choosing-the-store)). Avec `tag_store: native`, il vérifie d’abord la prise en charge des tags natifs dans `GET api/v1/info`.
3. Klipper (ou AFC) appelle `spoollink_resolve_spool` avec `channel`, `spool_id` et/ou `card_uid`.
   `POST /server/spoollink/assign` exécute directement la même étape, sans G-code. Avec `spool_id: 0`, il appelle plutôt `spoollink/set` avec `status: "clear"` et délie la carte.
4. `spoollink` résout la bobine depuis Spoolman :
   - Par ID : `GET api/v1/spool/{id}`
   - Par UID de carte : `GET api/v1/spool?tag={uid}` avec les tags natifs, sinon
     `GET api/v1/spool?limit=1000` filtré côté client sur `extra.card_uids`
     (UID hexadécimaux majuscules séparés par des virgules et encodés en JSON).
5. Si `spool_id` et `card_uid` sont tous deux fournis, toute autre bobine portant le même
   UID en est d’abord débarrassée : un UID ne peut appartenir qu’à une bobine à la fois. Puis, si la carte n’est pas encore sur la bobine, `spoollink` la lie : `POST api/v1/spool/{id}/tag` avec les tags natifs, sinon `PATCH api/v1/spool/{id}` avec `{"extra": {"card_uids": "\"UID1,UID2\""}}` (chaîne encodée en JSON, comme l’exige l’API des champs personnalisés Spoolman).
6. En cas de succès, `spoollink` transmet les informations de filament résolues à Klipper en appelant le
   point d’accès `spoollink/set` (enregistré par le routeur Klipper `[spoollink]`), qui les fusionne avec `filament_protocol.FILAMENT_INFO_STRUCT` et les applique à `print_task_config`.
7. Lorsque `force_generic_vendor` de SpoolLink est activé, les métadonnées de filament non Snapmaker
   envoyées à Klipper utilisent `Generic` comme fournisseur et effacent la variante. L’objet Spoolman résolu, l’ID de bobine, l’UID de carte, les données du cache, le suivi de bobine active et le signalement de consommation restent inchangés.
8. Klipper stocke les métadonnées dans `print_task_config` et avertit les abonnés.
   `AFC_lane.get_status()` expose `spool_id` à Fluidd/Mainsail.
9. Lorsque `clear_missing_card` est activé (par défaut), une mise à jour `filament_detect`
   avec un `CARD_EVENT_TIME` plus récent, sans `CARD_UID`, sans `CARD_TYPE` et avec `OFFICIAL` faux correspond à une lecture sans carte. Si la bobine du canal a été appliquée par `spoollink` à partir d’une lecture de carte et que `print_task_config` contient toujours cet ID de bobine, `spoollink` efface le canal via `spoollink/set` avec des informations vides (sérialisées par le verrou du canal), comme Klipper d’origine au retrait du filament. La bobine n’est pas modifiée dans Spoolman et la carte reste liée ; sa prochaine lecture la recharge donc. Rien n’est effacé pour une bobine appliquée sans carte (`SET_SPOOL_ID` sur un canal vide), un tag ayant répondu mais illisible (`CARD_TYPE` défini), après modification de la bobine du canal ailleurs, après effacement direct via `/server/spoollink/assign`, ou pour la première lecture après redémarrage de Klipper, car la carte ayant défini la bobine est suivie uniquement en mémoire Moonraker.


# Tests {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` exécute `spoolman_test.py` sur un nouveau conteneur `ghcr.io/donkie/spoolman` par version (`0.27.0` et `0.26.1` par défaut, ou les versions indiquées). Le test charge le véritable composant `spoollink` avec des parties Moonraker simulées et exécute `spoollink_migrate.py` ainsi que les commandes firmware-config sur un `extended2.cfg` temporaire. Il couvre les deux stockages d’UID de carte, la migration dans les deux sens et le refus des tags natifs sur un Spoolman plus ancien. Il nécessite Docker, Python 3 et PyYAML pour les vérifications firmware-config.

`spoollink_assign_test.py`, dans le même répertoire, teste `/server/spoollink/assign` et l’effacement `spoollink/set` sans Docker, avec un Spoolman en mémoire.
