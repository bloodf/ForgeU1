---
title: "Accès SSH"
---

# Accès SSH {#ssh-access}

Depuis v1.2.0, l'accès SSH est pris en charge nativement via l'interface de l'imprimante.

Accédez à `Settings` > `Maintenance` > `Root Access` > Agree (faites défiler pour accepter) > `Open`.

Activez ou désactivez SSH depuis l'interface web de l'imprimante :

1. Ouvrez `http://<printer-ip>/firmware-config/` dans un navigateur.
2. Descendez jusqu'à la section d'accès SSH et choisissez :
   - `Enabled` - connexion par mot de passe et clé publique
   - `Enabled (Public key only)` - connexion par clé publique uniquement, mot de passe désactivé
   - `Disabled`

## Activer SSH par USB {#enabling-ssh-via-usb}

Si la configuration initiale ne peut pas se terminer ou si vous ne pouvez pas accéder à l'écran tactile ou à l'interface web, par exemple après utilisation de `extended-recover.txt` ou `full-recover.txt`, qui réinitialisent tous deux `[remote_access]` `ssh` à `false`, vous pouvez activer SSH au démarrage avec une clé USB FAT32 :

1. Créez un fichier vide nommé `enable-ssh.txt` sur une clé USB FAT32
   (`enable-ssh.txt.txt` est aussi reconnu sous Windows lorsque les extensions sont masquées).
