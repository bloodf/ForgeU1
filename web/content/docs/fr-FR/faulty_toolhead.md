---
title: "Contournement d'une tête défectueuse"
---

# Contournement d'une tête défectueuse {#faulty-toolhead-bypass}

Ce firmware ajoute deux options de récupération dans Firmware Config pour les imprimantes Snapmaker U1 ayant une tête endommagée :

- **Contourner la thermistance** : pour l'erreur `0003-0523-0000-0002`, lorsqu'une tête possède un
  MCU actif communiquant par USB mais une thermistance défectueuse. Basé sur le guide officiel Snapmaker : https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Contourner le MCU (déconnecté)** : lorsque le MCU d'une tête est lui-même hors service ou
  que son câble USB est entièrement déconnecté, de sorte que Klipper ne peut plus communiquer avec lui. Klipper d'origine considère cela comme fatal pour toute l'imprimante : sans ce contournement, une carte de tête hors service bloque les quatre têtes. Ce réglage redirige le `[mcu]` de cette tête vers un simulateur logiciel (voir [Simulateur de MCU de tête](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) au lieu de la carte réelle, afin que Klipper puisse quand même démarrer.

## Avertissement {#warning}

Les deux contournements servent uniquement à permettre le démarrage de l'imprimante et l'utilisation des autres têtes jusqu'au remplacement ou à la reconnexion de la pièce endommagée.

- **Contourner la thermistance** : ne chauffez pas et n'imprimez pas avec la tête défectueuse tant que
  le contournement est activé.
- **Contourner le MCU (déconnecté)** : le moteur pas à pas et le chauffage de la tête sont
  entièrement inertes tant que ce contournement est activé : elle ne peut plus du tout se déplacer, extruder ou chauffer ; il ne s'agit pas seulement de ne pas la chauffer. **Avant l'activation, placez la tête dans son dock ou retirez-la de l'imprimante. Avec ce contournement, Klipper la considère toujours comme rangée.**
- Désactivez à nouveau le contournement une fois la réparation terminée.

## Configuration {#configure}

1. Activez le mode avancé sur l'écran de l'imprimante.
2. Ouvrez `http://<printer-ip>/firmware-config/`.
3. Accédez à **Paramètres -> Dépannage**.
4. Utilisez la ligne de chaque tête concernée :
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` ou `Faulty Toolhead 4`.
5. Remplacez **Normal** par **Contourner la thermistance** sur cette ligne (MCU actif,
   thermistance défectueuse) ou **Contourner le MCU (déconnecté)** (MCU hors service ou câble débranché).
6. Firmware Config redémarre le simulateur de tête (le cas échéant) et
   Klipper automatiquement.

Pour annuler ce réglage après remplacement de la pièce défectueuse, remettez la ligne de chaque tête concernée sur **Normal**.

## Modifications apportées par le contournement de la thermistance {#what-bypass-thermistor-changes}

Pour la tête sélectionnée, la surcharge :

- réaffecte la température de l'extrudeur `sensor_pin` à `PC5`
- augmente le `max_temp` de l'extrudeur à `999`
- définit le `max_power` de l'extrudeur à `0.000001` car Klipper rejette `0`
- définit le `heater_temp` du ventilateur de refroidissement de buse correspondant à `999`
- définit le `fan_speed` du ventilateur de refroidissement de buse correspondant à `0`
- remplace la dernière entrée `stepped_temp_table` de `260, 0.9` par `260, 0`

Correspondance des têtes :

- Tête 1 -> `[extruder]` et `[heater_fan e0_nozzle_fan]`
- Tête 2 -> `[extruder1]` et `[heater_fan e1_nozzle_fan]`
- Tête 3 -> `[extruder2]` et `[heater_fan e2_nozzle_fan]`
- Tête 4 -> `[extruder3]` et `[heater_fan e3_nozzle_fan]`

## Modifications apportées par le contournement du MCU (déconnecté) {#what-bypass-mcu-disconnected-changes}

Pour la tête sélectionnée, la surcharge :

- redirige `serial` de `[mcu eN]` vers un processus simulateur de MCU factice au lieu
  du périphérique série USB physique (absent)
- redirige le capteur de dock `pin` de `[park_detector extruderN]` vers le simulateur,
  afin que la tête soit considérée comme rangée même lorsqu'elle a été physiquement retirée de l'imprimante (évite l'erreur « Toolhead Swapping Anomaly ... detached »)
- augmente le `max_temp` de l'extrudeur à `999`
- définit le `max_power` de l'extrudeur à `0.000001` car Klipper rejette `0`
- définit le `heater_temp` du ventilateur de refroidissement de buse correspondant à `999`
- définit le `fan_speed` du ventilateur de refroidissement de buse correspondant à `0`
- remplace la dernière entrée `stepped_temp_table` de `260, 0.9` par `260, 0`

Correspondance des têtes :

- Tête 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Tête 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Tête 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Tête 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Consultez [Simulateur de MCU de tête](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) pour comprendre le fonctionnement du simulateur.

## Note d'implémentation {#implementation-note}

Déduction à partir du guide officiel et du `printer.cfg` d'origine de la U1 :

- Le guide officiel indique de remplacer le suffixe de broche du capteur de température par `PC5`.
- Les configurations U1 d'origine utilisent des noms de broches MCU propres à chaque tête (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Ce firmware implémente donc la réaffectation sous la forme `e0:PC5`, `e1:PC5`,
  `e2:PC5` ou `e3:PC5` pour la tête sélectionnée.

La surcharge active est installée dans :

```text
/oem/printer_data/config/extended/klipper/
```

Modèle de nom de fichier :

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Une seule surcharge est active par tête à la fois : passer de **Contourner la thermistance** à **Contourner le MCU (déconnecté)** ou inversement supprime le fichier marqueur de l'autre surcharge. Des têtes différentes peuvent avoir des contournements différents activés simultanément.
