---
title: "Accès cloud à distance (expérimental)"
---

# Accès cloud à distance (expérimental) {#cloud-remote-access-experimental}


Contrôlez votre imprimante à distance à l’aide de fournisseurs d’accès cloud.

> **Remarque** : les fournisseurs cloud sont téléchargés à la demande lorsque l’utilisateur les active. Voir la [conception de l’intégration tierce](design/third_party.md) pour les détails de gestion des composants externes.

> **Avertissement** : cette fonctionnalité est expérimentale. Les services cloud consomment davantage de processeur et de mémoire, ce qui peut affecter la qualité ou la fiabilité des impressions en cours. Il est recommandé de surveiller attentivement les performances du système.

## Fournisseurs pris en charge {#supported-providers}

- **none** - Accès cloud désactivé (par défaut)
- **octoeverywhere** - Accès à distance via [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Accédez à votre imprimante à distance depuis n’importe où
- Détection des échecs d’impression par IA et notifications
- Diffusion webcam et timelapse
- Ne nécessite ni redirection de port ni configuration VPN

### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Remote Access et sélectionnez OctoEverywhere sous Cloud Provider. Le plugin OctoEverywhere est automatiquement téléchargé et installé, puis les instructions de liaison du compte sont affichées.

### Configuration manuelle (avancé) {#manual-setup-advanced}

**Étape 1 :** téléchargez OctoEverywhere (connexion Internet requise) :
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Étape 2 :** modifiez `extended/extended2.cfg` et définissez `cloud` :
```ini
[remote_access]
cloud: octoeverywhere
```

**Étape 3 :** démarrez le service cloud :
```bash
/etc/init.d/S99cloud restart
```

**Étape 4 :** liez votre compte en téléchargeant `octoeverywhere.log` depuis Mainsail ou Fluidd pour trouver l’URL de liaison. Ouvrez-la dans votre navigateur pour lier l’imprimante à votre compte OctoEverywhere.com.

**Besoin d’aide ?** Consultez [l’assistance OctoEverywhere pour Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
