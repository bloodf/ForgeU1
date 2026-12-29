---
title: "Kamera desteği"
---

# Kamera desteği {#camera-support}


ForgeU1, WebRTC yayınıyla donanım hızlandırmalı kamera desteği içerir.

## Özellikler {#features}

- WebRTC yayınlı, donanım hızlandırmalı kamera hizmetleri (Rockchip MPP/VPU)
- MIPI CSI dahili kamera ve USB kamera desteği
- Düşük gecikmeli WebRTC yayını (en iyi kalite ve performans)
- USB kameraları çalışırken takıp çıkarma algılaması
- Ayarlanabilir çözünürlük ve kare hızı ön ayarları (yalnızca `v4l2-mpp` hizmeti)
- Ayarları kalıcı olan web tabanlı kamera denetimleri
- İsteğe bağlı RTSP yayın desteği
- Yapay zekâ ile algılama ve Snapmaker Cloud özellikleriyle uyumlu

## Kameralara Erişme {#accessing-cameras}

### Dahili kamera {#internal-camera}

Erişim adresi: `http://<printer-ip>/webcam/`

Dahili kamera otomatik olarak yapılandırılıp etkinleştirilir.

### USB kamera {#usb-camera}

Erişim adresi: `http://<printer-ip>/webcam2/`

