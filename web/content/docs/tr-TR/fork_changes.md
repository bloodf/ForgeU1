---
title: "Çatallamadaki değişiklikler"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Çatallamadaki değişiklikler {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1), [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) projesinin `GPL-3.0-or-later` çatallamasıdır. Stok Snapmaker U1 aygıt yazılımı `2.2.0.262` sürümünü topluluk yamalarıyla ve `Snapmaker/u1-klipper` ile `Snapmaker/u1-moonraker` projelerinden eski sürüme uyarlanan değişikliklerle birleştirir. ForgeU1'in Snapmaker ile bağı yoktur.

## Çatallamanın kimliği ve derleme yapılandırması {#fork-identity-and-build-configuration}

- **Depo**: `bloodf/ForgeU1` (önceki adı `bloodf/SnapmakerU1-Extended-Firmware`; duyurular [README.md](../README.md), [RELEASE.md](../RELEASE.md) ve [RELEASE.dev.md](../RELEASE.dev.md) dosyalarında).
- **Temel stok sürüm**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, [vars.mk](../vars.mk) dosyasında yapılandırılır).
- **Sürüm şeması**: Sürümler, [`scripts/next_version.sh`](../scripts/next_version.sh) ve [`scripts/generate_changelog.py`](../scripts/generate_changelog.py) üzerinden Semantik Sürümlemeyi izler (`vMAJOR.MINOR.PATCH`, başlangıç `v1.0.0`, [vars.mk](../vars.mk) dosyasındaki `FORGEU1_VERSION` varsayılanı). Kaynaktaki eski `*-paxx12-*` etiketleri dikkate alınmaz. Elle başlatılan sürekli önizlemeler `v<next>-develop-<sha>`, çekme istekleri ise `v<next>-pr<num>` kullanır. `GET /firmware-config/api/capabilities`, `u1control` ile uyumluluk için `"fork": "bloodf"` ve `"codename": "bloodf"` değerlerini korur.
- **OTA güncellemeleri**: Her derleme, `https://github.com/bloodf/ForgeU1` değerini ([vars.mk](../vars.mk) dosyasındaki `FORK_SOURCE_URL`) `/etc/FIRMWARE_SOURCE_URL` içine yerleştirir ve derleme ile açılış sırasında kaynak `paxx12` güncelleme yansılarını reddeder. `bloodf/SnapmakerU1-Extended-Firmware` yüklü mevcut yazıcılar, `bloodf/ForgeU1` sürüm dosyalarını indirmeye devam edebilir. Aygıt Yazılımı Yapılandırması'ndaki **Aygıt yazılımı güncelleme kanalı** varsayılan olarak `auto` değerini kullanır (sürüm derlemelerinde `stable`, sürekli derlemelerde `rolling`). `testing` ve `none` seçeneklerini destekler, yüklemeden önce depo önekini, derleme profilini, boyutu ve SHA-256 sağlama toplamını doğrular, yalnızca HTTPS yönlendirmelerine izin vererek `/usr/local/bin/curl` kullanır. [Kurulum kılavuzu](install.md) içindeki USB ile yerel güncelleme seçeneği kullanılabilir.
- **Cloudflare Pages koruması**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) yalnızca `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` için çalışır. Böylece çatallamaya yapılan gönderimler kaynak projenin belge dağıtımını tetiklemez.
- **Kaynak projeyle eşitleme modeli**: Kaynaktaki değişiklikler `git merge upstream/develop` aracılığıyla alınır. Çatallamanın kimlik dosyaları ve taşınan PR dalları kaynak commit'lerin üzerinde kalır.

## ForgeU1 develop {#forgeu1-develop}

- `64-app-openrfid` içinde OpenRFID, Creality `01004` malzeme kodunu Hyper Stardust PLA olarak tanır. Profil kurutma verisi belirtmediği için hem kurutma sıcaklığını hem de kurutma süresini `0` olarak bildirir.
- HelixScreen `1.1.6` sürümünden `1.1.7` sürümüne güncellendi. Yeni sürüm, U1 input shaper ve tabla vidası ekranları için kaynak proje düzeltmelerini içerir ve baskı sırasında hareket ekranından kafanın hareket ettirilmesini engeller. HelixScreen zaten yüklüyse, donanım yazılımını güncelledikten sonra Firmware Config içinde **HelixScreen'i güncelle** eylemini çalıştırın. Fiziksel bir U1 üzerinde test edilmedi.
- Pushraker `0.4.10`, `0.4.9` sürümünün yerini alır, bildirim şablonlarının belleğini sınırlar ve süresi, ağırlığı veya adı olağan dışı G-code dosyaları için de bildirim gönderir.

## ForgeU1 1.3.0 {#forgeu1-130}

`extended-module` içindeki bildirim dosyası okuyucusunu güncellemek için profilinize uygun tam Base `.bin` dosyasını yükleyin. Bu sürüm henüz fiziksel bir U1 üzerinde test edilmedi.

- Deneysel `extended-multiace` profili artık multiACE `2.02` kullanıyor. Firmware Config ve yükleyici, `2.01.1` gibi eski sürümleri belirten yerel ayarları yok sayar. Yazıcı boştayken paketi ayrıca güncelleyin. Yazıcı yeniden başlatılacak.
- `64-app-openrfid` içinde OpenRFID artık 72 TigerTag marka kimliğini daha tanıyor (toplam 210) ve `vendor` şablonu karşılık gelen adları gösteriyor. Daha önce bilinmeyen bu 72 marka için `unique_id` değişir. Bu, özel dışa aktarıcılar açısından önemlidir.
- TigerTag malzeme kimliği 10222 (MABS) artık tanınıyor ve `ABS` olarak bildiriliyor. Diğer malzeme eşlemeleri değişmedi. Sıcaklıklar yine etiketten alınıyor. MABS ve ABS için artık farklı `unique_id` değerleri kullanılıyor.
- `64-app-openrfid` içinde `openrfid_user.cfg` dosyasındaki `[webhook_exporter]` bölümünde `headers` artık `headers = {"X-Source": "OpenRFID"}` gibi, adları ve değerleri metin olan bir JSON nesnesi kabul ediyor. Başlık yoksa seçeneği yazmayın veya `{}` kullanın. Boş seçenek, `null` ya da başka bir geçersiz değer yalnızca o webhook gönderimini engeller, hizmet çalışmaya devam eder. Gönderim hataları URL olmadan günlüğe kaydedilir.
- `64-app-openrfid` içinde OpenRFID artık Snapmaker M1 etiketlerinin renk modunu (`MULTI_MODE`) koruyor; böylece renk geçişleri bölümlü renkler olarak gösterilmiyor.
- `64-app-openrfid` içinde OpenRFID artık alt tür kodu 0 olan Snapmaker M1 etiketleri için `Reserved` yerine, stok ürün yazılımı gibi boş bir alt tür bildiriyor. `unique_id` değişmiyor.
- Firmware Config’te kaydedilen bir ayar, daha yavaş durum veya güncelleme denetimleri beklenmeden, ayarlar yeniden yüklenir yüklenmez onaylanır.

## ForgeU1 1.2.0 {#forgeu1-120}

SSH, önyükleme betikleri, kamera ikili dosyaları, Prometheus dışa aktarıcısı, HTTPS araçları ve `rsync` bileşenlerini güncellemek için profilinize uygun tam Base görüntüsünü (`.bin`) yükleyin. Bu sürüm henüz fiziksel bir U1 üzerinde test edilmedi.

