---
title: "Mody"
---

# Mody {#mods}

`overlays/mods/<name>/` to miejsce na osobiste, eksperymentalne nakładki spoza utrzymywanej kompilacji `firmware-extended`. Pozwala autorom własnych forków lub zestawów funkcji zapisać swoją pracę w jednym katalogu nakładek, który można łączyć z innymi modami, bez utrzymywania osobnego forka.

## Nazewnictwo {#naming}

Katalog osobistego moda nazwij według swojej nazwy użytkownika GitHub. Nie używaj nazwy dodawanej funkcji:

```text
overlays/mods/<username>/
```

Zapobiega to kolizjom nazw osobistych modów i wskazuje ich właścicieli. Mody utrzymywane przez projekt mogą nosić nazwę funkcji, jeśli projekt publikuje dla nich osobny profil. Obecnie są to `devel`, `qemu`, `afc` i `multiace`.

## Dodawanie moda {#adding-a-mod}

1. Utwórz `overlays/mods/<username>/` z własnymi numerowanymi nakładkami
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`). Zachowaj taką samą strukturę jak w pozostałych kategoriach nakładek. Zobacz [Struktura nakładki](development.md#overlay-structure).
2. Skompiluj z nim własne oprogramowanie układowe:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Mody można łączyć. Są stosowane w podanej kolejności, więc można zestawiać je
   ze sobą i z modami utrzymywanymi przez projekt, np. `extended-<username>-devel`.

### Układ katalogów {#directory-layout}

Mod to katalog numerowanych nakładek umieszczony pod Twoją nazwą użytkownika. Ma tę samą strukturę co pozostałe kategorie nakładek. Tak może wyglądać mod `alice`, który dodaje własny komunikat MOTD i wyłącza fabryczną usługę:

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Dla każdego numerowanego katalogu (`01-custom-motd/`) kolejność jest następująca: najpierw `pre-scripts/`, potem `patches/`, następnie kopiowanie `root/`, a na końcu uruchomienie `scripts/`. Jeśli mod zawiera kilka numerowanych katalogów, cała sekwencja powtarza się w kolejności numerycznej.

### Poprawki {#patches}

Pliki w `patches/` to poprawki w formacie unified diff (`diff -u` / `git diff`). Polecenie `patch -p1` stosuje je od katalogu głównego oprogramowania układowego. Ścieżka wewnątrz `patches/` odpowiada ścieżce w oprogramowaniu, więc `patches/etc/init.d/S50motd.patch` modyfikuje `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Wygeneruj poprawkę względem pliku fabrycznego (np. z `./dev.sh make extract`, zobacz [Rozpakowywanie oprogramowania układowego](development.md#extract-firmware)), a potem zostaw w niej tylko potrzebne fragmenty.

### Pliki głównego systemu plików {#root-files}

Pliki z `root/` są kopiowane wprost do głównego systemu plików oprogramowania układowego z zachowaniem ścieżek i uprawnień. Na przykład `root/etc/motd` trafia do `$ROOTFS_DIR/etc/motd`. Używaj tego mechanizmu do dodawania nowych plików. Istniejące pliki fabryczne modyfikuj przez `patches/`. Zanim mechanizm skopiuje skrypt startowy lub plik binarny, nadaj mu `chmod 755` w drzewie `root/` moda i zapisz te uprawnienia w commicie. Kopiowanie ich nie poprawi.

### Skrypty {#scripts}

Pliki w `scripts/` (oraz `pre-scripts/`, które uruchamiają się przed zastosowaniem `patches/` i `root/`) to wykonywalne skrypty powłoki. Działają w środowisku `create_firmware.sh`, które eksportuje `$ROOTFS_DIR`:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

Używaj `scripts/` do zadań, których nie da się wykonać przez skopiowanie pliku ani przez poprawkę. Dotyczy to np. wartości znanych dopiero podczas kompilacji, pobierania i kompilowania zależności do głównego systemu plików oraz instalacji pakietów. Pliki statyczne umieszczaj w `root/`.

## Zasady {#rules}

- Projekt nie utrzymuje osobistych modów. Za ich działanie z
  najnowszym oprogramowaniem układowym odpowiada autor moda.
- Zgodność między modami nie jest gwarantowana. Problemy powstałe po połączeniu modów
  rozwiązują ich autorzy.
- Stabilne wydania domyślnie pomijają mody. Utrzymywane profile
  `afc` i `multiace` są dostępne w stabilnych wydaniach i kompilacjach rolling jako osobne, eksperymentalne obrazy oprogramowania układowego.
- Dojrzały mod można przenieść do
  `overlays/firmware-extended/` przez zwykły pull request.
