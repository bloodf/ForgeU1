---
title: "Demander à l'IA"
---

# Demander à l'IA {#ask-ai}

Ask AI est un panneau expérimental de dépannage pour la Snapmaker U1. Il affiche un instantané de l’imprimante en lecture seule et de courts guides issus de la documentation ForgeU1. Ces guides fonctionnent sans accès Internet ni modèle de navigateur.

## Activer le panneau {#enable-the-panel}

1. Ouvrez **Firmware Config → Settings → Integrations**.
2. Activez **Ask AI (Experimental)** lorsque l’imprimante est inactive.
3. Rechargez Fluidd, Mainsail ou Firmware Config et ouvrez **Ask AI**.

Le réglage est désactivé par défaut. Désactivez-le et rechargez les onglets ouverts de l’imprimante pour retirer le panneau.

## Trouver des conseils locaux {#find-local-guidance}

Posez une question sur une impression en pause, une erreur de tête, un flux de caméra, une première couche ou une étiquette RFID. Choisissez **Find local guidance** pour vérifier l’imprimante dans l’onglet actuel. Une question vide fournit un instantané et peut suggérer un guide pour une impression en pause ou échouée.

L’instantané comprend l’état d’impression, la tête active et les températures mesurées et cibles des chauffages. Une mesure inférieure à la consigne peut correspondre à une montée en température normale. Comparez-la à la tendance en direct sur le tableau de bord. En cas d’erreur, notez le code complet affiché sur l’écran de l’imprimante.

Les guides reconnaissent les mots-clés dans la langue du panneau et en anglais. À l’état `standby`, Klipper ne signale aucune impression en cours. Un étalonnage peut encore être en cours.

Lorsque Web Authentication est activé, connectez-vous avant d’utiliser le panneau. Si Moonraker ou Klipper ne peut pas fournir l’état, les guides locaux restent disponibles une fois le panneau chargé.

## Interroger le modèle du navigateur {#ask-the-browser-model}

**Ask on-device AI** transmet la question, l’instantané assaini et un guide local pertinent à l’API `LanguageModel` intégrée au navigateur. Chaque clic autorise une requête. Le navigateur doit exposer l’API sur une page sécurisée et disposer déjà du modèle. Le HTTP simple sur l’adresse LAN de l’imprimante permet toujours d’utiliser les conseils locaux.

L’assistant ne lance aucun téléchargement. Si le navigateur ne possède pas de modèle installé, refuse une requête ou atteint le délai de 20 secondes du modèle, utilisez les conseils locaux. Les réponses du modèle peuvent contenir des erreurs. Vérifiez-les à l’aide de l’écran de l’imprimante et du guide ForgeU1 indiqué.

## Données et utilisation des ressources {#data-and-resource-use}

Les questions sont limitées à 480 caractères. L’assistant lit une unique requête fixe d’état Moonraker par demande. Il écarte les champs non reconnus, notamment les noms de fichiers, journaux et messages d’état en texte libre. Ne saisissez ni mot de passe ni autre secret dans vos questions.

L’imprimante sert les ressources statiques et transmet la requête d’état via son serveur web existant. La recherche de conseils et l’inférence du modèle s’exécutent dans votre navigateur. L’assistant ne possède ni compte fournisseur, ni clé API, ni connexion cloud. Il ne conserve aucun historique de conversation et vide le panneau à sa fermeture. Il ne peut pas envoyer de commandes à l’imprimante ni modifier ses paramètres.

La mémoire utilisée par le modèle dépend de l’appareil et du navigateur. L’utilisation de la mémoire de l’imprimante avec d’autres composants facultatifs n’a pas été mesurée.
