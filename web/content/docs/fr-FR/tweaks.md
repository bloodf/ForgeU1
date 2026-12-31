---
title: "Ajustements Klipper"
---

# Ajustements Klipper {#klipper-tweaks}

Ajustements expérimentaux avancés de la configuration Klipper et des fonctions de l'imprimante. Ces paramètres sont configurés via l'interface web [Configuration du firmware](firmware_config.md). **Type de plateau chauffant** se trouve sous **Paramètres → Composants Snapmaker**, **Pause sécurisée en impression par objet** et **Traitement des objets pour le maillage adaptatif** sous **Paramètres → Préférences d'impression**, et les autres paramètres de cette page sous **Paramètres → Ajustements**. Les paramètres qui redémarrent Klipper sont bloqués pendant une impression active.

> **Avertissement** : ces fonctions expérimentales peuvent modifier des paramètres de bas niveau de l'imprimante. Utilisez-les avec prudence et surveillez attentivement votre imprimante après activation.

## Cartes mères avec la puce `gd32h757` {#mainboards-with-the-gd32h757-chip}

Certaines imprimantes ont une carte mère avec la puce `gd32h757`. Elles chargent `printer_v2.cfg` au lieu de `printer.cfg` et pilotent les moteurs X, Y et Z sans pilotes TMC. Pour vérifier, recherchez `Main MCU model:` dans le journal système.

Sur ces cartes mères, **TMC AutoTune**, **Courant TMC réduit**, **Accélération du ventilateur des pilotes** et **Vitesse maximale** sont masqués car ils sont conçus pour la carte mère TMC. AFC-Klipper-Add-On complet est aussi masqué. Les autres paramètres et vos propres fichiers dans `extended/klipper/` fonctionnent normalement.

Les fichiers dans `extended/klipper/` ne doivent pas utiliser `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` ou `[tmc2209 stepper_z]`, sinon Klipper ne démarrera pas. Si `tmc_autotune.cfg`, `tmc_current.cfg` ou `10_max_speed.cfg` y figure déjà, supprimez-le.

