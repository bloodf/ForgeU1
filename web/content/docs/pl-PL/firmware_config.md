---
title: "Konfiguracja oprogramowania układowego"
---

# Konfiguracja oprogramowania układowego {#firmware-configuration}


> Jeśli nadal używasz `extended.cfg`, przenieś ustawienia do `extended2.cfg` lub użyj konfiguracji oprogramowania układowego. Aktualizacja z ForgeU1 1.0.5 zachowuje istniejący plik `extended2.cfg`.

ForgeU1 można skonfigurować na dwa sposoby.

1. **Konfiguracja oprogramowania układowego przez WWW** - Narzędzie do zarządzania ustawieniami, aktualizowania oprogramowania układowego i rozwiązywania problemów
2. **extended2.cfg** - Plik konfiguracyjny do dostosowywania działania oprogramowania układowego

## Interfejs WWW konfiguracji oprogramowania układowego {#firmware-config-web-interface}

Otwórz konfigurację oprogramowania układowego pod adresem `http://<printer-ip>/firmware-config/` lub za pomocą przycisku **Konfiguracja oprogramowania układowego** na górnym pasku Fluidd i Mainsail. Przycisk otwiera nową kartę. Fluidd pokazuje go, gdy wybrane połączenie Moonraker ma tę samą nazwę hosta co bieżąca strona, niezależnie od portu. Po wybraniu innej nazwy hosta przycisk znika.

Interfejs ma pięć widoków (**Przegląd**, **Ustawienia**, **Działania**, **Aktualizacje i kopia zapasowa** oraz **Pomoc i dokumentacja**) dostępnych z paska nawigacji, który na małych ekranach znajduje się u dołu. Zawiera wspólną wyszukiwarkę w palecie poleceń (`/` lub `Ctrl+K`/`⌘K`), filtry kategorii, przełącznik **Tylko zmienione** pokazujący ustawienia różniące się od domyślnych, oznaczenia `Idle only` przy elementach blokowanych podczas druku, wysuwany panel pomocy kontekstowej (`?` w wierszach, oknach dialogowych i nagłówku) oraz wybór motywu `Auto` / `Dark` / `Light`. Ustawienia z dwiema opcjami mają przełączniki segmentowe, a ustawienia z co najmniej trzema opcjami mają listy rozwijane. Wszystkie zasoby i dokumentacja są wczytywane lokalnie, bez zewnętrznych czcionek, sieci CDN ani skryptów.

