---
title: "Anycubic ACE przez multiACE"
---

# Anycubic ACE przez multiACE {#anycubic-ace-via-multiace}

Ta eksperymentalna integracja jest dostępna w profilu ForgeU1 `extended-multiace`, zarówno w wydaniach ForgeU1, jak i kompilacjach `rolling`. Pakiet multiACE jest pobierany dopiero po wybraniu go w panelu Konfiguracja oprogramowania układowego. Obraz oprogramowania go nie zawiera.

Integracja pakietuje [multiACE](https://github.com/decay71/multiACE), implementację obsługi Anycubic ACE stworzoną przez [Decay (@decay71)](https://github.com/decay71) i rozwijaną ze współtwórcami. Pierwszy pakiet dla U1 przygotował `@paxx12`, a implementacja ACE pochodzi od autorów multiACE.

Integracja ustala konkretną opublikowaną wersję multiACE do testów sprzętowych z obrazem `extended-multiace`. Pierwsze próby na drukarce potwierdziły, że po naprawieniu uprawnień urządzenia szeregowego ACE 2 Pro osiąga stan gotowości. Operacje na filamencie i ponowne połączenie są nadal testowane. Integracja pozostaje eksperymentalna, chociaż korzysta z regularnego wydania dostawcy.

multiACE działa podobnie do innych opcjonalnych aplikacji zewnętrznych w ForgeU1. Wersja wydania dostawcy jest ustalona w źródłach oprogramowania. Pakiet jest pobierany na żądanie i sprawdzany za pomocą sumy SHA256.

## Włączanie {#enable-it}

1. Zainstaluj obraz `extended-multiace` ze strony [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases).
2. Otwórz **Konfigurację oprogramowania układowego**, a następnie **Integracje**.
3. Ustaw **Integracja multiACE** na **Włączone**.
4. Potwierdź operację i poczekaj na ponowne uruchomienie drukarki.

Kanały ForgeU1 `stable` i `rolling` udostępniają odpowiedni obraz `extended-multiace`.

Przed włączeniem opcji usuń osobno zainstalowaną lub ręcznie uruchomioną kopię multiACE. Dwie kopie nie mogą być aktywne jednocześnie, ponieważ mogą próbować udostępniać te same moduły Klippera lub port interfejsu internetowego.

Dla adaptera przetestowanego z ACE 2 Pro (ID USB `1a86:7523`) dodaj `v2_extra_usb_ids: 1a86:7523` do istniejącej sekcji `[ace]` w `/home/lava/printer_data/config/extended/ace.cfg`. Domyślna konfiguracja celowo nie uznaje każdego ogólnego adaptera szeregowego za ACE. ForgeU1 instaluje trwałą regułę udev dla tego konkretnego ID USB, aby konto `lava` mogło otworzyć urządzenie szeregowe po uruchomieniu i ponownym podłączeniu USB. Ta reguła obejmuje również czteroportowy adapter CH9104 (ID USB `1a86:55d5`) używany do połączeń łańcuchowych. Po wgraniu zmiany sprawdź to działanie. Testowa drukarka wymagała wcześniej jednorazowej ręcznej korekty uprawnień, zanim ACE osiągnął gotowość.

Przy włączaniu multiACE ForgeU1 porównuje zainstalowany pakiet ze sprawdzoną wersją ustaloną w oprogramowaniu i aktualizuje go w razie potrzeby. Jeśli integracja jest już włączona, szybka akcja **Zaktualizuj przypięty pakiet multiACE** wykonuje tę samą aktualizację i ponownie uruchamia drukarkę.

Pierwsza instalacja pobiera też zależności WWW dostawcy w określonych wersjach i instaluje je w wersjonowanym pakiecie MultiACE. Może potrwać dłużej niż kolejne uruchomienia. Drukarka musi mieć możliwość pobrania pakietu i zależności. Zależności pozostają dostępne po ponownym uruchomieniu bez włączania trybu trwałości debugowania.

## Za co odpowiada ForgeU1 {#what-forgeu1-manages}

Oprogramowanie układowe zarządza integracją, a dostawca odpowiada za działanie ACE:

- Dokładny adres URL wydania dostawcy i suma SHA256 są zapisane w
  definicji pakietu oprogramowania układowego.
- Wydanie jest instalowane w `/oem/apps/multiace/` z dowiązaniem `latest`.
- Moduły Klippera dostawcy są montowane tylko do odczytu w miejsce fabrycznych ścieżek wyłącznie
  po wybraniu `components ace: multiace`.
- Fabryczne pliki nie są nadpisywane. Wyłączenie komponentu usuwa
  montowania i przywraca fabryczne ścieżki przy następnym uruchomieniu Klippera.
- Trwała konfiguracja znajduje się w
  `/home/lava/printer_data/config/extended/multiace/`.
- Konfiguracja dostawcy jest dowiązana w standardowym katalogu rozszerzonych plików
  Klippera tylko wtedy, gdy integracja zarządzana jest włączona.
- Interfejs WWW jest udostępniany przez uwierzytelnioną witrynę Fluidd lub Mainsail pod adresem
  `/multiace/`. Jego serwer nasłuchuje wyłącznie na localhost.
- Zarządzany pakiet dostawcy wyłącza samodzielną instalację, odinstalowanie,
  automatyczną aktualizację i zmianę trybu przez kopiowanie plików. Zmiana trybu pracy między multiACE a głowicą pozostaje możliwa. ForgeU1 aktualizuje pakiet według sprawdzonej wersji i sumy kontrolnej.
- ForgeU1 zachowuje bezpieczne przy ponawianiu czyszczenie przestarzałych makr pośredniczących w aktualizacji w
  trwałych konfiguracjach utworzonych przez starsze archiwum testowe. Nie przekazuje dawnej zmiennej środowiskowej wyłączającej aktualizacje. Zarządzany pakiet nie zawiera tych makr i sam wymusza tryb zarządzany.

Integracja używa niezależnego od platformy znacznika `.multiace-managed` w katalogu stanu trwałego. Zmiana pakietu zarządzanego od Decay definiuje następujące zasady współpracy z dostawcą:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (katalog zawierający `printer.cfg`,
  `/home/lava/printer_data/config` w U1)
- `MULTIACE_PRINTER_DATA`

Znacznik i ścieżki pozwalają multiACE odróżnić instalację zarządzaną przez platformę od samodzielnej bez wiązania kodu dostawcy ze ścieżkami ani nazwami ForgeU1. ForgeU1 przekazuje pięć uzgodnionych zmiennych zarządzanej usłudze WWW i zachowuje domyślne ścieżki Klippera dostawcy dla U1.

## Wyłączanie lub usuwanie {#disable-or-remove-it}

W panelu Konfiguracja oprogramowania układowego ustaw **Integracja multiACE** na **Wyłączone** i potwierdź ponowne uruchomienie. Usługa ForgeU1 zatrzymuje interfejs WWW, odmontowuje pliki dostawcy i usuwa pobrany pakiet. Trwała konfiguracja ACE pozostaje do wglądu lub ponownego użycia po włączeniu integracji.

Jeśli pakiet jest obecny, lecz nie można go aktywować, procedura aktywacji wycofuje częściowe montowania i pozostawia dostępne fabryczne ścieżki Klippera. Konflikt plików lub zajęty port WWW dostawcy powoduje błąd, dzięki czemu inna instalacja nie zostanie zastąpiona bez ostrzeżenia.

## Ustalona wersja i zakres {#current-pin-and-scope}

ForgeU1 używa multiACE `2.01.1` z [wydania wstępnego `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (poprawka z `release1.99`), zbudowanego z rewizji źródłowej [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). Dokładny adres URL zarządzanego archiwum i suma SHA256 są zapisane w definicji pakietu. Instalator nie korzysta ze zmiennego wydania `latest` ani niezweryfikowanej gałęzi. Wydanie zawiera tunel dla Gen 1, narzędzie wstępnej kontroli WWW i rozdzielone moduły Klippera (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` i pozostałe) jako wymagane pliki pakietu zarządzanego. ForgeU1 montuje każdy z nich w drzewie `extras` Klippera.

Gdy multiACE jest włączony, `filament_feed_ace.py` i `extruder_ace.py` zastępują `filament_feed.py` i `extruder.py`. Następujące poprawki ForgeU1 są wtedy nieaktywne:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (tylko fragment `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- wyższy limit `preload_length` z `39-feature-filament-feeders`

Zarządzane archiwum `v2.01.1` zawiera `tools/merge_ace_cfg.py`, więc przy odświeżaniu pakietu ForgeU1 wywołuje narzędzie dostawcy, aby scalić nowe opcje szablonu z istniejącym `ace.cfg` użytkownika.

To wstępna integracja do testów sprzętowych. Sprawdzono strukturę pakietu, weryfikację sumy kontrolnej, składnię powłoki i testy trybu zarządzanego po stronie dostawcy. Ładowanie, rozładowywanie, zmiana głowic, odzyskiwanie po błędzie i długie wydruki nadal wymagają sprawdzenia na podłączonej drukarce.

Problemy z protokołem ACE, wykrywaniem urządzeń i interfejsem multiACE zgłaszaj w rejestrze multiACE pod https://github.com/decay71/multiACE/issues.. Problemy z pakietem oprogramowania układowego, wyborem komponentu, uprawnieniami urządzenia i aktywacją zgłaszaj w rejestrze ForgeU1 pod https://github.com/bloodf/ForgeU1/issues..

Obraz `extended-multiace` jest oddzielny od profilu AFC. Żaden obraz ich nie łączy.
