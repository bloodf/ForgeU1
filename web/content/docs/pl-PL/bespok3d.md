---
title: "Wtyczki Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Wtyczki Bespok3d {#bespok3d-plugins}

ForgeU1 zawiera `bespok3d-pkg`, niezależnie zaimplementowany menedżer pakietów na licencji GPL-3.0. Pozwala przeglądać i instalować zgodne wtyczki społeczności `.b3` z katalogu [Bespok3d](https://github.com/Bespok3d) bez opuszczania konfiguracji oprogramowania układowego.

Format `.b3` i indeks są utrzymywane przez twórców Bespok3d na licencji `AGPL-3.0-or-later`. ForgeU1 nie zawiera kodu źródłowego Bespok3d ani archiwów `.b3`. Drukarka pobiera pakiety na żądanie przez HTTPS.

## Jak to działa w ForgeU1 {#how-it-works-on-forgeu1}

Otwórz **Aktualizacje i wtyczki** w [konfiguracji oprogramowania układowego](firmware_config.md) i wybierz sekcję **Bespok3d**:

1. Kliknij **Odśwież katalog**, aby pobrać `index.json` z `Bespok3d/main-index`.
2. Przejrzyj wpisy oznaczone jako **Zgodne**, np. `panda-pwr`, `u1-audio` lub `layer-intervalometer`.
3. Instaluj i aktualizuj wtyczki, steruj usługami (`start`, `stop`, `restart`) lub odinstalowuj wtyczki bezpośrednio z interfejsu internetowego.

ForgeU1 pozostawia fabryczne `S90lmd` bez zmian i uruchamia usługi wtyczek w tle pod `S99bespok3d-plugins`, z limitem pamięci cgroup `96M` i opcjonalnym nadzorem `fake-service`.

## Ochrona przed konfliktami i weryfikacja {#conflict-guards-and-verification}

Przed instalacją dowolnego archiwum `.b3`, `bespok3d-pkg`:

- Odrzuca wtyczki już wbudowane w ForgeU1 (w tym `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` i `rfid-*`).
- Odrzuca różnice `install.instrument`, umieszczanie plików w `kernel-module` i kolizje ze ścieżkami nienależącymi do pakietu.
- Odrzuca adresy URL bez HTTPS, zbyt duże archiwa (`> 48 MB`), ścieżki bezwzględne, wyjście poza katalog przez `..`, dowiązania symboliczne w ZIP i pliki spoza `manifest.json["files"]` (z wyjątkiem `manifest.json` i `manifest.json.sig`).
- Sprawdza skrót `fingerprint` katalogu do wykrywania zmian (jeśli jest dostępny) i weryfikuje każdy wpis `sha256` wymieniony w `manifest.json["files"]`. Oddzielne podpisy GPG (`manifest.json.sig`) nie są jeszcze weryfikowane.

Każdy zainstalowany plik i deskryptor usługi jest rejestrowany w `/oem/bespok3d/installed/<name>.json`, aby odinstalowanie usuwało wszystkie utworzone dowiązania symboliczne i deskryptory.

## Wymóg aktywnej warstwy modułowej i kontrole nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Zapisywalne nakładki rootfs:** Umieszczanie plików w `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) lub `/home/lava/moonraker/moonraker/components` (`moonraker-component`) wymaga aktywnej [modułowej warstwy rozszerzonej](modular_updates.md), aby `extended-module boot-activate` zamontowało te katalogi jako zapisywalne `overlayfs` na tmpfs. Po rozruchu z bazowego SquashFS bez aktywnej warstwy modułowej katalogi pozostają tylko do odczytu i `bespok3d-pkg` odrzuca instalację podczas wstępnej kontroli zapisu.
- **Weryfikacja nginx:** `bespok3d-pkg` sprawdza konfigurację nginx za pomocą `nginx -t` podczas instalacji i aktualizacji (wycofuje zmiany w razie błędu) oraz podczas `S49zbespok3d-relink` przy rozruchu (tworzy brakujące `/var/log/nginx` i `/var/cache/nginx` oraz usuwa dowiązania do fragmentów `bespok3d-*` po nieudanej weryfikacji, aby `S50nginx` mogło się uruchomić). Po instalacji lub odinstalowaniu nie przeładowuje automatycznie działającego `nginx`. Przeładuj `S50nginx` lub uruchom drukarkę ponownie, aby zastosować dodane lub usunięte trasy.

## Konfiguracja {#configuration}

Przełącz obsługę wtyczek Bespok3d w sekcji **Ustawienia → Integracje → Wtyczki Bespok3d (.b3)** lub w `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

Polecenia CLI na drukarce:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
