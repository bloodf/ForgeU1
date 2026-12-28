---
title: "Implémentation simplifiée AFC-Lite"
---

# Implémentation simplifiée AFC-Lite {#afc-lite-stub-implementation}

**EXPÉRIMENTAL** : cette fonctionnalité est expérimentale et peut être supprimée à tout moment sans préavis.

## Vue d'ensemble {#overview}

Couche de compatibilité légère simulant [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) pour activer les panneaux AFC dans Fluidd/Mainsail. Elle fournit uniquement un état et ne contrôle pas le matériel AFC réel.

## Pourquoi cette fonction existe {#why-this-exists}

Pour permettre la gestion des extrudeurs U1 via l’interface `Fluidd/Mainsail`.

## Fonctionnalités {#what-it-provides}

**Intégration de l’état :**

- Points de terminaison d’état compatibles AFC pour l’interface Fluidd/Mainsail
- Associe les 4 extrudeurs U1 aux voies AFC (E0-E3)
- Affiche les informations de filament de `print_task_config`
- Boîte de dialogue de démarrage d’impression Fluidd avec sélection de voie par outil (Moonraker fournit les métadonnées
  `filament_weights` et `filament_colors` ; réanalysez les métadonnées des fichiers envoyés avant la mise à jour)

**Macros :**

- `CHANGE_TOOL` - encapsule `AUTO_FEEDING`
- `LANE_UNLOAD` - encapsule `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - encapsule `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - encapsule `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - encapsule `SET_PRINT_EXTRUDER_MAP`

## Limites {#limitations}

**Non pris en charge :**

- Intégration Spoolman (prévue pour une future version)
- Suivi des filaments et bases de données
- Configuration des voies de fin de filament
- Association d’un extrudeur à plusieurs outils logiques
- Matériel AFC (hubs, tampons, dispositifs physiques)

**Contraintes techniques :**

- Aucun paramètre de configuration AFC.cfg ne s’applique à AFC-Lite
- Modifier via AFC le filament chargé par RFID (couleur, matériau, etc.) n’est pas pris en charge et produit une erreur
- Modifier le poids n’est pas pris en charge ; le poids est fixé à 1000 g
- Modifier la voie de fin de filament n’est pas pris en charge
- Toutes les opérations sur les filaments utilisent le `AUTO_FEEDING` natif de l’U1
- Signalement d’état uniquement, sans contrôle AFC réel

## Activation et désactivation {#enablingdisabling}

> **AFC Lite et AFC-Klipper-Add-On complet ne peuvent pas être activés en
> même temps.** Activer le module complet désactive d’abord AFC Lite ;
> activer AFC Lite alors que le module complet est actif est refusé :
> désactivez d’abord le module complet.

Activez-le dans les paramètres Fluidd/Mainsail sous **Integrations > AFC Lite via Fluidd/Mainsail**, ou manuellement :

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Pour désactiver :

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Exemples {#examples}

**Synchronisation Snapmaker Orca :**

![Synchronisation AFC Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Réaffectation des outils :**

![Réaffectation des outils AFC](images/afc_tools.gif)

## Voir aussi {#see-also}

- [Intégration Spoolman](spoolman.md) — recherche automatique de bobines, liaison par UID de carte et suivi de la bobine active via le composant SpoolLink
