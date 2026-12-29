---
title: "rsync und OpenSSL"
---

# rsync und OpenSSL {#rsync-and-openssl}

ForgeU1 baut rsync aus dem Quellcode. Dieser Leitfaden beschreibt den Grund und die Anforderungen an den Build.

## Dateipfade {#where-it-lives}

- Installationsskript: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (baut rsync 3.2.9 aus dem Upstream-Quellarchiv und installiert die Binärdatei unter `/usr/local/bin/rsync`).
- Hinweise zum Overlay: `overlays/firmware-extended/01-system-utils/README.md`.
- Test: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (prüft die Bibliotheksverknüpfungen gegen das werkseitige Root-Dateisystem und führt `qemu-aarch64` aus. Ein Drucker ist nicht erforderlich).

## Der Fehler (#632) {#the-bug-632}

Die Firmware enthält OpenSSL 3.2.1. Im werkseitigen Root-Dateisystem gibt es nur `libcrypto.so.3`. `libcrypto.so.1.1` fehlt vollständig. Das wurde durch Extrahieren der Werksfirmware `U1_2.1.2.159` mit `scripts/extract_squashfs.sh` geprüft.

Die früher vom Overlay installierte rsync-Binärdatei stammte aus dem vorgefertigten CentOS-8-Archiv für aarch64 auf `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8 enthält OpenSSL 1.1, daher wurde die Binärdatei gegen OpenSSL 1.1 kompiliert:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

Sie hinterlegt die Versionsanforderung `OPENSSL_1_1_0`. Auf dem Drucker schlug sie genau wie in #632 beschrieben fehl:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

Nach dem Anlegen eines symbolischen Links von `libcrypto.so` auf `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

Der symbolische Link hilft nicht, weil OpenSSL 3 die von der Binärdatei benötigten versionierten Symbole nicht enthält. Auf `download.samba.org` gibt es kein vorgefertigtes rsync für aarch64, das gegen OpenSSL 3 gebaut wurde. Neuere Builds gibt es dort nur für x86_64, macOS und Cygwin. Ein Wechsel der Download-URL behebt den Fehler daher nicht. Die Binärdatei muss gebaut werden.

## Verhalten nach der Korrektur {#behaviour-after-the-fix}

`rsync_install.sh` lädt das **Quellarchiv** des Upstream-Projekts herunter (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, identisch mit der vom Upstream-Projekt veröffentlichten Prüfsumme für das Archiv der Version `v3.2.9`). Das Skript speichert es als `rsync-src-3.2.9.tar.gz` im Cache, getrennt vom alten Cache-Eintrag `rsync-3.2.7.tar.gz` für die vorgefertigte Binärdatei. Es kompiliert rsync mit der aarch64-Toolchain des Repositorys und verwendet dabei die arm64-Entwicklungsdateien für OpenSSL 3 aus dem Build-Abbild (`libssl-dev:arm64`, bereits durch `.github/dev/Dockerfile` installiert).

Diese drei Anforderungen werden vom Skript oder vom Test geprüft:

1. **Die Binärdatei ist gegen die OpenSSL-Version der Firmware gelinkt.** Die erzeugte
   Binärdatei hinterlegt `NEEDED libcrypto.so.3` (zusätzlich nur `libc.so.6`) und die Versionsanforderung `OPENSSL_3.0.0`, die das werkseitige `libcrypto.so.3` (OpenSSL 3.2.1) erfüllt. Die Installation lehnt eine Binärdatei ohne Verknüpfung zu `libcrypto.so.3` oder mit Verknüpfung zu `libcrypto.so.1.1` ab. Ändert sich die Build-Umgebung, schlägt dadurch der Build fehl, bevor eine nicht lauffähige Binärdatei ausgeliefert wird.
2. **Der Build übernimmt keine weiteren Bibliotheken vom Build-Host.** Alle
   optionalen Bibliotheken und Funktionen, die in der Firmware fehlen (xxhash, zstd, lz4, ACLs, xattrs), werden bei der Konfiguration ausdrücklich deaktiviert. `--with-included-popt --with-included-zlib` wählt die mitgelieferten Versionen von popt und zlib aus. Der Build linkt daher weder das dynamische `libpopt` noch `libz` des Hosts. Die alte vorgefertigte Binärdatei verwendete diese ebenfalls nicht. `rsync --version` meldet daher wie zuvor `openssl-crypto` und die Prüfsummenliste `md5 md4 sha1 none`.
3. **Die Binärdatei bleibt klein und auf die Zielarchitektur beschränkt.** Unnötige Symbole werden mit dem
   Cross-Tool `strip` entfernt, wie bei `60-app-camera` mit `01-v4l2-mpp.sh`. Die abschließende Prüfung des Root-Dateisystems in `create_firmware.sh` lehnt Nicht-ARM-Binärdateien ab.

Debians `libcrypto.so.3` benötigt beim Linken selbst `libz` und `libzstd`. Der Build übergibt daher `-Wl,-rpath-link,<multiarch-lib-dir>`. Das Flag wirkt nur beim Linken. Die Binärdatei speichert keinen rpath. Zur Laufzeit wird das von der Firmware mitgelieferte `libcrypto.so.3` aus Buildroot geladen, das nur `libc.so.6` benötigt.

## Prüfung {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` läuft ohne Drucker. Der Test prüft die `NEEDED`-Einträge und jede Versionsanforderung für `GLIBC_*` / `OPENSSL_*` gegen die Bibliotheken im werkseitigen Root-Dateisystem. Er führt `rsync --version` unter `qemu-aarch64` mit dem werkseitigen Root-Dateisystem als Sysroot aus und prüft eine tatsächliche Synchronisierung mit `rsync -a --checksum` (Inhalte, symbolischer Link, erneuter Lauf ohne Änderungen). Mit der alten Binärdatei als drittem Argument führt er zusätzlich eine Negativkontrolle durch. Die alte Binärdatei muss im selben Testaufbau mit dem Fehler `libcrypto.so.1.1` aus #632 fehlschlagen. So wird geprüft, dass der Test den Fehler erkennt.
