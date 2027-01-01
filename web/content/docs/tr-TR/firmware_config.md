---
title: "Aygıt yazılımı yapılandırması"
---

# Aygıt yazılımı yapılandırması {#firmware-configuration}


> Hâlâ `extended.cfg` kullanıyorsanız ayarlarınızı `extended2.cfg` konumuna taşıyın veya Aygıt Yazılımı Yapılandırması'nı kullanın. ForgeU1 1.0.5 sürümünden yükseltirken mevcut `extended2.cfg` korunur.

ForgeU1'i iki yolla yapılandırabilirsiniz.

1. **Aygıt Yazılımı Yapılandırması web arayüzü** - Ayarları yönetmek, aygıt yazılımını güncellemek ve sorun gidermek için web tabanlı araç
2. **extended2.cfg** - Aygıt yazılımının davranışını özelleştiren yapılandırma dosyası

## Aygıt Yazılımı Yapılandırması web arayüzü {#firmware-config-web-interface}

Aygıt Yazılımı Yapılandırması aracına `http://<printer-ip>/firmware-config/` adresinden veya Fluidd ve Mainsail'in üst çubuğundaki **Aygıt Yazılımı Yapılandırması** düğmesinden erişin. Düğme yeni sekmede açılır. Fluidd, seçilen Moonraker bağlantısı bu sayfayla aynı ana makine adını kullanıyorsa bağlantı noktasından bağımsız olarak düğmeyi gösterir. Başka bir ana makine adı seçilince düğmeyi gizler.

Arayüz, ekrana uyarlanan bir gezinme çubuğunda (küçük ekranlarda alt çubuk) beş görünüm sunar: **Genel Bakış**, **Ayarlar**, **İşlemler**, **Güncellemeler ve Yedekleme** ve **Yardım ve Belgeler**. Arayüzde birleşik komut araması (`/` veya `Ctrl+K`/`⌘K`), kategori filtreleri, varsayılanlardan farklı ayarları gösteren **Yalnızca Değiştirilenler** düğmesi, baskı sırasında engellenen kontrollerde `Idle only` işaretleri, yana açılan bağlamsal yardım paneli (satırlarda, iletişim kutularında ve başlıkta `?`) ve `Auto` / `Dark` / `Light` tema seçimi bulunur. İki seçenekli ayarlarda yan yana tek seçim düğmeleri, üç ve daha fazla seçenekli ayarlarda açılır listeler kullanılır. Tüm kaynaklar ve belgeler yerelden yüklenir. Harici yazı tipi, CDN veya betik kullanılmaz.

