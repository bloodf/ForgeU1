---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Son sürüm](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Ön sürüm](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1), dört baskı kafalı Snapmaker U1 3B yazıcı için orijinal `2.2.0.262` tabanlı, açık kaynaklı ve modüler bir özel aygıt yazılımıdır. Belgeler [forgeu1.vercel.app](https://forgeu1.vercel.app) adresinde yayımlanır.

ForgeU1, `GPL-3.0-or-later` lisansıyla dağıtılan [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) projesinin bir çatalıdır. ForgeU1 bağımsızdır ve Snapmaker ile bağlantısı yoktur.

![ForgeU1 Aygıt Yazılımı Yapılandırması Studio](screenshots/firmware-config.png)

> **Uyarı**: Özel aygıt yazılımı yüklemek ürün garantisini otomatik olarak geçersiz kılmaz. Özel aygıt yazılımının kurulması veya kullanılması nedeniyle oluşan ya da bunlara atfedilen hasarlar garanti kapsamında değildir. Kullanım sorumluluğu size aittir. Ayrıntılar için [Snapmaker Kullanım Koşullarına](https://www.snapmaker.com/terms-of-use) bakın.
>
> Özel aygıt yazılımı, gerekli teknik bilgiye sahip kullanıcılar içindir. Devam etmeden önce sonuçlarını anladığınızdan emin olun.

## Başlarken {#getting-started}

### Kurulum {#installation}

Aygıt yazılımını [ForgeU1 sürümlerinden](https://github.com/bloodf/ForgeU1/releases) indirin. [Sürüm notlarını](https://github.com/bloodf/ForgeU1/releases/latest) okuyun ve [kurulum kılavuzunu](install.md) izleyin.

İngilizce kılavuzları çevrimdışı okumak için [Aygıt Yazılımı Yapılandırması'nda](firmware_config.md) **Yardım ve Belgeler** bölümünü açın. Web sitesi, Aygıt Yazılımı Yapılandırması ve Filament Yöneticisi 15 dili destekler.

### Yardımcı eklentiler {#companion-plugins}

ForgeU1'i [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) ve [PeekForge](https://github.com/bloodf/peekforge) ile birlikte kullanın. [Yardımcı Eklentiler ve Araçlar](plugins.md) sayfasına bakın.

### Kaynak koddan derleme {#building-from-source}

Docker adımları için [derleme kılavuzuna](development.md) bakın. Vercel üzerindeki Next.js belge sitesi `web/` kullanır.

## Topluluk {#community}

ForgeU1 kullanan diğer kişilerle tanışmak, deneyimlerinizi paylaşmak ve yardım almak için [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) sunucusuna katılın ve **#u1-printer** kanalına gidin.

## Özellikler {#features}

**Web, API'ler ve yapılandırma:**

- [Aygıt yazılımı yapılandırması](firmware_config.md) - ForgeU1'i U1 Studio web arayüzü, çevrimdışı belgeler veya `extended2.cfg` üzerinden özelleştirin
- [ForgeU1 API'leri ve sözleşmeleri](u1_apis.md) - Yetenek uzlaşması, RFID, kamera, sistem sağlığı ve yapay zekâ API'leri, baskı zamanlayıcısı, ısıl denge beklemesi, sessiz mod ve ön denetimler
- [Ayrı modüler güncellemeler](modular_updates.md) - Temel `.bin` imajını yeniden yüklemeden genişletme katmanlarını (yaklaşık 8–15 MB) ve bağımsız uygulamaları güncelleyin
- [Fluidd veya Mainsail](firmware_config.md#web) (seçilebilir) - Snapmaker U1 Studio temalarını destekleyen web arayüzünüzü seçin
- [Aygıt yazılımı güncelleme kanalları](firmware_upgrade.md) - SHA-256 doğrulamasıyla doğrudan ForgeU1 GitHub Releases üzerinden güncelleyin
- [Yazıcı ana makine adı](hostname.md) - DHCP ve yerel DNS ana makine adı olarak yazıcı adını veya özel bir değer kullanın
- [Yardımcı eklentiler ve araçlar](plugins.md) - ForgeU1 için OrcaSlicer eklentileri ile yardımcı donanım ve masaüstü araçları

**Kamera ve medya:**

- [Kamera desteği](camera_support.md) - Dahili kamerada ve USB kameralarda WebRTC yayını yapabilen donanım hızlandırmalı kamera altyapısı
- [Uzak ekran](remote_screen.md) - Yazıcı ekranını uzaktan görün ve kontrol edin. İsteğe bağlı olarak yalnızca görüntüleme modunu kullanın
- [HelixScreen dokunmatik ekran arayüzü](helixscreen.md) - Orijinal dokunmatik ekran arayüzünü üçüncü taraf HelixScreen Klipper arayüzüyle değiştirin
- [Dokunmatik Ekran Çevirileri](touchscreen_translations.md) - Lehçe, İtalyanca veya Portekizceyi seçin ya da kendi çevirinizi yükleyin
- [HTTPS](https.md) - Sunucu sertifikalarını ve isteğe bağlı istemci kimlik doğrulamasını ayarlayın
- [Syncthing](syncthing.md) - Seçilen klasörleri güvenilir aygıtlarla eşitleyin
- [Yapay Zekâya Sor](assistant.md) - Yazıcının durumunu denetleyin ve isteğe bağlı tarayıcı modeliyle yerel kılavuzlar bulun
- Hızlandırılmış çekim desteği - Baskının hızlandırılmış çekimini kaydedin ve eski kayıtları otomatik olarak temizleyin
- [Hızlandırılmış çekim kurtarma aracı](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Oynatılamayan hızlandırılmış çekim videolarını kurtarın

**Klipper özelleştirmesi:**

- [Klipper ve Moonraker için özel yapılandırma ekleri](klipper_includes.md) - Fluidd veya Mainsail üzerinden özel yapılandırma dosyaları ekleyin
- [Klipper baskı kancaları](klipper_hooks.md) - Orijinal makroları değiştirmeden `PRINT_START`, `PRINT_END` ve `CANCEL_PRINT` olaylarına yanıt verin
- [Diklik düzeltmesi](skew_correction.md) - Klipper'ın `skew_correction` özelliği ve bir baskı kancasıyla XY çerçevesindeki diklik hatasını düzeltin
- [Klipper ince ayarları](tweaks.md) - Deneysel [TMC sürücü iyileştirmeleri](tweaks.md#tmc-autotune), [azaltılmış akım](tweaks.md#tmc-reduced-current), [ısıtmalı tabla seçimi](tweaks.md#heated-bed-type) ve [uyarlamalı ağ için nesne işleme](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite uyumluluk katmanı](afc-lite.md) - Fluidd ve Mainsail için deneysel AFC arayüzü uyumluluk katmanı
- [multiACE ile Anycubic ACE](multiace.md) - `extended-multiace` sürüm profilinde deneysel Anycubic ACE desteği
- [Panda Breath kabin ısıtıcısı](panda_breath.md) - Klipper `heater_generic` ile 300 W BIQU Panda Breath kabin ısıtıcısı ve hava filtresi entegrasyonu
- [Filament besleyiciler](filament_feeders.md) - Besleyici düzenini seçin. `filament_feed.py` veya `printer.cfg` dosyasını elle düzenlemeden [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) için daha uzun filament ön yüklemesi kullanın
- [Arızalı baskı kafasını devre dışı bırakma](faulty_toolhead.md) - Diğer baskı kafalarını kullanmaya devam etmek için bir kafanın arızalı termistörünü geçici olarak devre dışı bırakın
- [Baskı sırasında baskı kafası değiştirme](switch_print_extruder.md) - `SWITCH_PRINT_EXTRUDER` ile devam eden bir baskıyı elle başka bir baskı kafasına taşıyın
- [Yedek baskı kafası](backup_toolhead.md) - Makara takıldığında veya bittiğinde baskıya başka bir baskı kafasıyla devam edin
- [RFID filament etiketi desteği](design/rfid.md) - [OpenSpool biçimi](design/openspool.md) için NTAG213/215/216 desteği
- [Alternatif filament algılama](design/rfid.md#enabling-openrfid) - Bambu, Creality, Anycubic ve diğer üreticiler için genişletilmiş makara ve etiket desteği sunan alternatif algılama yöntemleri
- [Spoolman entegrasyonu](spoolman.md) - Spoolman ile otomatik filament meta verisi eşitleme ve makara takibi. Makaraları kimlik veya RFID kart UID'siyle bulun ve [topluluğun yardımcı uygulamalarıyla](spoolman.md#apps) etiketleyip bağlayın
- [NFC etiketleri ve Spoolman kurulum kılavuzu](nfc_spoolman_setup.md) - Makaraları etiketlemek ve Spoolman'da izlemek için adım adım kılavuz

**İzleme ve bildirimler:**

- [İzleme](monitoring.md) - Prometheus, Home Assistant, DataDog ve diğer izleme sistemleriyle entegrasyon
- [Anlık bildirimler](notifications.md) - Aygıt Yazılımı Yapılandırması'nda yapılandırılan [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, e-posta veya webhook üzerinden kamera görüntüleri ve hata kodları içeren baskı, ilerleme ve hata bildirimleri
- Moonraker Apprise bildirimleri - Discord, Telegram, Slack ve 90'dan fazla hizmete baskı bildirimi gönderin ([özel bildirim sağlayıcıları](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Uzaktan erişim:**

- [VPN ile uzaktan erişim](vpn.md) - Tailscale üzerinden güvenli uzaktan erişim
- [Bulut üzerinden uzaktan erişim](cloud.md) - 3B yazıcılar için bulut tabanlı uzaktan erişim hizmeti

## Destek {#support}

[ForgeU1 sorunlarını](https://github.com/bloodf/ForgeU1/issues) GitHub'da bildirin. Sürüme katkıda bulunanlar için [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) sayfasına bakın.
