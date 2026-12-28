---
title: "Własne pliki konfiguracyjne Klippera i Moonrakera"
---

# Własne pliki konfiguracyjne Klippera i Moonrakera {#klipper-and-moonraker-custom-includes}


Dodawaj własne pliki konfiguracyjne Klippera i Moonrakera przez interfejs WWW Fluidd lub Mainsail.

Pliki konfiguracyjne są automatycznie wczytywane z:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Użycie {#usage}

1. Otwórz Fluidd lub Mainsail (`http://<printer-ip>`)
2. Przejdź do karty **Konfiguracja**
3. Otwórz katalog **extended/klipper/** lub **extended/moonraker/**
4. Utwórz pliki `.cfg` z własną konfiguracją
5. Po zmianach uruchom ponownie odpowiednią usługę

### Przykład własnego makra Klippera {#example-custom-klipper-macro}

Utwórz `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Przykłady konfiguracji kamer znajdziesz w sekcji [Obsługa kamer](camera_support.md#configuration).

## Ważne informacje {#important-notes}

- Wszystkie pliki `.cfg` w `extended/klipper/` i `extended/moonraker/` są automatycznie wczytywane
- Pliki konfiguracyjne są zachowywane po ponownym uruchomieniu
- Nie modyfikuj ani nie usuwaj plików zastępczych `00_keep.cfg`
- Nieprawidłowa konfiguracja uniemożliwi uruchomienie Klippera lub Moonrakera
- Dokładnie sprawdź zmiany przed rozpoczęciem druku

## Odzyskiwanie konfiguracji {#configuration-recovery}

Jeśli nieprawidłowa konfiguracja uniemożliwia działanie Moonrakera (drukarka nie łączy się z Wi-Fi), skorzystaj z instrukcji w sekcji [Konfiguracja oprogramowania układowego – odzyskiwanie i resetowanie](firmware_config.md#recovery--reset).

## Zobacz także {#see-also}

- [Reakcje na zdarzenia druku w Klipperze](klipper_hooks.md) – reaguj na zdarzenia `PRINT_START`, `PRINT_END` i `CANCEL_PRINT` we własnych plikach konfiguracyjnych
