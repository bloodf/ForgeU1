---
title: "Persistance des données"
---

# Persistance des données {#data-persistence}

Par défaut, le firmware Snapmaker réinitialise toutes les modifications système au redémarrage pour assurer la stabilité.

## Règles des périphériques USB {#usb-device-rules}

Pour un concentrateur USB ou un adaptateur série, laissez la persistance système et le mode de débogage de l'écran tactile désactivés. Créez `/oem/printer_data/config/extended/udev.d/` et enregistrez-y un fichier texte brut se terminant par `.rules`. Utilisez l'une ou les deux lignes ci-dessous. Remplacez `2148` et `7022` par les identifiants fabricant et produit de votre concentrateur, en hexadécimal minuscule sur quatre chiffres.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

La première ligne désactive la suspension automatique des périphériques USB correspondants. La seconde accorde au groupe `lava` l'accès en lecture et écriture aux ports série USB. Conservez exactement les espaces, l'ordre des champs et les guillemets. Les lignes vides et les commentaires commençant par `#` sont autorisés. Utilisez au plus 16 fichiers ordinaires de 4096 octets chacun et 16 règles distinctes au total. Les liens, commandes exécutables et autres règles entraînent l'ignorance de tout l'ensemble.

Activez **Paramètres > Ajustements > Règles des périphériques USB** dans Firmware Config lorsque l'imprimante est inactive, puis redémarrez. Le réglage est désactivé au départ. Son activation vérifie les fichiers et définit `/oem/.persist_udev`. À chaque démarrage, ils sont revérifiés avant le lancement de Klipper et les règles sont écrites dans `/run/udev/rules.d/`. Les modifications et la désactivation prennent effet au redémarrage. La récupération USB et les actions de réinitialisation du dépannage suppriment l'indicateur.

## Activer la persistance système {#enable-system-persistence}

Pour conserver les modifications système apportées à `/etc` (mots de passe SSH, clés autorisées, etc.) :

```bash
touch /oem/.debug
```

Pour restaurer l'état système initial :

```bash
rm /oem/.debug
reboot
```

## Données de l'imprimante {#printer-data}

Le répertoire `/home/lava/printer_data` est toujours conservé, quelle que soit la valeur de `/oem/.debug`.

## Clés SSH {#ssh-keys}

Les clés SSH sont conservées après les redémarrages et les mises à niveau du firmware, quelle que soit la valeur de `/oem/.debug` :

- `/oem/dropbear/` contient les clés autorisées de `root` et la clé d'hôte ed25519. Seul `root` peut l'ouvrir
- `/oem/printer_data/dropbear/authorized_keys_lava` contient les clés autorisées de `lava`

Les versions précédentes les stockaient toutes dans `/oem/printer_data/dropbear/`. Les clés de `root` et la clé d'hôte sont déplacées vers `/oem/dropbear/` une seule fois, au premier démarrage de SSH après la mise à jour. Voir [Accès SSH](ssh_access.md#authorized-keys).

## Mises à niveau du firmware {#firmware-upgrades}

**Les mises à niveau du firmware effacent l'overlay système et suppriment `/oem/.debug`.**

Après la mise à niveau, vous pouvez réactiver la persistance si nécessaire :

```bash
touch /oem/.debug
```
