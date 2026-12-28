<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS est désactivé par défaut. Activez-le dans **Firmware Config → Settings → Remote Access → HTTPS certificate**. HTTPS sert Fluidd, Mainsail, Firmware Config et leurs proxys nginx, notamment les caméras, Syncthing et AI Assistant. Les paramètres existants d’authentification web restent applicables.

Lorsque HTTPS est activé, ouvrez l’imprimante sur le port 443 avec `https://` et un nom couvert par le certificat serveur. Les requêtes externes sur le port 80 sont redirigées vers HTTPS, sauf les requêtes de défi ACME. Les services locaux de l’imprimante peuvent toujours utiliser HTTP sur l’interface loopback.

Modifier les paramètres HTTPS redémarre nginx et peut fermer la page qui a envoyé la modification. Ouvrez l’imprimante à sa nouvelle URL si la page se déconnecte. Utilisez **Disabled** pour revenir à HTTP et désactiver l’exigence de certificat client. Les réglages et l’action de mise à jour du certificat sont bloqués pendant l’impression. Les renouvellements ACME automatiques rechargent le certificat sans redémarrer nginx.

Seul le trafic traité par nginx bénéficie de ces protections. Les ports directs des services, tels que Moonraker sur le port 7125 et les flux caméra RTSP, conservent leurs protocoles et règles d’accès actuels. Utilisez le réglage Moonraker **Printer Only** si tous les clients Moonraker peuvent se connecter via nginx. Mettez à jour les slicers et autres clients pour utiliser l’URL HTTPS et faire confiance à son certificat.

## Fichiers de certificat {#certificate-files}

Utilisez une session SSH root autorisée pour créer le répertoire et installer les fichiers nécessaires à votre mode. Ne placez pas les fichiers sources de clés et d’identifiants sur un stockage partagé ou synchronisé.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Tous les fichiers d’entrée sous `/oem/forgeu1-https` doivent être des fichiers ordinaires appartenant à root avec le mode `0600`. Lorsque vous créez directement un fichier JSON dans le répertoire, définissez d’abord `umask 077`. Le répertoire contient aussi le certificat actif et les clés du compte ACME. Gardez-le hors du stockage partagé et des sauvegardes lisibles par d’autres personnes.

### Autosigné {#self-signed}

Sélectionnez **Self-signed** pour créer un certificat valable un an. Il couvre le nom d’hôte de l’imprimante, son nom `.local` et loopback. Ajoutez tout autre nom DNS ou adresse IP stable utilisé à `settings.json` avant l’activation :

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copiez le certificat public depuis `/oem/forgeu1-https/active/fullchain.pem` par votre connexion SSH de confiance et importez-le dans le magasin de confiance du navigateur ou de l’appareil si celui-ci le permet. Vous pouvez comparer son empreinte SHA-256 à celle du certificat présenté par le navigateur :

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Utilisez **Actions → Services → Update the HTTPS certificate** pour le régénérer après l’ajout d’un nom ou avant son expiration. Accordez votre confiance au nouveau certificat sur chaque client.

### Manuel {#manual}

Installez `fullchain.pem` avec le certificat terminal suivi de ses certificats intermédiaires et `key.pem` avec la clé PEM non chiffrée correspondante. Incluez les noms ou adresses IP utilisés par les clients dans l’extension Subject Alternative Name du certificat. Répertoriez les noms d’hôte personnalisés sous `names` dans `settings.json` afin que Firmware Config accepte ces hôtes. Sélectionnez **Manual certificate**. Après remplacement des fichiers, lancez **Update the HTTPS certificate** pour charger la nouvelle paire.

### ACME {#acme}

Ajoutez un objet `acme` à `settings.json`, puis sélectionnez **ACME**. Le répertoire par défaut est Let's Encrypt. L’imprimante a besoin d’un DNS fonctionnel, d’une horloge correcte et d’un accès au répertoire ACME. Une autorité privée peut utiliser sa propre URL de répertoire HTTPS. Pour une chaîne de confiance privée, installez le bundle CA sous `/oem/forgeu1-https/acme-ca.pem` et accordez votre confiance à l’autorité émettrice du certificat serveur sur chaque client.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01 exige que l’autorité puisse atteindre le port 80 de l’imprimante par chaque adresse DNS publiée pour le domaine. Utilisez DNS-01 si l’accès HTTP est impossible ou si le certificat nécessite un caractère générique. Pour un certificat générique, ajoutez le nom d’hôte exact de l’imprimante à la liste `names` de premier niveau afin que Firmware Config accepte cet hôte. Pour DNS-01, définissez `challenge` sur `dns-01` et configurez un serveur DNS acceptant les mises à jour RFC 2136. Utilisez une clé TSIG autorisée uniquement pour les enregistrements TXT `_acme-challenge` concernés. L’autorité doit pouvoir interroger ces enregistrements. Pour configurer une autorité privée nécessitant External Account Binding (EAB), incluez les deux champs EAB. Enregistrez les champs nécessaires dans `acme-secrets.json` :

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

Le renouvellement s’exécute deux fois par jour. Utilisez **Update the HTTPS certificate** pour appliquer les modifications du répertoire ACME, des noms ou du défi avant leur utilisation par le renouvellement automatique. Le renouvellement lit les fichiers d’identifiants actuels. Un échec d’émission laisse le certificat actif en place.

## Certificats clients {#client-certificates}

mTLS ajoute la vérification des certificats clients à HTTPS dans nginx. Obtenez un certificat client et sa clé privée auprès d’une autorité que vous contrôlez. Importez-les dans le navigateur ou le client, généralement sous forme de fichier PKCS#12 protégé par mot de passe. Installez uniquement le bundle CA public auquel nginx doit faire confiance sous `/oem/forgeu1-https/client-ca.pem`.

1. Activez HTTPS et confirmez que le navigateur fait confiance au certificat serveur.
2. Choisissez **Client certificates → Preflight**. Ouvrez `https://<printer-name>/https-check` depuis le navigateur qui administrera l’imprimante. Il redirige vers le port 4443, qui sert uniquement la vérification.
3. Sélectionnez votre certificat client lorsque vous y êtes invité. Continuez uniquement si la vérification indique `Client certificate verification: SUCCESS`. Vérifiez chaque navigateur ou client devant accéder à l’imprimante avant d’imposer mTLS.
4. Choisissez **Required**, puis rouvrez l’URL HTTPS habituelle. Le port 4443 se ferme. Les clients HTTPS ont besoin d’un certificat approuvé par le bundle CA validé lors du précontrôle, ainsi que des identifiants exigés par les règles existantes d’authentification web.

Pour remplacer l’autorité cliente, assurez-vous de disposer d’une session d’administration fonctionnelle. Sélectionnez **Off**, installez le nouveau bundle et répétez le précontrôle avant de choisir **Required**.

## Récupération {#recovery}

Si HTTPS ou mTLS bloque l’accès, placez un fichier vide nommé `https-recover.txt` à la racine d’une clé USB et insérez-la dans l’imprimante. Si nginx est arrêté, redémarrez avec la clé insérée. La récupération désactive HTTPS et mTLS et restaure HTTP. L’imprimante supprime le marqueur après la récupération. Les fichiers de certificat restent disponibles pour le dépannage et la reconfiguration.

Avec un accès SSH root, vous pouvez exécuter `/usr/local/sbin/forgeu1-https recover` pour restaurer HTTP sans clé USB.
