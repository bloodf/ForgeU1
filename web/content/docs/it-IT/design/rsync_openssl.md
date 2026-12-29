---
title: "rsync e OpenSSL"
---

# rsync e OpenSSL {#rsync-and-openssl}

Perché ForgeU1 compila rsync dai sorgenti invece di distribuire un binario precompilato e quali condizioni deve mantenere la compilazione.

## Dove si trova {#where-it-lives}

- Installatore: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (compila rsync 3.2.9 dal tarball sorgente upstream e installa il binario in `/usr/local/bin/rsync`).
- Note dell'overlay: `overlays/firmware-extended/01-system-utils/README.md`.
- Test: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (controlli dei collegamenti rispetto al rootfs originale + esecuzione `qemu-aarch64`, senza stampante).

## Il bug (#632) {#the-bug-632}

Il firmware include OpenSSL 3.2.1. Il suo rootfs contiene solo `libcrypto.so.3`: non c'è `libcrypto.so.1.1` in nessuna parte del rootfs originale (verificato estraendo il firmware originale `U1_2.1.2.159` con `scripts/extract_squashfs.sh`).

Il binario rsync che l'overlay installava proveniva dal tarball precompilato CentOS 8 aarch64 su `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8 include OpenSSL 1.1, quindi quel binario era compilato con OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

e registra il requisito di versione `OPENSSL_1_1_0`. Sulla stampante falliva esattamente come segnalato in #632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

e dopo aver collegato simbolicamente `libcrypto.so` a `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

Il collegamento simbolico non aiuta: i simboli con versione richiesti dal binario non esistono in OpenSSL 3. Non esiste su `download.samba.org` un rsync aarch64 precompilato con OpenSSL 3 (le uniche compilazioni più recenti sono x86_64/macOS/Cygwin), quindi cambiare l'URL di download non risolve il problema: il binario deve essere compilato.

## Comportamento dopo la correzione {#behaviour-after-the-fix}

`rsync_install.sh` scarica il tarball **sorgente** upstream (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, coincide con l’hash pubblicato dal progetto upstream per il tarball della versione `v3.2.9`), lo salva nella cache come `rsync-src-3.2.9.tar.gz` (distinto dalla vecchia voce precompilata `rsync-3.2.7.tar.gz`) e lo cross-compila con la toolchain aarch64 del repository usando i file di sviluppo arm64 OpenSSL 3 dell'immagine di compilazione (`libssl-dev:arm64`, già installati da `.github/dev/Dockerfile`).

Tre invarianti (tutte applicate dallo script o dal test):

1. **Il binario si collega all'OpenSSL incluso nel firmware.** Il
   binario compilato registra `NEEDED libcrypto.so.3` (più solo `libc.so.6`) e il requisito di versione `OPENSSL_3.0.0`, fornito da `libcrypto.so.3` originale (OpenSSL 3.2.1). L'installatore rifiuta un binario che non si collega a `libcrypto.so.3` o che si collega ancora a `libcrypto.so.1.1`, affinché una futura modifica dell'ambiente faccia fallire la compilazione invece di distribuire un binario che non può avviarsi.
2. **Nessun'altra libreria può entrare dall'host di compilazione.** Ogni
   libreria facoltativa non inclusa nel firmware (xxhash, zstd, lz4, ACL, xattr) viene esplicitamente disabilitata durante la configurazione, e popt e zlib inclusi vengono selezionati con `--with-included-popt --with-included-zlib` affinché la compilazione non colleghi mai `libpopt` o `libz` dinamici dell'host. Anche il vecchio binario precompilato non ne collegava nessuno, quindi le funzioni sono invariate: `rsync --version` riporta `openssl-crypto` e l'elenco dei checksum `md5 md4 sha1 none`, come prima.
3. **Il binario rimane piccolo e destinato solo al target.** Viene ridotto con
   il cross `strip` (stessa convenzione di `01-v4l2-mpp.sh` di `60-app-camera`) e il controllo finale del rootfs in `create_firmware.sh` rifiuta i binari non ARM.

Un dettaglio della compilazione: `libcrypto.so.3` di Debian richiede esso stesso `libz` e `libzstd` al collegamento, quindi la compilazione passa `-Wl,-rpath-link,<multiarch-lib-dir>`. Questa opzione vale solo al collegamento: il binario non registra alcun rpath e all'esecuzione viene caricato `libcrypto.so.3` del firmware (Buildroot), che richiede solo `libc.so.6`.

## Verifica {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` viene eseguito senza stampante: controlla le voci `NEEDED`, confronta ogni requisito di versione `GLIBC_*` / `OPENSSL_*` con le librerie del rootfs originale, esegue `rsync --version` sotto `qemu-aarch64` con il rootfs originale come sysroot ed esegue una sincronizzazione funzionale `rsync -a --checksum` (contenuti, collegamento simbolico, riesecuzione pulita). Con il vecchio binario come terzo argomento esegue anche il controllo negativo: il vecchio binario deve fallire nello stesso ambiente con l'errore `libcrypto.so.1.1` di #632, dimostrando che il test rileva il bug.
