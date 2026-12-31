---
title: "Nom d’hôte de l’imprimante"
---

# Nom d’hôte de l’imprimante {#printer-hostname}

Lors d’une demande d’adresse IP (DHCP), l’imprimante peut envoyer au routeur le nom d’hôte d’origine (`U1`), son nom configuré ou un nom personnalisé. La plupart des routeurs domestiques ajoutent ce nom au DNS local pour que vous puissiez accéder à l’imprimante à une adresse telle que `http://workshop-u1.home.lan` au lieu de son adresse IP.

Par défaut, ForgeU1 utilise **Stock (U1)** afin de conserver le comportement du firmware d’origine jusqu’à l’activation des noms d’hôte automatiques ou personnalisés dans Firmware Config.

## Modes {#modes}

Configurez le mode dans [Firmware Config](firmware_config.md), sous **Settings > Network > Hostname**, ou dans `extended/extended2.cfg` sous `[network]` :

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Stock (U1)** (`stock`, par défaut) — conserve `U1` comme nom d’hôte du système et ne lance pas la surveillance des changements de nom en arrière-plan. Le retour depuis `auto` ou `custom` restaure `U1` et renouvelle le bail DHCP.
- **Automatic (Printer Name)** (`auto`) — convertit le nom de l’imprimante défini sur l’écran tactile ou dans Fluidd en nom d’hôte valide et surveille ses changements. Quelques secondes après un changement, le nom d’hôte est mis à jour et l’imprimante renouvelle son bail DHCP.
- **Custom…** (`custom`) — utilise le nom d’hôte fixe enregistré dans `[network] hostname` (1 à 63 lettres, chiffres ou traits d’union).

## Renommer l’imprimante {#renaming-the-printer}

Lorsque **Automatic (Printer Name)** est sélectionné, le nom de l’imprimante est converti en étiquette de nom d’hôte RFC 1123 :

- les lettres sont mises en minuscules
- les apostrophes sont supprimées
- les espaces et autres caractères deviennent `-`
- les caractères `-` répétés sont regroupés et les caractères `-` en début et en fin sont supprimés
- le résultat est tronqué à 63 caractères

| Nom de l’imprimante | Nom d’hôte |
|--------------|----------|
| `U1` (par défaut) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (aucun caractère utilisable ne reste) |

## Configuration dans Firmware Config {#configuring-in-firmware-config}

1. Ouvrez [Firmware Config](firmware_config.md).
2. Accédez à **Settings > Network > Hostname** et choisissez **Stock (U1)**, **Automatic (Printer Name)** ou **Custom…**.
3. Pour **Custom…**, saisissez un nom d’hôte de 1 à 63 lettres, chiffres ou traits d’union.

![Paramètre de nom d’hôte dans Firmware Config](screenshots/hostname-setting.png)

![Saisie d’un nom d’hôte personnalisé](screenshots/hostname-custom.png)

Pour modifier un nom d’hôte personnalisé existant, choisissez **Stock (U1)** ou **Automatic (Printer Name)**, puis sélectionnez à nouveau **Custom…**.

La section **Network** en haut de Firmware Config affiche le nom d’hôte actuel, suivi du domaine DNS du routeur si celui-ci en fournit un. Par exemple : `workshop-u1.home.lan`.

![Nom d’hôte actuel dans la section d’état du réseau](screenshots/hostname-status.png)

Si le nom n’est pas résolu, vérifiez les paramètres du routeur. Certains routeurs n’enregistrent pas les noms d’hôte DHCP dans le DNS ou demandent d’activer « DHCP hostname registration » ou « Local DNS ».
