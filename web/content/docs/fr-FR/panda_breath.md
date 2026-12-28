---
title: "Chauffage d’enceinte DragonBreath et Panda Breath"
---

# Chauffage d'enceinte {#chamber-heater}

La Snapmaker U1 peut piloter un chauffage d’enceinte externe via Klipper, en utilisant la carte [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) avec l’un de ces deux firmwares :

- **[DragonBreath](#dragonbreath) — recommandé.** Firmware ouvert communautaire installé
  sur la carte Panda Breath. Activement maintenu, doté d’un modèle de sécurité sur l’appareil et retenu comme solution standard par ce firmware.
- **[Panda Breath](#panda-breath).** Firmware d’origine BIQU, piloté via son
  API WebSocket.

Dans les deux cas, il s’agit d’un chauffage d’enceinte PTC de 300 W avec filtration d’air HEPA et au charbon, présenté à Klipper comme un `heater_generic` standard. Les commandes de température d’enceinte du slicer (`M141`/`M191`) fonctionnent donc directement. **Un seul peut être activé à la fois.**

Si vous possédez déjà un Panda Breath, une [migration](#migrating-from-panda-breath-no-usb) sans USB permet de le convertir en DragonBreath par Wi-Fi.

## Risques et garantie {#risks-and-warranty}

> Ces informations s’appliquent aux **deux** chauffages d’enceinte : elles découlent de l’utilisation d’une
> enceinte chaude sur l’U1, et non d’un appareil particulier.

### Garantie {#warranty}

L’installation et l’utilisation d’un chauffage d’enceinte augmentent considérablement les températures maintenues à l’intérieur de l’enceinte. Cela accélère l’usure de l’électronique, des moteurs et d’autres composants au-delà de leurs conditions nominales. Les dommages attribuables à une contrainte thermique accrue ont peu de chances d’être couverts par la garantie. **Utilisation à vos risques.**

### Surchauffe de la carte mère {#motherboard-overheating}

La marge thermique de la carte mère de l’U1 est insuffisante pour maintenir des températures d’enceinte élevées. Des cas documentés de surchauffe de la carte mère ont provoqué des échecs en cours d’impression. Le processeur principal RK3562 commence à réduire sa fréquence à 85 °C, ce qui dégrade les performances temps réel de Klipper et provoque des erreurs de mouvement ou de communication.

**Un refroidissement actif supplémentaire de la carte mère est nécessaire avant d’utiliser un chauffage d’enceinte.**

Solutions de refroidissement imprimables disponibles sur MakerWorld :

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — couvre toute la carte mère, y compris le processeur principal RK3562 (**recommandé**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — refroidit uniquement les pilotes de moteurs pas à pas ; ne couvre **pas** le processeur principal RK3562 et ne suffit pas à lui seul.

Voir aussi : [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — discussion communautaire sur d’autres modifications de ventilation (à évaluer).

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) est un firmware ouvert communautaire pour la carte Panda Breath. Il pilote le même chauffage PTC et le même ventilateur de filtration, ajoute un modèle de sécurité sur l’appareil (contrôles des capteurs, limitation de la consigne, réduction de puissance de l’élément, arrêt en cas de surchauffe, ventilation de refroidissement et chien de garde des communications) et s’intègre à Klipper comme un `heater_generic`.

> ⚠️ **Sécurité.** DragonBreath pilote un chauffage **alimenté par le secteur** et est fourni
> **sans garantie**. Une défaillance peut provoquer une surchauffe, un incendie ou des dommages. Utilisation à vos risques
> et **ne le laissez jamais fonctionner sans surveillance.** Un refroidissement supplémentaire de la carte mère est nécessaire — voir
> [Risques et garantie](#risks-and-warranty).

## Prérequis {#prerequisites}

1. **Installez un refroidissement de la carte mère** — voir [Risques et garantie](#risks-and-warranty).
2. Une carte Panda Breath **dotée du firmware DragonBreath et configurée** sur
   votre réseau — voir [Configuration de l’appareil](#device-setup), ou [migrez](#migrating-from-panda-breath-no-usb) un Panda Breath existant.
3. Un **bail DHCP statique** pour l’appareil DragonBreath — Klipper s’y connecte par son adresse IP
   à chaque impression ; son adresse IP ne doit donc pas changer.

## Activation {#enabling}

Dans l’interface web Firmware Config à l’adresse `http://<printer-ip>/firmware-config/`, ouvrez **Integrations → PandaBreath / DragonBreath Chamber Heater** et choisissez **DragonBreath (Recommended)**.

Vous devrez :

- lire et accepter l’avertissement en saisissant **`I UNDERSTAND`**, et
- saisir l’**adresse IP** de l’appareil DragonBreath.

L’activation écrit la configuration Klipper et redémarre Klipper. Elle ne modifie **pas** l’appareil : DragonBreath maintient sa propre connexion à l’imprimante (voir [Utilisation](#usage)), donc l’appareil doit déjà être flashé et configuré.

> Si un Panda Breath est actuellement activé, les deux sont mutuellement exclusifs : réglez
> d’abord l’option sur **Disabled**, ou utilisez
> [Migrer vers DragonBreath](#migrating-from-panda-breath-no-usb).

![Paramètre du chauffage d’enceinte DragonBreath](screenshots/dragonbreath-setting.png)

## Migration depuis Panda Breath (sans USB) {#migrating-from-panda-breath-no-usb}

Si un Panda Breath est déjà configuré, Firmware Config propose l’action **Migrate to DragonBreath** pour le convertir par Wi-Fi, sans USB ni flash manuel :

1. Elle installe le firmware DragonBreath fourni dans l’emplacement OTA **inactif** de la carte
   et redémarre dessus. Le firmware d’origine reste dans l’autre emplacement : la modification est donc **réversible**.
2. Les paramètres Wi-Fi et Moonraker sont **conservés** depuis la configuration d’origine au
   premier démarrage ; l’appareil rejoint donc votre réseau sans nouvelle configuration.
3. La liaison Panda est supprimée et la configuration Klipper DragonBreath est écrite
   à sa place.

![Migrer vers DragonBreath](screenshots/dragonbreath-migrate.png)

Pour revenir en arrière, redémarrez l’appareil sur son emplacement d’origine : **Settings → Maintenance → Boot inactive slot** sur l’appareil. Cette méthode fonctionne jusqu’à ce qu’une mise à jour du firmware DragonBreath écrase cet emplacement.

## Configuration de l’appareil {#device-setup}

Si vous ne migrez pas, configurez directement l’appareil :

1. **Flashez DragonBreath.** Dans l’interface web Panda Breath **d’origine**, ouvrez **Firmware
   Update** et envoyez `dragonbreath-<version>.bin` depuis les [versions DragonBreath](https://github.com/plastikman/DragonBreath/releases). Le firmware d’origine l’écrit dans l’emplacement inactif et redémarre dessus.
2. **Wi-Fi.** DragonBreath reprend vos identifiants Wi-Fi depuis la configuration
   d’origine au premier démarrage. S’il ne peut pas se connecter (par exemple si le réseau a changé), il lance un point d’accès **`DragonBreath_XXXX`** (mot de passe **`987654321`**) ; connectez-vous-y pour ouvrir automatiquement la page de configuration, ou accédez à `http://192.168.4.1`.
3. **Source de contrôle.** Sur la page **`/setup`** de l’appareil (également dans le portail du point d’accès), réglez
   **Control source** sur **Klipper / Moonraker** (valeur par défaut) et saisissez l’hôte Moonraker de votre imprimante. Il s’agit d’un choix unique : les autres sources (Bambu, Home Assistant, Klipper-MQTT) sont mutuellement exclusives.
4. **DHCP statique.** Réservez l’adresse IP de l’appareil ; Klipper s’y connecte par IP à chaque
   impression.

Pour la documentation complète de l’appareil, consultez le [dépôt DragonBreath](https://github.com/plastikman/DragonBreath).

## Fichier de configuration {#configuration-file}

L’activation écrit une configuration de connexion que vous gérez :

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Modifiez-la dans Fluidd/Mainsail ou par SSH pour changer l’adresse IP ou le port, puis redémarrez Klipper :

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` n’est nécessaire que si vous définissez un **jeton de contrôle** sur l’appareil (stocké dans la
  NVS de l’appareil) ; Klipper l’envoie comme en-tête `X-DragonBreath-Auth`. Laissez-le en commentaire si vous n’en avez pas configuré.
- Le chauffage lui-même est défini dans un fichier **géré par le firmware**
  (`dragonbreath_heater.cfg`), inclus automatiquement. **Ne le modifiez pas** : il est écrasé lors des mises à niveau du firmware. Il limite la consigne d’enceinte réglable à **70 °C**, limite stricte imposée par le firmware DragonBreath.

## Utilisation {#usage}

DragonBreath apparaît dans Fluidd/Mainsail comme chauffage d’enceinte (`heater_generic dragonbreath`) avec une commande de filtration. Utilisez le G-code standard :

| Commande | Effet |
|---------|--------|
| `M141 S45` | Définit la consigne d’enceinte à 45 °C |
| `M191 S45` | Définit la consigne d’enceinte à 45 °C et attend qu’elle soit atteinte |
| `M141 S0` | Éteint le chauffage d’enceinte |

Dans votre slicer, définissez la température d’enceinte du profil de filament comme d’habitude : les commandes `M141`/`M191` du G-code de démarrage sont traitées automatiquement. Pour les exemples de macro de démarrage, l’ordre plateau/enceinte et le piège de l’ordre des commandes OrcaSlicer, consultez [Utilisation du chauffage d’enceinte](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Ventilateur de filtration.** Le ventilateur est une simple sortie marche/arrêt (`output_pin dragonbreath_filter`) : commandez-le avec `SET_PIN PIN=dragonbreath_filter VALUE=1` (marche) / `VALUE=0` (arrêt). Par sécurité, l’appareil refuse de l’**allumer** pendant le chauffage ou le refroidissement ; son **arrêt** est toujours autorisé.

**Fonctionnement du contrôle.** Il n’existe pas de mode automatique ou manuel distinct. Klipper transmet la consigne et maintient un « bail » avec signal périodique auprès de l’appareil ; DragonBreath maintient cette consigne de façon autonome sur son propre contrôleur et **verrouille le chauffage à l’arrêt si Klipper s’arrête ou plante** (chien de garde des communications). L’enceinte suit les commandes de votre slicer ou de vos macros, avec l’appareil comme sécurité de repli.

### Commande native {#native-command}

| Commande | Description |
|---------|-------------|
| `DRAGONBREATH_RESET` | Efface un défaut verrouillé de l’appareil DragonBreath |

## Désactivation {#disabling}

Réglez **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. La configuration Klipper est supprimée et Klipper redémarre. Le firmware de l’appareil n’est pas restauré : voir [Migration depuis Panda Breath](#migrating-from-panda-breath-no-usb) pour redémarrer la carte sur le firmware d’origine.

## Dépannage {#troubleshooting}

**Klipper affiche une erreur de chauffage ou un échec `verify_heater`.** DragonBreath est un chauffage lent dont les mesures ont une résolution de 1 °C ; la configuration gérée utilise déjà des fenêtres `verify_heater` assouplies. Si l’erreur persiste, vérifiez le Wi-Fi entre l’imprimante et l’appareil.

**Appareil inaccessible.** Définissez un bail DHCP statique et utilisez l’adresse IP dans `dragonbreath.cfg` ; mDNS peut manquer de fiabilité.

**Chauffage verrouillé à l’arrêt pendant l’impression.** L’appareil coupe le chauffage si la liaison Klipper ne répond plus (chien de garde des communications). Vérifiez la stabilité du Wi-Fi, puis effacez le défaut verrouillé avec `DRAGONBREATH_RESET`.

**Accès bloqué ou réseau perdu.** Sur l’appareil, maintenez **Power + Auto pendant 5 s** pour effacer son réseau et sa configuration et revenir au point d’accès de configuration. Le firmware reste intact et le chauffage est coupé.

**Échec d’impression ou redémarrage de l’imprimante lors de longues impressions à haute température.** Cela indique une surchauffe de la carte mère. Voir [Surchauffe de la carte mère](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Intègre le [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) avec son firmware **d’origine**. Ce firmware utilise une analyse de l’API WebSocket Panda Breath et présente l’appareil comme un `heater_generic` Klipper standard : les commandes de température d’enceinte du slicer (`M141`/`M191`) fonctionnent donc directement.

> Si vous configurez un nouvel appareil ou souhaitez utiliser la solution maintenue, préférez
> [DragonBreath](#dragonbreath).

## Prérequis {#prerequisites-1}

1. **Installez un refroidissement de la carte mère** — voir [Risques et garantie](#risks-and-warranty).
2. Appareil Panda Breath équipé du firmware **v1.0.3 ou v1.0.4**. (La v1.0.4 ajoute uniquement une
   interface MQTT Home Assistant facultative ; le contrôle WebSocket utilisé par cette intégration reste inchangé, donc les deux versions fonctionnent ici de manière identique.)
3. **Baux DHCP statiques** pour l’imprimante et l’appareil Panda Breath sur votre
   routeur. L’adresse IP de l’imprimante est enregistrée dans l’appareil Panda Breath pendant la configuration et ne doit pas changer au redémarrage. Klipper se connecte au Panda Breath par adresse IP à chaque impression.
4. Éteignez et rallumez le Panda Breath, puis attendez au moins 5 secondes avant l’activation.

## Activation {#enabling-1}

Activez-le dans l’interface web Firmware Config sous **Integrations → PandaBreath / DragonBreath Chamber Heater → Panda Breath**.

Pendant la configuration, l’interface web demande l’adresse IP du Panda Breath et lie automatiquement l’appareil à l’imprimante.

Le mode Panda Auto chauffe l’enceinte jusqu’à la consigne sous Klipper, puis confie le maintien et le refroidissement au mode automatique natif du Panda (firmware v1.0.3 ou v1.0.4 requis). Un ancien **mode manuel** exclusivement `heater_generic` existe également, mais il est masqué : il est moins sûr si l’appareil ou le réseau devient inaccessible pendant l’impression et n’est pas recommandé.

## Fichier de configuration {#configuration-file-1}

Après activation, un fichier de configuration est placé à cet emplacement :

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Pour modifier l’adresse IP ou le port, modifiez directement ce fichier dans Fluidd/Mainsail ou par SSH :

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Redémarrez Klipper après l’enregistrement.

## Utilisation {#usage-1}

Une fois activé, le Panda Breath apparaît comme chauffage d’enceinte dans Fluidd/Mainsail. Utilisez les commandes G-code standard pour le piloter :

| Commande | Effet |
|---------|--------|
| `M141 S45` | Définit la consigne d’enceinte à 45 °C |
| `M191 S45` | Définit la consigne d’enceinte à 45 °C et attend qu’elle soit atteinte |
| `M141 S0` | Éteint le chauffage d’enceinte |

Dans votre slicer, définissez la température d’enceinte du profil de filament comme d’habitude : les commandes `M141`/`M191` du G-code de démarrage sont traitées automatiquement.

### Chauffer le plateau et l’enceinte ensemble {#heating-the-bed-and-chamber-together}

Pour utiliser le plateau pendant le chauffage de l’enceinte, démarrez d’abord le plateau dans le G-code de démarrage de la machine, puis définissez la consigne d’enceinte avec `M141`, qui n’attend pas :

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` est le paramètre substituable OrcaSlicer pour la température d’enceinte. `M191` attend : rien de ce qui suit ne s’exécute avant que l’enceinte soit chaude. Si votre G-code contient un `M191` avant ces lignes, le slicer l’a ajouté : désactivez l’option de contrôle de température d’enceinte dans le profil de filament, sinon le plateau reste éteint jusqu’à ce que l’enceinte soit chaude.

### Attente du refroidissement {#waiting-for-cool-down}

Si l’enceinte est plus chaude que la consigne au début d’une impression, `M191` attend son refroidissement. Pour démarrer immédiatement, réglez **Integrations → Panda Breath Cool-Down Wait** sur **Disabled** dans Firmware Config. Ce réglage apparaît lorsque Panda Breath est activé. L’attente du chauffage de l’enceinte reste inchangée.

Des matériaux comme le PLA peuvent ramollir et provoquer un bouchage dans une enceinte chaude ; laissez donc l’attente activée si vous les imprimez après une impression chauffée.

### Commandes natives {#native-commands}

Des commandes supplémentaires permettent de contrôler directement l’appareil :

| Commande | Paramètres | Description |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Active ou désactive le mode automatique natif Panda |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Démarre le cycle natif de séchage du filament |
| `PANDA_BREATH_DRY_STOP` | — | Arrête le cycle de séchage actif |

## Désactivation {#disabling-1}

Désactivez via **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. L’appareil est automatiquement dissocié de l’imprimante et le fichier de configuration est supprimé.

## Dépannage {#troubleshooting-1}

**Klipper affiche une erreur de chauffage ou un échec verify_heater**

Le Panda Breath est un chauffage externe lent dont les mesures ont une résolution de 1 °C. La configuration `verify_heater` par défaut utilise des fenêtres étendues de contrôle du gain et d’erreur pour éviter les faux positifs. Si les erreurs persistent, vérifiez la connexion Wi-Fi entre l’imprimante et le Panda Breath.

**Appareil inaccessible à `PandaBreath.local`**

La résolution mDNS peut manquer de fiabilité. Définissez un bail DHCP statique et utilisez directement l’adresse IP dans `panda_breath.cfg`.

**Échec d’impression ou redémarrage de l’imprimante lors de longues impressions à haute température**

Cela indique une surchauffe de la carte mère. Consultez [Surchauffe de la carte mère](#motherboard-overheating) pour les solutions de refroidissement.

---

## Documentation associée {#related-documentation}

- [Configuration du firmware](firmware_config.md) — activez le chauffage d’enceinte depuis l’interface web sous Integrations
- [Inclusions personnalisées pour Klipper et Moonraker](klipper_includes.md) — personnalisez davantage les fichiers `dragonbreath.cfg` / `panda_breath.cfg` générés
- [DragonBreath](https://github.com/plastikman/DragonBreath) — firmware de l’appareil, modèle de sécurité et configuration
- [Utilisation du chauffage d’enceinte](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — méthodes de contrôle et conseils pour le G-code de démarrage du slicer