2. Insérez la clé USB dans l'imprimante et redémarrez-la.
3. Au démarrage, `S49extended-config` définit `[remote_access]` `ssh` à `true` dans
   `extended2.cfg`, ne supprime le fichier déclencheur que si la relecture de `[remote_access]` `ssh` donne `true`, écrit un journal de diagnostic dans `enable-ssh-log.txt` sur la clé USB (horodatage UTC, résultat d'activation SSH et adresses IPv4 sur `eth0` et `wlan0`), puis synchronise la clé. Si `extended2.cfg` ne peut pas être analysé ou si la relecture de `ssh` ne donne pas `true`, `enable-ssh.txt` reste sur la clé USB et `enable-ssh-log.txt` enregistre l'erreur et suggère `extended-recover.txt`.
4. L’imprimante attend en arrière-plan jusqu’à 90 secondes que Dropbear réponde et qu’une adresse IPv4 soit attribuée. Dans le journal, `dropbear` indique si le service répond et `ssh_enable` si le réglage a été appliqué. Patientez 2 minutes complètes avant de retirer la clé USB.
5. Retirez la clé USB et consultez `enable-ssh-log.txt` si vous devez confirmer
   le résultat ou rechercher l'adresse IP de l'imprimante.

`enable-ssh.txt` définit toujours `ssh` à `true`. Si `ssh` valait `pubkey_only`, le déclencheur le remplace et la connexion par mot de passe fonctionne à nouveau jusqu'à ce que vous définissiez de nouveau `Enabled (Public key only)` dans l'interface web.

Vous pouvez placer `enable-ssh.txt` à côté de `extended-recover.txt` sur la même clé USB pour réinitialiser la configuration sans perdre l'accès SSH. Consultez [Réactiver SSH par USB](firmware_config.md#re-enabling-ssh-via-usb) pour plus de détails.

## Identifiants {#credentials}

- Utilisateur : `root` / Mot de passe : `snapmaker`
- Utilisateur : `lava` / Mot de passe : `snapmaker`

Avec `Enabled (Public key only)`, ces mots de passe ne sont pas acceptés ; connectez-vous avec une clé.

## Configurer la connexion par clé publique {#setting-up-public-key-login}

La connexion par mot de passe est nécessaire pour envoyer votre clé publique ; faites-le donc avant de passer à `Enabled (Public key only)` :

1. Réglez SSH sur `Enabled` dans l'interface web.
2. Copiez votre clé publique sur l'imprimante pour chaque utilisateur nécessaire, avec le mot de passe ci-dessus :

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` ajoute la clé à `~/.ssh/authorized_keys` sur l'imprimante, qui est un lien vers un fichier du stockage persistant (voir [Clés autorisées](#authorized-keys)).
3. Connectez-vous avec la clé pour confirmer son fonctionnement :

   ```bash
   ssh root@<printer-ip>
   ```

4. Réglez SSH sur `Enabled (Public key only)` dans l'interface web.

Si vous passez à `Enabled (Public key only)` avant d'avoir envoyé une clé, vous ne pouvez plus vous connecter par SSH. Utilisez l'interface web pour remettre SSH sur `Enabled` et envoyer une clé.

## Connexion {#connecting}

```bash
ssh root@<printer-ip>
```

Remplacez `<printer-ip>` par l'adresse IP de votre imprimante.

## Clés autorisées {#authorized-keys}

Les clés publiques sont stockées dans un répertoire distinct pour chaque utilisateur :

- `root` : `/oem/dropbear/authorized_keys_root`
- `lava` : `/oem/printer_data/dropbear/authorized_keys_lava`

Seul `root` peut ouvrir `/oem/dropbear/`. Le firmware d'origine attribue à `lava` tout le contenu de `/oem/printer_data/` à chaque démarrage, les clés de `root` sont donc conservées en dehors.

Au premier démarrage de SSH, le `~/.ssh/authorized_keys` de chaque utilisateur est créé comme lien symbolique vers son fichier ci-dessus ; les clés ajoutées à cet endroit persistent donc après redémarrage. Si `~/.ssh/authorized_keys` existe déjà comme fichier ordinaire, il reste inchangé et n'est pas déplacé vers `/oem`.

Les versions précédentes stockaient les clés de `root` dans `authorized_keys_root`, sous `/oem/printer_data/dropbear/`. Au premier démarrage de SSH après la mise à jour, ce fichier est déplacé vers `/oem/dropbear/`, et un lien symbolique `/root/.ssh/authorized_keys` vers l'ancien chemin est remplacé par un lien vers le nouveau. Le déplacement n'a lieu qu'une fois. `lava` pouvait écrire dans l'ancien fichier : vérifiez que `/oem/dropbear/authorized_keys_root` ne contient que des clés que vous reconnaissez.

La configuration SSH ignore les fichiers ou répertoires de clés qui sont des liens symboliques et consigne le chemin dans le journal.

## Clé d'hôte {#host-key}

La clé d'hôte ed25519 est stockée à `/oem/dropbear/dropbear_ed25519_host_key`, lisible uniquement par `root`. Si elle n'existe pas, elle est générée avec `dropbearkey`. Une clé `dropbear_ed25519_host_key` précédemment située dans `/oem/printer_data/dropbear/` y est déplacée une seule fois, au premier démarrage de SSH après la mise à jour. S'il n'y en a pas, la clé située à `/etc/dropbear/dropbear_ed25519_host_key` est déplacée à la place. Dans les deux cas, l'imprimante conserve la même clé d'hôte et les clients SSH n'affichent pas d'avertissement de changement de clé.

Lors d'une mise à niveau depuis d'anciennes versions, la clé d'hôte migrée était auparavant stockée dans `/oem/printer_data/dropbear/`, où `lava` pouvait la lire. Pour générer une nouvelle clé, supprimez `/oem/dropbear/dropbear_ed25519_host_key`, ainsi que `/etc/dropbear/dropbear_ed25519_host_key` s'il existe, puis redémarrez SSH. Les clients SSH affichent alors un avertissement de changement de clé.

## Modifier les mots de passe {#changing-passwords}

Pour conserver les changements de mot de passe après redémarrage, activez la persistance des données. Voir [Persistance des données](data_persistence.md).

## Considérations de sécurité {#security-considerations}

- SSH donne un accès système complet à votre imprimante
- N'activez SSH que sur des réseaux de confiance
- Envisagez de désactiver SSH lorsque vous n'en avez pas besoin
- Changez les identifiants par défaut après la première connexion ou utilisez l'authentification par clé publique