USB kameraları önce etkinleştirmelisiniz. Kurulum için aşağıdaki [USB Kamera Yapılandırması](#usb-camera-configuration) bölümüne bakın.

## Kamera Denetimleri {#camera-controls}

**Not: Kamera denetimleri ve RTSP yayını yalnızca Donanım Hızlandırmalı (`v4l2-mpp`) kamera hizmetinde kullanılabilir.**

`v4l2-mpp` kamera hizmeti, kamera ayarlarını anında değiştirebileceğiniz bir web arayüzü sunar. Kullanılabilir denetimler kamera donanımına bağlıdır.

### Kamera Denetimlerine Erişme {#accessing-camera-controls}

Kamera denetimlerini şu adreslerden açın:
- Dahili kamera: `http://<printer-ip>/webcam/control`
- USB kamera: `http://<printer-ip>/webcam2/control`

İlgili kamera **Donanım Hızlandırmalı (`v4l2-mpp`)** olarak ayarlandığında (`extended2.cfg` içinde `paxx12`), Aygıt Yazılımı Yapılandırması yayın bağlantılarının yanında **Dahili Kamera Denetimleri** ve **USB Kamera Denetimleri** kısayollarını da gösterir.

Etkin `v4l2-mpp` kamera yayın hizmetlerini (`S99v4l2-mpp-mipi` ve `S99v4l2-mpp-usb`), yazıcıyı yeniden başlatmadan yeniden açmak için Aygıt Yazılımı Yapılandırması'nda **İşlemler → Hizmetler** altında **Kamera Yayınlarını Yeniden Başlat** işlemini çalıştırın.

### Ayarların Kalıcılığı {#settings-persistence}

Kamera ayarları otomatik olarak kaydedilir ve yeniden başlatmadan sonra korunur:
- Dahili kamera: `/oem/printer_data/config/extended/camera/case.json`
- USB kamera: `/oem/printer_data/config/extended/camera/usb.json`

Kamerayı varsayılan ayarlara döndürmek için ilgili JSON dosyasını silin ve yazıcıyı yeniden başlatın.

## Yapılandırma {#configuration}

### Dahili Kamera Seçimi {#internal-camera-selection}

ForgeU1 varsayılan olarak özel bir donanım hızlandırmalı kamera hizmeti (`paxx12` / `v4l2-mpp`) kullanır.

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Kamera bölümünü açın. Kullanacağınız dahili kamera hizmetini seçin veya kamerayı devre dışı bırakın. Kamera sürücüsü ve yayın modu baskı sırasında değiştirilemez:
- **Donanım Hızlandırmalı (`v4l2-mpp`)** (uyumluluk için INI değeri `paxx12`), `S90lmd` hizmetini durdurur ve `S99v4l2-mpp-mipi` hizmetini yeniden başlatır. `20-camera-selection.sh`, `libv4l2-imposter.so` öğesini önceden yükleyip dokunmatik ekranı çalışır durumda tutsun diye `S90lmd` tekrar başlatılır. Moonraker da yeniden başlatılır.
- **Snapmaker** (`snapmaker`), `S99v4l2-mpp-mipi` hizmetini durdurur ve `S90lmd` hizmetini fabrika kamera yoluyla yeniden başlatır. Moonraker da yeniden başlatılır. Böylece `/etc/hooks/moonraker.d/14-internal-camera.sh`, `02_internal_camera.cfg` içinden `[webcam case]` kaydını temizler ve bağlantı kuramayan kamera girdisi kalmaz.
- **Devre dışı** (`none`) onay ister, `extended2.cfg` içine `[camera] internal: none` yazar, `02_internal_camera.cfg` içinden `[webcam case]` kaydını temizler ve hem `S99v4l2-mpp-mipi` hem `S90lmd` hizmetini durdurur. `lmd` durduğunda dokunmatik ekran (HelixScreen dahil) ve yapay zekâ ile kusur algılama kapanır. Dahili kamera yeniden etkinleştirilene kadar, yazıcı yeniden başlatılsa bile kapalı kalırlar.

`camera-internal` değeri `paxx12` veya `paxx12-ai` olduğunda Kamera bölümünde `WebRTC` (varsayılan), `H.264` ve `MJPEG` seçenekleriyle **Dahili Kamera Yayın Modu** (`camera-internal-stream-mode`) da görünür. Mod değiştirildiğinde `[camera] internal_stream_mode`, `extended2.cfg` içine kaydedilir ve Moonraker yeniden başlatılır. `/etc/hooks/moonraker.d/14-internal-camera.sh`, `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` içindeki tek `[webcam case]` girdisini yerinde günceller ve yinelenen kamera oluşturmaz.

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

**1. adım:** `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin.

Snapmaker'ın fabrika kamera hizmetine geçmek için:
```ini
[camera]
internal: snapmaker
```

Dahili kamerayı tamamen kapatmak için (hızlandırılmış çekimi de kapatır):
```ini
[camera]
internal: none
```

**2. adım (isteğe bağlı):** `/home/lava/printer_data/config/extended/extended2.cfg` dosyasındaki `[camera]` bölümünde `internal_stream_mode` değerini ayarlayın:
```ini
[camera]
internal_stream_mode: webrtc
```

Moonraker kancası `/etc/hooks/moonraker.d/14-internal-camera.sh`, Moonraker başlarken `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` dosyasını tek `[webcam case]` bölümüyle yeniden oluşturur. `# Managed by ` içermeyen mevcut dosya bir defaya mahsus `02_internal_camera.cfg.bak` konumuna yedeklenir.

**Kullanılabilir yayın modları:**
- `webrtc` - WebRTC yayını (`webrtc-camerastreamer`, `/webcam/webrtc`, varsayılan)
- `h264` - H264/MJPEG iframe yayını (`iframe`, `/webcam/player`)
- `mjpeg` - MJPEG yayını (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**3. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

Not: Dahili kamerada aynı anda yalnızca bir kamera hizmeti ve bir yayın modu çalışabilir.

### USB Kamera Yapılandırması {#usb-camera-configuration}

USB kamera desteği varsayılan olarak devre dışıdır (yalnızca `v4l2-mpp` hizmeti).

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred-1}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Kamera bölümüne gidin ve USB kamera desteğini açın. Hem kamera hizmeti hem Moonraker yayın ayarları otomatik yapılandırılır.

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced-1}

**1. adım:** USB kamerayı açmak için `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[camera]
usb: paxx12
```

