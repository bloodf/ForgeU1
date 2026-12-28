---
title: "Zdalny dostęp do ekranu"
---

# Zdalny dostęp do ekranu {#remote-screen-access}


Wyświetlaj ekran dotykowy drukarki i steruj nim zdalnie z dowolnej przeglądarki internetowej.

## Funkcje {#features}

- Odwzorowanie całego ekranu z obsługą dotyku
- Działa w przeglądarkach na komputerach, tabletach i telefonach
- Korzysta z uwierzytelniania Fluidd i Mainsail
- Obsługa progresywnej aplikacji internetowej (PWA)

## Dostęp {#access}

Po włączeniu otwórz `http://<printer-ip>/screen/`

## Włączanie zdalnego ekranu {#enabling-remote-screen}

Zdalny ekran jest domyślnie wyłączony.

### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji WWW i włącz Zdalny dostęp do ekranu.

### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg` i ustaw remote_screen na true:
```ini
[web]
remote_screen: true
```

**Krok 2.** Edytuj `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` i ustaw enabled na true:
```ini
[webcam gui]
enabled: true
```

**Krok 3.** Uruchom drukarkę ponownie, aby zastosować zmiany.

**Edycja w Fluidd lub Mainsail:**
1. Włącz **Tryb zaawansowany** w ustawieniach drukarki
2. Otwórz kartę Konfiguracja w Fluidd lub Mainsail
3. Edytuj pliki konfiguracyjne
4. Zapisz i uruchom drukarkę ponownie

**Edycja przez SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Diagnostyka {#troubleshooting}

**Zdalny ekran jest niedostępny:**
- Sprawdź, czy zdalny ekran jest włączony w obu plikach konfiguracyjnych
- Po włączeniu uruchom drukarkę ponownie
- Sprawdź, czy Fluidd lub Mainsail działa prawidłowo

**Ekran nie reaguje:**
- Odśwież stronę w przeglądarce
- Sprawdź reakcję fizycznego ekranu drukarki
- Uruchom ponownie usługę, wykonując `ssh lava@<printer-ip>`, a następnie `sudo /etc/init.d/S99fb-http restart`

## Tryb podglądu {#view-only-mode}

Zmień **Tryb zdalnego ekranu** w sekcji **WWW** w [Konfiguracji oprogramowania układowego](firmware_config.md), aby przełączać się między `Control (Touch Enabled)` a `View Only (Touch Blocked)`. Ustawienie jest zachowywane w `[web] remote_screen_view_only` w pliku `extended2.cfg` i steruje `/run/remote-screen-view-only`:

- `GET /screen/mode` zwraca `{"view_only":true}` lub `{"view_only":false}` (wymaga uwierzytelnienia).
- W trybie podglądu `/screen/touch` zwraca `403`, a `/screen/snapshot` i `/screen/stream` nadal udostępniają klatki.

## Szczegóły techniczne {#technical-details}

Zdalny ekran korzysta z lekkiego serwera HTTP w Pythonie (`fb-http.py`), który przechwytuje obrazy z bufora ramki i obsługuje zdarzenia dotykowe. Dostęp zapewnia nginx. Szczegóły implementacji znajdziesz w [README nakładki](../overlays/firmware-extended/61-app-remote-screen/README.md).
