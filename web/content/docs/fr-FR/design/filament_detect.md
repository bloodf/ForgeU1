---
title: "Prise en charge RFID externe"
---

# Prise en charge RFID externe {#external-rfid-support}

Ce document définit le contrat d’intégration RFID externe de ForgeU1. Pour le contexte de compilation et des overlays, voir [Compiler depuis les sources](../development.md).

## Champs `filament_detect` {#filament_detect-fields}

L’objet `filament_detect` contient l’état du filament par canal dans `FILAMENT_INFO_STRUCT`. Les mêmes noms de champs sont :

- renvoyés par `GET /printer/objects/query?filament_detect` à `result.status.filament_detect.info[channel]`
- acceptés par `POST /printer/filament_detect/set` dans l’objet `info` (sous-ensemble modifiable ; clés inconnues rejetées)

Champs modifiables :

| Champ | Type | Valeurs / format acceptés | Notes |
|---|---|---|---|
| `VENDOR` | `string` | Toute chaîne | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Autres valeurs acceptées mais non associées au protocole RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Autres valeurs acceptées mais non associées au protocole RFID |
| `RGB_1` | `int` | Valeur RVB entière | |
| `RGB_2` | `int` | Valeur RVB entière | Nécessite `COLOR_NUMS` >= 2 en lecture |
| `RGB_3` | `int` | Valeur RVB entière | Nécessite `COLOR_NUMS` >= 3 en lecture |
| `RGB_4` | `int` | Valeur RVB entière | Nécessite `COLOR_NUMS` >= 4 en lecture |
| `RGB_5` | `int` | Valeur RVB entière | Nécessite `COLOR_NUMS` >= 5 en lecture |
| `MULTI_MODE` | `int` | `0` = segment, `1` = dégradé | Mode d’affichage multicolore (valeurs Snapmaker) ; signalé comme `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Entier 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Entier | |
| `HOTEND_MAX_TEMP` | `int` | Entier | |
| `BED_TEMP` | `int` | Entier | |
| `CARD_UID` | `list[int]` | Tableau d’octets entiers | Indique la présence physique d’un tag ; indépendant des données de filament |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Type matériel du tag ; indépendant des données de filament |
| `SKU` | `int` | Entier | |

Champs en lecture seule (renvoyés par la requête, non acceptés par `set`) :

| Champ | Notes |
|---|---|
| `ARGB_COLOR` | Dérivé : `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` lorsque `info` contient au moins un champ de filament autre que `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` au moment de la dernière écriture de l’enregistrement de ce canal par `filament_detect/set` ou par une lecture matérielle native M1/NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Dérivé : nombre de champs `RGB_x` fournis (minimum 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## Contrat API : `filament_detect/set` {#api-contract-filament_detectset}

Point d’accès :

- `POST /printer/filament_detect/set`

Structure de la requête :

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| Champ | Obligatoire | Type | Valeurs acceptées |
|---|---|---|---|
| `channel` | Oui | `int` | `0..3` |
| `info` | Non | `object` | Voir la sémantique de définition ci-dessous |
| `clear` | Non | `int` ou `bool` | `0` (par défaut) ou `1`. Avec `1` et sans champ de filament, vide aussi l’emplacement dans `print_task_config` |

Réponse :

- Succès : `{"state": "success"}`
- Erreur : `{"state": "error", "message": "..."}`

### Sémantique de définition {#set-semantics}

Le point d’accès comporte quatre modes déterminés par les champs de filament présents dans `info`. `CARD_UID` est indépendant : il peut apparaître dans tous les modes pour enregistrer la présence d’un tag physique, même sans données de filament :

| Mode | Contenu de `info` | `OFFICIAL` | Mise à jour |
|---|---|---|---|
| Mise à jour complète | Un ou plusieurs champs de filament (± `CARD_UID`) | `true` | `_filament_info_update` appelé ; `print_task_config` mis en miroir |
| Tag présent, sans données | `CARD_UID` uniquement | `false` | Affectation directe ; `print_task_config` inchangé |
| Aucune donnée de filament | Vide (`{}`) | `false` | Affectation directe ; champs de filament réinitialisés aux valeurs par défaut de `FILAMENT_INFO_STRUCT` ; `print_task_config` inchangé |
| Aucun tag lu | Absent | inchangé, ou `false` | Tant que l’emplacement contient un `CARD_UID` non nul, seul `state` passe au repos et l’enregistrement est conservé. Sinon, même comportement qu’un `info` vide |

`clear: 1` modifie les trois derniers modes : si l’emplacement est officiel dans `print_task_config`, `_filament_info_update` est appelé pour le vider là aussi. Le filament défini par l’utilisateur n’est pas officiel et n’est jamais supprimé. Avec `clear: 1` et sans `info`, l’enregistrement est effacé même s’il contient un `CARD_UID`.

Un lecteur qui souhaite vider un emplacement doit envoyer `clear: 1` :

```json
{"channel": 0, "info": {}, "clear": 1}
```

Un lecteur qui ne trouve aucun tag omet `info` : une lecture échouée ne supprime pas une fiche précédemment lue. L’enregistrement est effacé au retrait du filament, avec `FILAMENT_DT_CLEAR`, ou par un appel avec `info` ou `clear: 1` vide.

`CARD_UID` et `CARD_TYPE` sont tous deux retirés avant le calcul de `has_params` et ne contribuent donc jamais à `OFFICIAL`. `CARD_TYPE` est renseigné automatiquement lors des lectures matérielles (`NTAG` via `filament_protocol_ndef`, `M1` via `filament_protocol`).

`channel` identifie normalement la tête de destination. Lorsque la correspondance facultative des supports RFID est activée pour un lecteur externe, il identifie le support physique et est traduit en tête configurée avant la mise à jour de l’état du filament. Le mode externe par défaut ne modifie pas les clients API existants.

## Intégration openrfid {#openrfid-integration}

OpenRFID appelle `filament_detect/set` via Moonraker. `[components] openrfid_transport` dans `extended2.cfg`, ou **OpenRFID Moonraker Transport** dans [firmware-config](../firmware_config.md), sélectionne la méthode :

| Valeur | Exportateur | Fichiers de configuration | Avec `force_logins` de Moonraker |
|---|---|---|---|
| `socket` (par défaut) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` sur `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Fonctionne, le socket ne nécessite pas de connexion |
| `http` (ancien) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Rejeté avec une erreur 401 |

Les deux envoient les mêmes données. Une section d’exportateur dans `openrfid_user.cfg` qui ne modifie que certaines clés d’une section ci-dessus nécessite le nom de section du transport sélectionné, par exemple `[moonraker_socket_exporter success_exporter]`.

Exportateurs :

| Exportateur | Événement | Données | Effet |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Définition limitée à l’UID ; capture l’UID matériel même si les données du tag ne peuvent pas être décodées |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Aucun tag lu ; termine la détection et conserve la fiche déjà présente dans l’emplacement |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Mise à jour complète avec les données de filament du tag |

En mode de lecture à la demande, un UID vide compte comme une tentative sans détection de la puce. OpenRFID émet `TAG_NOT_PRESENT` lorsqu’il ne reste plus de tentatives.

`success_exporter` envoie `MULTI_MODE` `1` lorsque le processeur signale `color_mode` `gradient`, et `0` sinon. Le correctif `05-openspool-gradient-color-mode.patch` ajoute `color_mode` et la lecture de `color_type` et `additional_color_hexes` au processeur OpenSpool d’OpenRFID. Le correctif `19-snapmaker-color-mode.patch` ajoute `color_mode` au processeur Snapmaker : pour les tags Snapmaker M1, un `MULTI_MODE` de `0` donne `segment` et toute autre valeur donne `gradient`. Les autres processeurs signalent `0`.

## Entrée au format OpenSpool U1 Extended {#openspool-u1-extended-format-input}

Ce micrologiciel utilise une variante OpenSpool nommée **OpenSpool U1 Extended Format**.

Données minimales :

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Données étendues :

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

Profil de correspondance OpenSpool U1 Extended :

| Champ OpenSpool | `filament_detect/set.info` | Cible `print_task_config` | Règle |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | chaîne transmise telle quelle |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | majuscules recommandées |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | chaîne transmise telle quelle |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | normaliser en `RRGGBB`, convertir en entier ; alpha ajouté ensuite |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | entier transmis tel quel ; combiné avec `RGB_1` sous `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | stocké uniquement dans `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | stocké uniquement dans `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | regroupé en une seule température de plateau |
| `protocol` | `N/A` | `N/A` | validation par l’analyseur uniquement |
| `version` | `N/A` | `N/A` | aucun champ de point d’accès |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | associé à `RGB_2`..`RGB_5` ; `COLOR_NUMS` dérivé du nombre total de couleurs |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | valeurs OrcaSlicer vers valeurs Snapmaker : `0` (dégradé) devient `1` ; `1` ou absent (par défaut) devient `0` |
| `diameter` | `N/A` | `N/A` | aucun champ de point d’accès |
| `weight` | `N/A` | `N/A` | aucun champ de point d’accès |

### Exemple {#example}

Données OpenSpool U1 Extended d’origine :

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

Appel 1 (transformation et écriture par un pont ou client externe) :

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

Réponse à l’appel 1 :

```json
{
  "state": "success"
}
```

Appel 2 (lecture de `filament_detect`) :

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Réponse à l’appel 2 (sous-ensemble pertinent) :

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

Appel 3 (lecture de `print_task_config`) :

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Réponse à l’appel 3 (sous-ensemble pertinent) :

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

Trace de transformation pour cet exemple :

| Source | Valeur transformée | Champ cible |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| dérivé | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| règle `OFFICIAL` | `info` non vide | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| identité mise en miroir | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Références {#references}

Overlays du dépôt :

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Code source Klipper :

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
