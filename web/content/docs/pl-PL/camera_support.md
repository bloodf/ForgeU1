---
title: "Obsługa kamer"
---

# Obsługa kamer {#camera-support}


ForgeU1 obsługuje sprzętowo przyspieszone kamery ze strumieniowaniem WebRTC.

## Funkcje {#features}

- Obsługa kamer z przyspieszeniem sprzętowym (Rockchip MPP/VPU) i strumieniowaniem WebRTC
- Obsługa wewnętrznej kamery MIPI CSI i kamer USB
- Strumieniowanie WebRTC z małym opóźnieniem (najlepsza jakość i wydajność)
- Wykrywanie kamer USB podłączanych w trakcie pracy
- Gotowe ustawienia rozdzielczości i liczby klatek na sekundę (tylko usługa `v4l2-mpp`)
- Sterowanie kamerą przez WWW z zapisywaniem ustawień
- Opcjonalne strumieniowanie RTSP
- Zgodność z wykrywaniem AI i funkcjami Snapmaker Cloud

## Dostęp do kamer {#accessing-cameras}

### Wbudowana kamera {#internal-camera}

Otwórz `http://<printer-ip>/webcam/`

Kamera wewnętrzna jest automatycznie konfigurowana i włączana.

### Kamera USB {#usb-camera}

Otwórz `http://<printer-ip>/webcam2/`

Kamerę USB trzeba najpierw włączyć. Zobacz [Konfiguracja kamery USB](#usb-camera-configuration).

## Ustawienia kamery {#camera-controls}

**Uwaga: ustawienia kamery i strumieniowanie RTSP są dostępne tylko w usłudze kamery z przyspieszeniem sprzętowym (`v4l2-mpp`).**

Usługa `v4l2-mpp` udostępnia interfejs WWW do zmiany ustawień kamery w czasie rzeczywistym. Dostępne ustawienia zależą od możliwości kamery.

### Dostęp do ustawień kamery {#accessing-camera-controls}

Ustawienia kamery są dostępne pod adresami:
- Kamera wewnętrzna: `http://<printer-ip>/webcam/control`
- Kamera USB: `http://<printer-ip>/webcam2/control`

Po ustawieniu danej kamery na **Przyspieszenie sprzętowe (`v4l2-mpp`)** (`paxx12` w `extended2.cfg`) panel Konfiguracja oprogramowania układowego pokazuje obok odsyłaczy do strumieni także skróty **Ustawienia kamery wewnętrznej** i **Ustawienia kamery USB**.

Aby ponownie uruchomić włączone usługi strumieniowania kamer `v4l2-mpp` (`S99v4l2-mpp-mipi` i `S99v4l2-mpp-usb`) bez ponownego uruchamiania drukarki, wybierz **Uruchom ponownie strumienie kamer** w sekcji **Działania → Usługi** panelu konfiguracji.

### Zapisywanie ustawień {#settings-persistence}

Ustawienia kamer są automatycznie zachowywane po ponownym uruchomieniu:
- Kamera wewnętrzna: `/oem/printer_data/config/extended/camera/case.json`
- Kamera USB: `/oem/printer_data/config/extended/camera/usb.json`

Aby przywrócić ustawienia domyślne kamery, usuń odpowiedni plik JSON i uruchom drukarkę ponownie.

## Konfiguracja {#configuration}

### Wybór kamery wewnętrznej {#internal-camera-selection}

ForgeU1 domyślnie używa własnej usługi kamery z przyspieszeniem sprzętowym (`paxx12` / `v4l2-mpp`).

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Kamery i wybierz usługę kamery wewnętrznej lub ją wyłącz. Zmiana sterownika kamery i trybu strumieniowania jest zablokowana podczas druku:
- **Przyspieszenie sprzętowe (`v4l2-mpp`)** (wartość INI `paxx12` dla zgodności) zatrzymuje `S90lmd`, uruchamia ponownie `S99v4l2-mpp-mipi` i uruchamia `S90lmd`, aby `20-camera-selection.sh` wczytał wstępnie `libv4l2-imposter.so` i utrzymał aktywny ekran dotykowy. Następnie uruchamia ponownie Moonrakera.
- **Snapmaker** (`snapmaker`) zatrzymuje `S99v4l2-mpp-mipi`, uruchamia ponownie `S90lmd` z fabryczną ścieżką kamery i uruchamia ponownie Moonrakera, aby `/etc/hooks/moonraker.d/14-internal-camera.sh` usunął `[webcam case]` z `02_internal_camera.cfg`. Dzięki temu na liście kamer nie pozostaje niedziałający wpis próbujący się połączyć.
- **Wyłączone** (`none`) prosi o potwierdzenie, zapisuje `[camera] internal: none` w `extended2.cfg`, usuwa `[webcam case]` z `02_internal_camera.cfg` oraz zatrzymuje `S99v4l2-mpp-mipi` i `S90lmd`. Zatrzymanie `lmd` wyłącza ekran dotykowy (w tym HelixScreen) i wykrywanie wad przez AI także po ponownym uruchomieniu, aż do włączenia kamery wewnętrznej.

Gdy `camera-internal` ustawiono na `paxx12` lub `paxx12-ai`, w sekcji Kamery pojawia się **Tryb strumieniowania kamery wewnętrznej** (`camera-internal-stream-mode`) z opcjami `WebRTC` (domyślna), `H.264` i `MJPEG`. Zmiana zapisuje `[camera] internal_stream_mode` w `extended2.cfg` i uruchamia ponownie Moonrakera, aby `/etc/hooks/moonraker.d/14-internal-camera.sh` zaktualizował istniejący wpis `[webcam case]` w `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` bez tworzenia duplikatów kamer.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`.

Aby przełączyć się na fabryczną usługę kamery Snapmaker:
```ini
[camera]
internal: snapmaker
```

Aby całkowicie wyłączyć kamerę wewnętrzną (wyłącza to też filmy poklatkowe):
```ini
[camera]
internal: none
```

**Krok 2.** Opcjonalnie ustaw `internal_stream_mode` w sekcji `[camera]` pliku `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

Procedura `/etc/hooks/moonraker.d/14-internal-camera.sh` generuje ponownie `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` przy uruchomieniu Moonrakera z pojedynczą sekcją `[webcam case]`. Jeśli istniejący plik nie zawiera `# Managed by `, jego kopia jest jednorazowo zapisywana w `02_internal_camera.cfg.bak`.

**Dostępne tryby strumieniowania:**
- `webrtc` – strumień WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, domyślnie)
- `h264` – strumień H264/MJPEG w ramce iframe (`iframe`, `/webcam/player`)
- `mjpeg` – strumień MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Krok 3.** Uruchom drukarkę ponownie, aby zastosować zmiany.