- `64-app-openrfid`, `OpenRFID#40`'ı (OpenTag3D 2.004 düzeni; böylece 2.004 etiketleri artık daha yeni sürüm uyarısı kaydetmez) ve `OpenRFID#31`'i (17 malzeme ve 20 marka ekleyen bir TigerTag veritabanı güncellemesi) içerir.
- root olarak çalışan hizmet hook'ları (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) ve Wi-Fi kalıcılığı (`49-feature-wifi-persistence`), geçici dosyaları `lava`'ya ait dizinlerin dışındaki, yalnızca root'un erişebildiği `/oem/.hook-tmp` (`0700`) içinde hazırlar. Kamera hook'ları, `.bak` yedeklerini kopyalamadan önce mevcut yapılandırmayı bir sabit bağlantıyla sabitler.
- `S49extended-config` ve `S49modular-layer`, varsayılan dosyaları `sync-extended-config` ile eşitler; `printer_data`, `config`, `extended` veya bir alt klasörün sembolik bağlantı olduğu yolları atlar ve kurtarma, sembolik bağlantılar dahil mevcut her `extended.backup.N` girdisini atlar. `firmware-config.py` içindeki yapılandırma geri yükleme, dosyaları yalnızca root'un erişebildiği `/oem/.firmware-config-restore` (`0700`) içinde hazırlar, `lchown` kullanır ve hazırlama veya takas hedeflerindeki sembolik bağlantıları reddeder. `extended-config.py`, root olarak çalıştırıldığında sembolik bağlantı olan yapılandırmaları reddeder ve `fchown`'u yalnızca kendisinin münhasıran oluşturduğu kilit dosyalarında çağırır. Ayrıca okurken veya kilitlerken FIFO gibi normal olmayan dosyaları reddeder. Pull request CI, `test_extended_config_sync.py` testini çalıştırır.
- `67-app-monitoring`, `prometheus-klipper-exporter` sürümünü U1 toplayıcılarını upstream'de içeren `v0.19.0`'a günceller ve ForgeU1'in filament rengi onaltılık doğrulamasını korur. `temperature` eksik veya `null` olsa da ekstrüderin diğer okumalarını dışa aktarır, eksik alanları atlar ve bildirilen sıfırları korur.
- `60-app-camera`, fazla V4L2 karelerini kodlamadan önce atar; böylece dahili kamera akışları istenen kare hızını korur.
- Uzak ekran, OpenRFID, bulut, VPN ve Prometheus dışa aktarıcısının init betikleri, daemon başlatılamadığında `FAIL` bildirir; `extended-pkg` de bir paketi kaldıramadığında hata bildirir.
- `30-feature-ssh`, `authorized_keys_root` ve `dropbear_ed25519_host_key` dosyalarını `lava`'ya ait `/oem/printer_data/` dışında, yalnızca root'un erişebildiği `/oem/dropbear/` (`0700`) içinde saklar. Mevcut dosyaları bir kez taşır ve eski `/root/.ssh/authorized_keys` sembolik bağlantılarını yeni konuma yönlendirir. `authorized_keys_lava` `/oem/printer_data/dropbear/` içinde kalır. `S50dropbear`'ın açılışta takılmaması için FIFO veya dizin gibi normal dosya olmayan anahtar depoları reddedilir. Taşınan ana makine anahtarının nasıl yeniden üretileceği [SSH erişimi](ssh_access.md) sayfasında anlatılır.
- Root olarak çalışan hizmet hook'ları (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` ve `69-app-helixscreen`), `printer_data` yollarında sembolik bağlantı olup olmadığını denetler ve yapılandırma dosyalarını geçici dosyalar üzerinden atomik olarak yazar; böylece sembolik bağlantıyla üzerine yazmayı ve özyinelemeli `chown`'un ağaç dışına çıkmasını önler.
- Eski `18_firmware_upgrade.yaml`, bekleyen yükseltme durumunu `/tmp` yerine yalnızca root'un erişebildiği `/run/firmware-upgrade` (`0700`) içinde saklar. `export-extended-config`, yedekleri Python `tarfile` ile oluşturur; farklı sahipler arasındaki sabit bağlantıları ve `extended/` ile `/usr/local/share/` dışına işaret eden sembolik bağlantıları atlar.
- PR için CI, `test_init_launch.py`, `test_dropbear_keys.py` (stok `S50dropbear` ile de), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` testlerini ve alt dizinlerdeki Moonraker küçük resimlerine yönelik `#941` test takımlarını (`test_metadata_thumbnails_941.py` ve `test_metadata_thumbnails_941_slic3rpe.py`) çalıştırır.
- `64-app-openrfid`, `OpenRFID#28` ile birlikte `OpenRFID#32` içindeki tabla sıcaklığı düzeltmesini ve `OpenRFID#37` içindeki çok renkli makara işleme iyileştirmelerini içerir. `bed_temp` ayarlanmamışsa OpenTag3D, `min_bed_temp` veya `max_bed_temp` değerini kullanır. TigerTag, `0` yerine etiketteki tabla sıcaklığını bildirir. OpenSpool, liste olmayan `additional_color_hexes` değerlerini yok sayar ve `unique_id` için özet hesaplarken kodu çözülen tüm renkleri kullanır.
- PR için CI, `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` ve `test_multiace_config_sanitizer.sh` testlerini çalıştırır. Kurulu OpenRFID paketini sınayan döngü, bağımsız sarmalayıcı testini atlar.
- `48-feature-https`, `acme.sh` sürümünü `3.1.8`'e ve `dnspython` sürümünü `2.9.2`'ye günceller. `forgeu1-https`, `ec-384` anahtarları ister ve `--issue` sırasında `acme.sh`'nin aşamalı anahtar değişimini kullanarak zamanlanmış yenilemelerin mevcut `ec-256` sertifikalarını `--force` olmadan geçirmesini sağlar.
- `01-system-utils`, `rsync` `3.2.9`'u (3.2 LTS) OpenSSL 3'e karşı kaynaktan derler; protokol 31'i koruyarak `3.2.8` ve `3.2.9` güvenlik ve veri güvenliği düzeltmelerini içerir.

