---
title: "Format RFID et conception du lecteur"
---

# Format RFID et conception du lecteur {#rfid-format--reader-design}

La Snapmaker U1 détecte automatiquement les propriétés du filament en lisant les étiquettes RFID des bobines. Les étiquettes sont lues lorsque le filament est chargé dans le chargeur, et les données sont effacées lorsque le filament est retiré.

**Prise en charge du firmware :**
- **Origine :** Mifare Classic 1K au format propriétaire Snapmaker
- **Étendu :** prend en charge les étiquettes personnalisées via OpenSpool, OpenRFID ou des lecteurs externes

Pour le format des données OpenSpool et la référence des champs, consultez [Conception du format OpenSpool](openspool.md).

## Lecteurs {#readers}

Ce que chaque système de détection ou lecteur matériel peut identifier.

| Lecteur | Auteur | Matériel | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Soutien |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (intégré, par défaut) | [Snapmaker](https://github.com/Snapmaker) | Interne | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Interne | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Externe - wasikuss : [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Externe — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Externe - baze : [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Externe — ESP32-C3 + PN532, flashable depuis le navigateur, [boîtier imprimable](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Notes :**

- **SpoolLink** signifie que le lecteur signale à l’imprimante l’UID d’une étiquette même lorsqu’il
  ne peut pas analyser son contenu (format inconnu, chiffré ou vierge), afin que la bobine puisse tout de même être retrouvée par liaison UID [SpoolLink](../spoolman.md#apps).
- Bambu et Creality nécessitent de fournir des clés de chiffrement (voir
  [Configuration des bobines Bambu / Creality](#enabling-openrfid) ci-dessous).
- Les lecteurs externes se placent hors de l’imprimante, par exemple sur une boîte de séchage, et
  envoient les étiquettes à l’U1 par le réseau. Pour en utiliser un, réglez RFID Detection System sur **External**. Licences : wasikuss MIT, baze CC BY-NC 4.0.

## Applications {#apps}

Applications communautaires qui créent et écrivent des étiquettes de filament. La méthode la plus rapide est PrintTag-Web : ouvrez-le dans Chrome sur Android, saisissez les détails du filament et posez une étiquette NTAG215/216 contre le téléphone. Toute application qui écrit du NDEF avec JSON (type MIME `application/json`) fonctionne également.

| Application | Auteur | Plateforme | Lecture | Écriture | Étiquettes fabricant | Source | Soutien |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, avec tous les champs étendus U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (source) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Code de parrainage Snapmaker : `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([bêta TestFlight](https://testflight.apple.com/join/Y4BmejQk) ; compilation depuis les sources) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE ; UID seul pour Mifare Classic et les étiquettes non reconnues | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool app](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (champs de base) | OpenSpool (champs de base) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (source) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (source) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, tout NDEF | OpenPrintTag, OpenTag3D, OpenSpool, tout NDEF | – | Source fermée | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (ordinateur, lecteur NFC USB ACR122U recommandé) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Source fermée | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Source fermée | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Source fermée | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (y compris `spool_id` et `subtype`) | – | Source fermée | — |

**Notes :**

- Les étiquettes personnalisées ne sont lisibles par l’U1 qu’avec ForgeU1 (ou le firmware étendu upstream).
- PrintTag-Web nécessite Chrome sur Android (API Web NFC) ; il ne peut ni lire ni
  écrire d’étiquettes sur iOS, Chrome sur ordinateur ou d’autres navigateurs.
- Utilisez **NFC Tools** pour inspecter le type et les enregistrements NDEF d’une étiquette existante.
- Les applications qui lient aussi les étiquettes aux bobines Spoolman figurent dans
  [Intégration Spoolman](../spoolman.md#apps).

## Activation de OpenRFID {#enabling-openrfid}

Le système de détection OpenRFID remplace la détection intégrée des étiquettes de filament Snapmaker et repose sur le projet [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Il ajoute la prise en charge de bobines étiquetées de plusieurs fabricants.

Pour l’activer, ouvrez l’interface web [firmware-config](../firmware_config.md), accédez à **Snapmaker Components > Filament Detection**, puis sélectionnez **OpenRFID** ou **OpenRFID (force generic vendor)**.

- **OpenRFID** - Le filament est identifié par marque et type. Les bobines non reconnues par Snapmaker Orca y sont masquées.
- **OpenRFID (force generic vendor)** - Identique à OpenRFID, mais les bobines portent la marque Generic afin de toujours apparaître dans Snapmaker Orca.
- **External** - Désactive entièrement les lecteurs intégrés, notamment pour utiliser des [lecteurs externes](#readers).

| Système | Activé par défaut | Remarques |
|--------|-------------------|---------|
| Bambu | Non | Nécessite une configuration supplémentaire (voir ci-dessous) |
| Creality | Non | Nécessite une configuration supplémentaire (voir ci-dessous) |
| Anycubic | Oui | - |
| Snapmaker | Oui | - |
| Elegoo | Non | Les bobines Elegoo avec RFID ne sont pas lues de façon fiable |
| [OpenSpool](https://openspool.io/) | Oui | - |
| [OpenTag3D](https://opentag3d.info/) | Oui | - |
| TigerTag | Oui | Implémentation entièrement hors ligne |
| Qidi | Oui | - |
| [SpoolEase](https://spoolease.io/) | Non | Étiquettes NTAG NDEF ; activez le processeur pour les utiliser |

**Configuration des bobines Bambu / Creality**

Les bobines Bambu et Creality étiquetées nécessitent des clés d’authentification. Ajoutez-les au fichier de configuration utilisateur OpenRFID :

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Pour les bobines **Bambu** :
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Les bobines Bambu « Support » sont chargées avec le matériau de base indiqué sur l’étiquette (`PETG`, `ABS`, `PA` ou `PLA`) et le sous-type `Support`. Sans nom, il vaut `PLA`.

Pour les bobines **Creality** :
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Après modification, redémarrez l’imprimante.

**Activer les systèmes d’étiquettes désactivés par défaut**

Certains formats d’étiquettes sont désactivés par défaut, notamment lorsque leur lecture n’est pas fiable. Activez-les dans `/oem/printer_data/config/extended/openrfid_user.cfg` en retirant le préfixe `#` du processeur d’étiquette :

```
# [elegoo_tag_processor]
```

Les étiquettes [SpoolEase](https://spoolease.io/) (NTAG NDEF) sont aussi prises en charge, mais pas activées par défaut. Ajoutez leur processeur au même fichier pour les utiliser :

```ini
[spoolease_tag_processor]
```

## Correspondance des supports RFID {#rfid-holder-mapping}

Sous **Filament Detection**, les quatre tuiles représentent les supports physiques de bobine vus de face (côté écran tactile) et les têtes d’outil qui leur sont affectées. Sélectionnez deux supports pour prévisualiser les nouvelles affectations, puis choisissez **Apply swap**. Chaque tête est affectée à un seul support. Les commandes restent désactivées jusqu’à la relecture de la correspondance par la page. Si le journal indique que le réglage a été enregistré mais qu’un service n’a pas redémarré, actualisez la page et redémarrez l’imprimante avant d’imprimer. Répéter l’échange l’annulerait.

La correspondance est stockée dans `extended2.cfg` et ne dépend ni du fournisseur de détection choisi ni du mode multiACE.

- **Snapmaker :** une demande pour une tête lit le support physique qui lui est associé et
  le résultat est enregistré sous cette tête.
- **OpenRFID :** les paramètres générés des emplacements de lecteur dirigent l’antenne physique
  sélectionnée vers la tête associée. Ils sont chargés après `openrfid_user.cfg` : la correspondance Firmware Config prime donc sur les sections personnalisées `slot_0_reader` à `slot_3_reader` qui s’y trouvent. Les autres options OpenRFID, comme les clés des processeurs d’étiquettes, ne sont pas affectées.
- **External :** l’option **External Reader Channels** n’apparaît que lorsque
  la détection externe est sélectionnée. Les lecteurs externes envoient normalement la tête de destination dans le champ API `channel` ; le réglage par défaut conserve donc ce comportement. Sélectionnez **Physical holder (apply mapping)** uniquement si le lecteur externe envoie l’indice du support.

Modifier une correspondance l’enregistre et redémarre Klipper ; OpenRFID redémarre aussi s’il est actif. Appliquez les modifications uniquement lorsqu’aucune impression n’est en cours.

## Puissance du lecteur RFID {#rfid-reader-power}

Pour choisir le réglage, consultez les [conseils](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Les emplacements 3 et 4 partagent une puce de lecture, comme les emplacements 1 et 2. Seule la sélection de bobine diffère : lorsque l’emplacement 3 est sélectionné, la bobine de l’emplacement 4 peut encore réveiller son étiquette, qui entre alors en collision avec la bonne étiquette ou répond à sa place. Dans [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792), l’emplacement 3 était perturbé par une bobine étiquetée en emplacement 4, avec des étiquettes NTAG, Mifare Classic (Bambu Lab) et Snapmaker. L’inverse n’a pas été observé avec l’étiquette côté moyeu de la bobine, mais avec une bobine Snapmaker en emplacement 3, réduire uniquement l’emplacement 3 a empêché la lecture de l’emplacement 4 ; les deux sont donc réduits ensemble. Seuls les emplacements 3 et 4 ont été signalés.

`reduced` définit l’option d’origine `rf_power` des emplacements 3 et 4 sur `low` (environ un quart de la puissance maximale : CWGsP 0x10, CWGsN 0x4, valeurs signalées comme fonctionnelles sur matériel) ; `stock` ne change rien. Ce réglage s’applique à la détection Snapmaker et OpenRFID et est stocké dans `extended2.cfg` :

```ini
[rfid_power]
slot34: reduced
```

Une valeur absente ou invalide signifie `stock` et un avertissement est consigné. À chaque démarrage de Klipper, `extended/klipper/rfid_slot34_reduced.cfg` est lié à la configuration de puissance réduite enregistrée (détection Snapmaker uniquement) ou supprimé. Lorsque la puissance est réduite, OpenRFID applique les paramètres de puissance aux têtes affectées aux supports physiques 3 et 4, même après un échange entre les côtés. Il charge ces paramètres avant `openrfid_user.cfg` afin que les valeurs de puissance personnalisées restent prioritaires.

Depuis le firmware 2.2.0, `[fm175xx_reader]` de Klipper possède des options `rf_power` par canal (`max`, `high`, `medium`, `low`). `reduced` définit `soc_ch_2_rf_power` (emplacement 3) et `soc_ch_1_rf_power` (emplacement 4) sur `low`. Les configurations d’origine définissent tous les canaux sur `max`, sauf `printer_v2.cfg`, qui définit l’emplacement 3 sur `medium`. Sur ces cartes, `stock` signifie donc `medium` pour l’emplacement 3 avec la détection Snapmaker. Le lecteur OpenRFID ne lit pas ces options et utilise la puissance maximale pour `stock`.

Avancé : pour la détection Snapmaker, un fichier personnel dans `extended/klipper/` dont le nom est trié après `rfid_slot34_reduced.cfg` peut remplacer des valeurs individuelles, par exemple `soc_ch_2_rf_power: medium` sous `[fm175xx_reader]`. Pour OpenRFID, définissez `cw_gsp` / `cw_gsn` sur `[gpio_enabled_rfid_reader slot_N_reader]` dans `openrfid_user.cfg`.

## Commandes manuelles {#manual-commands}

- Lire une étiquette : `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Effacer les données d’une étiquette : `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Vérifier l’étiquette actuelle : `FILAMENT_DT_QUERY CHANNEL=<n>`
- Identifier ou écrire une étiquette : voir [Écriture d’étiquettes](#writing-tags)

## Effacer une bobine sans étiquette {#clearing-a-spool-without-a-tag}

Lorsqu’un filament est chargé et qu’aucune étiquette n’est trouvée, l’emplacement conserve la bobine issue d’une étiquette précédente ou de Spoolman. Réglez **Clear Spool Without Tag** sur **Enabled** sous **Snapmaker Components > Filament Detection** pour vider l’emplacement à la place. Le réglage est `rfid_clear_stale` sous `[components]` dans `extended2.cfg`, désactivé par défaut.

- Il s’applique à la détection Snapmaker, lors du chargement du filament et à chaque
  démarrage de Klipper. Une bobine sans étiquette affectée par Spoolman est donc retirée à chaque démarrage de Klipper
- Une étiquette qui répond mais ne peut pas être lue ne vide pas l’emplacement
- Le filament défini par l’utilisateur est conservé

## Écriture d’étiquettes {#writing-tags}

Les commandes ci-dessous sont désactivées par défaut. Réglez **RFID Tag Writer** sur **Enabled** dans [firmware-config](../firmware_config.md), sous **Snapmaker Components > Filament Detection** ; Klipper redémarre. Le réglage est `rfid_tag_writer` sous `[components]` dans `extended2.cfg`.

Avec la détection Snapmaker, l’imprimante écrit des étiquettes OpenSpool sur NTAG215 et NTAG216 avec son propre lecteur. Cette fonction n’est pas disponible avec la détection OpenRFID ou External, où le lecteur Klipper est désactivé ; les commandes répondent alors `built-in RFID reader is disabled`. `CHANNEL` va de `0` à `3` et désigne le même canal que `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` indique le `UID` de l’étiquette, son type, son
  contenu (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` ou `other data`) et si elle peut être écrite. Le lecteur l’arrête après 60 s. Sans étiquette sur le canal, il répond `channel <n>: no tag`. L’absence d’étiquette, un échec de lecture et la limite de temps sont signalés dans la console, pas comme erreurs de commande, car une erreur de commande déclenche une exception machine sur l’écran U1. Seul un refus de commande, par exemple si le lecteur est occupé ou une impression en cours, constitue une erreur de commande
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` écrit
  un enregistrement OpenSpool. Facultatif : `BRAND` (défaut `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (0 à 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (jusqu’à 4 valeurs `RRGGBB` séparées par des virgules), `OVERWRITE=1`. `UID` et les couleurs n’acceptent que des chiffres hexadécimaux, les couleurs avec un `#` facultatif, `UID` avec des séparateurs `:` facultatifs. La commande retourne lorsque les vérifications de l’étiquette ont réussi et que l’écriture des pages commence, avec `writing tag <UID> (<n> pages)`, ou avec le refus. Son résultat unique est affiché dans la console à la fin. Si les vérifications dépassent 30 s, elle retourne avec `checking tag <UID>` et le résultat suit de la même manière. Le lecteur arrête une écriture à son étape suivante après 120 s et elle échoue ; une écriture dont la dernière page est déjà écrite se termine tout de même comme écrite. Une inspection ou écriture arrêtée par sa limite de temps se termine avec `state` `failed`
- `FILAMENT_TAG_CANCEL` arrête une écriture en cours avant sa page suivante. Une inspection
  ne peut pas être annulée : elle occupe la file G-code jusqu’à sa fin

Une nouvelle commande est refusée tant que le lecteur n’a pas terminé la tâche précédente, même après une expiration.

La progression figure dans l’objet imprimante `filament_tag_writer` : `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` et `message`.

L’étiquette écrite n’est pas chargée dans l’emplacement de filament. Exécutez `FILAMENT_DT_UPDATE CHANNEL=<n>` pour la lire comme une étiquette normale.

Règles :

- Les commandes sont refusées sauf si `print_stats` indique `standby`, `complete`,
  `cancelled` ou `error`. L’état, la limite de temps et `FILAMENT_TAG_CANCEL` sont vérifiés à l’exécution de la commande, avant chaque sélection d’étiquette et chaque lecture de l’inspection, et juste avant chaque écriture de page. Cette vérification est faite au mieux, sans verrouillage du démarrage d’impression : une impression démarrée pendant l’écriture d’une page est détectée avant la suivante ; une écriture de page, y compris celle de la dernière page 4, peut donc chevaucher le début d’une impression
- `UID` doit être celui signalé par `FILAMENT_TAG_PEEK`. Seul un réveil qui se termine
  sur la minuterie de la puce du lecteur sans réponse ni erreur compte comme absence d’étiquette. Une collision, y compris signalée avec la minuterie, un réveil qui atteint la limite de temps de l’hôte, une expiration après la réponse d’une étiquette au réveil ou toute autre erreur termine la tâche sans nouvelle tentative
- Une écriture de page ou sa relecture est réessayée après un NAK, une absence de réponse ou des
  données relues incorrectes. Une collision ou toute autre erreur à ce stade termine la tâche sans nouvelle tentative, avec l’état de l’étiquette décrit ci-dessous
- Les canaux `0` et `1` partagent une puce de lecture, comme `2` et `3`. L’autre
  canal de la paire ne doit donner aucune réponse ou le `UID` d’une autre étiquette ; la même étiquette, une collision ou une erreur à cet endroit entraîne un refus
- Seuls NTAG215 et NTAG216 sont écrits : `GET_VERSION` doit être
  `0004040201001103` ou `0004040201001303`, et le conteneur de capacité `E1 10 3E 00` ou `E1 10 6D 00`. NTAG213, les autres étiquettes de type NTAG, MIFARE Classic, les étiquettes dont les bits de verrouillage sont définis, une protection par mot de passe commençant dans la zone de données du conteneur de capacité (avant la page 128 sur NTAG215, avant la page 222 sur NTAG216), le miroir UID ou compteur activé, des pages de configuration illisibles ou un `UID` commençant par `E1` sont refusés
- Lorsqu’une écriture est réessayée, l’étiquette est sélectionnée à nouveau, l’autre canal est
  revérifié et `GET_VERSION`, les pages 0 à 3, le verrouillage et les pages de configuration doivent correspondre à la première inspection. La zone de données doit contenir les données inspectées avec les pages déjà écrites, et la page réessayée ses anciennes ou ses nouvelles données ; tout autre résultat indique une autre étiquette
- Seules les pages 4 à 127 sont écrites, ce qui limite l’enregistrement à 496 octets sur les deux
  types. Les pages 0 à 3, les octets de verrouillage, les pages de configuration et de mot de passe ne sont jamais écrits
- Une étiquette qui contient déjà des données est refusée sans `OVERWRITE=1`. Vide signifie
  que les TLV jusqu’au terminateur sont uniquement des TLV NULL, des TLV de contrôle de verrouillage et de mémoire avec une longueur d’un octet valant 3, et des TLV de message NDEF vide, et que l’étiquette n’est pas reconnue comme OpenSpool. L’inspection lit toute la zone de données indiquée par le conteneur de capacité, soit 496 octets sur NTAG215 et 872 sur NTAG216, même si seules les pages 4 à 127 sont écrites
- Avant la première écriture, le nouvel enregistrement est analysé avec les
  pages 0 à 3 de l’étiquette et les données qui le suivent. La page 4 est d’abord vidée, puis les pages 5 et suivantes sont écrites, puis la page 4. Pour chaque écriture de page de ce plan, chaque combinaison d’anciens et de nouveaux octets de la page est analysée comme lors d’un scan normal (pages 0 à 134) et doit donner l’ancien contenu, rien ou le nouvel enregistrement. La page 4 est vidée avec `03 00 FE 00`, sinon `FE 00 00 00`, sinon `FE FE FE FE`, sinon laissée telle quelle jusqu’à la fin, selon la première méthode qui passe la vérification. Si le nouvel enregistrement ne peut pas être analysé ou qu’aucun vidage ne convient, la tâche s’arrête sans modifier l’étiquette
- Chaque page est relue après écriture et l’enregistrement entier est relu
  et analysé à la fin. Une écriture interrompue, y compris avec une page partiellement écrite, laisse une étiquette qui se lit comme avant, comme vide ou comme le nouvel enregistrement. `filament_protocol_ndef` lit le conteneur de capacité à la page 3 d’une image complète d’étiquette ; les octets `UID` qui lui ressemblent sont donc ignorés. Il s’arrête à un type TLV réservé ou à un TLV de contrôle de verrouillage ou de mémoire dont la longueur n’est pas 3, et refuse un message NDEF qui dépasse la zone de données indiquée dans le conteneur de capacité. Un message NDEF situé dans cette zone mais au-delà des données lues, soit plus de 520 octets sur NTAG216 lors d’un scan normal, fournit ses enregistrements complets
- Une trame WRITE attend 25 ms la réponse de l’étiquette, au-delà des 10 ms que peut prendre une écriture
  EEPROM NTAG
- L’accès aux étiquettes s’exécute sur le thread du lecteur entre les lectures normales. Il ne
  modifie ni l’emplacement de filament ni `CARD_EVENT_TIME`

## Dépannage {#troubleshooting}

**Étiquette non détectée :**
- Vérifiez que l’étiquette est une NTAG213/215/216 ou Mifare Classic 1K : les étiquettes ISO15693
  (OpenPrintTag) ne sont pas prises en charge par le matériel U1
- Placez l’étiquette à 1–3 cm de l’antenne du lecteur
- Placez une étiquette sur le côté proche du boîtier de l’U1 ; ce côté dépend du côté de l’imprimante où la bobine est chargée
- Si une étiquette fabricant est présente, par exemple sur un filament Bambu Lab, elle gêne généralement la lecture d’une étiquette fournie par l’utilisateur (vous pouvez couvrir l’étiquette fabricant avec un ruban métallique)
- Lisez manuellement l’étiquette : `FILAMENT_DT_UPDATE CHANNEL=<n>` puis `FILAMENT_DT_QUERY CHANNEL=<n>`
- En cas de problème OpenRFID, ouvrez **Logs** dans Fluidd et récupérez `openrfid.log`

**Étiquettes NTAG non lues :**
- La prise en charge des NTAG213/215/216 nécessite ForgeU1 ; le firmware d’origine prend uniquement
  en charge Mifare Classic 1K au format propriétaire Snapmaker
- Une NTAG213 possède une zone de données de 144 octets. Si elle ne contient aucun enregistrement lu par
  l’imprimante, l’étiquette signale tout de même son `CARD_UID`