Aygıt Yazılımı Yapılandırması ve Filament Yöneticisi varsayılan olarak tarayıcınızın dilini kullanır. Değiştirmek için dil seçiciyi kullanın. Bu tarayıcıda aynı kaynak üzerinden açılan iki sayfa, dil tercihini (`u1-locale`) paylaşır. İbranice sağdan sola düzenlenir. Eksik çeviriler ve çevrimdışı kılavuzlar İngilizce gösterilir. Çevrilmiş kılavuzları [ForgeU1 web sitesinde](https://forgeu1.vercel.app) okuyun.

| Fluidd | Mainsail |
| --- | --- |
| ![Fluidd üst çubuğunda Aygıt Yazılımı Yapılandırması](screenshots/firmware-config-topbar.png) | ![Mainsail üst çubuğunda Aygıt Yazılımı Yapılandırması](screenshots/firmware-config-topbar-mainsail.png) |

**Not:** Aygıt Yazılımı Yapılandırması arayüzü yalnızca Gelişmiş Mod etkinken kullanılabilir. Yazıcının dokunmatik ekranında **Settings > Maintenance > Advanced Mode** yolunu izleyin, modu etkinleştirin ve yazıcıyı yeniden başlatın.

![Aygıt Yazılımı Yapılandırması genel bakış](screenshots/firmware-config.png)

### Durum {#status}

Şu sistem bilgilerini gösterir:
- Temel aygıt yazılımı sürümü
- Derleme sürümü ve profili
- Etkin aygıt yazılımı yuvası (A/B)
- Cihaz adı

### Hızlı bağlantılar {#quick-links}

Mevcut ayarlara göre değişen bağlantılar:
- **Web arayüzü** - Fluidd veya Mainsail'i açar
- **Dahili kamera** - Kamera yayını (donanım hızlandırmalı `v4l2-mpp` hizmeti etkin olduğunda)
- **USB kamera** - USB kamera yayını (etkin olduğunda)
- **Uzak ekran** - Uzaktan ekran erişimi (etkin olduğunda)
- **Anlık bildirimler** - Bildirim ayarları ([Anlık bildirimler](notifications.md))

### Ayarlar {#settings}

Kaydetme işleminden sonra iletişim kutusu güncel ayarları bekler. Kaydetme başarılı olduysa ancak sayfa ayarları yeniden yükleyemediyse değişikliği tekrarlamak yerine iletişim kutusunu kapatıp **Yenile** seçeneğini seçin. Yenileme istekleri 30 saniye sonra zaman aşımına uğrar. İşlem listeleri yüklendikçe işlemler onay istemleriyle birlikte kullanılabilir hâle gelir.

Ayarları doğrudan web arayüzünden değiştirin:

| Ayar | Seçenekler | Açıklama |
|---------|---------|-------------|
| Web arayüzü | Fluidd, Mainsail | Web arayüzleri arasında geçiş yapın |
| Web teması | Snapmaker U1 koyu, Snapmaker U1 açık, Orijinal | Fluidd ve Mainsail için Snapmaker U1 Studio temasını seçin (`[web] theme`, varsayılan `u1-dark`). Geçiş yaptıktan sonra Fluidd veya Mainsail'i yeniden yükleyin. **Orijinal**, uygulamanın kendi tercihlerini geri yükler |
| Oturum açmayı zorunlu kıl (yalnızca Fluidd) | Etkin, Devre dışı | Moonraker API erişimi için oturum açmayı zorunlu kılar |
| USB aygıt kuralları | Devre dışı, Etkin | Dokunmatik ekranın hata ayıklama modunu açmadan [USB seri bağlantı izinlerini veya hub güç ayarlarını](data_persistence.md#usb-device-rules) açılışta uygular |
| HTTPS sertifikası | Devre dışı, Kendinden imzalı, Elle, ACME | [HTTPS ve isteğe bağlı istemci sertifikalarını](https.md) yapılandırır |
| Syncthing | Devre dışı, Etkin | Eşleştirilmiş aygıtlarla [seçilen klasörleri eşitler](syncthing.md) |
| Yapay Zekâya Sor | Devre dışı, Etkin | [Salt okunur tarayıcı asistanını](assistant.md) gösterir |
| Dahili kamera pozlaması | Otomatik, Elle | Donanım hızlandırmalı dahili kameranın pozlama denetimini seçer |
| Dahili kamera | Donanım hızlandırmalı (v4l2-mpp), Snapmaker, Devre dışı | Kamera hizmetini seçin (`paxx12` INI değeri uyumluluk için korunur) |
| Dahili kamera çözünürlüğü | 1080p30, 1080p25, 1080p15, 1080p5 | Dahili kameranın kare hızı (yalnızca `v4l2-mpp` hizmeti, yapay zekâ algılaması için çözünürlük 1080p'de sabit) |
| Kamera RTSP yayını | Etkin, Devre dışı | RTSP yayınını etkinleştirin |
| USB kamera | Etkin, Devre dışı | USB kamera desteğini etkinleştirin |
| USB kamera çözünürlüğü | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | USB kameranın çözünürlüğü ve kare hızı (yalnızca `v4l2-mpp` hizmeti) |
| Uzak ekran | Etkin, Devre dışı | Uzaktan ekran erişimini etkinleştirin |
| Etkin baskıları koru | Etkin, Devre dışı | Etkin baskıyı durduracak Aygıt Yazılımı Yapılandırması değişikliklerini ve Fluidd/Mainsail üzerinden yeniden başlatma veya kapatma isteklerini reddeder ([ayrıntılar](#protect-active-prints)) |
| Genişletilmiş yapılandırmayı geri yükleme | Etkin, Devre dışı | Yedekleme ve geri yükleme bölümünü gösterir ([ayrıntılar](#backup-and-restore)) |
| Fluidd'den yeniden başlatma ve kapatma | Etkin, Devre dışı | Fluidd ve Mainsail'in Ana Makine menüsündeki yeniden başlatma ve kapatma düğmelerine, izin verilen `sudo` yardımcısı üzerinden izin verir |
| Kamera yayınlarını koru | Etkin, Devre dışı | `/webcam/` ile `/webcam4/` arasındaki yollar için Moonraker oturumunu zorunlu kılar (yalnızca Fluidd, RTSP `:8554`/`:8555` nginx üzerinden geçmez) |
| Klipper ölçümleri dışa aktarıcısı | Etkin, Devre dışı | Prometheus ölçümlerini etkinleştirin |
| VPN sağlayıcısı | Yok, Tailscale | İsteğe bağlı özel kontrol sunucusu URL'siyle (Headscale), VPN üzerinden uzaktan erişimi etkinleştirin (deneysel) |
| Bulut | Yok, OctoEverywhere | Bulut üzerinden uzaktan erişimi etkinleştirin (deneysel). Web kimlik doğrulamasıyla birlikte çalışır |
| Ağ | Ana makine adı, mDNS ana makine takma adı | DHCP ve sistem [ana makine adını](hostname.md) ve `<mdns_hostname>.local` duyurusunu yapılandırın |
| Snapmaker bileşenleri | Filament algılama, RFID etiket yazıcısı, Etiketsiz makarayı kaldır, Isıtmalı tabla türü, Filament besleyiciler, Dokunmatik ekran arayüzü (deneysel), Dokunmatik ekran dili | Yerleşik Snapmaker donanımını ve arayüz bileşenlerini seçin ([çeviriler](touchscreen_translations.md)) |
| Entegrasyonlar | Aygıt yazılımı güncellemesi, Güncel MCU'ya yazmayı atla, Fluidd/Mainsail üzerinden AFC Lite, Spoolman entegrasyonu, Spoolman etiket deposu, Spoolman kart önbelleğini temizleme, Etiket alt türünü koru, Fluidd'de seçilen makarayı ata, Panda Breath / DragonBreath kabin ısıtıcısı (soğuma beklemesi ayarıyla birlikte) | İsteğe bağlı aksesuar ve hizmet entegrasyonları |
| Baskı tercihleri | Tabla ağı kalibrasyonunu zorunlu kıl, Uyarlamalı ağ için nesne işleme, Hızlandırılmış çekimi zorunlu kıl, Nesne bazlı baskıda güvenli duraklatma, Akıllı akış kalibrasyonu, Egzoz fanının elle ayarlanan hızını koru, En düşük egzoz fanı hızı | Baskı davranışı tercihleri ([ince ayarlar](tweaks.md)) |
| İnce ayarlar | En yüksek hız, TMC otomatik ayarı, Azaltılmış TMC akımı, RFID okuyucu gücü (3 ve 4 numaralı yuvalar), Anakart sıcaklık sensörü, Z ivmesi, Boşta kalma zaman aşımı, Yay çözünürlüğü, Giriş şekillendirici grafikleri, Klipper yaşam döngüsü kancaları, Wi-Fi güç tasarrufunu kapat | Deneysel Klipper ince ayarları ([ince ayarlar](tweaks.md)) |
| Sorun giderme | Arızalı baskı kafasını devre dışı bırakma | Diğer baskı kafalarını kullanmaya devam etmek için arızalı kafanın termistörünü geçici olarak devre dışı bırakır ([arızalı baskı kafası](faulty_toolhead.md)) |

![Aygıt Yazılımı Yapılandırması ayarları](screenshots/firmware-config-settings.png)

Değişiklikler hemen uygulanır ve ilgili hizmetler yeniden başlatılır.

Aygıt Yazılımı Yapılandırması aynı anda bir değişiklik yapar. Başka bir değişiklik sürerken başlatılan değişiklik `Another operation is already in progress` ile reddedilir. Başlamış bir değişiklik, sayfayı kapatsanız bile sonuna kadar sürer.

### Etkin baskıları koru {#protect-active-prints}

Bir baskı devam ederken veya duraklatılmışken Aygıt Yazılımı Yapılandırması ve Moonraker şunları reddeder:

- URL'den veya dosyadan aygıt yazılımı güncellemeleri
- Genişletilmiş yapılandırma yedeğini geri yükleme
- **Klipper'ı Yeniden Başlat** ve **Sistemi Yeniden Başlat**
- Fluidd ve Mainsail'in Ana Makine menüsünden yeniden başlatma ve kapatma istekleri (Moonraker HTTP `409` döndürür)
- **Genişletilmiş Ayarları Sıfırla**, **Genişletilmiş Ayarları Sıfırla ve Yedek Aygıt Yazılımına Dön** ve **Yedek Aygıt Yazılımına Geç**
- YAML dosyalarında `block_while_printing: true` ile işaretlenen diğer ayarlar ve işlemler

Bu işareti taşımayan ayarlar baskı sırasında da hizmetleri yeniden başlatır. Aygıt Yazılımı Yapılandırması, Moonraker'a baskı durumunu sorar. Moonraker 2 saniye içinde yanıt vermezse değişikliğe izin verilir. Böylece yapılandırması bozuk bir yazıcıyı onarabilirsiniz.

Bu değişiklikleri yine de baskı sırasında yapmak için **Etkin Baskıları Koru** ayarını **Devre Dışı** olarak değiştirin.

### RFID okuyucu gücü (3 ve 4 numaralı yuvalar) {#rfid-reader-power-slots-3-and-4}

Tüm etiketleriniz doğru okunuyorsa **Orijinal** ayarını koruyun. 3 ve 4 numaralı yuvalar aynı okuyucuyu paylaşır. 4 numaralı yuvada etiketli makara varken 3 numaralı yuva okunamayabilir veya 4 numaralı yuvanın filamentini gösterebilir. Bu durumda **Azaltılmış** seçeneğini seçin. Bu ayar iki yuvanın okuyucu gücünü yaklaşık dörtte birine indirir. Yalnızca 3 numaralı yuvanın gücünü düşürmek bir kullanıcıda 4 numaralı yuvanın okunmasını engellediği için ikisi birlikte değişir. 1 ve 2 numaralı yuvalar hiçbir zaman değiştirilmez.

Bundan sonra bir yuva kendi etiketini okumazsa **Orijinal** ayarına dönün ve etiketin konumunu kontrol edin.

Değişikliği kontrol etmek için:

1. Hem 3 hem de 4 numaralı yuvaya etiketli bir makara yükleyin.
2. Filament sayfasını açın ve **Makara etiketlerini oku** düğmesine birkaç kez basın. Ayarı değiştirmek okuyucuları yeniden başlattığı için etiketler yeniden okunmalıdır.
3. İşlemi önce yalnızca 3 numaralı yuvada, sonra yalnızca 4 numaralı yuvada makara varken tekrarlayın.

Her yuva her seferinde kendi filamentini göstermelidir. Ayrıntılar için [RFID okuyucu gücü](design/rfid.md#rfid-reader-power) bölümüne bakın.

### Sorun giderme {#troubleshooting}

Kullanılabilir işlemler:
- **MCU sürümlerini göster** - Mikrodenetleyici aygıt yazılımı sürümlerini gösterir
- **Sistem günlüklerini topla** - Hata ayıklamak için sistem günlüklerini oluşturur ve indirir
- **Genişletilmiş yapılandırma yedeğini dışa aktar** - Genişletilmiş yapılandırmayı indirir ([ayrıntılar](#backup-and-restore))
- **Klipper'ı yeniden başlat** - Klipper hizmetini yeniden başlatır
- **Moonraker'ı yeniden başlat** - Moonraker hizmetini yeniden başlatır
- **Sistemi yeniden başlat** - Yazıcıyı yeniden başlatır
- **Değişiklikleri geri al** - Yapılandırma değişikliklerini kaldırır ve verilerin kalıcı tutulmasını devre dışı bırakır
- **Yedek aygıt yazılımına dön** - Önceki aygıt yazılımı sürümünü geri yükler

### Klavye kısayolları {#keyboard-shortcuts}

Odak, metin alanları, seçim kutuları ve IME ile metin oluşturma alanı dışındayken:

| Kısayol | İşlem |
| --- | --- |
| `/` veya `Ctrl+K` / `⌘K` | Ayarlar, işlemler ve belgelerde birleşik aramayı aç |
| `?` | Geçerli sayfanın bağlamsal yardım panelini aç |
| `ArrowUp` / `ArrowDown` | Komut menüsündeki arama sonuçları arasında ilerle |
| `Home` / `End` | İlk veya son arama sonucuna atla |
| `Enter` | Seçili arama sonucunu aç |
| `Escape` | En üstteki paneli, iletişim kutusunu veya komut menüsünü kapat |

### Yedekleme ve geri yükleme {#backup-and-restore}

**Dışa Aktar**, `extended` klasörünün `extended2.cfg` ve `klipper/` ile `moonraker/` içindeki dosyaları kapsayan kopyasını `extended-config-backup.tar.gz` olarak indirir. Bu dosyalarda saklanan parolaları ve erişim belirteçlerini içerir. Herkese açık biçimde paylaşmayın. Aygıt yazılımındaki dosyalara bağlantı olan ince ayarlar kopya olarak saklanır. Geri yüklemeden sonra yedekteki halleriyle kalırlar ve aygıt yazılımı güncellemeleri artık bunları güncellemez. Bu tür bir ayarı yeniden bağlamak için devre dışı bırakıp yeniden etkinleştirin. Yedek, `extended/` veya `/usr/local/share/` içindeki dosyalar dışında bir yere işaret eden simgesel bağlantıları ve başka bir kullanıcıya ait dosyalara olan sabit bağlantıları içermez.

Bir yedeği geri yüklemek için:

1. `.tar.gz` dosyasını seçin ve **Geri Yükle** düğmesine basın
2. Geçerli `extended` klasörü `extended.backup.N` olarak yeniden adlandırılır ve yedek onun yerini alır
3. Yazıcıyı yeniden başlatın

Dosya en fazla 10 MB olabilir ve açıldığında da 10 MB'ı aşamaz. En fazla 500 girdi bulunabilir ve dosya başına sınır 2 MB'tır. Bağlantı, cihaz dosyası veya klasör dışına çıkan yol içeren arşivler reddedilir ve mevcut yapılandırma olduğu gibi kalır.

Bölümü gizlemek ve geri yükleme dosyalarının yüklenmesini engellemek için **Genişletilmiş Yapılandırmayı Geri Yükleme** ayarını **Devre Dışı** olarak değiştirin.

### Aygıt yazılımı güncellemesi {#firmware-upgrade}

Aygıt yazılımını iki yöntemden biriyle güncelleyin:

**URL'den indirme:**
1. Bir aygıt yazılımı URL'si girin
2. "İndir ve güncelle" düğmesine tıklayın
3. Sistem aygıt yazılımını indirir ve kurar

**Dosya yükleme:**
1. Aygıt yazılımı dosyasını seçin veya sürükleyip bırakın
2. "Yükle ve güncelle" düğmesine tıklayın
3. Dosya yüklenir ve aygıt yazılımı kurulur

Başarılı güncellemeden sonra sistem otomatik olarak yeniden başlatılır.

## Yapılandırma dosyası (extended2.cfg) {#configuration-file-extended2cfg}

Gelişmiş yapılandırma için yapılandırma dosyasını doğrudan düzenleyin.

### Dosya konumu {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Yapılandırma dosyasını düzenleme {#editing-the-configuration-file}

`extended2.cfg` dosyası aygıt yazılımı tarafından otomatik oluşturulur.

İnce ayarlar ve sorun giderme araçları gibi bazı Aygıt Yazılımı Yapılandırması seçenekleri `extended2.cfg` dosyasına yazmak yerine `extended/klipper/` veya `extended/moonraker/` konumuna dosya kurar.

#### Fluidd veya Mainsail üzerinden {#via-fluiddmainsail}

1. Yazıcıda **Settings > Maintenance > Advanced Mode** yolunu izleyin ve bu modu etkinleştirin
2. Web tarayıcınızda Fluidd veya Mainsail'i açın (`http://<printer-ip>`)
3. **Yapılandırma** sekmesine gidin
4. `extended` dizinine gidin ve `extended2.cfg` dosyasını açın
5. Yapılandırma seçeneklerinizi ekleyin veya değiştirin (aşağıya bakın)
6. Dosyayı kaydedin
7. Yazıcıyı yeniden başlatın

#### SSH üzerinden {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Kaydettikten sonra yazıcıyı yeniden başlatın.

### Yapılandırma seçenekleri {#configuration-options}

#### [web] {#web}

**frontend** - Web arayüzü seçimi (yalnızca biri etkin olabilir)
- `fluidd` (varsayılan) - Fluidd web arayüzü
- `mainsail` - Mainsail web arayüzü

**firmware_config** - Aygıt Yazılımı Yapılandırması web arayüzünü etkinleştirir veya devre dışı bırakır
- `true` (varsayılan) - Gelişmiş Mod etkinken Aygıt Yazılımı Yapılandırması'na `/firmware-config/` adresinden erişilebilir
- `false` - Gelişmiş Mod etkin olsa bile Aygıt Yazılımı Yapılandırması devre dışı

**remote_screen** - `http://<printer-ip>/screen/` adresinde uzaktan ekran erişimini etkinleştirir
- `true` - Web tarayıcısında uzaktan ekran görüntülemeyi ve dokunmatik kontrolü etkinleştirir
- `false` (varsayılan) - Uzaktan ekran erişimi devre dışı

Not: Uzak ekran için ek Moonraker yapılandırması gerekir. Kurulumun tamamı için [uzaktan ekran erişimi](remote_screen.md) belgesine bakın.

**protect_active_print** - Etkin bir baskıyı durduracak Aygıt Yazılımı Yapılandırması değişikliklerini reddeder
- `true` (varsayılan) - [Etkin baskıları koru](#protect-active-prints) bölümüne bakın
- `false` - Bu değişikliklere izin verir

**config_restore** - Aygıt Yazılımı Yapılandırması'nda genişletilmiş yapılandırma yedeğini geri yükler
- `true` (varsayılan) - [Yedekleme ve geri yükleme](#backup-and-restore) bölümüne bakın
- `false` - Bölümü gizler ve geri yükleme dosyalarının yüklenmesini reddeder

**host_power_actions** - Fluidd ve Mainsail'in Ana Makine menüsünden yeniden başlatmaya ve kapatmaya izin verir
- `true` (varsayılan) - `/usr/bin/sudo` yardımcısının izin verilen `reboot`, `poweroff` ve `halt` komutlarını kabul etmesi için `/run/host-power-actions.enabled` dosyasını oluşturur
- `false` - Yardımcının sistemi kapatma ve yeniden başlatma komutlarını reddetmesi için izin dosyasını kaldırır

**protect_cameras** - `/webcam/` ile `/webcam4/` arasındaki yollar için Moonraker oturumunu zorunlu kılar
- `true` - Etkin nginx sitesinde kamera yollarında `auth_request /webcam_auth_check;` uygular (yalnızca Fluidd, `:8554` ve `:8555` üzerindeki RTSP nginx üzerinden geçmez)
- `false` (varsayılan) - Kamera HTTP uç noktalarına oturum açmadan erişilebilir

#### [camera] {#camera}

**internal** - Dahili kamera hizmeti seçimi (yalnızca biri etkin olabilir)
- `paxx12` (varsayılan) - WebRTC ve hızlandırılmış çekim sunan donanım hızlandırmalı v4l2-mpp kamera hizmeti
- `snapmaker` - Snapmaker'ın kendi kamera hizmeti
- `none` - Dahili kamerayı devre dışı bırakır

**internal_resolution** - Dahili kamera kare hızı (yalnızca `v4l2-mpp` hizmeti, yapay zekâ algılaması için çözünürlük 1080p'de sabit)
- `1080p30`, `1080p25` (varsayılan), `1080p15`, `1080p5`

**usb** - USB kamera hizmeti seçimi
- `paxx12` - `http://<printer-ip>/webcam2/` adresinde donanım hızlandırmalı `v4l2-mpp` hizmetiyle USB kamerayı etkinleştirir
- `none` (varsayılan) - USB kamera devre dışı

**usb_resolution** - USB kamera çözünürlüğü ve kare hızı (yalnızca `v4l2-mpp` hizmeti)
- `1080p30`, `1080p25` (varsayılan), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - RTSP yayın desteğini etkinleştirir (yalnızca `v4l2-mpp` hizmeti)
- `true` - `rtsp://<printer-ip>:8554/stream` (dahili) ve `rtsp://<printer-ip>:8555/stream` (USB) adreslerinde RTSP yayınını etkinleştirir
- `false` (varsayılan) - RTSP yayını devre dışı

**logs** - Kamera hizmeti günlüklerinin yazılacağı konum
- `syslog` - `/var/log/messages` konumuna günlük yazmayı etkinleştirir

#### [components] {#components}

**rfid** - Filament etiketi algılama sistemi
- `snapmaker` (varsayılan) - Snapmaker'ın yerleşik RFID okuyucusu
- `external` - Yerleşik okuyucuları devre dışı bırakır (harici okuyucular için)
- `openrfid` - Genişletilmiş makara ve etiket desteğiyle alternatif algılama
- `openrfid-generic` - openrfid ile aynıdır, tüm makara üreticilerini Generic olarak gösterir

Kurulum adımları için [alternatif filament algılama](design/rfid.md#enabling-openrfid) belgesine bakın.

**rfid_tag_writer** - OpenSpool NTAG215/216 etiketi yazma komutlarını etkinleştirir (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Klipper'da `filament_tag_writer` yükler
- `false` (varsayılan) - Etiket yazıcısı devre dışı kalır

**rfid_clear_stale** - Yükleme veya Klipper açılışı sırasında etiket yanıt vermezse saklanan makara bilgisini temizler
- `true` - Yükleme veya açılışta `FM175XX_CARD_ACTIVATE_ERR` gelirse bilgiyi temizler (elle yapılan düzenlemeler korunur)
- `false` (varsayılan) - Önceden saklanan makara bilgisini korur

**skip_current_mcu_flash** - `upgrade_all` sırasında hedef aygıt yazılımı sürümünü zaten çalıştıran MCU'lara yazmayı atlar
- `true` - `get_mcu_version` ile `MCU_DESC` eşleştiğinde ana MCU'ya ve baskı kafalarının MCU'larına yazmayı atlar (bkz. [aygıt yazılımı güncelleme kanalları](firmware_upgrade.md))
- `false` (varsayılan) - Orijinal aygıt yazılımı gibi tüm MCU'lara yazar

**gui_language** - Orijinal dokunmatik ekran arayüzünün dili
- `stock` (varsayılan) - Orijinal aygıt yazılımının dilleri
- `pl-PL`, `it-IT`, `pt-PT` - İngilizce yerine gösterilen yerleşik çeviri. [Dokunmatik ekran çevirileri](touchscreen_translations.md) belgesine bakın

Ayrıca [dokunmatik ekran için özel bir dil yükleyebilirsiniz](touchscreen_translations.md#uploading-a-language). Dokunmatik ekranın dili tarayıcı tercihinden bağımsızdır.

#### [backup_toolhead] {#backup_toolhead}

**mode** - Makara takıldığında veya bittiğinde [yedek baskı kafası](backup_toolhead.md)
- `none` - Orijinal davranış (varsayılan)
- `auto` - Filamenti eşleşen bir baskı kafasına geçer
- `screen` - Ayrıca dokunmatik ekranda yedek seçmenizi sağlar

#### [rfid_power] {#rfid_power}

**slot34** - 3 ve 4 numaralı yuvaların RFID okuyucu gücü
- `stock` (varsayılan) - Orijinal yapılandırmadaki güç (bazı kartlarda 3 numaralı yuva için `medium`, diğerlerinde tam güç)
- `reduced` - 3 ve 4 numaralı yuvalarda orijinal gücün yaklaşık %25'i

[RFID okuyucu gücü](design/rfid.md#rfid-reader-power) bölümüne bakın.

#### [remote_access] {#remote_access}

**ssh** - dropbear üzerinden uzaktan SSH erişimini etkinleştirir
- `true` - SSH erişimini etkinleştirir (parola ve açık anahtarla oturum açma)
- `pubkey_only` - SSH erişimini yalnızca açık anahtarla etkinleştirir (parolayla oturum açma devre dışı)
- `false` (varsayılan) - SSH devre dışı

Yetkili anahtarlar ve ana makine anahtarları hakkında ayrıntılar için [SSH erişimi](ssh_access.md) belgesine bakın.

**vpn** - Uzaktan erişim için VPN sağlayıcısı (yalnızca biri etkin olabilir)
- `none` (varsayılan) - VPN devre dışı
- `tailscale` - [Tailscale](https://tailscale.com) üzerinden Tailnet ağınıza bağlanın

**vpn_login_server** - İsteğe bağlı özel Tailscale kontrol sunucusu URL'si (örneğin Headscale). `tailscale up` komutuna `--login-server` olarak aktarılır

Kurulum adımları için [VPN ile uzaktan erişim](vpn.md) belgesine bakın.

**cloud**
- `none` (varsayılan) - Etkin bulut sağlayıcısı yok.
- `octoeverywhere` - [OctoEverywhere.com](https://octoeverywhere.com) ile uzaktan erişim (Web Kimlik Doğrulaması etkinken Moonraker API anahtarını `moonraker.sock` üzerinden okur)

Kurulum adımları için [3B baskı bulut hizmetleri](cloud.md) belgesine bakın.

#### [network] {#network}

**wlan_powersave_disable** - Wi-Fi güç tasarrufunu kapatır
- `true` (varsayılan) - Wi-Fi güç tasarrufunu kapatır
- `false` - Orijinal Wi-Fi güç tasarrufu davranışını korur

**hostname_mode** - DHCP ve sistem ana makine adı modu (bkz. [yazıcı ana makine adı](hostname.md))
- `stock` (varsayılan) - Orijinal `U1` ana makine adını korur ve ad değişikliği izleyicisini çalıştırmaz
- `auto` - Ana makine adını yazıcı adıyla eşitler
- `custom` - `[network] hostname` kullanır

**hostname** - `hostname_mode` değeri `custom` olduğunda kullanılan özel RFC 1123 ana makine adı (1–63 karakter)

**mdns_hostname_alias** - Seri numarasına dayalı mDNS kaydının yanında `<mdns_hostname>.local` adını `_http._tcp` mDNS hizmeti olarak da duyurur
- `true` (varsayılan) - Takma ad geçerliyse ve seri numarasına dayalı addan farklıysa duyurur
- `false` - Yalnızca orijinal seri numarası kaydını duyurur

#### [runtime] {#runtime}

**service_supervisor** - ForgeU1 hizmetlerini çöktüklerinde yeniden başlatır
- `true` (varsayılan) - Aygıt Yazılımı Yapılandırması'nı ve diğer desteklenen hizmetleri `fake-service` denetiminde çalıştırır
- `false` - Hizmetleri doğrudan başlatır

#### [monitoring] {#monitoring}

**klipper_exporter** - Klipper için Prometheus ölçümleri dışa aktarıcısını etkinleştirir
- `:9101` - `http://<printer-ip>:9101/metrics` adresinde ölçümleri etkinleştirir
- Özel biçim: `[host]:port` (ör. `127.0.0.1:9101`, `:8080`)
- Ayarlanmamış (varsayılan) - Klipper dışa aktarıcısı devre dışı

Grafana, Home Assistant veya DataDog entegrasyonu için [izleme](monitoring.md) belgesine bakın.

#### [spoolman] {#spoolman}

Aygıt Yazılımı Yapılandırması'nda **Ayarlar → Entegrasyonlar** altında yönetilir. İsteğe bağlı anahtarlar arasında `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` ve `fluidd_assign` bulunur. Ayrıntılar için [Spoolman entegrasyonu](spoolman.md) belgesine bakın.

### Örnek yapılandırma {#example-configuration}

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

### Özelleştirilmiş ayarları bulma {#identifying-customized-settings}

Bir yapılandırma dosyasını değiştirdiğinizde sistem, dosyanın yanına özgün varsayılan değerleri içeren bir `.default` dosyası oluşturur. Örneğin `extended2.cfg` dosyasını özelleştirirseniz aynı dizinde `extended2.cfg.default` dosyasını bulursunuz.

Böylece şunları yapabilirsiniz:
- Hangi dosyaları özelleştirdiğinizi görün
- Değişikliklerinizi varsayılan değerlerle karşılaştırın
- Gerekirse varsayılan değerleri geri yükleyin

`.default` dosyaları her açılışta geçerli aygıt yazılımı varsayılanlarını yansıtacak şekilde güncellenir.

## Önemli notlar {#important-notes}

- `extended2.cfg` dosyasını değiştirdikten sonra değişikliklerin yürürlüğe girmesi için yazıcıyı yeniden başlatın
- Dosya, `[camera]` ve `[web]` gibi bölümler içeren INI biçimini kullanır
- `#` ile başlayan satırlar yorumdur ve yok sayılır
- `extended2.cfg` dosyasında ayrıştırılamayan bir satır varsa düzeltilene kadar hizmetler varsayılan ayarlarını kullanır
- Dahili kamera için aynı anda yalnızca bir kamera hizmeti etkin olabilir
- Aynı anda yalnızca bir web arayüzü etkin olabilir
- Birçok Aygıt Yazılımı Yapılandırması ayarı `extended2.cfg` dosyasını günceller, bazı seçenekler ayrıca
  `extended/klipper/` veya `extended/moonraker/` konumundaki dosyaları yönetir

## Kurtarma ve sıfırlama {#recovery--reset}

### Varsayılan yapılandırmaya dönme {#reset-to-default-configuration}

Varsayılan genişletilmiş yapılandırmayı geri yüklemek için Fluidd veya Mainsail'in Yapılandırma sekmesinde `extended` klasörünü kaldırın veya yeniden adlandırın. Ardından yazıcıyı yeniden başlatın.

### Parola kurtarma {#password-recovery}

Oturum açmayı veya parolayı zorunlu kılma ayarı (yalnızca Fluidd) etkinken Moonraker yönetici parolanızı unutursanız:

1. USB bellekte `extended-recover.txt` adlı boş bir dosya oluşturun
2. USB belleği yazıcıya takın
3. Yazıcıyı yeniden başlatın
4. Kimlik doğrulaması ayarları dahil genişletilmiş yapılandırma yedeklenir ve sıfırlanır
5. USB belleği çıkarın
6. Yeni bir yönetici parolası oluşturmak için Aygıt Yazılımı Yapılandırması'nda oturum açmayı veya parolayı zorunlu kılma ayarını (yalnızca Fluidd) yeniden etkinleştirin

**Önemli:** `extended-recover.txt` yöntemi genişletilmiş yapılandırmanın TAMAMINI sıfırlar. Kamera, VPN ve diğer ayarlar da varsayılanlara döner.

### Yapılandırma sorunlarından kurtarma {#recovery-from-configuration-issues}

Geçersiz bir yapılandırma Moonraker'ı bozarsa (yazıcı Wi-Fi ağına bağlanamazsa):

1. USB bellekte `extended-recover.txt` adlı boş bir dosya oluşturun
2. USB belleği yazıcıya takın
3. Yazıcıyı yeniden başlatın
4. Genişletilmiş yapılandırma `extended.backup.N` konumuna yedeklenir ve varsayılanlara döndürülür
5. USB belleği çıkarın (kurtarma dosyası otomatik olarak silinir)

Windows'ta "Bilinen dosya türleri için uzantıları gizle" seçeneği açıksa dosya `extended-recover.txt.txt` olarak kaydedilebilir. Her iki ad da tanınır.

Yazıcı `extended-recover.txt` ve `full-recover.txt` dosyalarını silebilmelidir. USB bellek yazma korumalıysa her açılışta tekrarlanmasını önlemek için kurtarma atlanır.

**Önemli:** Hem `extended-recover.txt` hem `full-recover.txt`, `[remote_access]` `ssh` ayarını `false` değerine döndürür. İlk kurulum tamamlanamazsa USB belleğe `enable-ssh.txt` dosyasını da koymanız gerekir, aksi takdirde SSH erişimi kapalı kalır (bkz. [USB üzerinden SSH'yi yeniden etkinleştirme](#re-enabling-ssh-via-usb)).

### Tam kurtarma {#full-recovery}

Yukarıdaki genişletilmiş yapılandırma sıfırlaması yeterli olmazsa tam kurtarmayı kullanın. Örneğin kalıcı bir değişiklik veya `/oem/.debug` işareti arızalı durumu yeniden başlatmalarda koruyabilir. Tam kurtarma, genişletilmiş yapılandırmayı sıfırlamanın yanı sıra `/oem/.printer_data` ve `/oem/.debug` öğelerini kaldırır ve yazıcıyı yeniden başlatır. Sonraki açılışta üst katman (`S01aoverlayfs`) ve yazıcı verileri (`S48setup-lava-env`) varsayılanlardan yeniden oluşturulur.

1. USB bellekte `full-recover.txt` adlı boş bir dosya oluşturun
   (`full-recover.txt.txt` adı da tanınır)
2. USB belleği yazıcıya takın
3. Yazıcıyı yeniden başlatın
4. Yazıcı kurtarma dosyasını siler, kalıcılık ve hata ayıklama işaretlerini temizler,
   genişletilmiş yapılandırmayı sıfırlanmak üzere işaretler ve yeniden başlatılır
5. USB belleği çıkarın

**Önemli:** Tam kurtarma, `[remote_access]` `ssh` ayarının `false` değerine döndürülmesi dahil genişletilmiş yapılandırmanın TAMAMINI sıfırlar, kalıcı değişiklikleri ve yazıcı verilerini temizler. Yalnızca normal `extended-recover.txt` sıfırlaması sorunu çözmezse kullanın.

### USB üzerinden SSH'yi yeniden etkinleştirme {#re-enabling-ssh-via-usb}

Hem `extended-recover.txt` hem `full-recover.txt`, `extended2.cfg` içindeki `[remote_access]` `ssh` ayarını `false` değerine döndürür. İlk kurulum tamamlanamazsa SSH erişimi kapalı kalır. Dokunmatik ekran veya web arayüzü olmadan açılışta SSH'yi etkinleştirmek için:

1. FAT32 biçimli bir USB bellekte `enable-ssh.txt` adlı boş bir dosya oluşturun
   (Windows'ta dosya uzantıları gizliyse `enable-ssh.txt.txt` adı da tanınır)
2. USB belleği yazıcıya takın
3. Yazıcıyı yeniden başlatın
4. Açılış sırasında `S49extended-config`, `[remote_access]` `ssh` ayarına `true` değerini yazar. Bunun için
   `extended2.cfg` dosyasını kullanır, sonucu ve geçerli IPv4 adreslerini `/mnt/udisk/enable-ssh-log.txt` dosyasına yazar. Tetikleyici dosyayı yalnızca güncelleme başarılıysa ve `[remote_access]` `ssh` ayarı `true` olarak okunuyorsa siler. Aksi takdirde `enable-ssh.txt` USB bellekte kalır, günlük hatayı kaydeder ve `extended-recover.txt` önerir.
5. Yazıcı arka planda Dropbear yanıtını ve IPv4 adresi atanmasını en fazla 90 saniye bekler. Günlükte `dropbear` hizmetin yanıt verip vermediğini, `ssh_enable` ise ayarın uygulanıp uygulanmadığını gösterir. USB belleği çıkarmadan önce tam 2 dakika bekleyin.

Yapılandırmayı sıfırlamak ve kurtarma sonrasında SSH'yi etkin tutmak için `enable-ssh.txt` dosyasını aynı USB bellekte `extended-recover.txt` (veya `full-recover.txt`) dosyasının yanına koyabilirsiniz.

### SSH üzerinden kurulan özel uzantılar {#custom-extensions-installed-via-ssh}

Yukarıdaki yöntemler yalnızca desteklenen genişletilmiş yapılandırma üzerinden yapılan değişiklikleri sıfırlar. SSH üzerinden üçüncü taraf uzantıları veya değişiklikleri kurmak (ör. [helixscreen](https://github.com/prestonbrown/helixscreen)) bu mekanizmanın dışına dosya yazar. Bu nedenle `extended-recover.txt` veya `full-recover.txt` işleminin bu değişiklikleri geri alacağı garanti edilmez. Böyle değişiklikler sistemi bozabilir ve bazı durumlarda kurtarmayı çok zorlaştırabilir.

SSH üzerinden özel uzantıları yalnızca riskleri anlıyor ve yazıcıyı nasıl geri yükleyeceğinizi biliyorsanız kurun. Bir sorun çıkarsa şu sırayla kurtarmayı deneyin:

1. `extended-recover.txt` — yalnızca genişletilmiş yapılandırmayı sıfırlar
2. `full-recover.txt` — kalıcı değişiklikleri, yazıcı verilerini ve hata ayıklama
   işaretini de temizler, ardından yeniden başlatır
3. Orijinal aygıt yazılımını veya ForgeU1'i yeniden yükleyin (bkz. [kurulum kılavuzu](install.md)),
   iki kurtarma yöntemi de sorunu çözmediyse.

## İlgili belgeler {#related-documentation}

- [Kamera desteği](camera_support.md) - Kamera özellikleri ve WebRTC yayını
- [Klipper ve Moonraker için özel yapılandırma ekleri](klipper_includes.md) - Özel yapılandırma dosyaları ekleyin
- [Klipper baskı kancaları](klipper_hooks.md) - Kanca makrolarıyla baskı yaşam döngüsü olaylarına yanıt verin
- [Veri kalıcılığı](data_persistence.md) - Kalıcı depolamanın nasıl çalıştığını öğrenin
- [VPN ile uzaktan erişim](vpn.md) - Tailscale üzerinden güvenli uzaktan erişim
- [Panda Breath kabin ısıtıcısı](panda_breath.md) - Klipper ile BIQU Panda Breath entegrasyonu
