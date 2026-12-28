---
title: "Guide de configuration des étiquettes NFC et de Spoolman"
---

# Guide de configuration des étiquettes NFC et de Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>par [ni4223](https://github.com/ni4223)</sub>

Placez une étiquette NFC sur une bobine : l’imprimante la reconnaît dès son chargement et renseigne la marque, le matériau et la couleur, tandis que [Spoolman](https://github.com/Donkie/Spoolman) suit la quantité de filament restante.

**Vous voulez uniquement que l’imprimante reconnaisse vos bobines ?** Spoolman n’est pas nécessaire. Suivez la section 1, puis, dans la section 3, réglez Filament Detection sur OpenRFID et laissez Spoolman Integration désactivé. Passez ensuite directement à la [section 5](#5-writing-tags-without-spoolman).

## Sommaire {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Activer Spoolman et la détection de filament](#3-enable-spoolman-and-filament-detection)
- [4. Écrire les étiquettes avec l’application](#4-writing-tags-with-the-app)
- [5. Écrire les étiquettes sans Spoolman](#5-writing-tags-without-spoolman)
- [6. Gestionnaire de filament](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Téléchargez le firmware depuis la [page des versions ForgeU1](https://github.com/bloodf/ForgeU1/releases). Ouvrez **Assets** et téléchargez le fichier se terminant par `_upgrade.bin`, d’environ 260 Mo. Ignorez les fichiers de code source.

Pour l’intégration OrcaSlicer avec les profils RFID et Spoolman, consultez [Plugins et outils complémentaires](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Pour ce guide, ForgeU1 (ou upstream v1.6.0 ou ultérieur) est nécessaire.***

![Fichiers de la version GitHub](screenshots/github-releases.png)

### Installation du firmware {#installing-the-firmware}

Consultez le [guide d’installation](install.md).

Pendant que vous êtes devant l’imprimante, activez le mode avancé. Il est désactivé par défaut et nécessaire pour accéder ensuite à la page des paramètres. Sur l’écran tactile, ouvrez **Settings**, puis **Maintenance** :

![Settings, avec Maintenance en évidence](screenshots/advanced-mode-1-maintenance.png)

Ouvrez ensuite **Advanced Mode**, activez-le et redémarrez l’imprimante :

![Maintenance, avec Advanced Mode en évidence](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Ignorez cette étape si vous voulez uniquement que l’imprimante reconnaisse vos bobines ; voir la remarque en haut de page.

Spoolman est une base de données de vos filaments. Il ne fait pas partie du firmware : vous l’exécutez vous-même. J’utilise un Raspberry Pi, mais un NAS, un ancien ordinateur portable, un mini-PC ou votre ordinateur de bureau convient aussi. La seule véritable exigence est qu’il soit allumé pendant l’impression, sinon l’imprimante ne peut rien consulter.

Configurez-le maintenant, avant de continuer, à l’aide du [guide d’installation de Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). Vous obtiendrez une page web à l’adresse `http://<server-ip>:7912`. Revenez ici une fois cette étape terminée.

L’imprimante communique avec Spoolman sur votre réseau : elle doit donc pouvoir y accéder, pas seulement votre ordinateur portable. Attribuez aussi une adresse IP fixe à cette machine ou réservez-lui une adresse sur votre routeur : si l’adresse change, l’imprimante cesse de trouver vos bobines sans avertissement.

## 3. Activer Spoolman et la détection de filament {#3-enable-spoolman-and-filament-detection}

Ouvrez `http://<printer-ip>/firmware-config/` dans un navigateur. L’adresse IP de l’imprimante figure dans les paramètres réseau de l’écran tactile et ressemble à `192.168.1.50`. Si la page ne se charge pas, le mode avancé n’est pas encore activé : revenez à la section 1.

![Recherche de l’adresse IP de l’imprimante](screenshots/printer-ip.png)

Dans Firmware-config, ouvrez **Settings** > **Integrations**.

![Paramètres de Firmware Config](screenshots/snapmaker-components.png)

**Filament Detection.** Réglez cette option sur **OpenRFID**. Elle lit bien plus de formats d’étiquettes que le lecteur d’origine, notamment les étiquettes d’usine Bambu, Elegoo, Creality et autres. Voir [Format RFID et conception du lecteur](design/rfid.md).

**AFC Lite via Fluidd/Mainsail.** Réglez cette option sur **Enabled**. Elle affiche les quatre voies dans Fluidd ou Mainsail et indique où chaque bobine est chargée. Voir [AFC-Lite](afc-lite.md).

**Spoolman Integration.** Réglez cette option sur **Enabled** et saisissez l’adresse Spoolman de la section 2, avec `http://` et le port :

```
http://192.168.1.100:7912
```

L’imprimante vérifie qu’elle peut joindre Spoolman avant d’enregistrer. En cas d’erreur, l’adresse est incorrecte ou Spoolman n’est pas en cours d’exécution. Une fois la vérification réussie, Klipper et Moonraker redémarrent et sont de nouveau disponibles en quelques secondes. Il n’est pas nécessaire de redémarrer l’imprimante.

## 4. Écrire les étiquettes avec l’application {#4-writing-tags-with-the-app}

Achetez des étiquettes **NTAG215** ou **NTAG216**.

***La bobine SnapSpeed fournie avec l’U1 possède déjà une étiquette Snapmaker : vous pouvez donc vérifier la lecture et l’association avant de recevoir vos étiquettes.***

Les étapes ci-dessous utilisent mon application [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

D’autres applications communautaires offrent une fonction similaire ; elles sont répertoriées sur la [page des applications communautaires](spoolman.md#apps).

### Connecter l’application à Spoolman {#point-the-app-at-spoolman}

Ouvrez **Settings**, collez votre adresse Spoolman et appuyez sur **Save**.

### Étiqueter une nouvelle bobine {#tag-a-new-spool}

1. Renseignez la **marque**, le **matériau** et la **couleur**.
2. Placez une étiquette vierge contre le téléphone.

La bobine est créée dans Spoolman et l’étiquette est écrite en une seule opération.

### Étiqueter une bobine déjà présente dans Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. Ouvrez le sélecteur de bobine et saisissez une recherche. Vous pouvez rechercher par matériau, marque ou couleur
   indifféremment.
2. Sélectionnez la bobine, puis placez votre étiquette contre le téléphone.

| Paramètres | Nouvelle bobine | Recherche |
|---|---|---|
| ![Paramètres SpoolPainter, URL Spoolman](screenshots/spoolpainter-settings.png) | ![Écran principal SpoolPainter](screenshots/spoolpainter-main.png) | ![Recherche dans le sélecteur de bobine](screenshots/spoolpainter-search.png) |

### Placer une étiquette sur chaque face {#put-a-tag-on-each-side}

Le lecteur se trouve dans le boîtier de l’imprimante : une étiquette ne peut être lue que si elle lui fait face. Après la première écriture, l’application propose d’en associer une autre.

*Les étiquettes peuvent être réutilisées sans dissociation préalable. Si l’étiquette appartient déjà à une autre bobine, l’application vous le demande lors de l’écriture et la réaffecte.*

### Étiquettes des fabricants {#vendor-tags}

Les étiquettes Bambu, Snapmaker, QIDI, Anycubic, Elegoo et Creality sont lues et remplissent le formulaire. Leur association utilise l’UID : rien n’est écrit sur la puce.

Bambu et Creality nécessitent d’abord une configuration unique par marque dans **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. Écrire des étiquettes sans Spoolman {#5-writing-tags-without-spoolman}

Spoolman n’est pas nécessaire pour faire reconnaître les bobines. Laissez l’adresse Spoolman vide dans **Settings** : les sélecteurs de bobine et de filament disparaissent et seuls les champs de filament restent visibles.

Renseignez-les, appuyez sur **Write to NFC** et placez une étiquette contre le téléphone. L’imprimante lit les informations de filament directement sur l’étiquette. Vous perdez les fonctions Spoolman : inventaire et suivi du poids restant.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. Gestionnaire de filaments {#6-filament-manager}

Ouvrez `http://<printer-ip>/filament/` pour voir ce que l’imprimante considère comme chargé. Une carte par extrudeur affiche la marque, le matériau et la couleur détectés, ainsi qu’un badge indiquant leur origine : l’étiquette, Spoolman ou une saisie manuelle.

![Gestionnaire de filament](screenshots/filament-manager.png)

**Read spool tags** relit les quatre canaux, ce qui est utile après le changement d’une bobine pour vérifier son étiquette. Si Spoolman est connecté, chaque carte comporte aussi un bouton **⊕ Spool** permettant de choisir une bobine manuellement.
