---
title: "Intégrations tierces"
---

# Intégrations tierces {#third-party-integrations}

Les intégrations tierces de ce micrologiciel sont gérées par un système de téléchargement à la demande avec vérification cryptographique.

## Principes de conception {#design-principles}

Les composants externes volumineux et non essentiels aux fonctions principales de l’imprimante ne sont pas inclus dans l’image du micrologiciel. Ils sont plutôt :

1. Téléchargés à la demande lorsque l’utilisateur les active
2. Fixés à des versions précises
3. Vérifiés par des sommes SHA256

Cela réduit la taille de l’image du micrologiciel, permet des mises à jour indépendantes des composants et sépare les fonctions principales des fonctions facultatives.

## Schéma d’implémentation {#implementation-pattern}

Les composants externes sont installés par `extended-pkg`, un gestionnaire de paquets unique partagé par toutes les intégrations. Le téléchargement de l’archive, la vérification de sa somme, son extraction et la redirection de `latest` s’y déroulent ; une intégration déclare seulement *quoi* télécharger dans un fichier de définition que `extended-pkg` charge depuis `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` est fourni dans l’overlay `01-system-utils` ; chaque définition est fournie avec l’overlay responsable de l’application.

### Exemple {#example}

L’intégration VPN (`extended-pkg tailscale`) illustre ce schéma :

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Caractéristiques :
- Version fixée à `1.92.5`
- Téléchargement depuis le dépôt de paquets amont
- Somme SHA256 codée en dur pour la vérification
- Absent de l’image du micrologiciel
- Installé dans `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, avec `/oem/apps/tailscale/latest` qui pointe vers ce répertoire

### Référence des définitions {#definition-reference}

Trois variables sont obligatoires :

| Variable | Signification |
| --- | --- |
| `PKG_VERSION` | Version fixée. |
| `PKG_URL` | URL de l’archive — un `.zip` ou une archive tar compressée avec gzip. |
| `PKG_SHA256` | Somme de contrôle attendue de cette archive. |

Les autres sont facultatives et leur valeur par défaut est dérivée de `<name>` :

| Variable | Par défaut | Signification |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Nom lisible utilisé dans les messages. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Racine d’installation. |
| `PKG_PREFIX` | `<name>` | Nom du répertoire versionné, sans `-$PKG_VERSION`. Définissez-le lorsque l’archive ne s’extrait pas dans `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Répertoires initiaux supprimés à l’extraction, `1` ou `0`. Définissez `0` lorsque les fichiers de l’archive sont à sa racine et non dans un répertoire unique. |
| `PKG_BINARIES` | *(aucun)* | Chemins relatifs au répertoire d’installation qui doivent exister et être exécutables pour considérer le paquet installé. Si vide, le répertoire doit seulement exister. |
| `PKG_CLEAN_PATHS` | *(aucun)* | Chemins supplémentaires que `clean` supprime, comme les répertoires d’état hors de la racine d’installation. |
| `PKG_LEGACY_DIR` | *(aucun)* | Répertoire d’installation antérieur à `latest`. Utilisé jusqu’à son remplacement par une mise à niveau, puis supprimé. |

Une définition nécessitant plus qu’un téléchargement peut définir :

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Cette fonction s’exécute sur le répertoire temporaire après extraction, mais avant la mise en place de l’installation ; une valeur de retour non nulle fait échouer l’installation. OctoEverywhere l’utilise pour construire son environnement virtuel.

### Ajouter une intégration {#adding-an-integration}

1. Placez une définition dans
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` en définissant au moins `PKG_VERSION`, `PKG_URL` et `PKG_SHA256`.
2. Définissez `PKG_BINARIES` pour que `check` distingue une installation complète d’une installation partielle.
3. Appelez `extended-pkg <name> download` depuis l’action firmware-config de l’overlay,
   et `extended-pkg <name> exec <binary>` partout où l’application est lancée.
4. Documentez le composant selon les exigences ci-dessous.

Aucune modification de `extended-pkg` ne devrait être nécessaire ; si elle l’est, ajoutez un nouveau paramètre `PKG_*` plutôt qu’un cas particulier fondé sur le nom de l’application.

## Gestion stricte des versions {#strict-versioning}

Chaque composant externe est fixé à une version précise :
- Les numéros de version sont codés en dur dans la définition du paquet
- Pas de mise à jour automatique
- Les mises à niveau nécessitent une mise à jour du micrologiciel avec la nouvelle version et sa somme
- Une même version du micrologiciel télécharge une même version du composant externe

Les téléchargements sont vérifiés par des sommes SHA256. Si la vérification échoue, l’installation s’arrête.

## Interface du gestionnaire de paquets {#package-manager-interface}

`extended-pkg <name> <command>` fournit :

- `check` - vérifier si le composant est installé
- `needs_upgrade` - indiquer si la version installée diffère de la version fixée
- `download` - télécharger, vérifier et installer le composant
- `upgrade` - télécharger à nouveau et réinstaller par-dessus une installation existante
- `clean` - supprimer le composant installé
- `exec <binary> [args...]` - exécuter un binaire du composant installé

## Exigences de documentation {#documentation-requirements}

Les composants tiers doivent être documentés dans le fichier de catégorie pertinent (par exemple `docs/vpn.md`, `docs/cloud.md`) avec :

1. **Description technique neutre** - expliquer la fonction du composant sans langage promotionnel
2. **Instructions d’installation** - comment activer et télécharger le composant
3. **Configuration** - les étapes de configuration nécessaires
4. **Utilisation** - comment utiliser le composant une fois installé
5. **Limites** - contraintes ou problèmes connus
6. **Référence à ce document** - lien vers ce document de conception pour les détails techniques

La documentation doit rester factuelle et neutre, sans contenu marketing ni affirmation subjective.
