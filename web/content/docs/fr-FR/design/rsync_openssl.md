---
title: "rsync et OpenSSL"
---

# rsync et OpenSSL {#rsync-and-openssl}

Pourquoi ForgeU1 compile rsync depuis les sources au lieu de fournir un binaire précompilé, et quelles conditions la compilation doit respecter.

## Emplacement {#where-it-lives}

- Programme d’installation : `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (compile rsync 3.2.9 depuis l’archive source amont et installe le binaire dans `/usr/local/bin/rsync`).
- Notes de l’overlay : `overlays/firmware-extended/01-system-utils/README.md`.
- Test : `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (vérifications de liaison contre le système de fichiers racine d’origine et exécution de `qemu-aarch64`, sans imprimante).

## Le bogue (#632) {#the-bug-632}

Le micrologiciel fournit OpenSSL 3.2.1. Son système de fichiers racine ne contient que `libcrypto.so.3` : il n’y a aucun `libcrypto.so.1.1` dans le système d’origine (vérifié en extrayant le micrologiciel d’origine `U1_2.1.2.159` avec `scripts/extract_squashfs.sh`).

Le binaire rsync auparavant installé par l’overlay provenait de l’archive aarch64 CentOS 8 précompilée sur `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8 fournit OpenSSL 1.1 ; ce binaire était donc compilé avec OpenSSL 1.1 :

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

et enregistre l’exigence de version `OPENSSL_1_1_0`. Sur l’imprimante, il échouait exactement comme indiqué dans #632 :

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

et après création d’un lien symbolique de `libcrypto.so` vers `libcrypto.so.1.1` :

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

Le lien symbolique ne résout rien : les symboles versionnés requis par le binaire n’existent pas dans OpenSSL 3. Aucun rsync aarch64 précompilé sur `download.samba.org` n’est compilé avec OpenSSL 3 (les seules compilations plus récentes sont pour x86_64/macOS/Cygwin) ; changer l’URL de téléchargement ne peut donc pas corriger le problème : il faut compiler le binaire.

## Comportement après correction {#behaviour-after-the-fix}

`rsync_install.sh` télécharge l’archive **source** amont (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e` — correspond à l’empreinte publiée par le projet amont pour l’archive de la version `v3.2.9`), la met en cache sous `rsync-src-3.2.9.tar.gz` (distinct de l’ancienne entrée de cache précompilée `rsync-3.2.7.tar.gz`), puis la compile avec la chaîne croisée aarch64 du dépôt et les fichiers de développement OpenSSL 3 arm64 de l’image de compilation (`libssl-dev:arm64`, déjà installés par `.github/dev/Dockerfile`).

Trois invariants (tous imposés par le script ou le test) :

1. **Le binaire est lié à l’OpenSSL fourni par le micrologiciel.** Le binaire
   compilé enregistre `NEEDED libcrypto.so.3` (ainsi que `libc.so.6` uniquement) et l’exigence de version `OPENSSL_3.0.0`, fournie par `libcrypto.so.3` d’origine (OpenSSL 3.2.1). Le programme d’installation refuse un binaire qui n’est pas lié à `libcrypto.so.3` ou reste lié à `libcrypto.so.1.1` ; une modification future de l’environnement fait donc échouer la compilation au lieu de livrer un binaire incapable de démarrer.
2. **Aucune autre bibliothèque ne peut provenir à son insu de l’hôte de compilation.** Chaque
   bibliothèque facultative absente du micrologiciel (xxhash, zstd, lz4, ACL, xattrs) est explicitement désactivée à la configuration, et les versions incluses de popt et zlib sont sélectionnées avec `--with-included-popt --with-included-zlib` afin que la compilation ne lie jamais les bibliothèques dynamiques `libpopt` ou `libz` de l’hôte. L’ancien binaire précompilé ne liait aucune d’elles non plus ; les fonctionnalités restent donc inchangées : `rsync --version` indique `openssl-crypto` et la liste de sommes `md5 md4 sha1 none`, comme auparavant.
3. **Le binaire reste compact et réservé à la cible.** Il est dépouillé avec
   `strip` croisé (même convention que `01-v4l2-mpp.sh` de `60-app-camera`) et la vérification finale du système de fichiers racine dans `create_firmware.sh` rejette les binaires non ARM.

Un détail de compilation : `libcrypto.so.3` de Debian lui-même nécessite `libz` et `libzstd` à l’édition des liens ; la compilation transmet donc `-Wl,-rpath-link,<multiarch-lib-dir>`. Cet indicateur ne concerne que l’édition des liens : le binaire n’enregistre aucun rpath et, à l’exécution, le micrologiciel charge son propre `libcrypto.so.3` (Buildroot), qui ne nécessite que `libc.so.6`.

## Vérification {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` fonctionne sans imprimante : il vérifie les entrées `NEEDED`, chaque exigence de version `GLIBC_*` / `OPENSSL_*` par rapport aux bibliothèques du système de fichiers racine d’origine, exécute `rsync --version` sous `qemu-aarch64` avec ce système comme sysroot, puis effectue une synchronisation fonctionnelle `rsync -a --checksum` (contenu, lien symbolique, nouvelle exécution propre). Avec l’ancien binaire comme troisième argument, il exécute aussi le contrôle négatif : l’ancien binaire doit échouer dans le même banc avec l’erreur `libcrypto.so.1.1` de #632, prouvant que le banc détecte le bogue.
