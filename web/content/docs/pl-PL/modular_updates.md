---
title: "Rozdzielone aktualizacje modułowe oprogramowania układowego"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Rozdzielone aktualizacje modułowe oprogramowania układowego {#split-modular-firmware-updates}

ForgeU1 dzieli aktualizacje na trzy warstwy. Po wgraniu bazowego `.bin` można oddzielnie aktualizować funkcje rozszerzone i dołączone aplikacje z [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Warstwy {#layers}

| Warstwa | Plik wydania | Typowy rozmiar | Kiedy jest aktualizowana |
|---|---|---|---|
| Bazowy `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Nowe wersje fabrycznego systemu Snapmaker, aktualizacje jądra lub modułów, wgrywanie oprogramowania MCU albo zmiany skryptów wczesnego rozruchu lub odzyskiwania |
| Warstwa rozszerzona | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interfejs i zaplecze konfiguracji oprogramowania układowego, SpoolLink, menedżer filamentu, konfiguracje OpenRFID, Fluidd i Mainsail, fragmenty konfiguracji nginx, mechanizmy obsługi zdarzeń oraz zmodyfikowane pliki Pythona Klippera i Moonrakera |
| Samodzielne aplikacje | `U1_apps_manifest_<version>.json` + `extended-pkg` | Po 2–25 MB | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Manifest aktualizuje tylko aplikacje zdefiniowane w zainstalowanym obrazie bazowym. [Syncthing](syncthing.md) wymaga ForgeU1 Base w wersji `v1.1.0` lub nowszej, a MultiACE profilu `extended-multiace`.

Podstawowy rozruch, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` i skrypty odzyskiwania zawsze pozostają w bazowym obrazie SquashFS tylko do odczytu i nie mogą zostać nadpisane przez warstwę modułową.

## Jak to działa {#how-it-works}

1. W konfiguracji oprogramowania układowego (**Przegląd** lub **Aktualizacje i kopia zapasowa**) kliknij **Sprawdź dostępność aktualizacji modułowej** (używa `[components] fork_upgrade`, domyślnie `auto`).
   - Jeśli wydanie zawiera `U1_apps_manifest_<version>.json`, `extended-module` weryfikuje prefiks adresu repozytorium, rozmiar w bajtach i skrót SHA256, sprawdza nazwę hosta HTTPS każdego wpisu na podstawie definicji pakietu bazowego i zapisuje nadpisania zawierające wyłącznie dane w `/oem/modules/extended-pkg/<name>.override`.
   - Jeśli wydanie zawiera `U1_layer_<profile>_<version>.tar.gz` zgodne z `/etc/BUILD_PROFILE` i ma nowszą wersję, `extended-module` zapisuje `/run/modular-upgrade/pending-layer.json`.
2. Kliknij **Zainstaluj modułową warstwę rozszerzoną**, aby pobrać pakiet, zweryfikować rozmiar i SHA256, bezpiecznie rozpakować go do `/oem/modules/extended/layer-<version>`, zweryfikować `manifest.json` (`profile` i `base_version`), atomowo zaktualizować dowiązania symboliczne `active`/`previous` i uruchomić drukarkę ponownie.
3. Podczas rozruchu `S49modular-layer` uruchamia `extended-module boot-activate` po `S49extended-config`, ale przed `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` i `S90lmd`.
   - Montowania wiązane tylko do odczytu zastępują `bind_dirs` i `bind_files`, z wyjątkiem `etc/nginx/fluidd.d`, które najpierw próbuje użyć zapisywalnego `overlayfs` na tmpfs (aby `bespok3d-pkg` mogło umieścić dowiązania symboliczne `web-location`), a gdy `overlayfs` jest niedostępne, używa montowania wiązanego tylko do odczytu.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) najpierw próbują użyć zapisywalnego `overlayfs` na tmpfs, następnie `overlayfs` tylko do odczytu, a jeśli `overlayfs` jest niedostępne, stosują montowania wiązane tylko do odczytu dla poszczególnych plików.
4. `S99modular-confirm` ponawia sprawdzenie w tle (30 prób co 3 s, łącznie ok. 90 s) i uruchamia `extended-module confirm-boot`, gdy Moonraker odpowie HTTP `200` lub `401` na `http://127.0.0.1:7125/server/info`, konfiguracja oprogramowania układowego odpowie HTTP `200` na `http://127.0.0.1:9091/api/enabled` (gdy `[web] firmware_config` ma wartość `true` i istnieje `/oem/printer_data/.fluidd`), a Klipper (`klippy.py`) działa. Nie wymaga, aby Klipper zgłaszał `ready`, i nie sprawdza `S50nginx` ani `S90lmd`. Jeśli inna usługa ulegnie awarii mimo przejścia tych kontroli, użyj ręcznie **Przywróć poprzednią warstwę modułową** lub `extended-module rollback`.

## Bezpieczeństwo i odzyskiwanie {#safety-and-recovery}

- **Blokada wersji bazowej:** Warstwy wymagają dokładnej zgodności `/etc/BASE_VERSION`. Jeśli wgrasz nowszy pełny `.bin` z inną wersją bazową, `boot-activate` wyłączy niezgodną warstwę i wykona czysty rozruch z obrazu bazowego.
- **Ochrona przed pętlą rozruchu:** Jeśli podczas dwóch kolejnych uruchomień nie uda się osiągnąć `confirm-boot`, `S49modular-layer` automatycznie przywraca `active` do `previous` lub wyłącza warstwę i uruchamia obraz bazowy, jeśli `previous` nie istnieje.
- **Ręczne przywracanie poprzedniej wersji:** Kliknij **Przywróć poprzednią warstwę modułową** w konfiguracji oprogramowania układowego lub uruchom `extended-module rollback` przez SSH.
- **Odzyskiwanie przez USB:** `extended-recover.txt` czyści `active`, `.boot-pending` i `/oem/modules/extended-pkg/*.override`. `full-recover.txt` całkowicie usuwa `/oem/modules`.
- **Bezpieczeństwo nadpisań:** `extended-pkg` nigdy nie wykonuje `source` na plikach `.override`. Przetwarza tylko `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 znaki szesnastkowe) i `PKG_STRIP_COMPONENTS` (`0` lub `1`).

## Lokalne kompilowanie plików modułowych {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Wyłączanie aktualizacji modułowych {#disabling-modular-updates}

Ustaw **Integracje → Aktualizacje modułowe (warstwa i aplikacje)** na **Wyłączone** (`[components] modular_updates: false` w `extended2.cfg`).
