---
title: "rsync i OpenSSL"
---

# rsync i OpenSSL {#rsync-and-openssl}

Dlaczego ForgeU1 kompiluje rsync ze źródeł i jakie warunki musi spełniać ta kompilacja.

## Pliki {#where-it-lives}

- Instalator: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (kompiluje rsync 3.2.9 z archiwum źródłowego projektu i instaluje plik binarny w `/usr/local/bin/rsync`).
- Uwagi o nakładce: `overlays/firmware-extended/01-system-utils/README.md`.
- Test: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (kontrole powiązań z bibliotekami z fabrycznego głównego systemu plików i uruchomienie `qemu-aarch64` bez drukarki).

## Błąd (#632) {#the-bug-632}

Oprogramowanie układowe zawiera OpenSSL 3.2.1. Jego główny system plików zawiera tylko `libcrypto.so.3`. Fabryczny system plików nie zawiera `libcrypto.so.1.1`, co sprawdzono, rozpakowując fabryczne oprogramowanie układowe `U1_2.1.2.159` przez `scripts/extract_squashfs.sh`.

Plik binarny rsync instalowany wcześniej przez nakładkę pochodził z gotowego archiwum dla CentOS 8 aarch64 na `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8 zawiera OpenSSL 1.1, więc ten plik skompilowano z OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

Plik deklaruje wymóg wersji `OPENSSL_1_1_0`. Na drukarce kończył się dokładnie takim błędem jak w zgłoszeniu #632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

A po utworzeniu dowiązania symbolicznego `libcrypto.so` do `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

Dowiązanie symboliczne nie rozwiązuje problemu, ponieważ OpenSSL 3 nie zawiera wersjonowanych symboli wymaganych przez plik binarny. `download.samba.org` nie udostępnia gotowego rsync dla aarch64 skompilowanego z OpenSSL 3. Nowsze kompilacje są dostępne tylko dla x86_64, macOS i Cygwin. Zmiana adresu pobierania nie wystarczy. Trzeba skompilować plik binarny.

## Zachowanie po poprawce {#behaviour-after-the-fix}

`rsync_install.sh` pobiera oryginalne archiwum **źródeł** (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, zgodna z sumą kontrolną opublikowaną przez projekt źródłowy dla archiwum wydania `v3.2.9`). Zapisuje je w pamięci podręcznej jako `rsync-src-3.2.9.tar.gz` (osobno od poprzedniego gotowego pliku `rsync-3.2.7.tar.gz`). Następnie kompiluje je skrośnie zestawem narzędzi aarch64 z repozytorium, używając plików programistycznych OpenSSL 3 dla arm64 z obrazu kompilacji (`libssl-dev:arm64`, zainstalowane przez `.github/dev/Dockerfile`).

Trzy warunki sprawdzane przez skrypt lub test:

1. **Plik binarny korzysta z OpenSSL dostarczanego z oprogramowaniem układowym.** Skompilowany
   plik deklaruje zależności od `NEEDED libcrypto.so.3` i wyłącznie dodatkowego `libc.so.6` oraz wymóg wersji `OPENSSL_3.0.0`, którą udostępnia fabryczna biblioteka `libcrypto.so.3` (OpenSSL 3.2.1). Instalator odrzuca plik binarny bez powiązania z `libcrypto.so.3` lub wciąż powiązany z `libcrypto.so.1.1`. Ewentualna zmiana środowiska przerwie kompilację przed wydaniem pliku, który się nie uruchomi.
2. **Plik binarny nie korzysta z dodatkowych bibliotek hosta kompilacji.** Wszystkie
   opcjonalne biblioteki i funkcje niedostarczane z oprogramowaniem układowym (xxhash, zstd, lz4, ACL i xattrs) są jawnie wyłączane przy konfiguracji. Opcja `--with-included-popt --with-included-zlib` wybiera dołączone popt i zlib, więc kompilacja nie łączy dynamicznie z `libpopt` ani `libz` hosta. Poprzedni gotowy plik również ich nie używał, więc zestaw funkcji pozostaje taki sam. `rsync --version` zgłasza jak wcześniej `openssl-crypto` i listę sum kontrolnych `md5 md4 sha1 none`.
3. **Plik binarny pozostaje mały i przeznaczony wyłącznie dla architektury docelowej.** Symbole usuwa
   skrośne narzędzie `strip` (zgodnie z konwencją `01-v4l2-mpp.sh` z `60-app-camera`). Końcowa kontrola głównego systemu plików w `create_firmware.sh` odrzuca pliki binarne spoza ARM.

Debianowa biblioteka `libcrypto.so.3` sama wymaga `libz` i `libzstd` podczas łączenia, dlatego kompilacja przekazuje `-Wl,-rpath-link,<multiarch-lib-dir>`. Flaga działa tylko na etapie łączenia. Plik binarny nie zapisuje rpath. Podczas uruchamiania ładowana jest biblioteka `libcrypto.so.3` oprogramowania układowego (z Buildroot), która wymaga tylko `libc.so.6`.

## Weryfikacja {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` działa bez drukarki. Sprawdza wpisy `NEEDED` i każdy wymóg wersji `GLIBC_*` / `OPENSSL_*` względem bibliotek fabrycznego głównego systemu plików, uruchamia `rsync --version` pod `qemu-aarch64` z fabrycznym głównym systemem plików jako sysroot i testuje synchronizację `rsync -a --checksum` (zawartość, dowiązanie symboliczne, ponowne uruchomienie bez zmian). Jeśli otrzyma poprzedni plik binarny jako trzeci argument, wykonuje też kontrolę negatywną. Stary plik musi w tym samym środowisku testowym zwrócić błąd `libcrypto.so.1.1` ze zgłoszenia #632, co potwierdza wykrywanie usterki.
