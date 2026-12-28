---
title: "Accès VPN à distance (expérimental)"
---

# Accès VPN à distance (expérimental) {#vpn-remote-access-experimental}

Contrôlez votre imprimante à distance à l’aide d’un fournisseur VPN.

> **Remarque** : les fournisseurs VPN sont téléchargés à la demande lorsque l’utilisateur les active. Voir la [conception de l’intégration tierce](design/third_party.md) pour les détails de gestion des composants externes.

> **Avertissement** : cette fonctionnalité est expérimentale. Les services VPN consomment davantage de processeur et de mémoire, ce qui peut affecter la qualité ou la fiabilité des impressions en cours. Il est recommandé de désactiver le VPN pendant l’impression ou de surveiller attentivement les performances du système.

## Fournisseurs pris en charge {#supported-providers}

- **none** - VPN désactivé (par défaut)
- **tailscale** - Accédez à votre imprimante sur votre [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Accédez pleinement à votre imprimante depuis n’importe où
- Ne nécessite aucune redirection de port

### Avec l’interface web firmware-config (recommandé) {#using-firmware-config-web-ui-preferred}

Ouvrez l’interface web [firmware-config](firmware_config.md), accédez à la section Remote Access et sélectionnez Tailscale sous VPN Provider. Tailscale sera automatiquement téléchargé et installé.

### Configuration manuelle (avancé) {#manual-setup-advanced}

La configuration Tailscale nécessite un [accès SSH](ssh_access.md) à l’imprimante.

**Étape 1 :** téléchargez Tailscale (connexion Internet requise) :
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Étape 2 :** modifiez `extended/extended2.cfg` et définissez `vpn` :
```ini
[remote_access]
vpn: tailscale
```

**Étape 3 :** démarrez le service VPN :
```bash
/etc/init.d/S99vpn restart
```

**Étape 4 :** connectez-vous à votre tailnet avec la [commande tailscale up](https://tailscale.com/kb/1241/tailscale-up) :
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Remarque : vous pouvez utiliser `tailscale up --ssh` pour activer [tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) et vous passer de mots de passe et de clés.

### Facultatif : activer les certificats SSL {#optional-enable-ssl-certificates}

Tailscale peut générer des certificats SSL Let's Encrypt pour votre imprimante avec [Tailscale Serve](https://tailscale.com/kb/1312/serve) :

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Accédez en toute sécurité à : `https://lava.${YOUR_TAILNET}.ts.net/`

Remarque : lors du premier chargement, la génération du certificat prend une minute.

Remarque : les utilisateurs avancés peuvent activer [Funnel](https://tailscale.com/kb/1223/funnel) pour exposer Fluidd/Mainsail à Internet. Ne le faites que si vous savez parfaitement comment assurer la sécurité.
