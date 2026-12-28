---
title: "Anycubic ACE via multiACE"
---

# Anycubic ACE via multiACE {#anycubic-ace-via-multiace}

Cette intégration expérimentale est fournie dans le profil ForgeU1 `extended-multiace` (inclus dans les versions ForgeU1 et les builds `rolling`). Le paquet du fournisseur multiACE n’est téléchargé que lorsqu’il est sélectionné dans Firmware Config ; il n’est pas inclus dans l’image du firmware.

Cette intégration empaquette [multiACE](https://github.com/decay71/multiACE), l’implémentation Anycubic ACE upstream créée par [Decay (@decay71)](https://github.com/decay71) et développée avec ses contributeurs. Le paquet U1 d’origine a été créé par `@paxx12` ; l’implémentation ACE upstream est l’œuvre des auteurs de multiACE.

Cette intégration fixe une version publiée de multiACE pour la validation matérielle sur l’image `extended-multiace`. Les premiers tests sur imprimante ont confirmé qu’un ACE 2 Pro peut atteindre l’état prêt après correction d’un problème de permissions du périphérique série ; les opérations sur le filament et le comportement de reconnexion sont encore en cours de test. L’intégration reste expérimentale même si la version du fournisseur est une version normale.

multiACE suit le modèle général des autres applications tierces facultatives de ForgeU1 : la version du fournisseur est fixée dans les sources du firmware, téléchargée à la demande et vérifiée par une somme SHA256.

## Activation {#enable-it}

1. Installez l’image `extended-multiace` depuis [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases).
2. Ouvrez **Firmware Config**, puis **Integrations**.
3. Réglez **multiACE Integration** sur **Enabled**.
4. Confirmez l’action et laissez l’imprimante redémarrer.

Les canaux ForgeU1 `stable` et `rolling` comprennent tous deux une image `extended-multiace` correspondante.

Supprimez toute copie de multiACE installée séparément ou démarrée manuellement avant d’activer cette option. Deux copies ne doivent pas être actives simultanément : elles pourraient toutes deux tenter de fournir les mêmes modules Klipper ou le même port web.

Pour l’adaptateur testé avec l’ACE 2 Pro (identifiant USB `1a86:7523`), ajoutez `v2_extra_usb_ids: 1a86:7523` sous la section `[ace]` existante dans `/home/lava/printer_data/config/extended/ace.cfg`. Le réglage par défaut n’accepte volontairement pas tous les adaptateurs série génériques comme ACE. ForgeU1 installe une règle udev persistante pour cet identifiant USB précis, afin que le compte `lava` puisse ouvrir le périphérique série après le démarrage et la reconnexion USB. La même règle couvre aussi l’adaptateur quatre ports CH9104 (identifiant USB `1a86:55d5`) utilisé pour les chaînes en série. Vérifiez ce comportement après installation de cette modification ; l’imprimante de test nécessitait auparavant une correction manuelle unique des permissions avant que l’ACE atteigne l’état prêt.

Lors de l’activation de multiACE, ForgeU1 vérifie si le paquet installé diffère de la version fixée et revue du firmware et le met à niveau si nécessaire. Si multiACE est déjà activé, l’action rapide **Upgrade pinned multiACE package** effectue la même mise à niveau puis redémarre.

La première installation installe également les dépendances web contraintes du fournisseur dans le paquet MultiACE versionné. Cela peut prendre plus de temps que les démarrages suivants et nécessite que l’imprimante puisse télécharger le paquet et ses dépendances. Les dépendances survivent ainsi au redémarrage sans nécessiter le mode de persistance de débogage du firmware.

## Ce que ForgeU1 gère {#what-forgeu1-manages}

Le firmware gère la frontière d’intégration tandis que le fournisseur gère le comportement ACE :

- L’URL exacte de la version du fournisseur et sa somme SHA256 sont fixées dans la
  définition du paquet du firmware.
- La version est installée sous `/oem/apps/multiace/` avec un lien `latest`.
- Les modules Klipper du fournisseur sont montés en lecture seule sur leurs chemins d’origine uniquement
  lorsque `components ace: multiace` est sélectionné.
- Les fichiers d’origine ne sont pas écrasés. Désactiver le composant supprime les
  montages et restaure les chemins d’origine au prochain démarrage de Klipper.
- La configuration persistante est conservée sous
  `/home/lava/printer_data/config/extended/multiace/`.
- La configuration du fournisseur est liée au répertoire habituel des inclusions Klipper étendues
  uniquement lorsque l’intégration gérée est activée.
- L’interface web est servie via l’origine authentifiée de Fluidd ou Mainsail à
  `/multiace/` ; son backend écoute uniquement sur localhost.
- Le paquet géré du fournisseur désactive l’installation et la désinstallation autonomes,
  la mise à jour autonome et le changement de mode par copie de fichiers. Les changements de mode d’exécution multiACE vers tête restent disponibles. ForgeU1 gère les mises à niveau du paquet au moyen de la version et de la somme de contrôle revues et fixées.
- ForgeU1 conserve un nettoyage idempotent des anciennes macros de mise à jour dans les
  configurations persistantes créées par l’ancienne archive de test ; il ne transmet pas l’ancien indicateur d’environnement de désactivation des mises à jour. Le paquet géré du fournisseur est livré sans ces macros et impose lui-même le mode géré.

L’intégration utilise le marqueur indépendant de la plateforme `.multiace-managed` dans son répertoire d’état persistant. La PR de paquet géré de Decay définit ce contrat fournisseur :

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (le répertoire contenant `printer.cfg`,
  `/home/lava/printer_data/config` sur l’U1)
- `MULTIACE_PRINTER_DATA`

Le marqueur et les chemins permettent à multiACE de distinguer une installation gérée par la plateforme de son installation autonome sans lier le code fournisseur à des chemins ou noms propres au firmware. ForgeU1 transmet le contrat à cinq variables au service web géré et conserve les chemins U1 par défaut du fournisseur pour Klipper.

## Désactivation ou suppression {#disable-or-remove-it}

Dans Firmware Config, réglez **multiACE Integration** sur **Disabled** et confirmez le redémarrage. Le service ForgeU1 arrête l’interface web, supprime les montages du fournisseur et le paquet téléchargé. La configuration ACE persistante est volontairement conservée pour être inspectée ou réutilisée si l’intégration est réactivée.

Si un paquet est présent mais ne peut pas être activé, le hook d’activation échoue en mode fermé : il démonte les montages partiels du fournisseur et laisse les chemins Klipper d’origine disponibles. Un fichier conflictuel ou un port web fournisseur déjà occupé est traité comme une erreur au lieu de remplacer silencieusement une autre installation.

## Version fixée et portée actuelles {#current-pin-and-scope}

ForgeU1 fixe la version multiACE `2.01.1` issue de la [préversion `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (correctif de `release1.99`), compilée depuis le commit source [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). L’URL exacte de l’archive gérée et sa somme SHA256 sont fixées dans la définition du paquet ; l’installateur ne suit pas une version `latest` mouvante ni une branche non vérifiée. Cette version inclut le tunnel Gen 1, l’assistant de précontrôle web et les modules Klipper séparés (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` et autres) comme fichiers requis du paquet géré. ForgeU1 monte chacun d’eux par bind dans l’arborescence Klipper `extras`.

Lorsque multiACE est activé, `filament_feed_ace.py` et `extruder_ace.py` remplacent `filament_feed.py` et `extruder.py` : ces correctifs ForgeU1 sont donc inactifs :

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (uniquement le bloc `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- la limite `preload_length` plus élevée de `39-feature-filament-feeders`

L’archive gérée `v2.01.1` fournit `tools/merge_ace_cfg.py` ; ForgeU1 invoque donc l’assistant du fournisseur lors de l’actualisation du paquet pour fusionner les nouvelles options du modèle dans un `ace.cfg` utilisateur existant.

Cette intégration est un brouillon destiné aux tests matériels. La structure du paquet, la vérification de la somme de contrôle, la syntaxe shell et les tests de la frontière gérée côté fournisseur ont été vérifiés ; le chargement et le déchargement ACE, les changements d’outil, la récupération et le comportement lors d’impressions longues nécessitent encore des tests sur une imprimante connectée.

Signalez les problèmes de protocole ACE, de détection d’appareil et de comportement de l’interface multiACE dans le suivi des problèmes multiACE à https://github.com/decay71/multiACE/issues. Signalez les problèmes de paquet firmware, de sélection de composant, de permissions d’appareil et d’activation dans le suivi ForgeU1 à https://github.com/bloodf/ForgeU1/issues.

L’image `extended-multiace` est distincte du profil AFC ; aucune image ne combine les deux.
