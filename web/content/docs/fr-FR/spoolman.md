---
title: "Intégration Spoolman"
---

# Intégration Spoolman {#spoolman-integration}

Synchronisation automatique des métadonnées du filament et suivi des bobines via [Spoolman](https://github.com/Donkie/Spoolman).

> Première configuration ? Consultez le
> [guide de configuration des étiquettes NFC et de Spoolman](nfc_spoolman_setup.md).

## Fonctionnalités {#what-it-provides}

- Recherche une bobine Spoolman par identifiant ou UID de carte RFID et applique ses
  métadonnées (fabricant, matériau, variante, couleur) au canal de l’extrudeur.
- Associe automatiquement les UID de cartes RFID aux bobines : scanner une
  carte connue charge son filament sans intervention manuelle.
- Efface une bobine chargée depuis une carte lorsqu’une lecture ultérieure de ce canal
  ne trouve aucune étiquette, afin que l’écran et la bobine active ne conservent pas une bobine absente. Une bobine affectée avec `SET_SPOOL_ID` alors qu’aucune carte n’était sur le canal reste affectée, tout comme une bobine dont l’étiquette a répondu mais n’a pas pu être lue. Contrôlé par **Clear Spool When Tag Missing** (`clear_missing_card` sous `[spoolman]` dans `extended2.cfg`, activé par défaut).
- Suit la bobine active dans Moonraker afin que Spoolman puisse mettre à jour le poids de
  filament restant pendant l’impression.
- Enregistre la consommation en millimètres par identifiant de bobine dans l’historique des impressions de Moonraker (`spool_usage` dans `auxiliary_data`). Les canaux sans bobine attribuée sont ignorés. Cet enregistrement ne déduit pas de filament une deuxième fois dans Spoolman.

## Captures d’écran {#screenshots}

**Filament Manager** (`/filament/`) rapproche pour chaque canal les données de l’étiquette officielle, le filament défini par l’utilisateur, la bobine Spoolman active et l’étiquette RFID brute :

![Gestionnaire de filament](screenshots/filament-manager.png)

## Activation {#enabling}

Activez l’intégration dans l’interface web [firmware-config](firmware_config.md) sous **Settings > Integrations > Spoolman Integration**, puis saisissez l’URL Spoolman avec son protocole et son port (par exemple `http://192.168.1.100:7912`). Réglez la même option sur **Disabled** pour la désactiver.

## Créer une bobine {#creating-a-spool}

L’onglet **Create** de la boîte de dialogue **Spoolman** crée une bobine pour l’étiquette détectée et l’affecte. Il est activé sur tout canal sans bobine affectée dont l’étiquette fournit un UID ; sur un canal qui possède déjà une bobine, affectez-en une à la place. Le formulaire reprend le fabricant, le matériau, la couleur et les autres données présents sur l’étiquette ; pour une étiquette vierge ou tierce, il utilise les valeurs par défaut des palettes et doit être rempli manuellement, puis lié à la nouvelle bobine par son UID. Le nom et la densité du filament suivent le matériau, le sous-type et la couleur choisis jusqu’à leur modification. Le formulaire utilise les mêmes palettes que **User**, avec le diamètre, la densité et les températures sous **Advanced**.

![Onglet Create rempli à partir de l’étiquette détectée](screenshots/filament-manager-spoolman-create-spool.png)

L’appartenance de l’UID est vérifiée à nouveau lors de la validation : si l’étiquette appartient déjà à une bobine, celle-ci est affectée au lieu de créer un doublon. Avec les [étiquettes natives](#card-uid-storage), l’étiquette est liée à la nouvelle bobine dès sa création ; sinon, elle est enregistrée dans `card_uids`.

## Affecter une bobine {#assigning-a-spool}

L’onglet **Assign**, ouvert par le bouton **Spoolman** de la carte, répertorie les UID de cartes enregistrés pour chaque bobine. La bobine déjà affectée à cet extrudeur apparaît en premier, suivie, sous **Suggested spools**, de celles qui portent le même filament que l’étiquette détectée : même fabricant, matériau, variante et couleur. Utilisez-le pour enregistrer une deuxième étiquette sur une bobine ou lier une étiquette vierge à une bobine existante. Survolez le badge Spoolman de la carte pour afficher les UID enregistrés de la bobine.

![Onglet Assign avec la bobine suggérée en premier](screenshots/filament-manager-spoolman-suggested-spools.png)

## Stockage des UID de cartes {#card-uid-storage}

SpoolLink enregistre l’appartenance des cartes RFID aux bobines dans l’un de deux stockages, choisi sous **Spoolman Tag Storage** dans firmware-config. Le réglage apparaît lorsque Spoolman Integration est activé. Les étiquettes natives sont expérimentales.

- **Card UIDs** (par défaut) - le champ supplémentaire `card_uids` de la bobine. Fonctionne avec toutes les
  versions de Spoolman et toutes les applications répertoriées [ci-dessous](#apps).
- **Spoolman native tags** - les étiquettes NFC/RFID de Spoolman, affichées dans la section
  **Tags** de la bobine. Nécessite Spoolman v0.27.0 ou ultérieur et une application compatible avec les étiquettes natives ; les [applications non compatibles](#not-supported-apps) ne trouvent plus les bobines.

Le changement déplace tous les liens existants vers le nouveau stockage et les efface de l’ancien, pendant que Moonraker est arrêté. Une carte répertoriée sur plusieurs bobines ou impossible à déplacer reste à sa place et est signalée ; corrigez le problème dans Spoolman, puis lancez **Retry Spoolman Tag Migration** sous Troubleshooting dans firmware-config. Le passage aux étiquettes natives supprime une entrée `card_uids` pour une carte déjà associée à une autre bobine, car cette étiquette constitue le lien le plus récent. Filament Manager utilise le même stockage.

Le réglage est enregistré sous `tag_store` (`card_uids` ou `native`) dans la section `[spoolman]` de `extended2.cfg`. Le modifier manuellement change le stockage sans déplacer les liens.

## Cache des cartes {#card-cache}

SpoolLink conserve dans `/oem/printer_data/config/extended/spoollink/<UID>.json` la dernière bobine trouvée pour chaque carte scannée. Le cache n’est utilisé que si Spoolman est inaccessible lors du scan d’une carte.

Les entrées expirent afin que les cartes qui ne sont plus utilisées ne restent pas indéfiniment. Une entrée est supprimée si elle n’a pas été écrite pendant 14 jours.

**L’âge est mesuré selon l’horloge de Spoolman, pas celle de l’imprimante.** L’horloge de l’imprimante peut être incorrecte ou désynchronisée (NTP inaccessible, absence d’horloge sur batterie), ce qui supprimerait les entrées trop tôt ou les conserverait indéfiniment. Chaque réponse de Spoolman fournit son heure dans l’en-tête `Date`, que SpoolLink utilise à la place :

- chaque scan réussi écrase l’entrée de cette carte et définit son heure de
  modification (`mtime`) selon l’heure de Spoolman dans cette réponse. L’écriture de l’entrée ne dépend pas de cette opération ; si le réglage de l’heure échoue, l’entrée est tout de même écrite
- la première réponse Spoolman d’un nouveau jour (calendrier Spoolman, UTC) lance une
  expiration qui supprime les entrées de plus de 14 jours. Lorsque Klippy devient prêt, SpoolLink demande son heure à Spoolman (`GET /api/v1/info`) afin que la première exécution n’attende pas un scan. Ensuite, le premier scan qui atteint Spoolman après minuit lance l’exécution suivante, ce qui nettoie également une imprimante qui reste allumée plusieurs jours
- une exécution n’attend ni Spoolman ni un scan et ne peut pas s’entrelacer avec
  l’écriture d’une entrée de cache. Rien n’est supprimé lorsque Spoolman est inaccessible. Si Spoolman n’est pas disponible lorsque Klippy devient prêt, la première exécution démarre au premier scan qui l’atteint
- la première exécution après une mise à jour définit uniquement le `mtime` des entrées existantes sur
  l’heure de Spoolman ; leur délai de 14 jours commence alors. Le fichier marqueur `.spoolman-time` dans le répertoire du cache indique que cette opération a eu lieu. Une entrée dont le `mtime` ne peut pas être défini est ignorée avec un avertissement, sans arrêter les autres
- sans en-tête `Date` exploitable dans les réponses (par exemple derrière un proxy
  qui le supprime), aucune entrée n’expire et le cache reste inchangé

Lorsque **Spoolman Card Cache Cleanup** est activé (par défaut), SpoolLink compare aussi le cache à Spoolman chaque fois que Klipper devient prêt. Les entrées dont la bobine a changé sont réécrites. Les entrées des cartes qui n’appartiennent plus à aucune bobine active sont supprimées, par exemple après l’archivage d’une bobine ou le déplacement d’une étiquette, afin qu’une telle carte ne corresponde pas à une ancienne bobine lorsque Spoolman est inaccessible. Une carte présente sur plusieurs bobines reste inchangée. Rien n’est modifié lorsque Spoolman ne peut pas être lu ou renvoie 1000 bobines ou plus. Le réglage est `cache_reconcile` dans la section `[spoolman]` de `extended2.cfg`.

Une carte non scannée pendant 14 jours n’est plus dans le cache. Si Spoolman est inaccessible lors de son prochain scan, elle ne peut pas être résolue hors ligne.

## Données du filament {#filament-data}

SpoolLink applique le fabricant, le matériau, la variante et les couleurs du filament Spoolman au canal de l’extrudeur.

### Variante {#variant}

Le champ supplémentaire `variant` du filament définit le sous-type. Lorsqu’il est vide, le sous-type est `Basic` pour les filaments Snapmaker et vide pour tous les autres fabricants. Saisissez `-` ou `none` pour laisser aussi le sous-type vide pour un filament Snapmaker.

Lorsque **Keep Tag Subtype** est activé (par défaut), un `variant` vide utilise le sous-type enregistré sur l’étiquette scannée, s’il existe. `variant`, `-` et `none` restent prioritaires. Le réglage est `keep_tag_subtype` dans la section `[spoolman]` de `extended2.cfg`.

### Couleurs {#colors}

L’imprimante stocke jusqu’à 5 couleurs. Les couleurs supplémentaires d’un filament Spoolman sont ignorées.

Lorsque **Spoolman Transparency and Gradients** est activé (par défaut), deux valeurs supplémentaires sont appliquées :

- **Transparence.** Spoolman stocke une couleur sous la forme `RRGGBB` ou `RRGGBBAA`, avec
  les deux derniers chiffres pour l’alpha. Elle est appliquée sous la forme `ALPHA`. Une couleur à 6 chiffres est opaque (`0xFF`). L’imprimante possède une valeur alpha par filament : un filament multicolore utilise donc l’alpha de sa première couleur.
- **Direction multicolore.** Le champ `multi_color_direction` de Spoolman définit
  `MULTI_MODE` : `1` (dégradé) pour `coaxial`, `0` (segment) pour `longitudinal` ou si non défini.

Lorsque l’option est désactivée, `ALPHA` vaut `0xFF` et `MULTI_MODE` vaut `0`. Le réglage est `extended_colors` dans la section `[spoolman]` de `extended2.cfg`.

## Protection contre les étiquettes en double {#duplicate-tag-guard}

Un lecteur RFID peut capter l’étiquette de la bobine dans l’emplacement voisin. Lorsque **Spoolman Duplicate Tag Guard** est activé (par défaut), SpoolLink ignore une étiquette déjà présente sur une autre tête d’outil et consigne un avertissement, afin que la bobine de la première ne soit pas affectée deux fois. Après le déplacement d’une bobine, son étiquette est reconnue une fois l’ancienne tête libérée. L’affectation manuelle d’une bobine n’est jamais bloquée.

La protection couvre les affectations de SpoolLink. Les données de filament stockées sur l’étiquette elle-même sont appliquées par Klipper et ne sont pas filtrées.

Désactivez-la pour affecter une bobine à plusieurs têtes avec la même étiquette. Le réglage est `duplicate_uid_guard` dans la section `[spoolman]` de `extended2.cfg`.

## Sélectionner une bobine dans Fluidd {#selecting-a-spool-in-fluidd}

Sélectionner une bobine dans le panneau Spoolman de Fluidd ou Mainsail définit la bobine active de Moonraker. Par défaut, SpoolLink rétablit celle de la tête d’outil active.

Lorsque **Assign Spool Selected in Fluidd** est activé (désactivé par défaut), la bobine sélectionnée est affectée à la tête active, comme avec `SET_SPOOL_ID` : les données du filament sont appliquées et l’étiquette de cette tête est liée à la bobine.

- Une bobine déjà présente sur une tête d’outil n’est pas affectée à une autre
- Effacer la bobine active ne libère pas la tête d’outil. Utilisez
  `SET_SPOOL_ID SPOOL_ID=0` ou Filament Manager
- Si la bobine ne peut pas être affectée, la bobine active redevient celle de la
  tête d’outil, et l’erreur figure dans `moonraker.log`

Le réglage est `fluidd_assign` dans la section `[spoolman]` de `extended2.cfg`.

## Synchronisation de l’emplacement {#location-mirroring}

Lorsque **Mirror Spoolman Location** est activé (sous **Settings > Integrations**, désactivé par défaut), SpoolLink synchronise l’emplacement Spoolman de chaque bobine avec la tête sur laquelle elle est chargée :

- Charger une bobine sur l’extrudeur `T<n>` définit son emplacement Spoolman sur
  `<printer> T<n>` (en remplaçant tout emplacement précédent, même défini manuellement). La colonne d’emplacement de Spoolman et toutes les applications Spoolman indiquent ainsi où se trouve physiquement la bobine, même lorsque OrcaSlicer est fermé et qu’une étiquette est scannée directement sur l’imprimante.
- Décharger une bobine efface son emplacement uniquement si celui-ci désigne encore
  cette tête (`<printer> T<n>`). Les emplacements définis manuellement, comme « Tiroir », une étagère ou l’emplacement d’une autre imprimante, sont conservés au déchargement.
- `print_task_config.filament_spool_id` reste la source de référence pour
  lire quelle bobine se trouve sur chaque tête ; cette fonction écrit uniquement la colonne d’emplacement de Spoolman. Toutes les écritures Spoolman sont effectuées au mieux : les échecs sont consignés et n’interrompent jamais une association.
- Lorsque la connexion à Spoolman revient, les emplacements des bobines chargées
  sont réécrits. Une bobine déchargée entre-temps conserve son ancien emplacement.

Le nom de l’imprimante correspond par défaut à son nom d’hôte. Saisissez-en un autre lors de l’activation du réglage ou laissez le champ vide pour revenir au nom d’hôte. Il est enregistré sous `printer_name`, dans `[spoolman]` de `extended2.cfg`. Comme cette fonction s’exécute dans Moonraker sur l’imprimante, elle couvre les scans RFID, `SET_SPOOL_ID` et les associations OrcaSlicer : le plugin OrcaSlicer u1control propose la même option ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), mais fonctionne uniquement lorsque OrcaSlicer est ouvert.

## Applications {#apps}

Pour les plugins OrcaSlicer et le matériel complémentaire compatibles avec ForgeU1 et Spoolman (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`), consultez [Plugins et outils complémentaires](plugins.md).

Applications communautaires compatibles avec SpoolLink, permettant de retrouver automatiquement la bobine lors du scan d’une étiquette au chargement du filament. Les applications sans prise en charge des étiquettes natives Spoolman figurent séparément parmi les [applications non compatibles](#not-supported-apps).

| Application | Auteur | Plateforme | Lecture | Prise en charge SpoolLink | Anciennes bobines | Étiquettes Spoolman | Source | Soutenir l’auteur |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([versions](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) ; ou compilation depuis les sources) | OpenSpool ; toute étiquette par UID (NTAG, Mifare Classic) | Implémentation de référence — lie les étiquettes aux bobines par UID et préremplit à partir des étiquettes OpenSpool | ✅ (voir notes) | ✅ (voir notes) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS (IPA des [versions](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest), installation via AltStore ou équivalent ; la compilation depuis les sources nécessite un compte Apple Developer payant pour le droit NFC) | OpenSpool ; toute étiquette par UID (NTAG uniquement — pas de Mifare Classic sur iOS) | Implémentation de référence — lie les étiquettes aux bobines par UID et préremplit à partir des étiquettes OpenSpool | ✅ (voir notes) | ✅ (voir notes) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool ; Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (décodage fabricant et préremplissage ; Bambu Lab et Creality nécessitent une clé par marque) ; toute étiquette par UID pour l’association | Lie les étiquettes aux bobines ; création et association de bobines, liaison de plusieurs étiquettes et association d’étiquettes fabricant | ✅ (voir notes) | ✅ (voir notes) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Code de parrainage Snapmaker : `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([bêta TestFlight](https://testflight.apple.com/join/Y4BmejQk) ; ou compilation depuis les sources) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE ; toute autre étiquette par UID (y compris Mifare Classic) | Lie les UID d’étiquettes aux bobines, y compris par UID seul pour Mifare Classic et les autres étiquettes autrement illisibles | – | ✅ (voir notes) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, voir notes) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([versions](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool ; Bambu Lab (avec clé fournie par l’utilisateur) ; anciennes étiquettes Spool Studio (pour conversion) ; toute étiquette par UID | Lie les étiquettes aux bobines par UID de carte NFC ; écrit des étiquettes OpenSpool compatibles Paxx12 et affiche l’état des têtes communiqué par l’imprimante | ✅ (voir notes) | ✅ (voir notes) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Lie les étiquettes aux bobines par UID à l’écriture et à la lecture, dans `card_uids` et, sous Spoolman 0.27.0+, comme étiquettes Spoolman natives ; écrit des étiquettes OpenSpool compatibles Paxx12 ; plusieurs étiquettes par bobine ; réutiliser une étiquette sur une autre bobine déplace son UID | ✅ (voir notes) | ✅ selon son auteur (voir notes) | Source fermée | — |

### Applications non compatibles {#not-supported-apps}

Ces applications ne prennent pas en charge les étiquettes natives Spoolman et stockent les liens uniquement dans `card_uids`. Elles fonctionnent uniquement lorsque [Stockage des UID de cartes](#card-uid-storage) est réglé sur **Card UIDs** (par défaut) et cessent de trouver les bobines après passage à **Spoolman native tags**.

| Application | Auteur | Plateforme | Lecture | Prise en charge SpoolLink | Anciennes bobines | Étiquettes Spoolman | Source | Soutenir l’auteur |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (ordinateur, lecteur NFC USB ACR122U ; [versions](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG) ; Mifare Classic par UID uniquement | Lie les étiquettes aux bobines (jusqu’à 2 étiquettes par bobine) | ✅ (voir notes) | **Non compatible** — `card_uids` uniquement | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Auto-hébergé (Windows ; [versions](https://github.com/MKloberg/3dmrp/releases/latest)), téléphone via Chrome sur Android | Toute étiquette par UID (sélection par scan Web NFC ; sans analyse du contenu) | Gestionnaire de parc d’impression — lie les étiquettes aux bobines, sélection par scan NFC ; contrôle aussi les voies AFC et le miroir de l’écran tactile U1 | – (voir notes) | **Non compatible** — `card_uids` uniquement | [GitHub](https://github.com/MKloberg/3dmrp) (source, sans licence) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Notes sur les applications {#app-notes}

- **Anciennes bobines** signifie que l’application convertit une ancienne étiquette en lien SpoolLink,
  pour que les bobines déjà étiquetées restent reconnues :
  - **Applications SpoolLink** (Android et iOS) — une étiquette scannée portant un
    `spool_id` OpenSpool est automatiquement liée à cette bobine.
  - **SpoolPainter** — une étiquette scannée portant un `spool_id` OpenSpool
    retrouve sa bobine et propose de l’associer à nouveau.
  - **SpoolTagger** — migre toute la bibliothèque Spoolman en une seule opération au
    démarrage.
  - **FilaSpool** — lit les étiquettes OpenSpool, OpenPrintTag et OpenTag3D ; lorsqu’une
    étiquette scannée porte un `spool_id` appartenant à l’une de ses
    bobines liées à Spoolman, son UID est enregistré sur cette bobine ; les étiquettes
    écrites auparavant n’ont donc pas besoin d’être réécrites. Les étiquettes sans `spool_id`
    (y compris OpenTag3D) sont lues pour leurs données de filament, mais pas liées.
  - **3DMRP** — écrit selon la convention actuelle depuis v0.8.1 ; les liens antérieurs
    sont mis à jour au prochain scan.
  - **Spool Studio** — la v3 convertit après confirmation les étiquettes écrites selon son ancien
    format spool-id (antérieur à SpoolLink) ; la v2 stable reste
    disponible pour les anciens firmwares antérieurs à SpoolLink.
- **Étiquettes Spoolman** signifie que l’application lit et écrit les étiquettes NFC/RFID natives
  de Spoolman (Spoolman v0.27.0 ou ultérieur) et continue donc de fonctionner lorsque [Stockage des UID de cartes](#card-uid-storage) est réglé sur **Spoolman native tags**. Sauf indication contraire, choisissez dans l’application le même stockage que sur l’imprimante : celle-ci n’en lit qu’un seul.
  - **Applications SpoolLink** (Android et iOS) — depuis v0.2.0, **Settings → Tag
    Storage** permet de choisir **Card UIDs** (par défaut) ou **Spoolman native tags** ;
    seul le stockage sélectionné est lu et modifié.
  - **SpoolPainter** — depuis v2.5.0, **Settings → Spoolman tag storage** permet de choisir
    **Card UIDs** (par défaut) ou **Spoolman native tags** ; seul le stockage sélectionné
    est lu et modifié. Le changement copie les liens vers le nouveau stockage et
    conserve les anciens.
  - **SpoolKid** — depuis v0.24, avec des interrupteurs distincts pour les deux stockages ; une
    étiquette native est prioritaire à la lecture et Settings peut copier les liens entre eux. Depuis
    v0.37, l’application active le stockage lu par l’imprimante et y copie les liens.
  - **Spool Studio** — depuis v3.1.0. Depuis v3.1.3, un réglage par serveur choisit
    les deux stockages (par défaut, une étiquette native étant prioritaire à la lecture), uniquement
    `card_uids` ou uniquement les étiquettes natives. Settings peut aussi copier les liens `card_uids`
    vers les étiquettes natives.
  - **FilaSpool** — avec Spoolman v0.27.0 ou ultérieur, écrit dans les deux stockages et
    fonctionne donc avec les deux réglages de l’imprimante. Cette information vient de son auteur ;
    l’application est à source fermée et n’a donc pas pu être vérifiée.
- **Source** : sauf pour FilaSpool, la dernière version de chaque application dispose
  d’un code source public.
  - **SpoolKid** — open source sous licence MIT jusqu’à v0.9, puis développé en privé.
    Le code source est à nouveau public depuis v0.34 (novembre 2026), désormais sous licence AGPL-3.0.
  - **3DMRP** — le dépôt est public, mais ne contient aucun fichier de licence.
- La prise en charge Android de 3DMRP correspond à son client mobile NFC basé sur Chrome (API
  Web NFC) ; le serveur de parc d’impression lui-même fonctionne uniquement sous Windows.
- Les applications qui écrivent des données de filament (matériau, couleur, températures) sur les étiquettes
  figurent dans [Format RFID et conception du lecteur](design/rfid.md#apps).

## Lecteurs externes {#external-readers}

Les lecteurs matériels communautaires envoient les étiquettes détectées au même webhook `filament_detect/set` que les lecteurs intégrés de l’imprimante. Pour qu’une étiquette retrouve une bobine Spoolman par UID, le lecteur doit signaler l’UID de chaque étiquette détectée, même s’il ne peut pas la lire autrement, comme [OpenRFID](design/rfid.md#enabling-openrfid) qui se rabat sur un signalement de l’UID seul lorsqu’une étiquette ne peut pas être analysée. Un appel sans `info` conserve la carte déjà présente dans l’emplacement. Pour vider l’emplacement, envoyez `info` et `"clear": 1` vides ; voir [Sémantique de définition](design/filament_detect.md#set-semantics).

| Projet | Auteur | Prise en charge SpoolLink | Source | Soutenir l’auteur |
|---------|--------|--------------------|--------|---------------------|
| Externe - wasikuss : [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Partielle — signale une étiquette uniquement si son contenu est un JSON OpenSpool valide ; les étiquettes illisibles, vierges ou au format fabricant ne sont jamais signalées et leurs bobines ne peuvent donc pas être retrouvées par UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Externe - baze : [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Complète — signale par défaut l’UID de chaque étiquette détectée (mode « UID seul ») ; peut passer en mode lecture complète, qui envoie aussi les métadonnées OpenSpool, mais ignore alors les étiquettes OpenSpool non valides | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Les détails matériels et de configuration des deux lecteurs figurent dans [Format RFID et conception du lecteur](design/rfid.md#readers).

## Commandes GCode {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Affecte une bobine Spoolman à un canal d’extrudeur. Lit l’UID de la carte RFID du canal, le lie à la bobine pour qu’un scan ultérieur la retrouve automatiquement, puis applique les métadonnées du filament au canal :

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Paramètre | Valeur par défaut | Description |
|-----------|---------|-------------|
| `LANE` | — | Nom de la voie (par exemple `E0`) ; résolu via [AFC-Lite](afc-lite.md) s’il est activé, sinon à partir du nom lui-même |
| `CHANNEL` | — | Indice du canal d’extrudeur (`0`-`3`), utilisé à la place de `LANE` |
| `SPOOL_ID` | `0` | Identifiant de bobine Spoolman ; `0` efface l’affectation et dissocie la carte du canal dans Spoolman pour que le prochain scan ne la réaffecte pas |

La macro est fournie par l’intégration Spoolman elle-même : elle est donc disponible dès que Spoolman est activé, avec ou sans AFC-Lite. Elle est omise lorsque AFC-Klipper-Add-On est installé (`AFC_utils.py` dans `extras` de Klipper), car celui-ci possède son propre `SET_SPOOL_ID`.

En tant que G-code, elle attend les commandes encore en cours, comme un chargement de filament. Le [point de terminaison d’affectation](#assign-endpoint) n’attend pas.

## Point de terminaison d’affectation {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) fait la même chose que `SET_SPOOL_ID` sans G-code et fonctionne donc aussi pendant le chargement d’un extrudeur. Filament Manager l’utilise.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Paramètre | Valeur par défaut | Description |
|-----------|---------|-------------|
| `channel` | — | Indice du canal d’extrudeur (`0`-`3`) |
| `spool_id` | — | Identifiant de bobine Spoolman ; `0` efface l’affectation et dissocie la carte |
| `card_uid` | `""` | UID de carte RFID en hexadécimal ; si vide, utilise la carte du canal |

Il renvoie `channel`, `spool_id` et le `card_uid` utilisé une fois la bobine appliquée, ou une erreur. Contrairement à `SET_SPOOL_ID SPOOL_ID=0`, l’effacement ne réinitialise pas la calibration du débit de l’extrudeur.

La bobine doit exister : si Spoolman ne renvoie pas la bobine demandée, rien n’est appliqué, même si la carte est liée à une autre bobine.

## Journal des pertes de bobine {#spool-drop-log}

Pour déterminer pourquoi une tête perd sa bobine, activez **Log Spoolman Spool Drops** (`log_spool_drops` dans la section `[spoolman]` de `extended2.cfg`, désactivé par défaut). Chaque fois que l’identifiant de bobine d’une tête devient `0`, y compris après un redémarrage de Klipper, une ligne est écrite dans `moonraker.log` :

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` est le canal (`0`-`3`) et `spool_id` la bobine qu’il possédait. Les autres valeurs sont celles au moment de la perte.

## Dépannage {#troubleshooting}

### Les mises à jour en direct de Spoolman ne fonctionnent pas dans Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd signale « Live updates from Spoolman aren't working » et Spoolman consigne `Refused a websocket handshake from an untrusted origin`. Le navigateur se connecte directement à Spoolman pour ces mises à jour, et Spoolman refuse les pages servies depuis une autre adresse.

Définissez `SPOOLMAN_CORS_ORIGIN` dans l’environnement de Spoolman avec l’adresse utilisée pour ouvrir Fluidd ou Mainsail, y compris `http://`, puis redémarrez Spoolman. Séparez plusieurs adresses par des virgules :

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` autorise toutes les adresses, ce qui permet à tout site web visité de lire et modifier vos données Spoolman. Utilisez-le uniquement sur un réseau de confiance. Voir [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Conflits connus {#known-conflicts}

- **Anciennes macros Spoolman antérieures à SpoolLink.** Si Spoolman a été auparavant
  configuré manuellement (par exemple une inclusion Klipper communautaire de type `spoolman_multi_tool` avec `CHANGE_SPOOL` et les macros associées) avant le passage à SpoolLink, ce fichier entre en conflit avec l’intégration et peut empêcher Klipper de démarrer avec une erreur telle que :

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Renommez ou supprimez l’ancienne inclusion (par exemple en ajoutant le suffixe `.bak`) avant d’activer Spoolman ici. Voir [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) pour un cas signalé et sa solution.

## Limites {#limitations}

- Spoolman doit être accessible depuis l’imprimante par HTTP.
- La création et l’affectation RFID nécessitent l’API v1 actuelle de Spoolman.
- Les vérifications de propriété des UID utilisent la même limite de 1000 bobines candidates que SpoolLink.
- Une carte scannée non liée à une bobine est signalée uniquement dans
  `moonraker.log`, pas dans la console Klipper.

Pour le format de transmission, les champs personnalisés et le flux entre composants, consultez les [notes de conception](design/spoolman.md). Pour l’état des voies AFC qui expose `spool_id`, voir [AFC-Lite](afc-lite.md).