Uwaga: dla kamery wewnętrznej może działać jednocześnie tylko jedna usługa kamery i jeden tryb strumieniowania.

### Konfiguracja kamery USB {#usb-camera-configuration}

Obsługa kamery USB jest domyślnie wyłączona (tylko usługa `v4l2-mpp`).

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred-1}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Kamery i włącz obsługę kamery USB. Panel automatycznie skonfiguruje usługę kamery i strumieniowanie Moonrakera.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced-1}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`, aby włączyć kamerę USB:
```ini
[camera]
usb: paxx12
```

**Krok 2.** Opcjonalnie ustaw `usb_stream_mode` w sekcji `[camera]` pliku `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

Procedura `/etc/hooks/moonraker.d/15-usb-camera.sh` generuje ponownie `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` przy uruchomieniu Moonrakera z pojedynczą sekcją `[webcam usb]`. Jeśli istniejący plik nie zawiera `# Managed by `, jego kopia jest jednorazowo zapisywana w `03_usb_camera.cfg.bak`.

**Dostępne tryby strumieniowania:**
- `webrtc` – strumień WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, domyślnie)
- `h264` – strumień H264/MJPEG w ramce iframe (`iframe`, `/webcam2/player`)
- `mjpeg` – strumień MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Ustawienia kamery USB w Fluidd" width="300"/>

**Krok 3.** Uruchom drukarkę ponownie, aby zastosować zmiany.

Aby wyłączyć kamerę USB, ustaw `usb: none` w extended2.cfg.