Konfiguracja oprogramowania układowego i Menedżer filamentu domyślnie używają języka przeglądarki. Możesz go zmienić przełącznikiem języka. Obie strony współdzielą ustawienie (`u1-locale`) w tej przeglądarce pod tym samym adresem źródłowym. Hebrajski używa układu od prawej do lewej. Brakujące tłumaczenia i instrukcje offline są wyświetlane po angielsku. Przetłumaczone instrukcje znajdziesz w [witrynie ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Konfiguracja oprogramowania układowego na górnym pasku Fluidd](screenshots/firmware-config-topbar.png) | ![Konfiguracja oprogramowania układowego na górnym pasku Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Uwaga:** Interfejs konfiguracji oprogramowania układowego jest dostępny tylko w trybie zaawansowanym. Na ekranie dotykowym drukarki przejdź do **Settings > Maintenance > Advanced Mode**, włącz tryb i uruchom drukarkę ponownie.

![Przegląd konfiguracji oprogramowania układowego](screenshots/firmware-config.png)

### Stan {#status}

Wyświetla informacje o systemie, w tym:
- Wersję bazowego oprogramowania układowego
- Wersję i profil kompilacji
- Aktywny slot oprogramowania układowego (A/B)
- Nazwę urządzenia

### Szybkie łącza {#quick-links}

Łącza dobierane na podstawie bieżących ustawień:
- **Interfejs WWW** - Otwiera Fluidd lub Mainsail
- **Wbudowana kamera** - Strumień z kamery (gdy włączono usługę `v4l2-mpp` z akceleracją sprzętową)
- **Kamera USB** - Strumień z kamery USB (jeśli jest włączona)
- **Zdalny ekran** - Dostęp do zdalnego ekranu (jeśli jest włączony)
- **Powiadomienia push** - Ustawienia powiadomień ([Powiadomienia push](notifications.md))

### Ustawienia {#settings}

Po zapisaniu okno dialogowe czeka na wczytanie zaktualizowanych ustawień. Jeśli zapis się powiódł, ale strona nie mogła ich wczytać, zamknij okno i wybierz **Odśwież**, zamiast powtarzać zmianę. Limit czasu żądań odświeżenia wynosi 30 sekund. Działania stają się dostępne w miarę wczytywania poszczególnych list wraz z komunikatami potwierdzenia.

Zmieniaj ustawienia bezpośrednio z interfejsu WWW:

| Ustawienie | Opcje | Opis |
|---------|---------|-------------|
| Interfejs | Fluidd, Mainsail | Przełączaj interfejsy WWW |
| Motyw WWW | Snapmaker U1 — ciemny, Snapmaker U1 — jasny, Fabryczny | Wybierz motyw Snapmaker U1 Studio dla Fluidd i Mainsail (`[web] theme`, domyślnie `u1-dark`). Po zmianie odśwież Fluidd lub Mainsail. Opcja **Fabryczny** przywraca własne preferencje aplikacji |
| Wymagaj logowania (tylko Fluidd) | Włączone, Wyłączone | Wymagaj logowania do API Moonraker |
| Reguły urządzeń USB | Wyłączone, Włączone | Przy uruchomieniu zastosuj [uprawnienia do portów szeregowych USB lub ustawienia zasilania koncentratora](data_persistence.md#usb-device-rules) bez włączania trybu debugowania ekranu dotykowego |
| Certyfikat HTTPS | Wyłączony, Z podpisem własnym, Dostarczony ręcznie, ACME | Skonfiguruj [HTTPS i opcjonalne certyfikaty klienta](https.md) |
| Syncthing | Wyłączony, Włączony | [Synchronizuj wybrane katalogi](syncthing.md) ze sparowanymi urządzeniami |
| Zapytaj AI | Wyłączone, Włączone | Pokaż [asystenta przeglądarki działającego tylko w trybie odczytu](assistant.md) |
| Ekspozycja wbudowanej kamery | Automatyczna, Ręczna | Wybierz sposób sterowania ekspozycją wbudowanej kamery z akceleracją sprzętową |
| Wbudowana kamera | Akceleracja sprzętowa (v4l2-mpp), Snapmaker, Wyłączona | Wybierz usługę kamery (wartość `paxx12` w pliku INI zachowano dla zgodności) |
| Rozdzielczość wbudowanej kamery | 1080p30, 1080p25, 1080p15, 1080p5 | Liczba klatek na sekundę wbudowanej kamery (tylko usługa `v4l2-mpp`. Rozdzielczość jest stała i wynosi 1080p ze względu na wykrywanie przez AI) |
| Strumień RTSP z kamery | Włączony, Wyłączony | Włącz strumieniowanie przez RTSP |
| Kamera USB | Włączona, Wyłączona | Włącz obsługę kamery USB |
| Rozdzielczość kamery USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Rozdzielczość i liczba klatek na sekundę kamery USB (tylko usługa `v4l2-mpp`) |
| Zdalny ekran | Włączony, Wyłączony | Włącz dostęp do zdalnego ekranu |
| Chroń aktywne wydruki | Włączone, Wyłączone | Odrzucaj zmiany konfiguracji oprogramowania układowego oraz żądania ponownego uruchomienia lub wyłączenia hosta z Fluidd lub Mainsail, jeśli zatrzymałyby aktywny wydruk ([szczegóły](#protect-active-prints)) |
| Przywracanie konfiguracji rozszerzonej | Włączone, Wyłączone | Pokaż sekcję tworzenia i przywracania kopii zapasowej ([szczegóły](#backup-and-restore)) |
| Ponowne uruchamianie i wyłączanie hosta z Fluidd | Włączone, Wyłączone | Zezwalaj na korzystanie z przycisków ponownego uruchamiania i wyłączania hosta w Fluidd i Mainsail przez dopuszczone narzędzie `sudo` |
| Wymagaj logowania do strumieni z kamer | Włączone, Wyłączone | Wymagaj zalogowania do Moonrakera na ścieżkach od `/webcam/` do `/webcam4/` (tylko Fluidd. RTSP na portach `:8554`/`:8555` omija nginx) |
| Eksporter metryk Klippera | Włączony, Wyłączony | Udostępniaj metryki Prometheus |
| Dostawca VPN | Brak, Tailscale | Włącz dostęp zdalny przez VPN (eksperymentalny) z opcjonalnym adresem URL własnego serwera sterowania (Headscale) |
| Chmura | Brak, OctoEverywhere | Włącz dostęp zdalny przez chmurę (eksperymentalny). Działa równolegle z uwierzytelnianiem WWW |
| Sieć | Nazwa hosta, Alias mDNS nazwy hosta | Ustaw nazwę hosta w systemie i DHCP ([nazwa hosta](hostname.md)) oraz rozgłaszanie `<mdns_hostname>.local` |
| Komponenty Snapmaker | Wykrywanie filamentu, Zapis tagów RFID, Usuń przypisanie szpuli bez tagu, Typ stołu grzewczego, Podajniki filamentu, Interfejs ekranu dotykowego (eksperymentalny), Język ekranu dotykowego | Wybierz wbudowane komponenty sprzętowe i interfejsu Snapmaker ([tłumaczenia](touchscreen_translations.md)) |
| Integracje | Aktualizacja oprogramowania układowego, Pomiń aktualne MCU przy wgrywaniu, AFC Lite przez Fluidd lub Mainsail, Integracja Spoolman, Magazyn tagów Spoolman, Czyszczenie pamięci podręcznej kart Spoolman, Zachowaj podtyp z tagu, Przypisuj szpulę wybraną we Fluidd, Grzałka komory Panda Breath / DragonBreath (oraz przełącznik oczekiwania na ostygnięcie) | Opcjonalne integracje akcesoriów i usług |
| Preferencje druku | Wymuś kalibrację siatki stołu, Przetwarzanie obiektów do siatki adaptacyjnej, Wymuś film poklatkowy, Bezpieczne wstrzymanie druku obiekt po obiekcie, Inteligentna kalibracja przepływu, Utrzymuj ręczną prędkość wentylatora wyciągowego, Minimalna prędkość wentylatora wyciągowego | Preferencje dotyczące przebiegu druku ([dostosowania](tweaks.md)) |
| Dostosowania | Maksymalna prędkość, Automatyczne strojenie TMC, Zmniejszony prąd TMC, Moc czytników RFID (sloty 3 i 4), Czujnik temperatury płyty głównej, Przyspieszenie osi Z, Limit czasu bezczynności, Rozdzielczość łuków, Wykresy Input Shaper, Makra cyklu druku Klippera, Wyłącz oszczędzanie energii Wi-Fi | Eksperymentalne dostosowania Klippera ([dostosowania](tweaks.md)) |
| Diagnostyka | Ominięcie uszkodzonej głowicy | Tymczasowe obejście termistora głowicy, umożliwiające dalsze korzystanie z pozostałych głowic ([faulty_toolhead](faulty_toolhead.md)) |

![Ustawienia konfiguracji oprogramowania układowego](screenshots/firmware-config-settings.png)

Zmiany zaczynają obowiązywać od razu, a powiązane usługi są uruchamiane ponownie.

Konfiguracja oprogramowania układowego wykonuje jedną zmianę naraz. Próba rozpoczęcia kolejnej zmiany w trakcie wykonywania poprzedniej jest odrzucana z kodem `Another operation is already in progress`. Rozpoczęta zmiana zostanie dokończona, nawet jeśli zamkniesz stronę.

### Chroń aktywne wydruki {#protect-active-prints}

Podczas trwającego lub wstrzymanego druku konfiguracja oprogramowania układowego i Moonraker odrzucają:

- Aktualizacje oprogramowania układowego z adresu URL lub pliku
- Przywracanie kopii zapasowej konfiguracji rozszerzonej
- **Uruchom ponownie Klippera** i **Uruchom ponownie system**
- Żądania ponownego uruchomienia i wyłączenia hosta wysyłane przez Fluidd i Mainsail (Moonraker zwraca HTTP `409`)
- **Przywróć domyślne ustawienia rozszerzone**, **Zresetuj ustawienia rozszerzone i przywróć zapasowe oprogramowanie układowe** oraz **Przełącz na zapasowe oprogramowanie układowe**
- Inne ustawienia i działania oznaczone `block_while_printing: true` w pliku YAML

Ustawienia bez tego oznaczenia nadal uruchamiają usługi ponownie podczas druku. Konfiguracja oprogramowania układowego pyta Moonrakera o stan druku. Jeśli Moonraker nie odpowie w ciągu 2 sekund, zmiana jest dozwolona, aby nadal można było naprawić drukarkę z uszkodzoną konfiguracją.

Aby mimo to wprowadzać te zmiany podczas druku, ustaw **Chroń aktywne wydruki** na **Wyłączone**.

### Moc czytników RFID (sloty 3 i 4) {#rfid-reader-power-slots-3-and-4}

Pozostaw **Fabryczna**, jeśli wszystkie tagi są odczytywane poprawnie. Sloty 3 i 4 korzystają z jednego czytnika. Jeśli w slocie 4 znajduje się szpula z tagiem, slot 3 może nie zostać odczytany lub może pokazywać filament slotu 4. W takim przypadku wybierz **Zmniejszona**, aby obniżyć moc czytnika w slotach 3 i 4 do około jednej czwartej. Oba sloty zmieniają się razem, ponieważ u jednego użytkownika obniżenie mocy tylko w slocie 3 uniemożliwiło odczyt w slocie 4. Ustawienia slotów 1 i 2 nigdy się nie zmieniają.

Jeśli slot przestanie odczytywać własny tag, wróć do ustawienia **Fabryczna** i sprawdź położenie tagu.

Aby sprawdzić zmianę:

1. Umieść szpule z tagami w obu slotach, 3 i 4.
2. Otwórz stronę filamentu i kilka razy naciśnij **Odczytaj tagi szpul**. Zmiana ustawienia uruchamia czytniki ponownie, więc tagi trzeba odczytać od nowa.
3. Powtórz z samą szpulą w slocie 3, a następnie z samą szpulą w slocie 4.

Każdy slot powinien za każdym razem pokazywać własny filament. Szczegóły w sekcji [Moc czytników RFID](design/rfid.md#rfid-reader-power).

### Diagnostyka {#troubleshooting}

Dostępne działania:
- **Pokaż wersje MCU** - Wyświetl wersje oprogramowania układowego mikrokontrolerów
- **Zbierz dzienniki systemowe** - Utwórz i pobierz dzienniki systemowe na potrzeby diagnostyki
- **Eksportuj kopię konfiguracji rozszerzonej** - Pobierz konfigurację rozszerzoną ([szczegóły](#backup-and-restore))
- **Uruchom ponownie Klippera** - Uruchom ponownie usługę Klipper
- **Uruchom ponownie Moonrakera** - Uruchom ponownie usługę Moonraker
- **Uruchom ponownie system** - Uruchom drukarkę ponownie
- **Cofnij zmiany** - Usuń zmiany konfiguracji i wyłącz trwały zapis danych
- **Przywróć zapasowe oprogramowanie układowe** - Przywróć poprzednią wersję oprogramowania układowego

### Skróty klawiaturowe {#keyboard-shortcuts}

Gdy aktywny element nie jest polem tekstowym, listą wyboru ani polem, w którym trwa wprowadzanie tekstu przy użyciu IME:

| Skrót | Działanie |
| --- | --- |
| `/` lub `Ctrl+K` / `⌘K` | Otwórz wspólną wyszukiwarkę ustawień, działań i dokumentacji |
| `?` | Otwórz panel pomocy kontekstowej bieżącej strony |
| `ArrowUp` / `ArrowDown` | Przechodź między wynikami wyszukiwania w palecie poleceń |
| `Home` / `End` | Przejdź do pierwszego lub ostatniego wyniku |
| `Enter` | Otwórz wybrany wynik |
| `Escape` | Zamknij najwyżej położony panel, okno dialogowe lub paletę poleceń |

### Kopia zapasowa i przywracanie {#backup-and-restore}

Przycisk **Eksportuj** pobiera `extended-config-backup.tar.gz`, czyli kopię katalogu `extended` z plikiem `extended2.cfg` i plikami z `klipper/` oraz `moonraker/`. Kopia zawiera wszelkie hasła i tokeny zapisane w tych plikach. Nie udostępniaj jej publicznie. Dostosowania będące dowiązaniami do plików z oprogramowania układowego są zapisywane jako kopie plików. Po przywróceniu zachowują zawartość z kopii zapasowej, a aktualizacje oprogramowania już ich nie zmieniają. Aby ponownie utworzyć dowiązanie, wyłącz i włącz dane dostosowanie. Kopia zapasowa pomija dowiązania symboliczne prowadzące do czegokolwiek innego niż pliki w `extended/` lub `/usr/local/share/` oraz dowiązania twarde do plików należących do innego użytkownika.

Aby przywrócić kopię zapasową:

1. Wybierz plik `.tar.gz` i naciśnij **Przywróć**
2. Bieżący katalog `extended` otrzyma nazwę `extended.backup.N`, a kopia zapasowa zajmie jego miejsce
3. Uruchom drukarkę ponownie

Plik może mieć do 10 MB przed rozpakowaniem i do 10 MB po rozpakowaniu, maksymalnie 500 wpisów i najwyżej 2 MB na plik. Archiwa z dowiązaniami, plikami urządzeń lub ścieżkami wykraczającymi poza katalog są odrzucane, a bieżąca konfiguracja pozostaje bez zmian.

Ustaw **Przywracanie konfiguracji rozszerzonej** na **Wyłączone**, aby ukryć sekcję i odrzucać przesyłane pliki przywracania.

### Aktualizacja oprogramowania układowego {#firmware-upgrade}

Oprogramowanie układowe można zaktualizować na dwa sposoby:

**Pobierz z adresu URL:**
1. Wpisz adres URL oprogramowania układowego
2. Kliknij „Pobierz i zaktualizuj”
3. System pobierze i zainstaluje oprogramowanie układowe

**Prześlij plik:**
1. Wybierz lub przeciągnij i upuść plik oprogramowania układowego
2. Kliknij „Prześlij i zaktualizuj”
3. Plik zostanie przesłany i zainstalowany

Po udanej aktualizacji system automatycznie uruchomi się ponownie.

## Plik konfiguracyjny (extended2.cfg) {#configuration-file-extended2cfg}

Aby uzyskać dostęp do ustawień zaawansowanych, edytuj plik konfiguracyjny bezpośrednio.

### Lokalizacja pliku {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Edycja pliku konfiguracyjnego {#editing-the-configuration-file}

Oprogramowanie układowe automatycznie tworzy plik `extended2.cfg`.

Niektóre opcje konfiguracji oprogramowania układowego, np. dostosowania i narzędzia diagnostyczne, instalują pliki w `extended/klipper/` lub `extended/moonraker/`, zamiast zapisywać ustawienia w `extended2.cfg`.

#### Przez Fluidd lub Mainsail {#via-fluiddmainsail}

1. Na drukarce przejdź do **Settings > Maintenance > Advanced Mode** i włącz tryb zaawansowany
2. Otwórz Fluidd lub Mainsail w przeglądarce (`http://<printer-ip>`)
3. Przejdź do karty **Konfiguracja**
4. Przejdź do katalogu `extended` i otwórz `extended2.cfg`
5. Dodaj lub zmień opcje konfiguracji (patrz niżej)
6. Zapisz plik
7. Uruchom drukarkę ponownie

#### Przez SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Po zapisaniu uruchom drukarkę ponownie.

### Opcje konfiguracji {#configuration-options}

#### [web] {#web}

**frontend** - Wybór interfejsu WWW (może być aktywny tylko jeden)
- `fluidd` (domyślnie) - Interfejs WWW Fluidd
- `mainsail` - Interfejs WWW Mainsail

**firmware_config** - Włącz lub wyłącz interfejs WWW konfiguracji oprogramowania układowego
- `true` (domyślnie) - Konfiguracja oprogramowania układowego dostępna pod adresem `/firmware-config/` po włączeniu trybu zaawansowanego
- `false` - Konfiguracja oprogramowania układowego wyłączona nawet w trybie zaawansowanym

**remote_screen** - Włącz dostęp do zdalnego ekranu pod adresem `http://<printer-ip>/screen/`
- `true` - Włącz podgląd zdalnego ekranu i sterowanie dotykiem w przeglądarce
- `false` (domyślnie) - Dostęp do zdalnego ekranu wyłączony

Uwaga: Zdalny ekran wymaga dodatkowej konfiguracji Moonrakera. Pełna instrukcja znajduje się w sekcji [Dostęp do zdalnego ekranu](remote_screen.md).

**protect_active_print** - Odrzucaj zmiany konfiguracji oprogramowania układowego, które zatrzymałyby aktywny wydruk
- `true` (domyślnie) - Zobacz [Ochrona aktywnych wydruków](#protect-active-prints)
- `false` - Zezwalaj na takie zmiany

**config_restore** - Przywróć kopię konfiguracji rozszerzonej w konfiguratorze oprogramowania układowego
- `true` (domyślnie) - Zobacz [Kopia zapasowa i przywracanie](#backup-and-restore)
- `false` - Ukryj sekcję i odrzucaj przesyłane pliki przywracania

**host_power_actions** - Zezwalaj na ponowne uruchamianie i wyłączanie hosta z Fluidd i Mainsail
- `true` (domyślnie) - Utwórz `/run/host-power-actions.enabled`, aby `/usr/bin/sudo` zezwalało na dopuszczone polecenia `reboot`, `poweroff` i `halt`
- `false` - Usuń plik zezwolenia, aby narzędzie odrzucało polecenia dotyczące zasilania hosta

**protect_cameras** - Wymagaj zalogowania do Moonrakera na ścieżkach od `/webcam/` do `/webcam4/`
- `true` - Wymuś `auth_request /webcam_auth_check;` dla ścieżek kamer w aktywnej witrynie nginx (tylko Fluidd. RTSP na portach `:8554` i `:8555` omija nginx)
- `false` (domyślnie) - Pozostaw dostęp do punktów końcowych HTTP kamer bez logowania

#### [camera] {#camera}

**internal** - Wybór usługi wbudowanej kamery (może być aktywna tylko jedna)
- `paxx12` (domyślnie) - Usługa kamery v4l2-mpp z akceleracją sprzętową, WebRTC i filmami poklatkowymi
- `snapmaker` - Fabryczna usługa kamery Snapmaker
- `none` - Wyłącz wbudowaną kamerę

**internal_resolution** - Liczba klatek na sekundę wbudowanej kamery (tylko usługa `v4l2-mpp`. Rozdzielczość jest stała i wynosi 1080p ze względu na wykrywanie przez AI)
- `1080p30`, `1080p25` (domyślnie), `1080p15`, `1080p5`

**usb** - Wybór usługi kamery USB
- `paxx12` - Włącz kamerę USB z usługą `v4l2-mpp` z akceleracją sprzętową pod adresem `http://<printer-ip>/webcam2/`
- `none` (domyślnie) - Kamera USB wyłączona

**usb_resolution** - Rozdzielczość i liczba klatek na sekundę kamery USB (tylko usługa `v4l2-mpp`)
- `1080p30`, `1080p25` (domyślnie), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Włącz obsługę strumieniowania RTSP (tylko usługa `v4l2-mpp`)
- `true` - Włącz strumieniowanie RTSP pod adresem `rtsp://<printer-ip>:8554/stream` (wbudowana) i `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (domyślnie) - Strumieniowanie RTSP wyłączone

**logs** - Miejsce zapisu dzienników usługi kamery
- `syslog` - Włącz zapisywanie dzienników w `/var/log/messages`

#### [components] {#components}

**rfid** - System wykrywania tagów filamentu
- `snapmaker` (domyślnie) - Wbudowany czytnik RFID Snapmaker
- `external` - Wyłącz wbudowane czytniki (przydatne w przypadku czytników zewnętrznych)
- `openrfid` - Alternatywne wykrywanie z rozszerzoną obsługą szpul i tagów
- `openrfid-generic` - Jak openrfid, ale oznacza wszystkich producentów szpul jako Generic

Instrukcję konfiguracji znajdziesz w sekcji [Alternatywne wykrywanie filamentu](design/rfid.md#enabling-openrfid).

**rfid_tag_writer** - Włącz polecenia zapisu tagów NTAG215/216 w formacie OpenSpool (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Wczytaj `filament_tag_writer` w Klipperze
- `false` (domyślnie) - Pozostaw zapis tagów wyłączony

**rfid_clear_stale** - Usuń zapisane informacje o szpuli, gdy żaden tag nie odpowiada podczas ładowania lub uruchamiania Klippera
- `true` - Traktuj `FM175XX_CARD_ACTIVATE_ERR` podczas ładowania lub uruchamiania jako polecenie usunięcia (zmiany ręczne zostają zachowane)
- `false` (domyślnie) - Zachowaj zapisane wcześniej informacje o szpuli

**skip_current_mcu_flash** - Pomiń wgrywanie oprogramowania MCU, które mają już wersję docelową, podczas `upgrade_all`
- `true` - Pomiń wgrywanie oprogramowania głównego MCU i MCU głowic, gdy `get_mcu_version` jest zgodne z `MCU_DESC` (patrz [Kanały aktualizacji oprogramowania układowego](firmware_upgrade.md))
- `false` (domyślnie) - Wgraj oprogramowanie wszystkich MCU, tak jak w oprogramowaniu fabrycznym

**gui_language** - Język fabrycznego interfejsu ekranu dotykowego
- `stock` (domyślnie) - Języki oprogramowania fabrycznego
- `pl-PL`, `it-IT`, `pt-PT` - Dołączone tłumaczenie wyświetlane w miejsce angielskiego. Zobacz [Tłumaczenia ekranu dotykowego](touchscreen_translations.md)

Możesz też [przesłać własne tłumaczenie ekranu dotykowego](touchscreen_translations.md#uploading-a-language). Język ekranu dotykowego jest niezależny od ustawienia przeglądarki.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Głowica zapasowa](backup_toolhead.md), gdy szpula się zablokuje lub skończy
- `none` - Zachowanie fabryczne (domyślnie)
- `auto` - Przełącz na głowicę z pasującym filamentem
- `screen` - Dodatkowo pozwala wybrać zapas na ekranie dotykowym

#### [rfid_power] {#rfid_power}

**slot34** - Moc czytników RFID w slotach 3 i 4
- `stock` (domyślnie) - Moc z konfiguracji fabrycznej (`medium` dla slotu 3 na niektórych płytkach, w pozostałych przypadkach pełna moc)
- `reduced` - Około 25% fabrycznej mocy w slotach 3 i 4

Zobacz [Moc czytników RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Włącz zdalny dostęp przez SSH za pomocą dropbear
- `true` - Włącz dostęp przez SSH (logowanie hasłem i kluczem publicznym)
- `pubkey_only` - Włącz dostęp przez SSH z logowaniem wyłącznie kluczem publicznym (logowanie hasłem wyłączone)
- `false` (domyślnie) - SSH wyłączone

Informacje o autoryzowanych kluczach i kluczach hosta znajdziesz w sekcji [Dostęp przez SSH](ssh_access.md).

**vpn** - Dostawca VPN do dostępu zdalnego (może być aktywny tylko jeden)
- `none` (domyślnie) - VPN wyłączony
- `tailscale` - Połącz się ze swoją siecią Tailnet przez [Tailscale](https://tailscale.com)

**vpn_login_server** - Opcjonalny adres URL własnego serwera sterowania Tailscale (np. Headscale), przekazywany jako `--login-server` do `tailscale up`

Instrukcję konfiguracji znajdziesz w sekcji [Dostęp zdalny przez VPN](vpn.md).

**cloud**
- `none` (domyślnie) - Nie włączono żadnego dostawcy chmury.
- `octoeverywhere` - Dostęp zdalny przez [OctoEverywhere.com](https://octoeverywhere.com) (odczytuje klucz API Moonrakera przez `moonraker.sock` po włączeniu uwierzytelniania WWW)

Instrukcję konfiguracji znajdziesz w sekcji [Usługi chmurowe dla druku 3D](cloud.md).

#### [network] {#network}

**wlan_powersave_disable** - Wyłącz oszczędzanie energii Wi-Fi
- `true` (domyślnie) - Wyłącz oszczędzanie energii Wi-Fi
- `false` - Zachowaj fabryczny sposób oszczędzania energii Wi-Fi

**hostname_mode** - Tryb nazwy hosta DHCP i systemu (patrz [Nazwa hosta drukarki](hostname.md))
- `stock` (domyślnie) - Zachowaj fabryczną nazwę hosta `U1` i nie uruchamiaj monitorowania zmian nazwy
- `auto` - Synchronizuj nazwę hosta z nazwą drukarki
- `custom` - Użyj `[network] hostname`

**hostname** - Własna nazwa hosta zgodna z RFC 1123 (1–63 znaki), używana, gdy `hostname_mode` ma wartość `custom`

**mdns_hostname_alias** - Rozgłaszaj również `<mdns_hostname>.local` jako usługę mDNS `_http._tcp` obok rekordu mDNS opartego na numerze seryjnym
- `true` (domyślnie) - Rozgłaszaj alias, gdy jest poprawny i różni się od nazwy opartej na numerze seryjnym
- `false` - Rozgłaszaj tylko fabryczny rekord numeru seryjnego

#### [runtime] {#runtime}

**service_supervisor** - Uruchamiaj ponownie usługi ForgeU1 po awarii
- `true` (domyślnie) - Uruchamiaj konfigurację oprogramowania układowego i inne obsługiwane usługi pod nadzorem `fake-service`
- `false` - Uruchamiaj je bezpośrednio

#### [monitoring] {#monitoring}

**klipper_exporter** - Włącz eksporter metryk Prometheus dla Klippera
- `:9101` - Udostępnij metryki pod adresem `http://<printer-ip>:9101/metrics`
- Własny format: `[host]:port` (np. `127.0.0.1:9101`, `:8080`)
- Brak wartości (domyślnie) - Eksporter Klippera wyłączony

Informacje o integracji z Grafana, Home Assistant lub DataDog znajdziesz w sekcji [Monitorowanie](monitoring.md).

#### [spoolman] {#spoolman}

Zarządzana w konfiguracji oprogramowania układowego w sekcji **Ustawienia → Integracje**. Opcjonalne klucze obejmują `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` i `fluidd_assign`. Szczegóły w sekcji [Integracja Spoolman](spoolman.md).

### Przykładowa konfiguracja {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Rozpoznawanie zmienionych ustawień {#identifying-customized-settings}

Gdy zmienisz plik konfiguracyjny, system automatycznie utworzy obok niego plik `.default` z oryginalnymi wartościami domyślnymi. Jeśli na przykład dostosujesz `extended2.cfg`, w tym samym katalogu znajdziesz `extended2.cfg.default`.

Ułatwia to:
- Sprawdzenie, które pliki zostały zmienione
- Porównanie zmian z wartościami domyślnymi
- Przywrócenie ustawień domyślnych w razie potrzeby

Pliki `.default` są aktualizowane przy każdym uruchomieniu, aby odzwierciedlały bieżące wartości domyślne oprogramowania.

## Ważne informacje {#important-notes}

- Po zmianie `extended2.cfg` uruchom drukarkę ponownie, aby zastosować zmiany
- Plik ma format INI z sekcjami takimi jak `[camera]` i `[web]`
- Wiersze rozpoczynające się od `#` są komentarzami i są pomijane
- Jeśli w `extended2.cfg` jest wiersz, którego nie można przetworzyć, usługi stosują ustawienia domyślne do czasu jego poprawienia
- Dla wbudowanej kamery może być aktywna tylko jedna usługa naraz
- Tylko jeden interfejs WWW może być aktywny naraz
- Wiele ustawień w konfiguracji oprogramowania układowego aktualizuje `extended2.cfg`, ale niektóre opcje także
  zarządzają plikami w `extended/klipper/` lub `extended/moonraker/`

## Odzyskiwanie i resetowanie {#recovery--reset}

### Przywracanie konfiguracji domyślnej {#reset-to-default-configuration}

Aby przywrócić domyślną konfigurację rozszerzoną, usuń katalog `extended` lub zmień jego nazwę na karcie konfiguracji Fluidd lub Mainsail, a następnie uruchom drukarkę ponownie.

### Odzyskiwanie hasła {#password-recovery}

Jeśli zapomnisz hasła administratora Moonrakera, gdy włączony jest wymóg logowania hasłem (tylko Fluidd):

1. Utwórz pusty plik o nazwie `extended-recover.txt` na nośniku USB
2. Podłącz nośnik USB do drukarki
3. Uruchom drukarkę ponownie
4. Zostanie utworzona kopia zapasowa konfiguracji rozszerzonej, w tym ustawień uwierzytelniania, a konfiguracja zostanie zresetowana
5. Odłącz nośnik USB
6. W konfiguracji oprogramowania układowego ponownie włącz wymóg logowania hasłem (tylko Fluidd), aby wygenerować nowe hasło administratora

**Ważne:** Metoda `extended-recover.txt` resetuje CAŁĄ konfigurację rozszerzoną, w tym uwierzytelnianie. Pozostałe ustawienia (kamera, VPN itd.) również wrócą do wartości domyślnych.

### Odzyskiwanie po problemach z konfiguracją {#recovery-from-configuration-issues}

Jeśli nieprawidłowa konfiguracja uniemożliwia działanie Moonrakera (drukarka nie łączy się z Wi-Fi):

1. Utwórz pusty plik o nazwie `extended-recover.txt` na nośniku USB
2. Podłącz nośnik USB do drukarki
3. Uruchom drukarkę ponownie
4. Kopia konfiguracji rozszerzonej zostanie zapisana w `extended.backup.N`, a ustawienia wrócą do wartości domyślnych
5. Odłącz nośnik USB (plik odzyskiwania zostanie automatycznie usunięty)

W systemie Windows z włączoną opcją „Ukryj rozszerzenia znanych typów plików” plik może zostać zapisany jako `extended-recover.txt.txt`. Obie nazwy są rozpoznawane.

Drukarka musi móc usunąć `extended-recover.txt` i `full-recover.txt`. Jeśli nośnik USB jest zabezpieczony przed zapisem, odzyskiwanie zostanie pominięte, ponieważ w przeciwnym razie powtarzałoby się przy każdym uruchomieniu.

**Ważne:** Zarówno `extended-recover.txt`, jak i `full-recover.txt` przywracają `[remote_access]` `ssh` do `false`. Jeśli nie da się ukończyć wstępnej konfiguracji, dostęp przez SSH zostanie zablokowany, chyba że na nośniku USB umieścisz też `enable-ssh.txt` (patrz [Ponowne włączanie SSH przez USB](#re-enabling-ssh-via-usb)).

### Pełne odzyskiwanie {#full-recovery}

Jeśli powyższe resetowanie konfiguracji rozszerzonej nie wystarcza, np. zapisana zmiana lub flaga `/oem/.debug` zachowuje nieprawidłowy stan po kolejnych uruchomieniach, użyj pełnego odzyskiwania. Oprócz resetowania konfiguracji rozszerzonej usuwa ono `/oem/.printer_data` i `/oem/.debug`, a następnie uruchamia drukarkę ponownie, aby nakładka (`S01aoverlayfs`) i dane drukarki (`S48setup-lava-env`) zostały odtworzone z wartości domyślnych.

1. Utwórz pusty plik o nazwie `full-recover.txt` na nośniku USB
   (Rozpoznawana jest również nazwa `full-recover.txt.txt`)
2. Podłącz nośnik USB do drukarki
3. Uruchom drukarkę ponownie
4. Drukarka usuwa plik odzyskiwania, czyści flagi trwałego zapisu i debugowania,
   oznacza konfigurację rozszerzoną do zresetowania i uruchamia się ponownie
5. Odłącz nośnik USB

**Ważne:** Pełne odzyskiwanie resetuje CAŁĄ konfigurację rozszerzoną (w tym przywraca `[remote_access]` `ssh` do `false`) oraz usuwa utrwalone zmiany i dane drukarki. Użyj go tylko wtedy, gdy zwykłe resetowanie przez `extended-recover.txt` nie rozwiązuje problemu.

### Ponowne włączanie SSH przez USB {#re-enabling-ssh-via-usb}

Zarówno `extended-recover.txt`, jak i `full-recover.txt` przywracają `[remote_access]` `ssh` w `extended2.cfg` do `false`, co blokuje dostęp przez SSH, jeśli nie da się ukończyć wstępnej konfiguracji. Aby włączyć SSH przy uruchomieniu bez ekranu dotykowego i interfejsu WWW:

1. Utwórz pusty plik o nazwie `enable-ssh.txt` na nośniku USB w formacie FAT32
   (W systemie Windows z ukrytymi rozszerzeniami plików rozpoznawana jest też nazwa `enable-ssh.txt.txt`)
2. Podłącz nośnik USB do drukarki
3. Uruchom drukarkę ponownie
4. Podczas uruchamiania `S49extended-config` ustawia `[remote_access]` `ssh` na `true` w pliku
   `extended2.cfg`, zapisuje wynik i bieżące adresy IPv4 w `/mnt/udisk/enable-ssh-log.txt` oraz usuwa plik wyzwalający tylko wtedy, gdy aktualizacja się powiedzie, a odczyt `[remote_access]` `ssh` zwróci `true`. W przeciwnym razie `enable-ssh.txt` pozostaje na nośniku USB, a w dzienniku zapisywany jest błąd i wskazówka użycia `extended-recover.txt`.
5. Drukarka czeka w tle do 90 sekund na odpowiedź usługi Dropbear i przydzielenie adresu IPv4. W dzienniku `dropbear` wskazuje, czy usługa odpowiada, a `ssh_enable` informuje, czy zastosowano ustawienie. Przed odłączeniem nośnika USB odczekaj pełne 2 minuty.

Możesz umieścić `enable-ssh.txt` obok `extended-recover.txt` (lub `full-recover.txt`) na tym samym nośniku USB, aby zresetować konfigurację i zachować dostęp przez SSH po odzyskaniu.

### Własne rozszerzenia instalowane przez SSH {#custom-extensions-installed-via-ssh}

Powyższe metody odzyskiwania resetują tylko zmiany wprowadzone przez obsługiwaną konfigurację rozszerzoną. Instalowanie rozszerzeń lub modyfikacji innych firm przez SSH (np. [helixscreen](https://github.com/prestonbrown/helixscreen)) zapisuje pliki poza tym mechanizmem, więc ani `extended-recover.txt`, ani `full-recover.txt` nie gwarantują ich cofnięcia. Takie zmiany mogą uszkodzić system, a w niektórych przypadkach znacznie utrudnić jego odzyskanie.

Instaluj własne rozszerzenia przez SSH tylko wtedy, gdy rozumiesz ryzyko i wiesz, jak przywrócić drukarkę do działania. Jeśli wystąpi awaria, spróbuj odzyskać drukarkę w tej kolejności:

1. `extended-recover.txt` — resetuje tylko konfigurację rozszerzoną
2. `full-recover.txt` — usuwa również utrwalone zmiany, dane drukarki oraz flagę
   debugowania, a następnie uruchamia drukarkę ponownie
3. Wgraj ponownie oprogramowanie fabryczne lub ForgeU1 (patrz [Instrukcja instalacji](install.md)), jeśli
   żadna metoda odzyskiwania nie rozwiąże problemu

## Powiązana dokumentacja {#related-documentation}

- [Obsługa kamer](camera_support.md) - Funkcje kamer i strumieniowanie przez WebRTC
- [Własne pliki dołączane przez Klippera i Moonrakera](klipper_includes.md) - Dodawaj własne pliki konfiguracyjne
- [Makra cyklu druku Klippera](klipper_hooks.md) - Reaguj na zdarzenia cyklu druku za pomocą makr
- [Trwały zapis danych](data_persistence.md) - Jak działa trwały zapis
- [Dostęp zdalny przez VPN](vpn.md) - Bezpieczny dostęp zdalny przez Tailscale
- [Grzałka komory Panda Breath](panda_breath.md) - Integracja BIQU Panda Breath z Klipperem