**2. adım (isteğe bağlı):** `/home/lava/printer_data/config/extended/extended2.cfg` dosyasındaki `[camera]` bölümünde `usb_stream_mode` değerini ayarlayın:
```ini
[camera]
usb_stream_mode: webrtc
```

Moonraker kancası `/etc/hooks/moonraker.d/15-usb-camera.sh`, Moonraker başlarken `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` dosyasını tek `[webcam usb]` bölümüyle yeniden oluşturur. `# Managed by ` içermeyen mevcut dosya bir defaya mahsus `03_usb_camera.cfg.bak` konumuna yedeklenir.

**Kullanılabilir yayın modları:**
- `webrtc` - WebRTC yayını (`webrtc-camerastreamer`, `/webcam2/webrtc`, varsayılan)
- `h264` - H264/MJPEG iframe yayını (`iframe`, `/webcam2/player`)
- `mjpeg` - MJPEG yayını (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB kamera ayarları" width="300"/>

**3. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

USB kamerayı kapatmak için extended2.cfg içinde `usb: none` değerini ayarlayın.

USB kameralar etkinleştirilince `http://<printer-ip>/webcam2/` adresinden erişilebilir. `/etc/hooks/moonraker.d/15-usb-camera.sh`, Moonraker'ın `03_usb_camera.cfg` ayarını `[camera] usb` ve `[camera] usb_stream_mode` üzerinden (`webrtc`, `h264`, `mjpeg`) otomatik eşitler ve her zaman aynı `[webcam usb]` bölümünü kullanır. `[camera] usb_stream_mode` ayarlanmamışsa kanca, `03_usb_camera.cfg` içindeki eski `h264` veya `mjpeg` girdisini taşır ve `extended2.cfg` içine kaydeder.

JSON kamera denetim API'leri `/webcam/api/controls` (dahili) ve `/webcam2/api/controls` (USB) adreslerinde `/server/camera_controls/*` üzerinden sunulur. [U1 Genişletilmiş API'leri ve Sözleşmeleri](u1_apis.md) sayfasına bakın.

Not: Kamera başına yalnızca bir yayın modu etkin olabilir.

### Çözünürlük ve Kare Hızı {#resolution--framerate}

Yalnızca Donanım Hızlandırmalı (`v4l2-mpp`) kamera hizmetinde kullanılabilir.

Yapay zekâ ile algılama gerektirdiği için dahili kamera 1080p'ye sabittir. Yalnızca kare hızı düşürülebilir. USB kamerada bant genişliği ve işlemci kullanımını azaltmak için hem çözünürlük hem kare hızı düşürülebilir.

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred-2}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünün Kamera bölümünde **Dahili Kamera Çözünürlüğü**, **USB Kamera Çözünürlüğü** veya ikisini birden seçin. **Dahili Kamera Çözünürlüğü** dahili kamera `paxx12` veya `paxx12-ai` olarak ayarlandığında, **USB Kamera Çözünürlüğü** USB kamera `paxx12` olarak ayarlandığında görünür.

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced-2}

