---
title: "Warstwa zgodności AFC-Lite"
---

# Warstwa zgodności AFC-Lite {#afc-lite-stub-implementation}

**FUNKCJA EKSPERYMENTALNA** może zostać usunięta w dowolnym momencie bez uprzedzenia.

## Przegląd {#overview}

Lekka warstwa zgodności emuluje [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/), aby włączyć panele AFC w Fluidd i Mainsail. Udostępnia tylko stan i nie steruje sprzętem AFC.

## Przeznaczenie {#why-this-exists}

Umożliwia zarządzanie ekstruderami U1 przez interfejs `Fluidd/Mainsail`.

## Funkcje {#what-it-provides}

**Udostępnianie stanu:**

- Punkty końcowe stanu zgodne z AFC dla interfejsu Fluidd i Mainsail
- Przypisanie 4 ekstruderów U1 do torów AFC (E0–E3)
- Wyświetlanie informacji o filamencie z `print_task_config`
- Okno rozpoczęcia druku w Fluidd z wyborem toru dla każdej głowicy (Moonraker zgłasza
  metadane `filament_weights` i `filament_colors`. Ponownie przeskanuj metadane plików przesłanych przed aktualizacją)

**Makra:**

- `CHANGE_TOOL` – opakowuje `AUTO_FEEDING`
- `LANE_UNLOAD` – opakowuje `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` – opakowuje `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` – opakowuje `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` – opakowuje `SET_PRINT_EXTRUDER_MAP`

## Ograniczenia {#limitations}

**Brak obsługi:**

- Integracja ze Spoolmanem (planowana w przyszłym wydaniu)
- Śledzenie filamentu i bazy danych
- Konfiguracja toru zapasowego
- Przypisanie jednego ekstrudera do kilku logicznych głowic
- Sprzęt AFC (rozdzielacze, bufory i urządzenia fizyczne)

**Ograniczenia techniczne:**

- Ustawienia AFC.cfg nie mają zastosowania do AFC-Lite
- Zmiana koloru, materiału i innych danych filamentu odczytanego przez RFID za pomocą AFC nie jest obsługiwana i powoduje błąd
- Nie można zmieniać masy. Jest ustawiona na 1000 g
- Nie można zmieniać toru zapasowego
- Wszystkie operacje na filamencie używają fabrycznego `AUTO_FEEDING` U1
- Tylko raportowanie stanu bez sterowania sprzętem AFC

## Włączanie i wyłączanie {#enablingdisabling}

> **AFC Lite i pełny AFC-Klipper-Add-On nie mogą być włączone
> jednocześnie.** Włączenie pełnego dodatku najpierw wyłącza AFC Lite.
> Gdy pełny dodatek jest aktywny, nie można włączyć AFC Lite.
> Najpierw wyłącz pełny dodatek.

Włącz w ustawieniach Fluidd lub Mainsail w sekcji **Integracje → AFC Lite w Fluidd i Mainsail** albo ręcznie:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Aby wyłączyć:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Przykłady {#examples}

**Synchronizacja z Snapmaker Orca:**

![Synchronizacja AFC z Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Zmiana przypisań głowic:**

![Zmiana przypisań głowic AFC](images/afc_tools.gif)

## Zobacz także {#see-also}

- [Integracja ze Spoolmanem](spoolman.md) – automatyczne wyszukiwanie szpul, wiązanie UID tagów i śledzenie aktywnej szpuli przez SpoolLink