Po włączeniu kamera USB jest dostępna pod `http://<printer-ip>/webcam2/`, a `/etc/hooks/moonraker.d/15-usb-camera.sh` automatycznie synchronizuje `03_usb_camera.cfg` Moonrakera z `[camera] usb` i `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), zawsze używając tej samej sekcji `[webcam usb]`. Gdy `[camera] usb_stream_mode` nie jest ustawione, procedura przenosi starszy wpis `h264` lub `mjpeg` z `03_usb_camera.cfg` i zapisuje go w `extended2.cfg`.

Interfejsy API JSON do sterowania kamerami są dostępne pod `/webcam/api/controls` (wewnętrzna) i `/webcam2/api/controls` (USB). Obsługuje je `/server/camera_controls/*` (zobacz [Rozszerzone API i kontrakty U1](u1_apis.md)).

Uwaga: dla każdej kamery może być aktywny tylko jeden tryb strumieniowania.

### Rozdzielczość i liczba klatek na sekundę {#resolution--framerate}

Dostępne tylko dla usługi kamery **Przyspieszenie sprzętowe (`v4l2-mpp`)**.

Kamera wewnętrzna pracuje w stałej rozdzielczości 1080p wymaganej do wykrywania AI. Można tylko zmniejszyć liczbę klatek na sekundę. W kamerze USB można zmniejszyć oba parametry, aby ograniczyć zużycie pasma i procesora.

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred-2}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Kamery i wybierz **Rozdzielczość kamery wewnętrznej** lub **Rozdzielczość kamery USB**. Opcja kamery wewnętrznej pojawia się po ustawieniu jej na `paxx12` lub `paxx12-ai`. Opcja USB pojawia się po ustawieniu kamery USB na `paxx12`.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced-2}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Opcje kamery wewnętrznej: `1080p30`, `1080p25` (domyślna), `1080p15`, `1080p5`.

Opcje kamery USB: `1080p30`, `1080p25` (domyślna), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Krok 2.** Uruchom ponownie odpowiednią usługę kamery (`S99v4l2-mpp-mipi` lub `S99v4l2-mpp-usb`) lub drukarkę, aby zastosować zmiany.

### Ekspozycja kamery wewnętrznej {#internal-camera-exposure}

Ręczna ekspozycja wymaga obrazu bazowego ForgeU1 `1.1.0`. Kamera wewnętrzna `paxx12` domyślnie używa automatycznej ekspozycji. Wybierz **Ekspozycja kamery wewnętrznej** w panelu Konfiguracja oprogramowania układowego, aby zachować `exposure` i `analogue_gain` z ustawień kamery, lub ustaw `internal_exposure: manual` w sekcji `[camera]` pliku `extended2.cfg`. Uruchom drukarkę ponownie, aby zastosować ustawienie. Ręczna ekspozycja wpływa także na obraz używany przez wykrywanie AI i filmy poklatkowe. Dostosuj ją do oświetlenia.

Ustawienie nie dotyczy `snapmaker` ani `paxx12-ai`. Gdy wybrano `manual`, zmiana trybu kamery wewnętrznej w panelu uruchamia ponownie drukarkę, aby zastosować właściwe ustawienia. Po zmianie trybu przez edycję pliku konfiguracji uruchom drukarkę ponownie.

### Strumieniowanie RTSP {#rtsp-streaming}

Strumieniowanie RTSP jest domyślnie wyłączone (tylko usługa `v4l2-mpp`).

W obrazie Base `1.1.0` każdy klient RTSP ma osobną kolejkę. Gdy kolejka się zapełni, klient wznawia odbiór od następnej klatki kluczowej H.264 (IDR) z parametrami SPS i PPS. Transmisja HTTP pozostaje bez zmian.

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred-3}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Kamery i włącz strumieniowanie RTSP.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced-3}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`, aby włączyć RTSP:
```ini
[camera]
rtsp: true
```

**Krok 2.** Uruchom drukarkę ponownie, aby zastosować zmiany.

Strumienie RTSP będą dostępne pod adresami:
- Kamera wewnętrzna: `rtsp://<printer-ip>:8554/stream`
- Kamera USB: `rtsp://<printer-ip>:8555/stream`

### Dodatki do widoku kamery w Fluidd {#fluidd-camera-mods}

Opcjonalne dodatki do podglądu z kamer w Fluidd, domyślnie wyłączone:
- **Powiększenie** – przewijaj, aby powiększyć obraz do 8 razy, przeciągnij, aby go przesunąć, lub kliknij dwukrotnie, aby przywrócić widok
- **Powiększenie i nakładka** – powiększenie oraz panel stanu na obrazie z kamery. Pokazuje stan druku, plik, postęp, pozostały czas i przewidywaną godzinę zakończenia (szacunek slicera uwzględniający postęp), temperatury dyszy, stołu i komory, głowice z kolorami filamentu i oznaczeniem aktywnej głowicy, przełącznik oświetlenia, liczbę klatek na sekundę i przycisk zatrzymania

Dodatki są dostępne tylko w Fluidd. Mainsail działa bez zmian.

#### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred-4}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji WWW i wybierz **Dodatki kamery Fluidd**. Odśwież Fluidd (Ctrl+F5), aby zastosować zmiany.

#### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced-4}

Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Opcje: `off` (domyślna), `zoom`, `overlay`. Odśwież Fluidd, aby zastosować zmiany.

### Dziennik kamery {#camera-logging}

**Krok 1.** Edytuj `/home/lava/printer_data/config/extended/extended2.cfg`, aby włączyć zapisywanie dziennika:
```ini
[camera]
logs: syslog
```

**Krok 2.** Uruchom drukarkę ponownie, aby zastosować zmiany.

Dzienniki znajdziesz w `/var/log/messages`.

## Filmy poklatkowe {#timelapse-support}

Włącz film poklatkowy w preferencjach druku Snapmaker. Oryginalne oprogramowanie nagrywa obraz z kamery wewnętrznej. Podgląd z kamery USB jej nie zastępuje. Jeśli Fluidd wyświetla czarny ekran, sprawdź podgląd osobno pod adresem `/webcam/`.

Moduł zgodności Moonraker udostępnia folder kamery jako `timelapse` w Fluidd i Mainsail. Zawsze zwraca `enabled: false` i nie zapisuje ustawień. Sprawdź G-code ze slicera w [ustawieniach druku](tweaks.md).

Jeśli pliku MP4 nie da się odtworzyć, wypróbuj `fix_timelapse broken.mp4 recovered.mp4` przez SSH. Można odzyskać tylko istniejące klatki.