**1. adım:** `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Dahili kamera seçenekleri: `1080p30`, `1080p25` (varsayılan), `1080p15`, `1080p5`.

USB kamera seçenekleri: `1080p30`, `1080p25` (varsayılan), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**2. adım:** Değişiklikleri uygulamak için ilgili kamera hizmetini (`S99v4l2-mpp-mipi` veya `S99v4l2-mpp-usb`) ya da yazıcıyı yeniden başlatın.

### Dahili Kamera Pozlaması {#internal-camera-exposure}

Manuel pozlama için ForgeU1 `1.1.0` temel imajı gerekir. `paxx12` dahili kamerası varsayılan olarak otomatik pozlama kullanır. Kamera denetimlerindeki `exposure` ve `analogue_gain` değerlerini korumak için Aygıt Yazılımı Yapılandırması'nda **Dahili Kamera Pozlaması** seçeneğini seçin veya `extended2.cfg` dosyasının `[camera]` bölümünde `internal_exposure: manual` değerini ayarlayın. Ayarı uygulamak için yeniden başlatın. Elle pozlama, yapay zekâ ile algılama ve hızlandırılmış çekim için kullanılan görüntüyü de etkiler. Pozlamayı ortam ışığına göre ayarlayın.

Ayar `snapmaker` veya `paxx12-ai` için geçerli değildir. `manual` seçiliyken Aygıt Yazılımı Yapılandırması'ndan dahili kamera modu değiştirilirse doğru ayarı uygulamak için yazıcı yeniden başlar. Modu yapılandırma dosyasını düzenleyerek değiştirirseniz ardından yazıcıyı yeniden başlatın.

### RTSP Yayını {#rtsp-streaming}

RTSP yayını varsayılan olarak devre dışıdır (yalnızca `v4l2-mpp` hizmeti).

Base `1.1.0` ile her RTSP istemcisinin ayrı bir kuyruğu vardır. Kuyruk dolarsa o istemci SPS ve PPS içeren bir sonraki H.264 anahtar karesinden (IDR) devam eder. HTTP yayını değişmez.

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred-3}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Kamera bölümüne gidin ve RTSP yayınını etkinleştirin.

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced-3}

**1. adım:** RTSP'yi açmak için `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[camera]
rtsp: true
```

**2. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

RTSP yayınları şu adreslerden kullanılabilir:
- Dahili kamera: `rtsp://<printer-ip>:8554/stream`
- USB kamera: `rtsp://<printer-ip>:8555/stream`

### Fluidd kamera değişiklikleri {#fluidd-camera-mods}

Fluidd kamera görünümlerine eklenebilen seçenekler. Varsayılan olarak kapalıdır:
- **Yakınlaştırma** - Tekerlekle görüntüyü en fazla 8 kat yakınlaştırın. Sürükleyerek kaydırın, çift tıklayarak sıfırlayın
- **Yakınlaştırma ve Durum Katmanı** - Yakınlaştırmaya ek olarak kamera görüntüsünde bir durum paneli gösterir. Panelde baskı durumu, dosya, ilerleme, kalan süre, tahmini bitiş (dilimleyici tahmini ve ilerleme birlikte hesaplanır), nozul, tabla ve kabin sıcaklıkları, filament renkleriyle baskı kafaları, etkin kafa işareti, ışık anahtarı, kare hızı ve durdurma düğmesi bulunur

Bu seçenekler yalnızca Fluidd'de çalışır. Mainsail aynı kalır.

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred-4}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Web bölümüne gidin ve **Fluidd Kamera Ekleri** seçeneğini seçin. Uygulamak için Fluidd'yi yeniden yükleyin (Ctrl+F5).

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced-4}

`/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[web]
camera_mods: overlay
```

Seçenekler: `off` (varsayılan), `zoom`, `overlay`. Uygulamak için Fluidd'yi yeniden yükleyin.

### Kamera Günlükleri {#camera-logging}

**1. adım:** Günlük tutmayı açmak için `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[camera]
logs: syslog
```

**2. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

Günlükler `/var/log/messages` konumundadır.

## Hızlandırılmış Çekim Desteği {#timelapse-support}

Snapmaker baskı tercihlerinde hızlandırılmış çekimi açın. Orijinal aygıt yazılımı dahili kamerayla kayıt yapar. USB kameranın canlı yayını onun yerini tutmaz. Fluidd siyah ekran gösterirse canlı yayını ayrıca `/webcam/` adresinden kontrol edin.

Moonraker uyumluluk modülü kamera klasörünü Fluidd ve Mainsail’de `timelapse` adıyla sunar. Her zaman `enabled: false` döndürür ve ayarları kaydetmez. Dilimleyicinin G kodunu [baskı ayarları](tweaks.md) bölümünden kontrol edin.

MP4 oynatılamıyorsa SSH üzerinden `fix_timelapse broken.mp4 recovered.mp4` komutunu deneyin. Yalnızca mevcut kareler kurtarılabilir.
