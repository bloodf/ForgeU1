---
title: "Interface tactile HelixScreen (expérimental)"
---

# Interface tactile HelixScreen (expérimental) {#helixscreen-touchscreen-gui-experimental}

Remplacez l’interface tactile Snapmaker d’origine par [HelixScreen](https://github.com/prestonbrown/helixscreen), une interface tactile Klipper tierce.

> **Remarque** : HelixScreen est téléchargé à la demande lorsque l’utilisateur le sélectionne. Consultez
> la [conception de l’intégration tierce](design/third_party.md) pour comprendre comment
> les composants externes sont gérés.

> **Avertissement** : cette fonctionnalité est expérimentale et remplace entièrement l’interface d’origine.
> Les fonctions de l’écran Snapmaker absentes d’HelixScreen ne sont pas disponibles
> lorsque celui-ci est sélectionné. Un seul réglage permet de revenir à l’interface d’origine.

## Options {#options}

- **snapmaker** - Interface tactile Snapmaker d’origine (par défaut)
- **helixscreen** - HelixScreen

## Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Snapmaker Components et sélectionnez HelixScreen sous Touchscreen GUI. Cela télécharge et installe HelixScreen (environ 46 Mo dans `/oem/apps/helixscreen`), puis redémarre l’imprimante pour appliquer le changement : l’interface n’est remplacée qu’au démarrage de `lmd`.

Sélectionner à nouveau Snapmaker supprime `/oem/apps/helixscreen` et redémarre ; revenir à HelixScreen le télécharge donc à nouveau.

## Configuration manuelle (avancé) {#manual-setup-advanced}

Nécessite un [accès SSH](ssh_access.md) à l’imprimante.

**Étape 1 :** téléchargez HelixScreen (connexion Internet requise) :

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Étape 2 :** modifiez `extended/extended2.cfg` et définissez `gui` :

```ini
[components]
gui: helixscreen
```

**Étape 3 :** redémarrez.

## Fonctionnement {#how-it-works}

L’interface d’origine est `/usr/bin/gui`, lancée et supervisée par `/usr/bin/lmd` depuis un chemin compilé dans le binaire : aucun script init ou lanceur ne peut être redirigé. Le hook `/etc/hooks/lmd.d/30-helixscreen.sh` monte donc le binaire `helix-screen` sur `/usr/bin/gui` par bind avant le démarrage de `lmd`, afin que `lmd` exécute et supervise HelixScreen exactement comme l’interface d’origine. Le binaire d’origine n’est jamais lancé ; il ne prend donc jamais le contrôle DRM et l’affichage est transmis correctement.

Le montage bind est appliqué à chaque démarrage de `lmd` et n’existe qu’en mémoire ; sélectionner `snapmaker` ou redémarrer sans ce réglage restaure donc le comportement d’origine sans opération sur le disque.

[Écran à distance](remote_screen.md) continue de fonctionner : HelixScreen effectue son rendu par DRM et n’écrit jamais dans le framebuffer capturé par `fb-http` ; il lui est donc demandé de recopier chaque image rendue dans `/dev/fb0`.

## Paramètres {#settings}

HelixScreen écrit ses paramètres, thèmes et affectations de bobines dans `printer_data/config/extended/helixscreen/` afin qu’ils survivent aux redémarrages et aux mises à niveau du firmware. Par défaut, il les conserverait dans son propre répertoire d’installation, remplacé à chaque téléchargement d’une nouvelle version.

Le répertoire est déplacé par `extended-recover` et supprimé par `full-recover` avec le reste de la configuration étendue : voir [Persistance des données](data_persistence.md).

## Détection des défauts par IA {#ai-defect-detection}

La détection des défauts par IA intégrée (`defect_detection.py` et le backend caméra `lmd`) reste active lorsque `gui: helixscreen` est sélectionné. Comme HelixScreen n’expose pas le menu des paramètres IA d’origine, activez ou désactivez la détection principale, la détection de spaghetti, les contrôles du plateau et la détection d’amas sur la buse dans Firmware Config (**AI Defect Detection**) ou via `/server/ai_detection/status` et `/server/ai_detection/config` (voir [API et contrats U1 Extended](u1_apis.md)).

## Limites connues {#known-limitations}

- **La caméra ne doit pas être réglée sur Disabled.** Dans ce cas, `lmd` ne démarre
  pas du tout, alors qu’il lance l’interface ; cela s’applique aussi à l’interface d’origine.
