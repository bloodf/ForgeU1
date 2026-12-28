---
title: "Wtyczki i narzędzia uzupełniające"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Wtyczki i narzędzia uzupełniające {#companion-plugins-and-tools}

Te wtyczki i narzędzia sprzętowe o otwartym kodzie źródłowym współpracują z **ForgeU1** i drukarką Snapmaker U1.

## Wtyczki OrcaSlicer {#orcaslicer-plugins}

| Projekt | Przeznaczenie | Współpraca z ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Wtyczka OrcaSlicer 2.5+ do konfiguracji druku, z przypisywaniem głowic, podglądem kamer na żywo, profilami filamentu z RFID, synchronizacją Spoolman, menedżerem plików i ustawieniami oprogramowania układowego | Odczytuje `GET /firmware-config/api/capabilities` i używa [interfejsów API Wave 7](u1_apis.md) (uwierzytelnianie przez `X-Api-Key`, Bearer, plik cookie lub `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inwentarz Spoolman dla OrcaSlicer z automatyczną synchronizacją profili filamentu i bieżącym podglądem slotów drukarki | Współpracuje z [SpoolLink](spoolman.md), aby ustawienia slicera odpowiadały załadowanym szpulom |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Wycenia każdą płytę roboczą z uwzględnieniem kosztu filamentu ze Spoolman, energii, pracy, opłat, wyceny partii i ofert | Odczytuje koszty filamentu z tej samej instancji Spoolman, z której korzysta ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Tworzy kieszenie na magnesy i tagi NFC z automatycznym wstrzymywaniem druku w OrcaSlicer 2.5+ | Współpracuje z `PAUSE`/`RESUME` w Klipperze i bezpiecznym wstrzymaniem druku obiekt po obiekcie w ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Rozmieszcza części na płycie według ich faktycznej geometrii, dzięki czemu wklęsłości pozwalają dopasować części do siebie | Narzędzie do rozmieszczania działające w samym slicerze, zgodne z zadaniami druku ForgeU1 |

## Sprzęt i narzędzia komputerowe {#companion-hardware-and-desktop-tools}

| Projekt | Przeznaczenie | Współpraca z ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Waga do filamentu oparta na ESP32-S3, z otwartym kodem źródłowym, NFC, lokalnym inwentarzem WWW, opcjonalnym Spoolman i modelami CAD do druku | Śledzi pozostałą masę i tagi szpul obok funkcji [OpenRFID](design/rfid.md#enabling-openrfid) i [Spoolman](spoolman.md) ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Rozszerzenie Szybkiego podglądu macOS do plików druku 3D i CAD (STL, wielokolorowy 3MF, STEP, IGES, GLB, OBJ) oraz Markdown | Wyświetla podgląd wyeksportowanych płyt U1 i poradników z repozytorium lokalnie na macOS |

## Korzystanie z U1 Control z ForgeU1 {#using-u1-control-with-forgeu1}

1. Zainstaluj [U1 Control](https://github.com/bloodf/u1control) w OrcaSlicer 2.5 lub nowszym.
2. Podaj adres drukarki (`http://<printer-ip>`).
3. Jeśli w [konfiguracji oprogramowania układowego](firmware_config.md) włączono **Wymagaj logowania** (`force_logins: true`), podaj klucz API Moonrakera (`X-Api-Key`) lub zaloguj się, aby przejść kontrole uwierzytelniania nginx dla `/firmware-config/`, `/screen/` i `/webcam*/`.
4. `u1control` wywołuje `GET /firmware-config/api/capabilities`, aby wykryć `brand: "ForgeU1"`, wersję aktywnej warstwy, kamery, interfejs ekranu, tryb samego podglądu i dostępne punkty końcowe.

Pełną listę punktów końcowych znajdziesz w sekcji [Interfejsy API i kontrakty ForgeU1](u1_apis.md).
