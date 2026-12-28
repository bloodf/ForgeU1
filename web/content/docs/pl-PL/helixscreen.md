---
title: "Interfejs dotykowy HelixScreen (eksperymentalny)"
---

# Interfejs dotykowy HelixScreen (eksperymentalny) {#helixscreen-touchscreen-gui-experimental}

Zastąp fabryczny interfejs dotykowy Snapmaker przez [HelixScreen](https://github.com/prestonbrown/helixscreen), zewnętrzny interfejs dotykowy Klippera.

> **Uwaga:** HelixScreen jest pobierany na żądanie po wybraniu przez użytkownika. Zobacz
> [projekt integracji zewnętrznych](design/third_party.md), aby sprawdzić zasady zarządzania
> komponentami zewnętrznymi.

> **Ostrzeżenie:** funkcja jest eksperymentalna i zastępuje cały fabryczny interfejs.
> Funkcje ekranu Snapmaker, których nie ma w HelixScreen, są niedostępne,
> gdy jest on wybrany. Powrót do fabrycznego interfejsu wymaga zmiany jednego ustawienia.

## Opcje {#options}

- **snapmaker** – fabryczny interfejs dotykowy Snapmaker (domyślny)
- **helixscreen** – HelixScreen

## Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Komponenty Snapmaker i wybierz HelixScreen w ustawieniu Interfejs ekranu dotykowego. Panel pobierze i zainstaluje HelixScreen (około 46 MB do `/oem/apps/helixscreen`), a potem uruchomi drukarkę ponownie. Interfejs jest zmieniany dopiero przy starcie `lmd`.

Ponowne wybranie Snapmaker usuwa `/oem/apps/helixscreen` i uruchamia drukarkę ponownie. Powrót do HelixScreen pobierze go jeszcze raz.

## Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

Wymaga [dostępu SSH](ssh_access.md) do drukarki.

**Krok 1.** Pobierz HelixScreen (wymaga połączenia z internetem):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Krok 2.** Edytuj `extended/extended2.cfg` i ustaw `gui`:

```ini
[components]
gui: helixscreen
```

**Krok 3.** Uruchom drukarkę ponownie.

## Jak to działa {#how-it-works}

Fabryczny interfejs to `/usr/bin/gui`, uruchamiany i nadzorowany przez `/usr/bin/lmd` ze ścieżki zapisanej w pliku wykonywalnym. Nie ma skryptu startowego, którego ścieżkę można przekierować. Procedura `/etc/hooks/lmd.d/30-helixscreen.sh` montuje więc plik wykonywalny `helix-screen` w miejscu `/usr/bin/gui` przed uruchomieniem `lmd`. Dzięki temu `lmd` uruchamia i nadzoruje HelixScreen tak samo jak fabryczny interfejs. Fabryczny program nie startuje, więc nie przejmuje roli DRM master i ekran można przekazać bez konfliktu.

Montowanie odbywa się przy każdym starcie `lmd` i istnieje tylko w pamięci. Wybranie `snapmaker` lub ponowne uruchomienie bez tego ustawienia przywraca fabryczne działanie bez zmian na dysku.

[Zdalny ekran](remote_screen.md) nadal działa. HelixScreen rysuje przez DRM i nie zapisuje bufora ramki przechwytywanego przez `fb-http`, więc otrzymuje polecenie kopiowania każdej wyrenderowanej klatki do `/dev/fb0`.

## Ustawienia {#settings}

HelixScreen zapisuje swoje ustawienia, motywy i przypisania szpul w `printer_data/config/extended/helixscreen/`, więc pozostają po ponownym uruchomieniu i aktualizacji oprogramowania układowego. Domyślnie zapisywałby je we własnym katalogu instalacyjnym, zastępowanym przy pobieraniu nowej wersji.

`extended-recover` przenosi ten katalog, a `full-recover` usuwa go wraz z pozostałą rozszerzoną konfiguracją. Zobacz [Trwałość danych](data_persistence.md).

## Wykrywanie wad przez AI {#ai-defect-detection}

Wbudowane wykrywanie wad przez AI (`defect_detection.py` i obsługa kamery `lmd`) działa także przy wybranym `gui: helixscreen`. HelixScreen nie udostępnia fabrycznego menu AI, więc przełączaj główne wykrywanie, wykrywanie splątanego filamentu, kontrolę płyty roboczej i wykrywanie grudek na dyszy w panelu Konfiguracja oprogramowania układowego (**Wykrywanie wad przez AI**) lub przez `/server/ai_detection/status` i `/server/ai_detection/config` (zobacz [Rozszerzone API i kontrakty U1](u1_apis.md)).

## Znane ograniczenia {#known-limitations}

- **Kamera nie może być ustawiona na Wyłączone.** W takim przypadku `lmd`
  w ogóle nie startuje, a to on uruchamia interfejs. Dotyczy to również fabrycznego interfejsu.