Consultez [Versions de l'imprimante](design/printer_versions.md) pour plus de détails.

## TMC AutoTune {#tmc-autotune}

Ajuste les registres du chopper SpreadCycle et de délai des pilotes de moteurs pas à pas TMC2240 X et Y.

Le firmware `2.2.0` d'origine exécute les pilotes TMC2240 X et Y en mode SpreadCycle (les seuils StealthChop et CoolStep ne sont pas activés) et applique `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` et `SLOPE_CONTROL=2` via `SET_TMC_FIELDS` après la prise d'origine. Comme les registres StealthChop (`driver_PWM_*`) et CoolStep (`driver_SE*`) n'ont aucun effet en mode SpreadCycle d'origine, `tmc_autotune.cfg` les omet et ne conserve que les paramètres SpreadCycle actifs (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` et `driver_IRUNDELAY`).

**Fonctionnement :**
- Augmente `driver_HEND` de la valeur d'origine `8` à `9` sur `stepper_x` et `stepper_y` (également repris par la macro `SET_TMC_FIELDS` après prise d'origine)
- Définit `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` et `driver_IRUNDELAY: 0`
- Conserve `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` et `driver_TPFD: 2` d'origine

**Risques :**
- Peut modifier la résonance des moteurs ou augmenter leur température
- Peut réduire le couple ou provoquer des pertes de pas sous forte charge
- Modifie des paramètres de pilote de bas niveau qui remplacent les valeurs d'origine

**Recommandation :**
- Relancez la calibration de compensation des vibrations des moteurs (input shaper / `SHAPER_CALIBRATE`) après activation ou désactivation de cet ajustement
- Surveillez la température des moteurs lors de la première utilisation
- Testez avec des impressions simples avant un travail de production
- Désactivez l'option si vous rencontrez des problèmes

**Configuration :** configurez sous **Paramètres → Ajustements → TMC AutoTune** dans l'interface web de configuration du firmware. Bloqué pendant une impression active.

## Accélération du ventilateur des pilotes {#driver-fan-boost}

**Paramètres → Ajustements → Accélération du ventilateur des pilotes** est désactivé par défaut. Sur les cartes mères TMC2240, cette option permet aux températures des pilotes X et Y d'augmenter la vitesse du ventilateur d'alimentation. Le pilote le plus chaud fixe un plancher de 40 % à 55 °C, qui monte à 100 % à 75 °C. Ce plancher disparaît sous 52 °C ou lorsque les deux températures sont indisponibles. Les règles de buse d'origine peuvent toujours demander une vitesse supérieure.

Exécutez `DRIVER_FAN_STATUS` dans la console Klipper pour voir les deux températures, l'accélération et la vitesse du ventilateur d'alimentation. Le ventilateur peut être plus bruyant lorsque les pilotes sont chauds.

## Courant TMC réduit {#tmc-reduced-current}

Réduit le courant de fonctionnement des moteurs pas à pas des axes X et Y de 1.2A à 1.0A.

**Fonctionnement :**
- Réduit le courant des moteurs des axes X et Y à 1.0A
- Réduit la chaleur produite par les moteurs
- Rend les moteurs moins bruyants

**Risques :**
- Peut provoquer des pertes de pas sous forte charge ou lors de déplacements rapides
- Peut entraîner des décalages de couches sur les impressions exigeantes
- Peut réduire la précision de positionnement sous forte accélération

**Recommandation :**
- Relancez la calibration de compensation des vibrations des moteurs (input shaper / `SHAPER_CALIBRATE`) après activation ou désactivation de cet ajustement
- Surveillez la qualité d'impression après activation
- Surveillez les décalages de couches ou les problèmes de positionnement
- Désactivez l'option si vous rencontrez des problèmes de déplacement

**Configuration :** configurez sous **Paramètres → Ajustements → Courant TMC réduit** dans l'interface web de configuration du firmware. Bloqué pendant une impression active.

## Vitesse maximale {#max-speed}

Augmente les limites de déplacement XY et accélère les changements d'outil. Seuls les paramètres de déplacement changent ; aucun registre de pilote de moteur pas à pas n'est modifié, donc la prise d'origine sans capteur n'est pas affectée.

Les deux niveaux font fonctionner l'imprimante au-delà des limites de mouvement prévues par Snapmaker : la colonne `Stock` ci-dessous correspond à la configuration nominale et toutes les valeurs à sa droite dépassent les spécifications de la machine. Ces valeurs ont été testées par la communauté, pas validées par le fabricant, et cette vitesse supplémentaire accroît l'usure.

Valeurs dérivées de [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Deux niveaux :**

| | Origine | Équilibré | Agressif |
|---|---|---|---|
| Vitesse XY maximale | 500 mm/s | 600 mm/s | 750 mm/s |
| Accélération maximale | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Vitesse de changement d'outil | 400 mm/s | 550 mm/s | 700 mm/s |
| Vitesse lente d'entrée au dock | 60 mm/s | 40 mm/s | 60 mm/s |
| Vitesse de prise au dock | 10 mm/s | 30 mm/s | 50 mm/s |
| Accélération du changement d'outil | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Choix :** commencez par `Balanced` et ne passez à `Aggressive` que lorsque les changements d'outil sont fiables. La vitesse d'entrée au dock de `Balanced` est volontairement inférieure à celle d'origine : ce mouvement est court, une approche légèrement plus lente est donc attendue et ne constitue pas une régression.

**Conditions requises :**
- Les positions des docks sont correctement calibrées
- La tension des courroies est correcte
- Input shaper est calibré pour votre imprimante (exécutez `SHAPER_CALIBRATE`)
- Les changements d'outil sont déjà fiables avec la configuration d'origine

**Risques :**
- Usure accélérée due au fonctionnement de l'imprimante au-delà de ses limites nominales
- Collisions avec les docks d'outils si leurs positions sont incorrectes
- Décalages de couches et pertes de pas sous forte charge
- Températures plus élevées des pilotes et moteurs
- Échos et autres défauts de qualité si input shaper n'est pas calibré

**Recommandation :**
- Calibrez complètement l'imprimante avant activation
- Commencez avec `Balanced` et une petite impression de test, puis surveillez les premiers changements d'outil
- Désactivez l'option en cas de problèmes d'alignement des docks ou de décalages de couches

**Remarque :** cet ajustement ne peut pas être combiné avec [Courant TMC réduit](#tmc-reduced-current) : le fonctionnement des moteurs X/Y à 1.0A avec ces limites de vitesse accrues n'a pas été testé. Firmware Config refuse cette combinaison et indique quel ajustement désactiver d'abord. [TMC AutoTune](#tmc-autotune) peut être utilisé avec Vitesse maximale ; les deux ne modifient plus de paramètre commun.

**Configuration :** cette fonction peut **uniquement** être configurée dans l'interface web de configuration du firmware. La configuration manuelle n'est pas prise en charge.

## Type de plateau chauffant {#heated-bed-type}

Sélectionne la configuration du plateau chauffant installé. La valeur par défaut est `Stock` ; ne sélectionnez `R3men Graphite Bed` que si ce plateau est installé.

**Fonctionnement :**
- Applique la définition de thermistance R3men et les paramètres du chauffage du plateau, dont une température maximale de 120°C
- Définit la butée et la position maximale de l'axe Z à 265 mm et limite les mouvements de stationnement à 260.5 mm
- Redémarre Klipper après modification de la sélection

**Remarque sur la thermistance :** les plateaux d'origine et R3men utilisent tous deux une thermistance NTC standard de 100K. La configuration R3men utilise une valeur bêta différente (`4157.62`) pour introduire un décalage intentionnel de mesure de température : le plateau chauffe donc plus que la température affichée. R3men a ajouté ce décalage pour aider les coins du plateau à atteindre la température cible et publie la valeur dans ses [instructions d'installation](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Calcul par rapport à la table du capteur d'origine :

| Affichée | Réelle |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C (limite) | 123.9°C |

R3men spécifie le plateau jusqu'à 130°C. La sélection de la configuration R3men est facultative, mais elle sélectionne `sensor_type: R3men_bed`, qui nécessite la définition de thermistance R3men. L'option R3men modifie aussi les paramètres du chauffage et de l'axe Z décrits ci-dessus.

Pour supprimer le décalage de valeur bêta tout en conservant les autres paramètres R3men :
1. Sélectionnez `R3men Graphite Bed` dans Configuration du firmware
2. Ouvrez `extended/klipper/r3men_bed.cfg` dans Fluidd ou Mainsail
3. Remplacez `sensor_type: R3men_bed` par `sensor_type: Generic 3950`
4. Enregistrez le fichier et redémarrez Klipper

`Generic 3950` est un type de thermistance intégré à Klipper et ne nécessite pas de définition personnalisée. Configuration du firmware ne peut pas sélectionner la thermistance séparément : sélectionner à nouveau `R3men Graphite Bed` écrase le fichier et restaure `sensor_type: R3men_bed` ; répétez donc la modification si nécessaire.

**Risques :**
- Sélectionner la configuration R3men pour un autre plateau applique les paramètres de chauffage et d'axe Z à un matériel inadapté
- Des paramètres incorrects du chauffage ou de l'axe Z peuvent rendre le chauffage ou le mouvement dangereux

**Recommandation :**
- Réglez **Printable height** sur 260.5 mm dans les paramètres d'imprimante du slicer. Le plateau R3men est plus épais et laisse moins de course en Z
- Confirmez que le plateau chauffant en graphite R3men est installé avant de le sélectionner
- Surveillez attentivement l'imprimante lors du premier chauffage du plateau et du premier déplacement de l'axe Z
- Lorsque vous remontez le plateau d'origine, sélectionnez `Stock` avant de chauffer ou de faire la prise d'origine. D'ici là, la limite de 120°C, le décalage de température et la hauteur Z de 265 mm restent actifs

**Configuration :** sélectionnez le plateau installé sous **Paramètres → Composants Snapmaker → Type de plateau chauffant** dans l'interface web de configuration du firmware. Confirmez l'avertissement. Klipper redémarre pour appliquer la sélection.

## Pause sécurisée en impression par objet {#print-by-object-safe-pause}

Empêche la tête de heurter les objets terminés plus hauts lors de la pause ou de la reprise d'une impression par objet.

**Fonctionnement :**
- Réinitialise `INNER_PAUSE.max_printed_z` à `0.0` dans `PRINT_START`
- Met à jour `max_printed_z` de façon monotone dans `SET_PRINT_STATS_INFO` chaque fois que le Z actuel dépasse la valeur enregistrée, afin que les slicers qui réinitialisent `CURRENT_LAYER` par objet n'effacent pas la hauteur suivie
- À la pause, abaisse le plateau de la plus grande valeur entre la descente d'origine de 5 mm et la distance nécessaire pour dégager `max_printed_z` plus le dégagement configuré (`2.0` mm par défaut ou `5.0` mm), avec une limite de `move_z_max_heigh`
- À la reprise, transmet `XY_FIRST=1` à `RESUME_BASE` afin que la tête se déplace horizontalement au-dessus de l'objet actif avant de relever le plateau
- Lorsque la valeur est `Disabled`, ignore le dégagement Z supplémentaire dans `INNER_PAUSE` et `XY_FIRST=1` dans `INNER_RESUME` afin de rétablir le comportement de pause et de reprise d'origine

**Options :**
- `Enabled — 2 mm clearance` (par défaut) : dégage l'objet imprimé le plus haut de 2 mm
- `Enabled — 5 mm clearance` : dégage l'objet imprimé le plus haut de 5 mm
- `Disabled` : utilise la descente de pause et le mouvement diagonal de reprise d'origine

**Configuration :** configurez sous **Paramètres → Préférences d'impression → Pause sécurisée en impression par objet** dans l'interface web de configuration du firmware. Bloqué pendant une impression active.

## Hooks du cycle de vie Klipper {#klipper-lifecycle-hooks}

Exécute les hooks `gcode_macro` personnalisés enregistrés avec les préfixes `_PRINT_START_`, `_PRINT_END_` et `_CANCEL_PRINT_` via l'extra Klipper `print_hooks` (`RUN_PRINT_HOOKS`). Consultez [Hooks d'impression Klipper](klipper_hooks.md) pour des exemples de macros.

**Fonctionnement :**
- Exécute les hooks correspondants par ordre alphabétique de nom de macro
- Isole chaque hook dans son propre gestionnaire d'erreurs : si un hook échoue, l'erreur est journalisée et affichée dans la console tandis que les autres hooks et la macro appelante continuent
- Exécute les hooks `_CANCEL_PRINT_` après `TURN_OFF_HEATERS` dans `CANCEL_PRINT` afin que les chauffages soient éteints avant tout hook d'annulation
- Protège les appels de hooks dans `fluidd.cfg` avec `{% if 'print_hooks' in printer %}` afin qu'une configuration absente ne provoque jamais d'erreur de commande inconnue

**Options :**
- `Enabled (Error-Isolated)` (par défaut) : définit `enabled: True` dans `extended/klipper/01_print_hooks.cfg`
- `Disabled` : définit `enabled: False` dans `extended/klipper/01_print_hooks.cfg` afin que tous les hooks de cycle de vie soient ignorés

**Configuration :** configurez sous **Paramètres → Ajustements → Hooks du cycle de vie Klipper** dans l'interface web de configuration du firmware. Bloqué pendant une impression active.

## Traitement des objets pour le maillage adaptatif {#object-processing-for-adaptive-mesh}

Active le traitement des objets dans le gestionnaire de fichiers Moonraker pour prendre en charge le maillage adaptatif.

**Fonctionnement :**
- Traite les fichiers gcode pour extraire les informations des objets
- Génère les limites pour le nivellement par maillage adaptatif
- Permet les paramètres et commandes d'impression par objet

**Risques :**
- Peut entraîner des traitements très longs pour les gros fichiers gcode (> 100MB)
- Peut entraîner des délais prolongés lors de l'envoi des fichiers
- Snapmaker Orca peut rester longtemps à 100 % lors de l'envoi des impressions
- Forte utilisation de mémoire pendant le traitement des fichiers
- Peut retarder le démarrage des impressions

**Important :**
- Activer ce paramètre seul ne suffit pas pour utiliser le maillage adaptatif
- Vous devez aussi mettre à jour le gcode de démarrage du slicer pour utiliser : `BED_MESH_CALIBRATE ADAPTIVE=1`
- Cela indique à Klipper de ne sonder que la zone où les objets seront imprimés

**Recommandation :**
- **Méthode préférée :** activez plutôt `Exclude Object` dans les paramètres du slicer
- Les étiquettes d'objets générées par le slicer sont plus fiables et ne nécessitent pas de traitement côté serveur
- N'activez le traitement des objets Moonraker que si votre slicer ne prend pas en charge l'exclusion des objets
- Désactivez l'option si vous imprimez souvent de gros fichiers gcode
- Surveillez les temps d'envoi des fichiers après activation
- Envisagez de diviser les grands modèles en impressions plus petites si le traitement est trop lent

**Configuration :** cette fonction peut **uniquement** être configurée dans l'interface web de configuration du firmware. La configuration manuelle n'est pas prise en charge.

## Forcer le nivellement automatique du plateau {#force-auto-bed-leveling}

Remplace la préférence de calibration du maillage du plateau afin que chaque impression effectue un maillage avant de commencer.

- **Forcer le maillage complet** : effectue un maillage complet du plateau avant chaque impression (`extended/klipper/bed_leveling_force.cfg`).
- **Forcer le maillage adaptatif** : ne sonde que la zone couverte par les objets imprimés (`extended/klipper/bed_leveling_adaptive_force.cfg`). Le maillage adaptatif nécessite l'activation de **Exclude Object** dans le slicer pour que Klipper reçoive les limites des objets ; sinon il revient à un maillage complet.
- **Désactivé** (par défaut) : suit la préférence d'impression Snapmaker normale.

Configurez sous **Paramètres → Préférences d'impression → Forcer la calibration du maillage du plateau**. Bloqué pendant une impression active.

## Forcer le timelapse {#force-timelapse}

Autorise `TIMELAPSE_START` à ignorer la préférence timelapse de Snapmaker et à enregistrer un timelapse chaque fois que le slicer appelle les macros timelapse (`extended/klipper/timelapse_force.cfg`).

Si votre slicer propose les deux méthodes, le mode traditionnel prend une image à chaque changement de couche. Le mode fluide gare d’abord la tête. Forcer l’enregistrement ne sélectionne aucune méthode et n’ajoute pas les macros manquantes.

Le G-code de votre slicer doit appeler `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` et `TIMELAPSE_STOP`.

Configurez sous **Paramètres → Préférences d'impression → Forcer le timelapse** (`disabled` par défaut). Bloqué pendant une impression active.

## Calibration intelligente du débit {#smart-flow-calibration}

Ignore la calibration du débit avant impression pour les têtes dont le filament chargé n'a pas été déchargé, retiré, modifié ou réaffecté depuis leur dernière calibration de débit réussie.

**Fonctionnement :**
- Suit l'état de la voie et la signature du filament (y compris `filament_spool_id` lorsqu'il est défini sur `print_task_config`, afin que les affectations directes SpoolLink invalident la voie)
- Exécute la validation des voies depuis `_PRINT_START_SMART_FLOW` et dans les enveloppes de calibration/préchauffage afin de fonctionner même lorsque les hooks du cycle de vie Klipper sont désactivés
- N'enregistre une voie comme valide que lorsque la calibration du débit réussit (`SUCCESS=1` depuis `flow_calibrator.py`), ce qui évite la mise en cache de valeurs par défaut de repli
- Utilise un lien symbolique `smart_flow_save_variables.cfg` distinct géré par `klipper.d/20-smart-flow-vars.sh`, qui n'ajoute pas `[save_variables]` lorsqu'une autre configuration active (par exemple `multiACE`) en définit déjà un
- Fournit les macros `SMART_FLOW_RESET` et `SMART_FLOW_MARK_VALID`, acceptant chacune un paramètre facultatif `EXTRUDER=0..3`

**Configuration :** configurez sous **Paramètres → Préférences d'impression → Calibration intelligente du débit** (`disabled` par défaut). Bloqué pendant une impression active.

## Refroidissement rapide de la buse {#fast-nozzle-cooldown}

Assistance expérimentale du ventilateur de refroidissement des pièces pour le refroidissement final de la buse avant la prise d'origine précise en Z. Activez-la sous **Paramètres → Préférences d'impression → Refroidissement rapide de la buse**. Elle est désactivée par défaut et le réglage est bloqué pendant une impression.

Dans le G-code de démarrage de votre slicer, trouvez le dernier `M109` de la buse active après `FINELY_CLEAN_NOZZLE_STAGE_2` et avant `G28 Z` précis. Remplacez uniquement cette attente par `FAST_NOZZLE_COOLDOWN S=<temperature>`, en conservant la consigne du slicer. Par exemple, remplacez `M109 S130` par `FAST_NOZZLE_COOLDOWN S=130`. Conservez les deux étapes de nettoyage de la buse, les commandes du ventilateur auxiliaire et toutes les étapes de prise d'origine et de sondage.

La commande exécute l'attente `M109` d'origine à la même température. Lorsque le réglage est activé, elle fait aussi fonctionner le ventilateur de refroidissement des pièces pendant le refroidissement et restaure sa vitesse précédente environ 5 °C au-dessus de la consigne. L'option de configuration `settle_margin` de `[fast_nozzle_cooldown]` définit cette marge en °C. Laissez les autres commandes `M109` en place, y compris les attentes de changement d'outil et de calibration du débit.

## Commandes du ventilateur d'extraction {#exhaust-fan-controls}

Ajoute des commandes facultatives de verrouillage manuel et de vitesse minimale pour le ventilateur d'extraction du purificateur pendant les modes de conservation de chaleur de l'enceinte.

**Fonctionnement :**
- **Verrouillage manuel du ventilateur d'extraction** : lorsqu'un mode d'enceinte est actif, une commande manuelle de vitesse sur `exhaust_fan` (y compris `0%`) ou via `control/purifier` est maintenue jusqu'au retour du mode à l'état inactif, à l'arrêt de l'impression ou à l'exécution de `SET_PURIFIER EXHAUST_LOCK=0`. Si l'enceinte atteint une température critique, le ventilateur passe quand même à pleine vitesse et l'alarme de température critique met l'impression en pause
- **Vitesse minimale du ventilateur d'extraction** : maintient le ventilateur d'extraction à `10%`, `20%` ou `30%` au lieu de `0%` en modes de préchauffage et d'enceinte chaude lorsque le verrouillage manuel est inactif

**Configuration :** configurez sous **Paramètres → Préférences d'impression → Verrouillage manuel du ventilateur d'extraction** et **Vitesse minimale du ventilateur d'extraction** (`disabled` et `0%` par défaut). Bloqué pendant une impression active.

## Étapes au démarrage de l’impression {#print-start-steps}

Les profils U1 d’OrcaSlicer appellent trois commandes du firmware d’origine au début d’une impression. Elles agissent sur les têtes que l’impression utilise. L’imprimante les lit dans le fichier, les commandes fonctionnent donc de la même façon que vous lanciez l’impression depuis OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca ou l’écran tactile.

| Commande | Effet |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Saisit chaque tête une fois, environ 5 secondes par tête |
| `SM_PRINT_AUTO_FEED` | Charge le filament présent dans le chargeur mais pas dans la tête |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Purge 20 mm de filament à la première utilisation d’une tête, environ 15 secondes par tête |

Le profil mixte `0.4+0.6 nozzle` d’OrcaSlicer ne contient pas ces commandes. Pour les utiliser, copiez le G-code de démarrage et de changement de filament du profil 0,4 mm.

Chaque commande a un réglage sous **Paramètres → Préférences d’impression**, activé par défaut. Bloqué pendant une impression active.

| Réglage | Désactivé |
|---|---|
| Vérification des têtes au démarrage | Une tête qui ne peut pas être saisie se révèle à sa première utilisation pendant l’impression |
| Charger le filament au démarrage | L’impression se met en pause à la première utilisation d’une tête non chargée. La reprise après une fin de filament charge toujours la nouvelle bobine |
| Purge à la première utilisation | Les premières lignes de chaque tête peuvent être trop fines |

Avec la purge désactivée, la buse ne chauffe pas non plus jusqu’à la température d’impression puis ne refroidit pas pour celle-ci avant l’impression, ce qui prend environ une minute. Un G-code de démarrage qui extrude avant le premier `G28 Z` n’est pas modifié.

## Capteur de température de la carte mère {#mainboard-temperature-sensor}

Ajoute une entrée `[temperature_sensor Mainboard]` utilisant le capteur `temperature_host` de Klipper pour afficher la température du processeur principal sur le tableau de bord.

- Limites : `0` à `100` °C (Klipper s'arrête au-dessus de `100` °C)
- Configurez sous **Paramètres → Ajustements → Capteur de température de la carte mère** (`disabled` par défaut). Bloqué pendant une impression active.

## Accélération Z {#z-acceleration}

Remplace `[printer] max_z_accel` de la valeur d'origine `500` mm/s² par `300`, `200` ou `100` mm/s² pour des sauts Z moins bruyants.

- Configurez sous **Paramètres → Ajustements → Accélération Z** (`stock` par défaut). Bloqué pendant une impression active.

## Délai d'inactivité {#idle-timeout}

Remplace `[idle_timeout] timeout` de la valeur d'origine `5` minutes (`300` s) par `10`, `20`, `30` ou `60` minutes (`600`, `1200`, `1800` ou `3600` s).

- Configurez sous **Paramètres → Ajustements → Délai d'inactivité** (`stock` par défaut). Bloqué pendant une impression active.

## Résolution des arcs {#arc-resolution}

Remplace `[gcode_arcs] resolution` de la valeur d'origine `0.5` mm par `0.1` mm pour une segmentation plus fine des arcs (utilise légèrement plus de CPU hôte sur les mouvements d'arc denses).

- Configurez sous **Paramètres → Ajustements → Résolution des arcs** (`stock` par défaut). Bloqué pendant une impression active.

## Graphiques Input Shaper {#input-shaper-graphs}

Active `[resonance_tester] debug: 1` afin que `SHAPER_CALIBRATE` et `TEST_RESONANCES` écrivent des résumés CSV de shaper, ainsi que des graphiques PNG si `matplotlib` est installé dans Python.

- L'activation vérifie `python3` pour `matplotlib` et indique si la sortie PNG est disponible
- Inclut le correctif Klipper `14_resonance_tester_debug_shapers.patch` afin que `debug: 1` ne déclenche plus un arrêt `TypeError` pendant `TEST_RESONANCES`
- Configurez sous **Paramètres → Ajustements → Graphiques Input Shaper** (`disabled` par défaut). Bloqué pendant une impression active.

## Comment configurer {#how-to-configure}

1. Ouvrez l'interface web de l'imprimante (Fluidd ou Mainsail)
2. Accédez à **Firmware Config** dans le menu
3. Accédez à **Paramètres → Ajustements**
4. Sélectionnez l'option souhaitée pour chaque ajustement
5. Confirmez le dialogue d'avertissement si demandé
6. Klipper redémarrera automatiquement pour appliquer les modifications

Les modifications prennent effet immédiatement après le redémarrage de Klipper (aucun redémarrage système requis).

## Détails techniques {#technical-details}

Ces ajustements fonctionnent en ajoutant, mettant à jour ou supprimant des fichiers de configuration dans `/oem/printer_data/config/extended/` :
- `klipper/01_print_hooks.cfg` - Paramètre d'activation ou désactivation des hooks du cycle de vie Klipper (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - Lien symbolique de surcharge de pause sécurisée en impression par objet (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, absent pour la valeur par défaut de 2 mm)
- `klipper/smart_flow_calibration.cfg` et `klipper/smart_flow_save_variables.cfg` - Macros de calibration intelligente du débit et lien symbolique `[save_variables]` protégé
- `klipper/fast_nozzle_cooldown.cfg` - active l'assistance du ventilateur pour `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` et `klipper/purifier_exhaust_min_*.cfg` - Surcharges du verrouillage et de la vitesse minimale du ventilateur d'extraction
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - Ajustements Klipper facultatifs
- `klipper/tmc_autotune.cfg` - Paramètres SpreadCycle de TMC AutoTune
- `klipper/tmc_current.cfg` - Paramètres de courant réduit
- `klipper/10_max_speed.cfg` - Limites de vitesse maximale et vitesses de changement d’outil (les deux niveaux s’installent dans ce même fichier)
- `klipper/r3men_bed.cfg` - Paramètres du chauffage de plateau en graphite R3men et de l’axe Z
- `moonraker/object_processing.cfg` - Paramètres de traitement des objets Moonraker
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - étapes de démarrage d’impression désactivées

Ces fichiers sont automatiquement inclus par la configuration principale de l’imprimante s’ils existent. Les modifications manuelles peuvent être écrasées par l’interface Configuration du firmware.

La définition de la thermistance R3men est fournie séparément par le firmware et incluse dans la configuration Klipper.