- `octoeverywhered`, Moonraker API anahtarını kendi sürecinde okur. Anahtar başlangıçtaki JSON bağımsız değişkenlerine, ortam değişkenlerine, başlangıç günlüklerine veya `syslog` kaydına girmez. Hizmet eksik `octoeverywhere.conf` dosyasını `0600` izinleriyle oluşturur, sembolik bağları reddeder ve yardımcı hizmetin ayarlarını yazamazsa başlatmayı durdurur. OctoEverywhere’i Moonraker kimlik doğrulaması açıkken kullandıysanız güncellemeden sonra Moonraker API anahtarınızı yenileyin.
- `15_settings_security.yaml`, Moonraker’daki `admin` hesabının yeni parolasını `curl` aracına komut satırı yerine standart girdiden (`--data-binary @-`) iletir. `extended-config.py` kilit dosyalarını `O_NOFOLLOW` ile açar ve hata durumunda dosya tanıtıcısını kapatır. `S49extended-config` varsayılan dosyaları kopyalamadan önce bozuk sembolik bağları kaldırır. Böylece USB üzerinden SSH erişimini kurtarma işlemi başlamadan `extended2.cfg` geri yüklenir.
- `30-helixscreen.sh` dosyaya erişmeden önce `/oem/printer_data/gui/wpa_supplicant.conf` dosyasının ve üst dizinlerinin sembolik bağ olup olmadığını denetler. Kayıtlı Wi-Fi ayarlarının izinlerini `0600` olarak belirler. `chmod` veya `chown` başarısız olursa `wpa_supplicant` hizmetini yeniden başlatmaz.
- `S99openrfid` betiği `/var/run/openrfid.cfg` yolunu `openrfid.py` betiğine iletir. Bu betik birleştirilmiş yapılandırmayı `O_NOFOLLOW` bayrağıyla yazar ve dosya izinlerini `0600` olarak ayarlar. Günlük dizinini `O_DIRECTORY | O_NOFOLLOW` ile açar, `openrfid.log` dosyasını `fstat` ile denetler ve gece yarısı günlükleri döndürürken ve eski yedekleri silerken sembolik bağları izlemez. Dosyaya yazma reddedilirse iletileri `syslog` ve `stderr` üzerinden kaydetmeye devam eder.
- `OpenRFID#47` OpenRFID, UID boşsa mevcut deneme sınırına kadar okumayı tekrarlar. Tarama sırasında gelen istekler tüm deneme haklarını korur.
- `#725` SpoolLink, makara başına tüketimi milimetre cinsinden Moonraker iş geçmişine (`spool_usage`) kaydeder. Moonraker bu geçmiş alanı için `basic` izleme stratejisini kullanır.
- `#1031` USB üzerinden SSH tanılaması, Dropbear tanıtım iletisini ve `eth0` veya `wlan0` üzerinde genel kapsamlı bir IPv4 adresini (DHCP ile atanmış veya statik) arka planda en fazla 90 saniye bekler.
- `#1023` `#981` Firmware Config, `if_config` koşulunu kendi sürecinde değerlendirir ve okumalar için en fazla iki iş parçacığı kullanır.
- `stream-webrtc`, Fluidd `v1.39.0` sonradan gelen ICE adaylarını iletebilsin diye tekliflere `"iceServers": []` ekler.
- `#553` `#1029` Kılavuzlar, Syncthing `v2.2.0` dahil beş bağımsız paketi kapsar. U1’in dahili kamerayla nasıl aralıklı çekim yaptığını ve `fix_timelapse` ile mevcut karelerin nasıl kurtarılabileceğini açıklar.
- Tüm güncelleme istemcileri her `## Notice` bölümünü korur. Eski OTA istemcisi, indirmeden önce ürün yazılımının kaynak URL’sini doğrular.
- Bağımsız OctoEverywhere paketi `5.4.1` sürümünden `5.5.2` sürümüne yükseltildi.
- `OpenRFID#36` OpenRFID, TigerTag etiketlerindeki ikinci ve üçüncü renkleri okur.
- `OpenRFID#42` OpenRFID, `PEBA` ve `TPE` dahil 18 standart Snapmaker malzeme türünün tamamını tanır.
- `#1034` SpoolLink testleri, bileşen aramasında katı kurallar uygular ve Moonraker’ın `spoolman` bileşeni olmadan kart tekrar tarandığında makaranın yeniden yüklendiğini doğrular.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1, `upstream/develop` dalındaki `cf0fc0d8` dahil tüm değişiklikleri aşağıdaki istisnalarla birleştirdi. HelixScreen `1.1.6` korundu ve `#1026` yerine ForgeU1’in kendi asistanı kullanılıyor.
- Base `1.1.0` her istemcinin RTSP yayınına ayrı ayrı devam etmesini sağlar. Dört hotend, etkin araç ve besleyici kanalları için Prometheus metrikleri ekler.
- Aygıt Yazılımı Yapılandırması ile Filament Yöneticisi, tarayıcı dil ayarını paylaşır. Web panelleri ve site, İbranice dahil 15 dili destekler. [Çevrimdışı kılavuzlar](firmware_config.md) İngilizce kalır. [Özel dokunmatik ekran çevirileri](touchscreen_translations.md) kaynak `#1032` projesini izler.
- SpoolLink ve Filament Yöneticisi, 1.000 makaranın ötesindeki Spoolman sonuçlarını sayfa sayfa alır. OpenRFID, iki renkli Bambu etiketlerinin ikinci rengini doğru bayt sırasıyla okur (`OpenRFID#50`).
- Başarısız takım değişimi zamanlayıcıyı temizler. [Akıllı takım değiştirme ön beslemesi](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), sürücü fanı hız artırımı (`#932`) ve hızlı nozül soğutma (`#903`) elle etkinleştirilir. Kullanımdan önce kart desteğini ve baskı davranışını kontrol edin.
- [USB aygıt kuralları](data_persistence.md#usb-device-rules) ayrı bir etkinleştirme ayarı ve kısıtlı kural biçimi kullanır (`#1046`, `#1047`). Kayıtlı Wi-Fi ağları yeniden başlatmalarda korunur (`#592`). Tanılama verilerinde `psk` değerleri gizlenir. Dahili kameranın pozlama ayarı varsayılan olarak otomatiktir (`#862`).
- [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) ve Pushraker `0.4.9` (`#1048`) için yeni Base kalıbını yükleyin. HTTPS ve Syncthing varsayılan olarak kapalıdır. Pushraker büyük baskı dosyalarını okurken bellek kullanımını sınırlar.
- Kameranın manuel pozlaması, Wi-Fi ağlarının kalıcı olarak kaydedilmesi ve Ask AI için de `1.1.0` temel imajı gerekir. Eski temel imajlarda tanılama verilerini Firmware Config üzerinden toplayın. Komut satırı hâlâ eski filtreyi kullanır.
- [Yapay zekâya sor](assistant.md) ayrı, salt okunur bir uygulamadır. Yerel kılavuzları ve isteğe bağlı bir tarayıcı modelini kullanır. Yazıcıda model çalıştırmaz ve `paxx12/ai-assistant` kodunu içermez.
- Ana bilgisayardaki kaynak paketleyici, üst biti ayarlı tamsayıları ve kısa dosya adlarını işler. Çekme isteği kontrollerinde `extended-paxx12` da derlenir.

## Entegre edilen kaynak proje çekme istekleri {#integrated-upstream-pull-requests}

Bu kaynak proje çekme istekleri `develop` çatallamasına alınmıştır. Tüm Klipper, `fluidd.cfg` ve Moonraker yamalarının stok `2.2.0` kaynaklarına uygulanabildiği deneme çalıştırmasıyla doğrulanmıştır. Günlük kullanımdan önce yazıcı üzerinde test gerekir.

| PR | Başlık | Notlar |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | [`scripts/create_firmware.sh`](../scripts/create_firmware.sh) içinde. |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID başlatılırken Moonraker aboneliğini yeniden dener. |
| `#827` | `Remote screen: proxy /screen/stream` | Bkz. [Uzaktan ekran erişimi](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | `topbar.js` içinde ana bilgisayar adlarını bağlantı noktası numaralarını dikkate almadan karşılaştırır. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Birim testleri içerir. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Yenileme sırasında işlem onaylarını korur ve takılan okuma işlemlerini zaman aşımıyla sonlandırır. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Birim testleriyle birlikte `printer_v2.cfg` (`gd32h757`) kapsamına genişletildi. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Bkz. [Spoolman entegrasyonu](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | HTTP hatalarını daha iyi işler ve Spoolman yeniden bağlandığında kanalları kurtarır. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Yüklemede konumu değiştirir, boşaltmada yalnızca `<printer> T<n>` değerini temizler. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Yalnızca seçilen değişiklikler alındı: OpenRFID alt tür kodları 9–18, bilinmeyen alt tür için varsayılan davranış ve `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | `print_task_config`, OpenSpool makara değişimlerini yok saymasın diye sabit ve sıfırdan farklı bir `SKU` değeri. |
| `#942` | `Add configurable RFID holder mapping` | Makara tutucu eşleme, değişim önizlemesini kilitleme ve yeniden başlatma hatalarını bildirme. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`. Takım değişimlerinde ölçeklenmemiş hızı korur. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | `11-patch-klipper` içine `11_purifier_startup_detection.patch` olarak taşındı. Hata stok `2.2.0` içinde hâlâ mevcut. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Yalnızca Moonraker yaması alındı. Klipper `toolchange_guard.cfg` değişikliği dahil edilmedi. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | `extended-afc` küçük resim yamasını da günceller. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` anahtarları ve ana makine anahtarı `/oem/dropbear/` içinde saklanır (`/oem/printer_data/dropbear/` konumundan taşınır); `lava` anahtarları `/oem/printer_data/dropbear/` içinde kalır. Bkz. [SSH erişimi](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | `libv4l2-imposter.so` bağlamı temel alınarak yeniden uygulandı. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), DRM bağlayıcılarının düzenli sorgulanmasını da devre dışı bırakır. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Bkz. [Kamera desteği](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Bkz. [Kaynaktan derleme](development.md). |
| `#1010` | `Update multiACE to v2.01` | Bkz. [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Stok `2.2.0` `fluidd.cfg` üzerine yeniden uyarlandı. `INNER_PAUSE`, tamamlanmış daha uzun nesnelere çarpmadan geçer ve `INNER_RESUME` önce `XY` eksenini hareket ettirir. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Bkz. [Eksen çarpıklığı düzeltmesi](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Üç ayar baskı sırasında değiştirilemez. Bkz. [Baskı başlangıcı adımları](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Yeni overlay `43-feature-switch-print-extruder`. PR'ın Pushraker sürümünü sabitleyen commit'i alınmadı (fork zaten `0.4.10` içeriyor). Bkz. [Baskı sırasında baskı kafası değiştirme](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Yeni overlay `44-feature-backup-toolhead`, varsayılan olarak devre dışıdır. Fork, `SWITCH_PRINT_EXTRUDER` komutunun duraklatmasını yok sayar ve geri yükleme dosyasını korur. Bkz. [Yedek baskı kafası](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, `05` renk geçişi yaması temel alınarak yeniden uygulandı. |

## Kaynak projeye yönelik düzeltmeler (`wave-3`) {#upstream-targeted-fixes-wave-3}

Bu dallar doğrudan `upstream/develop` (`7a94b56a`) üzerine kuruludur ve `develop` çatallamasına entegre edilmiştir:

| Sorun / Dal | Özet | Entegrasyon notları |
|---|---|---|
| `chore/helixscreen-1.1.4` | Birlikte sunulan HelixScreen'i `1.1.3` sürümünden `1.1.4` sürümüne günceller | `69-app-helixscreen` `extended-pkg/helixscreen` içinde arşivin SHA-256 sağlama toplamı ve düzeni doğrulandı (`#1012`/`#1021` ile ilgili). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | OctoEverywhere cgroup sınırını `128M` değerine yükseltir ve hizmeti `fake-service --retry 5` ile denetler | Günlük döndürmeyi korur, `S99cloud` içindeki bozuk `-u lava` eşleme filtresini kaldırır ve `octoeverywhered` içindeki `$DIR`/`$STATE_DIR` işlemeyi düzeltir. |
| `#1028` (`fix/usb-enable-ssh-1028`) | `S49extended-config` içinde `enable-ssh.txt` ve `enable-ssh.txt.txt` USB tetikleyicisini destekler | `S50dropbear` başlamadan önce `[remote_access] ssh = true` seçeneğini yeniden etkinleştirir. Kurtarma davranışı [Aygıt yazılımı yapılandırması](firmware_config.md) ve [SSH erişimi](ssh_access.md) kılavuzlarında açıklanır. |
| `#986` (`fix/spoollink-direct-assign-986`) | `POST /server/spoollink/assign` (`server.spoollink.assign`) ve Klipper `status: "clear"` desteğini ekler | Filament Yöneticisi'nden G-code kuyruğuna girmeden işlem yapar. Yalnızca `-32601` durumunda `SET_SPOOL_ID` yöntemine döner. Temizleme sırasında `FLOW_RESET_K` çalıştırılmaz. |

`wave-4` ile çözüldü. SpoolLink artık Spoolman'ın `variant` alanındaki `-` ve `none` özel değerlerini açıkça boş alt tür olarak yorumlar. Form `variant` alanını boş bıraktığında veya `'""'` durumunda Snapmaker `Basic` varsayılanı korunur.

## 4. dalga sağlamlaştırmaları, düzeltmeleri ve Aygıt Yazılımı Yapılandırması ayarları {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Aygıt Yazılımı Yapılandırması**: `extended-config.py`, biçim farklılıklarını kabul eden bir ayrıştırıcı, dosya kilitleme ve atomik yazma kullanır. Web arka ucu aynı kaynaklı CSRF kontrolleri, tek seferde bir işlem (`409`), etkin baskı koruması, isteğe bağlı girdiler ve `.tar.gz` olarak yapılandırma yedekleme ve geri yükleme özellikleri ekler. İşlemler kendi cgroup'larında çalışır ve istemci bağlantısı kopsa da sürer. `S49extended-config` artık salt okunur bir USB sürücüyle sürekli yeniden başlamaz. v1 ince ayar dosyaları `gd32h757` sırasında kaldırılır.
- **Çalışma zamanı ve tanılama**: `fake-service`, hizmetleri artan üstel gecikmeyle yeniden başlatır. Hizmet 60 saniye kararlı kalırsa gecikmeyi sıfırlar. VPN, bulut, uzaktan ekran ve Prometheus dışa aktarma hizmetlerini denetler. Hassas bilgileri gizlenmiş `extended-diag` arşivini ve bellek ve cgroup durum panelini ekler, `extended-pkg` işlemini atomik yapar, indirme zaman aşımı ekler ve sembolik bağlantı olan SSH anahtar depolarını reddeder.
- **Moonraker, OTA ve kamera**: `notify_klippy_ready` / `_klippy_started` yarış koşulunu ve alt klasörlerde küçük resim aramayı (`extended-afc` dahil) düzeltir. `fork-firmware-upgrade.py` (SHA-256 doğrulamalı GitHub Releases), dahili kamera yayın modu ve kamera denetim bağlantıları ekler.
- **SpoolLink ve RFID**: Renk sayısını 5 ile sınırlar, etiketin `SKU` değerini iletir, konum eşitlemeyi kanal başına sıraya koyup yeniden bağlantıda tekrarlar ve Moonraker'ın başlamasını engellemez. Yinelenen UID koruması (`#694`), renk geçişi ve alfa kanalı desteği (`#818`), makara kimliği kaybı tanılaması (`#1003`), özel `variant` değerleri (`#897`) ve `CARD_UID` değerini koruma (`#847`) özelliklerini ekler. OpenRFID PR `#45` Unix soketi dışa aktarıcısını içerir. Filament Yöneticisi G-code argümanlarını güvenli hâle getirir ve gizli sekmelerde sorgulamayı duraklatır.
- **Klipper güvenliği**: Nesneye göre baskıda güvenli duraklatmayı yapılandırılabilir kılar, hataları birbirinden yalıtılan yaşam döngüsü kancaları (`print_hooks.py`) ekler, `TURN_OFF_HEATERS` sonrasında `_CANCEL_PRINT_` çalıştırır ve kullanılmayan TMC sürücü ayarlarını `tmc_autotune.cfg` içinden kaldırır.
- **CI ve derleme**: Değişiklik günlüğü etiketi eşleştirmesini, sürekli derleme notlarını ve önbellek anahtarlarını düzeltir. PR yorumlarını commit SHA değerine göre çözümler, çekme isteklerinde daha çok birim testi çalıştırır, `AFC-Klipper-Add-On` sürümünü sabitler ve `scripts/check_patches.sh` ile `upstream_sync_check.yaml` ekler.

### Yeni Aygıt Yazılımı Yapılandırması sayfaları ve ayarları {#new-firmware-config-pages-and-toggles}

| Bölüm | Anahtar / Kimlik | Denetim | Varsayılan |
|---|---|---|---|
| Web | `protect_active_print` | Etkin baskıları koru (`true` / `false`) | `true` |
| Web | `config_restore` | Genişletilmiş yapılandırmayı geri yükle (`true` / `false`) | `true` |
| Kurtarma (işlem) | `export-extended-config` | Genişletilmiş yapılandırma yedeğini dışa aktar (`tarfile`) | — |
| Kamera | `camera-internal-stream-mode` | Dahili kamera yayın modu (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Kamera (bağlantılar) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Hizmetler (işlem) | `restart-cameras` | Kamera yayınlarını yeniden başlat | — |
| Entegrasyonlar | `fork-firmware-upgrade` | Çatallamanın aygıt yazılımı güncellemeleri (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Yükseltmeler (işlemler) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | GitHub sürüm güncellemesini denetle ve kur | — |
| Entegrasyonlar | `spoolman_mirror_location` | Spoolman konumunu eşitle (artık görünür, `PRINTER_NAME` isteğe bağlı) | `disabled` |
| Entegrasyonlar | `spoolman_duplicate_uid_guard` | Yinelenen UID koruması (`#694`) | `true` |
| Entegrasyonlar | `spoolman_extended_colors` | Genişletilmiş renk üst verileri (`#818`) | `true` |
| Entegrasyonlar | `spoolman_drop_logging` | Makara kimliği kaybı tanılaması (`#1003`) | `false` |
| Snapmaker bileşenleri | `openrfid_transport` | OpenRFID Moonraker aktarımı (`socket` / `http`) | `socket` |
| Baskı tercihleri | `pbo_safe_pause` | Nesneye göre baskıda güvenli duraklatma (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| İnce ayarlar | `klipper_hooks` | Klipper yaşam döngüsü kancaları (`enabled` / `disabled`) | `enabled` |
| İnce ayarlar | `wlan_powersave_disable` | Wi-Fi güç tasarrufunu devre dışı bırak (`true` / `false`) | `true` |
| İzleme ve hata ayıklama | `service_supervisor` | Hizmetleri otomatik yeniden başlatma denetimi (`true` / `false`) | `true` |
| İzleme ve hata ayıklama | `memory_status` | Genişletilmiş bellek durum paneli (`true` / `false`) | `true` |
| Durum | `memory` | Bellek ve cgroup paneli (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Sorun giderme (işlem) | `collect-extended-diag` | Genişletilmiş tanılama verilerini topla (hassas bilgileri gizlenmiş tar arşivi) | — |

## 7. dalga `u1control` sözleşmeleri, yapay zekâ ekranının bağımsızlığı ve modüler API'ler {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

İstek ve yanıt şemaları ve Klipper durum nesneleri için bkz. [ForgeU1 API'leri ve sözleşmeleri](u1_apis.md). 7. dalgadaki tüm eklemeler `04-modular-updates` yollarında (`U1_layer_*.tar.gz`) kalır.

- **Sözleşmeler**: `X-Api-Key`, JWT, çerez veya tek kullanımlık belirteç ile nginx `auth_request`. Klipper'ı veya yazıcıyı yeniden başlatan her ayar ve işlemde `block_while_printing: true`. Arıtıcı egzoz durumu, SpoolLink durumu ve `GET /firmware-config/api/capabilities`.
- **API'ler**: NTAG213 etiketlerinde salt okunur incelemeyi destekleyen RFID, baskı zamanlayıcısı, kalibrasyon özeti ve çıktıları, sistem sağlığı telemetrisi, kamera denetimleri ve baskı ön kontrolleri.
- **Klipper nesneleri ve ince ayarları**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` ve isteğe bağlı `phase_stepping_unlocked` ile `adaptive_pa_coil`.
- **Yapay zekâyla kusur algılama**: Her iki ekranla da çalışır (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Snapmaker `u1-klipper` ve `u1-moonraker` sürümlerinden uyarlanan düzeltmeler {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| Kaynak PR | Yama | Özet |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | `max(1.0, duty + 0.05)` yerine `min(1.0, duty + 0.05)` kullanır. Böylece 3. aşamadaki yükleme denemelerinde değer doğrudan `1.0`–`1.20` aralığına sıçramak yerine `0.85` değerinden `1.0` değerine kademeli yükselir. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Başka bir hız alanı reddedilse bile G-code dosyasının doğrulanmış nozül sıcaklığını `FLOW_CALIBRATE` içinde korur. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | `self.kin` üzerinde tanımlandığında `max_z_velocity` ve `max_z_accel` değerlerini `toolhead` durumunda bildirir. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Atlanan bir nesneden çıktıktan sonraki ilk XY hareketinden önce Z ekseninde yükselir (`#24` üzerine uygulanır). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Filament bittiğinde baskı duraklatılır ve aynı filament yeniden beslenirse ölçülen akış katsayısını korur. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | `result.get("print_stats", {})` verisini `dict(...)` ile kopyalar. Böylece WebSocket istemcisi bağlı olmasa da duraklatma ve iptal olayları tetiklenir. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Orca dışındaki dilimleyicilerin (ör. Cura) `AttributeError` hatası oluşturmaması için U1 ayrıştırıcısının eksik beş `BaseSlicer` işlevini ekler. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Moonraker CORS yanıtlarında `Access-Control-Allow-Headers` başlığına `X-Request-Id` ekler. |

Snapmaker kaynak projesinden alınmayanlar: `u1-fluidd` (`1.36.2`, ForgeU1'in `v1.39.0` sürümünden eski), `u1-moonraker#12` (`extended-afc` ile çakışıyor ve `01_fix_unescaped_quotes.patch` zaten tırnakları kaldırıyor), `u1-moonraker#11` (stok `2.2.0` içinde mevcut), `u1-klipper#19` ve `u1-moonraker#16` (yalnızca inceleme için işaretli), `u1-klipper#26` (198 dosyalık toplu PR) ve `u1-klipper#16` (XY eksenlerini yeniden referanslayarak park etmeyi tekrar deneme, test edilmedi).

Filament Yöneticisi'nin statik sayfaları nginx `auth_request` kullanmaz. Sayfa yükleme istekleri Bearer belirteci göndermez ve `force_logins` ile birlikte `401` dönerdi. Sayfa verileri, kimlik doğrulamalı Moonraker WebSocket bağlantısını kullanmaya devam eder.

## 5. dalga uygulama güncellemeleri ve sürüm hazırlığı {#wave-5-application-updates-and-release-readiness}

| Bileşen | Önceki | Yeni | Notlar |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh`, yalnızca kök için geçerli yeni gezinti `allowlist` değerini kabul eder. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | `ce7017c` commit'inden hazırlanan düzeltme ön sürümü. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | `go.mod`, `go 1.25` gerektirdiği için `GOTOOLCHAIN=auto` değerini ayarlar. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | `v1.0.3` ve `v1.0.4` ile uyumlu. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | Yalnızca belgeleri değiştiren PR `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml), Semantik Sürümleme etiketlerinde veya elle tetiklendiğinde çalışır. `extended`, `extended-afc` ve `extended-multiace` derlemelerini oluşturur, modüler katmanları ve uygulama manifestini ekler ve [CHANGELOG.md](../CHANGELOG.md) dosyasındaki sürüm notlarını sağlama toplamlarıyla birlikte yazar.
- `extended-config.py`, kilit dosyalarını noktayla başlayan adlarla saklar. Bu dosyalar Fluidd'de görünmez.
- `extended-diag`, `auth` anahtarlarını ve URL'lerdeki kimlik bilgilerini de gizler.
- `S99cloud`, 10 saniye içinde kapanmazsa OctoEverywhere cgroup'unu zorla sonlandırır.
- `01-check-ssh-config.patch`, sembolik bağlantı olan `.ssh` dizinlerini reddeder.

Giderilen diğer sorunlar: `#981` (Aygıt Yazılımı Yapılandırması'nda bellek yetersizliği: okuma havuzu, `64M` cgroup sınırı ve `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (`#999` alt tür kodları) ve `#792` (**RFID okuyucu gücü (3. ve 4. yuvalar)** ayarı).

## 6. dalgada kaynak projeden alınan değişiklikler, düzeltmeler ve Aygıt Yazılımı Yapılandırması ayarları {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Derleme ve belgeler**: `rsync 3.2.7` bileşenini OpenSSL 3 ile kaynak koddan derler (`#970`, `#632`). Shebang, satır sonu ve derleme ortamı kontrolleri ile atomik indirme önbelleği ekler (`#801`). AllMyPrinters (`#1011`), kurtarma dosyaları (`#926`) ve Wi-Fi uyumluluğu (`#877`) belgelenir.
- **Klipper**: Ekstrüder başına basınç avansı kilidi (`#745`), akış kalibrasyonunda ve baskı görevlerinde yüzde olarak çizgi genişliği (`#824`), arıtıcı başlatma zaman aşımı (`#989`), egzoz fanı için elle kilitleme ve asgari hız (`#851`, `#895`), isteğe bağlı Panda Breath soğuma beklemesi (`#708`, `#552`) ile `#842`, `#766`, `#735` ve `#913` ince ayarlarını içerir. `14_resonance_tester_debug_shapers.patch`, `TEST_RESONANCES` `TypeError` sorununu düzeltir. Akıllı Akış Kalibrasyonu (`#906`, `#556`) yeniden düzenlendi ve `[save_variables]` öğesini `multiACE` ile paylaşır.
- **Moonraker, kimlik doğrulama ve kamera**: `#824` üst veri desteği, mDNS ana bilgisayar adı takma adı (`#975`) ve Desterly'nin `sudo` uyumluluk katmanı (`#783`) üzerinden Fluidd'den ana bilgisayarı yeniden başlatma ve kapatma. Baskı sırasında bu işlemler `409` ile reddedilir. OctoEverywhere, Web Kimlik Doğrulaması ile çalışır (`#752`). Kamera yayınları oturum açmayı gerektirebilir (`#653`). `:8554` ve `:8555` üzerindeki RTSP erişimi açık kalır.
- **SpoolLink ve RFID**: `extended-afc` üzerindeki `SET_SPOOL_ID` çakışmasını düzeltir ve malzeme ile üretici adlarının başındaki ve sonundaki boşlukları temizler (`#617`). Önbellekteki kartları Spoolman'den yeniler (`#902`), etiket alt türünü korur (`#366`), Fluidd'de seçilen makarayı atayabilir (`#617`) ve `SPOOLMAN_CORS_ORIGIN` özelliğini belgeler (`#703`). OpenRFID, OpenSpool renk geçişlerini (`#818`), Bambu destek malzemelerini (`#762`) ve etiket yoksa makara atamasını isteğe bağlı temizlemeyi (`#999`) destekler. İsteğe bağlı yazıcı, OpenSpool NTAG215 ve NTAG216 etiketlerini işler (`#1030`).
- **Sistem**: Cihazın ana bilgisayar adı (`#979`), güncel MCU'lara yeniden aygıt yazılımı yüklemeyi atlama (`#1024`), Headscale gibi özel bir Tailscale denetim sunucusu (`#517`) ve USB üzerinde SSH tanılama günlüğü (`#1031`).
- **Dokunmatik ekran dilleri**: Lehçe, İtalyanca ve Avrupa Portekizcesi (`#1007`, `#917`). Stok `gui` ikili dosyası değişmez.

### 6. dalgada eklenen Aygıt Yazılımı Yapılandırması ayarları {#new-wave-6-firmware-config-settings}

| Bölüm | Anahtar / Kimlik | Denetim | Varsayılan |
|---|---|---|---|
| Web | `host_power_actions` | Fluidd'den ana bilgisayarı yeniden başlat ve kapat (`true` / `false`) | `true` |
| Uzaktan erişim | `protect_cameras` | Kamera yayınlarını koru (`true` / `false`) | `false` |
| Uzaktan erişim | `vpn_login_server` | İsteğe bağlı Tailscale denetim sunucusu URL'si (`LOGIN_SERVER`) | — |
| Ağ | `hostname_mode` / `hostname` | Ana bilgisayar adı (`stock` / `auto` / `override`) | `stock` |
| Ağ | `mdns_hostname_alias` | mDNS ana bilgisayar takma adı (`true` / `false`) | `true` |
| Filament algılama | `rfid_tag_writer` | RFID etiket yazıcı (`true` / `false`) | `false` |
| Filament algılama | `rfid_clear_stale` | Etiket yoksa makara atamasını temizle (`true` / `false`) | `false` |
| Snapmaker bileşenleri | `gui_language` | Dokunmatik ekran dili (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Entegrasyonlar | `skip_current_mcu_flash` | Güncel MCU'ya aygıt yazılımı yüklemeyi atla (`true` / `false`) | `false` |
| Entegrasyonlar | `spoolman_cache_reconcile` | Spoolman kart önbelleğini temizle (`true` / `false`) | `true` |
| Entegrasyonlar | `spoolman_keep_tag_subtype` | Etiket alt türünü koru (`true` / `false`) | `true` |
| Entegrasyonlar | `spoolman_fluidd_assign` | Fluidd'de seçilen makarayı ata (`true` / `false`) | `false` |
| Entegrasyonlar | `panda_wait_cooldown` | Panda Breath soğumasını bekle (`enabled` / `disabled`) | `enabled` |
| Baskı tercihleri | `smart_flow_calibration` | Akıllı Akış Kalibrasyonu (`disabled` / `enabled`) | `disabled` |
| Baskı tercihleri | `exhaust_manual_lock` | Egzoz fanını elle kilitle (`disabled` / `enabled`) | `disabled` |
| Baskı tercihleri | `exhaust_min_speed` | Egzoz fanı asgari hızı (`0` / `10` / `20` / `30`) | `0` |
| İnce ayarlar | `host_temperature_sensor` | Anakart sıcaklık sensörü (`disabled` / `enabled`) | `disabled` |
| İnce ayarlar | `z_accel` | Z ivmesi (`stock` / `300` / `200` / `100`) | `stock` |
| İnce ayarlar | `idle_timeout` | Boşta kalma zaman aşımı (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| İnce ayarlar | `gcode_arcs` | Yay çözünürlüğü (`stock` / `fine`) | `stock` |
| İnce ayarlar | `shaper_graphs` | Girdi şekillendirme grafikleri (`disabled` / `enabled`) | `disabled` |

### 6.1 dalgası iyileştirmeleri ve stok `2.2.0.262` doğrulaması {#wave-61-polish-and-stock-220262-verification}

- **Güç işlemleri koruması (`08-guard-power-during-print.patch`)**: `systemUpgrade.sh` veya `rk_ota` çalışırken `/machine/reboot` ve `/machine/shutdown`, `409` döndürür. Klipper'a ulaşılamadığında veya `protect_active_print` kapalıyken de bu koruma geçerlidir.
- **mDNS takma adı (`07-mdns-hostname-alias.patch`)**: Birden çok yazıcının adı çakışmasın diye `stock` ana bilgisayar adı modunda `U1.local` adını kaydetmez. Diğer modlarda stok `U1`, sistemin ana bilgisayar adına çözümlenir. Özel `mdns_hostname` değerleri her zaman kaydedilir.
- **Akıllı Akış Kalibrasyonu (`15_flow_calibrator_end_result.patch`)**: Kalibrasyonu yalnızca hedef ekstrüderin bir `current_k` değeri varsa atlar ve uygulanan değeri kaydeder.
- **NDEF ayrıştırma (`12-add-ntag-raw-tag-access.patch`)**: Katı ayrıştırma yalnızca `[components] rfid_tag_writer` açıkken uygulanır. Ayar kapalıyken eski ve klonlanmış etiketler okunabilir.
- **Stok `2.2.0.262` kök dosya sistemiyle doğrulananlar (Docker ortamında, yazıcı kullanılmadan)**: Ana bilgisayar adı dosyaları, `matplotlib 3.8.2`, `systemUpgrade.sh`, dört kamera yolu da korumalıyken `nginx -t`, stok yükleyici altında `rsync 3.2.7` derlemesi ve hem `printer.cfg` hem `printer_v2.cfg` üzerinde `41-feature-generic-purifier` yamaları.

## Kaynak proje eşitlemesi (`5f58921a`) ve birlikte sunulan uygulamaların güncellemeleri {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop` (`5f58921a`) birleştirildi**: `Update HelixScreen to v1.1.4 (#1035)` içerir.
- **HelixScreen `1.1.6`** (`1.1.5` sonrasında): U1 filament bitmesi, ana ekrandaki takım değiştirme denetimi, uzun tabla ağı ve yeniden bağlanma denemeleriyle ilgili düzeltmeler ekler.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): Üst kapak ölçümleri için isteğe bağlı `snapmaker_purifier` modülünü ekler.
- **Mainsail `v2.20.0` (`#1039`)**: `1f26f66b` değişikliğini seçerek alır.
- **DragonBreath `v1.1.22`**: Stok NTC sıcaklık eğrisini geri getirir (yaklaşık 2 °C sapmayı düzeltir) ve tekil PTC ADC sıçramalarını üç örneğin medyanıyla süzer.
- **RFID etiket yazıcı bildirimleri (`#1030`)**: `01f49801` değişikliğini seçerek alır. `FILAMENT_TAG_PEEK`, etiket bulunmadığını ve okuma hatalarını U1 ekranında istisna olarak göstermek yerine konsola bildirir. `FILAMENT_TAG_WRITE`, etiket kontrolleri için en fazla `30 s` bekler.
- **NTAG213 okuma desteği (`#1033`)**: Etiket NTAG215 veya NTAG216 olduğunu bildirmezse `13-read-ntag213.patch` 45. sayfada durur. Bkz. [RFID desteği](design/rfid.md).
- **SpoolLink'te eksik etiket için atama temizleme (`#1034`)**: **Etiket yoksa makara atamasını temizle** (`[spoolman] clear_missing_card`, varsayılan `true`).
- **Aygıt yazılımı yükleme kurtarma belgeleri (`#1037`)**: `37437566` değişikliğini seçerek [Kurulum kılavuzu](install.md) içine alır.
- **SSH ana bilgisayar anahtarları (`30-feature-ssh`)**: Sembolik bağlantı olan Ed25519 ana bilgisayar anahtarını reddeder, `root:root` ve `0600` koşullarını zorunlu kılar.
- **Yalnızca çatallamadan aygıt yazılımı güncellemesi**: Derlemeler ve açılış kancası kaynak projenin yansılarını reddeder. `fork_upgrade` varsayılan olarak `auto` kullanır. Bkz. [Aygıt yazılımını yükseltme](firmware_upgrade.md).
- **Ayrılmış modüler aygıt yazılımı güncellemeleri (`04-modular-updates`)**: Katmanlar, tam eşleşen bir `BASE_VERSION` üzerinde salt okunur olarak bağlanır. Uygulama geçersiz kılmaları yalnızca veri içerir. Onaylanmamış 2 açılıştan sonra önceki sürüme dönülür. USB ile kurtarma, güncelleme kalıntılarını temizler. Bkz. [Ayrılmış modüler aygıt yazılımı güncellemeleri](modular_updates.md).

## Snapmaker U1 Studio arayüzü, çevrimdışı yardım belgeleri ve Fluidd/Mainsail temaları {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Aygıt Yazılımı Yapılandırması](firmware_config.md) yeniden tasarlandı. U1 Studio koyu ve açık renk paleti, ekran boyutuna uyumlu gezinme çubuğu, komut paleti (`/` veya `Ctrl+K`/`⌘K`), telemetri kartları (Sistem, Ağ, eMMC aşınması, Bellek), yalnızca değişenleri ve kategorileri gösteren filtreler, `T0–T3` RFID makara tutucu değişim şeması ve zamanlayıcı ile canlı günlük içeren bir işlem paneli eklendi.
- Çevrimdışı belgeler, `scripts/build_docs_bundle.py` tarafından `docs-bundle.json` (operatör belgeleri ve tam dizin) ve `docs-reference.json` (gerektiğinde yüklenen geliştirici ve tasarım belgeleri) içine paketlenir. XSS'ye karşı güvenli, yalnızca DOM kullanan Markdown oluşturucu, belgeleri **Yardım ve belgeler** görünümünde ve bağlama göre açılan yardım panelinde gösterir.
- Fluidd ve Mainsail için U1 Studio temaları eklendi (`[web] theme`: `u1-dark`, `u1-light` veya `stock`, varsayılan `u1-dark`). Acil durdurma düğmesi yüksek kontrastlı koyu kırmızı kalır. Kullanıcının `.theme/` ve `.fluidd-theme/` geçersiz kılmaları uygulanmaya devam eder. Her iki uygulama da 4 baskı kafalı `u1.svg` logosunu kullanır.

## `2.2.0` kaynak projesinde bilinen sorunlar {#known-220-upstream-issues}

- **HelixScreen bağlantı kaybı (`#1012`, `#1021`)**: Kaynak projedeki açık sorunlarda, `2.2.0` sürekli derlemelerinde HelixScreen'in bağlantısının koptuğu (`disconnected`) veya bağlanamadığı ve güncellenemediği (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`) bildiriliyor. 4. dalgada `12-patch-moonraker` içine `03-fix-klippy-ready-state.patch` eklendi. Bu değişiklik, hazır bildirimleri sırasında `startup` değerini açığa çıkaran `notify_klippy_ready` / `_klippy_started` yarış koşulunu düzeltir. `gui: helixscreen` ayarını açmadan önce HelixScreen'i bir yazıcıda doğrulayın.
- **Aralıklı ağ kopmaları (`#973` bildirimleri)**: Bazı kullanıcılar `2.2.0.262` derlemelerinde Wi-Fi veya ağ bağlantısının 2–3 dakikada bir koptuğunu ve ping süresinin `3000 ms` üzerine çıktığını bildirdi. Başka kullanıcılar bağlantının normal olduğunu bildirdi. Uzun baskılardan önce hedef yazıcıda bağlantının kararlılığını doğrulayın.
- **TMC ince ayarları ve motor titreşimi telafisi (test edilmedi)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` ve `tmc_current.cfg`), TMC donanımlı anakartlarda TMC2240/TMC2209 sürücü parametrelerini geçersiz kılar. Bu seçenek `gd32h757` anakartlarda gizlenir. Bkz. [Klipper ince ayarları](tweaks.md) ve [Yazıcı sürümleri](design/printer_versions.md). Bu ayarların `2.2.0` motor titreşimi telafisiyle etkileşimi donanımda doğrulanmadı.
- **`[camera] internal: paxx12` ile topaklanma algılama (test edilmedi)**: `[camera] internal` değeri `paxx12` olduğunda `60-app-camera`, `lmd` hizmetini `libv4l2-imposter.so` ile başlatır (`/tmp/capture-mipi-raw.sock` ve `/dev/video11` üzerinden `1920x1080` NV12). Stok `2.2.0` topaklanma algılama, `paxx12` kamera taklit hizmetiyle doğrulanmadı.

## Yazıcı güvenliği doğrulama listesi {#printer-safety-verification-checklist}

Çatallamanın bir derlemesini günlük kullanımda kullanmadan önce bu kontrolleri bir test yazıcısında tamamlayın.

### 1.2.0 için bekleyen kontroller {#pending-120-checks}

- SSH anahtarlarının taşındığını ve yeniden başlatma sonrasında oturum açabildiğinizi doğrulayın. `1.1.0` anahtarları eski konumda aradığı için bu sürüme dönmeden önce başka bir oturum açma yöntemi hazırlayın.
- Dahili kameranın kare hızını ölçün. Wi-Fi ayarlarını kaydettikten sonra `/oem/.hook-tmp` dizinine yalnızca `root` kullanıcısının erişebildiğini ve yeniden başlatma sonrasında Wi-Fi bağlantısının tekrar kurulduğunu doğrulayın.

### 1.1.0 için bekleyen kontroller {#pending-110-checks}

Bu kontroller için operatör onayı ve fiziksel yazıcı gerekir. Yerel testler ve öykünme, bu kontrolleri doğrulayamaz.

- Moonraker hem çalışırken hem durdurulduğunda Fluidd oturum açmayı, korumalı kameraları, uzaktan ekranı ve Aygıt Yazılımı Yapılandırması'nı kontrol edin. HTTPS kurtarmayı ve istemci kimlik doğrulamasını doğrulayın.
- Eski bir Base sürümü üzerine modüler güncelleme kurun. Onaylama, başarısız açılıştan sonra geri dönme, USB ile kurtarma, Wi-Fi'a yeniden bağlanma ve USB aygıt izinlerini kontrol edin.
- Başarısız bir takım değişiminden sonra takım değiştirme sürelerini karşılaştırın. Ön beslemeyi, hassas Z referanslama sıcaklığını, nozül silmeyi, filament boşaltmayı, Akıllı Akış Kalibrasyonu'nu ve tamamlamadan ve iptalden sonra fan ayarlarının geri yüklenmesini kontrol edin.
- Desteklenen kartlarda sürücü soğutmasını, elle kamera pozlamasını, nozül topaklanma algılamasını, dokunmatik ekran dillerini ve HelixScreen'in yeniden bağlanmasını kontrol edin.
- Syncthing aktarımları sırasında yazıcı boşta ve baskı yaparken bellek kullanımının en yüksek değerlerini kaydedin. Yapay zekâya sor açıkken ve kapalıyken yazıcının bellek kullanımını karşılaştırın. Tarayıcının bellek kullanımını ayrıca ölçün.

### MCU aygıt yazılımı yükleme {#mcu-flashing}

- Hedef profilin yama bağlamında sapma veya reddedilen bölüm olmadan derlendiğini doğrulayın (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` ve kullanılan mod profilleri).
- Kurtarma için FAT32 biçimli bir USB sürücüde çalıştığı bilinen bir stok kalıbı veya önceki `.bin` kalıbını saklayın.
- USB ile yerel güncellemeden sonra `mcu0` ve bağlı tüm baskı kafası MCU'larının (`head0`–`head3`) beklenen sürümleri bildirdiğini ve Klipper'ın açılışta `check-restore` hatası vermeden `ready` durumuna ulaştığını doğrulayın.

### Hareket {#motion}

- `G28` referanslamasını ve dört baskı kafasının da yuvaya girip çıkmasını doğrulayın. Hatalı park sensörü uyarılarını (`#938`) kontrol edin.
- Atlanan bir nesneyle duraklatma ve sürdürme testi (`#869`) yapın. Ayrıca uzun bir nesne basıldıktan sonra nesneye göre baskıyı duraklatıp sürdürün ve baskı kafasının nesneye çarpmadan geçtiğini doğrulayın (`#763`).
- TMC anakartta `tmc_autotune.cfg` veya `tmc_current.cfg` etkinleştirilecekse kısa baskılar yapın. `2.2.0` titreşim telafisiyle adım atlama, katman kayması, olağandışı motor sesi veya ısınma olup olmadığını kontrol edin. `gd32h757` anakartların TMC yapılandırmalarını yüklemediğini doğrulayın.

### Sıcaklık ve fanlar {#thermal-and-fans}

- Tabla ve sıcak ucun, ortam sıcaklığında ve hedef sıcaklığa ulaştığında doğru ölçüm bildirdiğini doğrulayın. `Heated Bed Type` (`Stock` veya `R3men Graphite Bed`) ayarının takılı donanımla eşleştiğini kontrol edin.
- Takım değişimlerinde parça soğutma fanının hız geçişlerini ve `M106`/`M107` zamanlamasını (`#787`) doğrulayın.
- Klipper yeniden başlatıldığında `[fan_generic exhaust_fan]` ve `[fan_generic circulation_fan]` (`#963`) ile üst kapak varlığı algılamasını (`#989`) doğrulayın.

### Baskı başlatma kontrolleri {#print-start-gating}

- G-code dosyalarını alt dizinlere yükleyin. Dilimleyici filament üst verilerinde tırnak bulunan dosyaları ve UFP küçük resimlerini de deneyin. Küçük resimlerin ve baskıyı başlatma parametrelerinin hatasız ayrıştırıldığını doğrulayın (`#750`, `#960`, `#971`).
- Farklı nozül kontrollerini (`#929`) ve `0.2 mm` PCTG iznini (`#930`) beklenen takım eşlemelerine göre doğrulayın.
- `afc-lite` ile tam `afc` modunun birlikte etkinleştirilemediğini doğrulayın (`#962`). [Klipper baskı kancalarının](klipper_hooks.md) `PRINT_START`, `PRINT_END` ve `CANCEL_PRINT` olaylarında tetiklendiğini kontrol edin.

### SSH erişiminin kilitlenmesi {#ssh-lockout}

- `pubkey_only` moduna (`#937`) geçmeden önce mevcut root SSH oturumunun açılabildiğini ve açık anahtarların kalıcı olarak saklandığını doğrulayın.
- Açık root oturumunu kapatmadan önce anahtarla oturum açmayı yeni bir uçbirim oturumunda deneyin.
- `Reset Extended to Defaults` gerekirse [Aygıt Yazılımı Yapılandırması'na](firmware_config.md) HTTP üzerinden erişilebildiğini doğrulayın.

### Ekran {#display}

- Stok dokunmatik ekranın birkaç kez uykuya girip uyanmasını bekleyin. Fiziksel LCD'nin siyah ekranla sonuçlanan DRM/IOMMU hataları olmadan geri geldiğini doğrulayın (`#896`).
- Fiziksel ekranın arka aydınlatması hem açıkken hem kapalıyken [Uzaktan ekran erişiminin](remote_screen.md) (`/screen/stream`, `#827`) kareleri gösterip güncellediğini doğrulayın.
- HelixScreen'i test ederken, yeniden başlatmalar ve boşta kalma dönemleri boyunca Moonraker ve Klipper bağlantısını izleyin (`#1012`, `#1021`). `lmd` hizmetinin başlaması için `[camera] internal` ayarını `paxx12` veya `snapmaker` değerinde tutun.

### Filament kimliği {#filament-identity}

- Açılıştan ve Klipper yeniden başlatıldıktan sonra dört besleyici yuvasının da stok Snapmaker ve OpenRFID etiketlerini algıladığını doğrulayın (`#1025`). Fiziksel makara tutucu sırasını ve değişim davranışını kontrol edin (`#942`).
- Snapmaker alt tür çözümlemesini doğrulayın (`#999` kodları 9–18, `Gradient` = 19 ve bilinmeyen alt tür için `Basic` varsayılanı).
- Spoolman kullanıyorsanız 14 günlük kart önbelleği süresini (`#1013`), Spoolman yeniden başlatıldıktan sonra toparlanmayı (`#748`) ve yüklü makaranın konum eşitlemesini (`#987`) doğrulayın.
