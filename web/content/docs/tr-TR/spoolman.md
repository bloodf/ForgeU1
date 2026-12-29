---
title: "Spoolman entegrasyonu"
---

# Spoolman entegrasyonu {#spoolman-integration}

[Spoolman](https://github.com/Donkie/Spoolman) üzerinden filament bilgilerinin otomatik eşitlenmesi ve makara takibi.

> İlk kez kuruyorsanız
> [NFC Etiketleri ve Spoolman Kurulum Kılavuzu'na](nfc_spoolman_setup.md) bakın.

## Özellikler {#what-it-provides}

- Spoolman makarasını kimliği veya RFID kart UID'si ile bulur
  ve verilerini (üretici, malzeme, varyant ve renk) ekstrüder kanalına uygular.
- RFID kart UID'lerini makaralarla otomatik eşleştirir.
  Böylece kayıtlı bir kart tarandığında ek işlem gerekmeden filament yüklenir.
- Bir karttan yüklediği makarayı, aynı kanalı daha sonra okuduğunda etiket bulamazsa temizler.
  Böylece çıkarılan makara ekranda ve etkin makara olarak kalmaz. Kanalda kart yokken `SET_SPOOL_ID` ile atanan makara korunur. Etiketi yanıt veren ancak okunamayan makara da korunur. Bu davranışı **Etiket Yoksa Makarayı Temizle** ayarı belirler (`extended2.cfg` dosyasındaki `[spoolman]` bölümünde `clear_missing_card`, varsayılan olarak etkin).
- Etkin makarayı Moonraker'da izler.
  Böylece Spoolman baskı sırasında kalan filament ağırlığını günceller.
- Moonraker iş geçmişine her makara kimliği için tüketimi milimetre cinsinden kaydeder (`auxiliary_data` içindeki `spool_usage`). Makara atanmamış kanalları atlar. Bu kayıt Spoolman’da filament miktarını ikinci kez düşürmez.

## Ekran Görüntüleri {#screenshots}

**Filament Yöneticisi** (`/filament/`), her kanal için resmi etiket verisini, kullanıcının ayarladığı filamenti, etkin Spoolman makarasını ve ham RFID etiketini karşılaştırıp eşleştirir:

![Filament Yöneticisi](screenshots/filament-manager.png)

## Etkinleştirme {#enabling}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzündeki **Ayarlar > Entegrasyonlar > Spoolman Entegrasyonu** bölümünden etkinleştirin. Spoolman URL'sini şema ve bağlantı noktasıyla birlikte girin (örneğin `http://192.168.1.100:7912`). Kapatmak için aynı anahtarı **Devre dışı** yapın.

## Makara Oluşturma {#creating-a-spool}

**Spoolman** penceresindeki **Oluştur** sekmesi, algılanan etiket için yeni makara oluşturup atar. UID bildiren etikete sahip ve makara atanmamış kanallarda kullanılabilir. Zaten makara atanmış kanalda atama işlemini kullanın. Etiket üretici, malzeme, renk veya başka bilgiler içeriyorsa form bu bilgilerle doldurulur. Boş veya üçüncü taraf etiketlerde form renk paletinin varsayılanlarıyla açılır. Bilgileri elle girince etiket UID'siyle yeni makaraya bağlanır. Filament adı ve yoğunluğu, elle değiştirilene kadar seçilen malzemeyi, alt türü ve rengi izler. Form **Kullanıcı** sekmesiyle aynı paletleri kullanır. Çap, yoğunluk ve sıcaklıklar **Gelişmiş** bölümündedir.

![Algılanan etiketin verileriyle açılan Oluştur sekmesi](screenshots/filament-manager-spoolman-create-spool.png)

Gönderim sırasında UID'nin hangi makaraya ait olduğu yeniden denetlenir. Etiketin zaten bir makaraya ait olduğu anlaşılırsa yeni bir kopya oluşturulmadan mevcut makara atanır. [Yerleşik etiketler](#card-uid-storage) kullanılıyorsa etiket yeni makaraya oluşturulduğu anda bağlanır. Diğer durumda `card_uids` içinde saklanır.

## Makara Atama {#assigning-a-spool}

Karttaki **Spoolman** düğmesinin açtığı **Ata** sekmesi, her makaranın kayıtlı kart UID'lerini listeler. Önce o ekstrüdere atanmış makara gelir. Ardından algılanan etiketle aynı üretici, malzeme, varyant ve renge sahip filamentleri taşıyan makaralar **Önerilen makaralar** altında görünür. Bir makaranın ikinci etiketini kaydetmek veya boş bir etiketi mevcut makaraya bağlamak için bu sekmeyi kullanın. İmleci kartın Spoolman rozetinin üzerine getirince makaranın kayıtlı UID'leri görünür.

![Önerilen makaranın ilk sırada gösterildiği Ata sekmesi](screenshots/filament-manager-spoolman-suggested-spools.png)

## Kart UID'lerinin Saklanması {#card-uid-storage}

SpoolLink, hangi RFID kartının hangi makaraya ait olduğunu iki kayıt yönteminden biriyle saklar. Yöntemi Aygıt Yazılımı Yapılandırması'ndaki **Spoolman Etiket Depolama** ayarından seçin. Ayar, Spoolman Entegrasyonu etkinleştirilince görünür. Yerleşik etiketler deneyseldir.

- **Kart UID'leri** (varsayılan) - Makaranın `card_uids` ek alanı.
  Tüm Spoolman sürümleriyle ve [aşağıda](#apps) listelenen tüm uygulamalarla çalışır.
- **Spoolman yerleşik etiketleri** - Spoolman'ın NFC ve RFID etiketleri.
  Makaranın **Etiketler** bölümünde görünür. Spoolman v0.27.0 veya daha yenisi ve yerleşik etiketleri destekleyen bir uygulama gerekir. [Desteklemeyen uygulamalar](#not-supported-apps) artık makaraları bulamaz.

Depolama yöntemi değiştirildiğinde mevcut bağlantılar yeni depoya taşınır ve eski depodan silinir. Moonraker bu sırada durdurulur. Birden fazla makaraya bağlanan veya taşınamayan kart yerinde bırakılır ve raporlanır. Spoolman'da sorunu giderin, ardından Aygıt Yazılımı Yapılandırması'nın Sorun Giderme bölümünde **Spoolman Etiket Geçişini Yeniden Dene** işlemini çalıştırın. Yerleşik etiketlere geçişte başka makaraya zaten etiket olarak bağlı bir kartın `card_uids` kaydı silinir, çünkü etiket bağlantısı daha yenidir. Filament Yöneticisi de aynı depoyu kullanır.

Ayar `extended2.cfg` içindeki `[spoolman]` bölümünde `tag_store` (`card_uids` veya `native`) olarak saklanır. Elle düzenlerseniz depo değişir ancak bağlantılar taşınmaz.

## Kart Önbelleği {#card-cache}

SpoolLink, taranan her kart için en son bulunan makarayı `/oem/printer_data/config/extended/spoollink/<UID>.json` içinde saklar. Önbellek yalnızca kart taraması sırasında Spoolman'a ulaşılamıyorsa kullanılır.

Artık kullanılmayan kartların birikmemesi için kayıtların süresi dolar. 14 gün boyunca yeniden yazılmayan kayıt silinir.

**Kayıt yaşı Spoolman'ın saatiyle ölçülür.** Yazıcı saati yanlış veya eşitlenmemiş olabilir (NTP'ye erişilememesi veya pil destekli saat bulunmaması). Bu da kayıtların erken silinmesine veya hiç silinmemesine yol açabilir. Spoolman her yanıtta `Date` başlığıyla kendi saatini gönderir. SpoolLink bu saati kullanır:

- Başarılı her tarama kartın kaydının üzerine yazar
  ve dosyanın değiştirilme zamanını (`mtime`) Spoolman yanıtındaki saate ayarlar. Saat ayarlanamasa bile kayıt yazılır
- Spoolman'ın UTC takviminde yeni günün ilk yanıtı temizliği başlatır.
  14 günden eski kayıtlar silinir. Klippy hazır olduğunda, ilk temizliğin taramaya bağlı kalmaması için SpoolLink saati Spoolman'dan ister (`GET /api/v1/info`). Sonraki günlerde gece yarısını geçtikten sonra Spoolman'a ulaşan ilk tarama bir sonraki temizliği başlatır. Böylece günlerce açık kalan yazıcıda da eski kayıtlar silinir
- Temizlik, Spoolman'ı veya bir taramayı beklemez.
  Önbellek kaydı yazılırken çalışmaz. Spoolman'a ulaşılamazsa hiçbir kayıt silinmez. Klippy hazır olduğunda Spoolman çalışmıyorsa ilk temizlik, Spoolman'a ulaşan ilk taramayla başlar
- Güncelleme sonrası ilk temizlikte yalnızca mevcut kayıtların `mtime` değeri Spoolman'ın saatine ayarlanır.
  Böylece 14 günlük süre o anda başlar. Önbellek dizinindeki `.spoolman-time` işaret dosyası bu işlemin yapıldığını kaydeder. `mtime` değeri ayarlanamayan kayıt uyarıyla atlanır ve diğer kayıtların işlenmesi sürer
- Yanıtlar kullanılabilir bir `Date` başlığı içermiyorsa (örneğin aradaki vekil sunucu başlığı kaldırıyorsa)
  hiçbir kaydın süresi dolmaz ve önbellek olduğu gibi kalır

**Spoolman Kart Önbelleğini Temizle** ayarı etkinken (varsayılan), SpoolLink Klipper her hazır olduğunda önbelleği Spoolman ile karşılaştırır. Makarası değişmiş kayıtlar yeniden yazılır. Artık hiçbir etkin makaraya bağlı olmayan kartların kayıtları silinir. Örneğin makara arşivlendiğinde veya etiket taşındığında kayıt silinir ve Spoolman'a ulaşılamadığında kart eski makaraya çözümlenmez. Birden çok makaraya bağlı kart olduğu gibi kalır. Spoolman okunamazsa veya en az 1000 makara döndürürse hiçbir kayıt değiştirilmez. Ayar `extended2.cfg` dosyasının `[spoolman]` bölümünde `cache_reconcile` anahtarıdır.

14 gün boyunca taranmamış kart artık önbellekte bulunmaz. Sonraki taramada Spoolman'a ulaşılamazsa kart çevrimdışı çözümlenemez.

## Filament Verileri {#filament-data}

SpoolLink, Spoolman'daki filamentin üreticisini, malzemesini, varyantını ve renklerini ekstrüder kanalına uygular.

### Varyant {#variant}

Filamentin `variant` ek alanı alt türü belirler. Alan boşsa Snapmaker filamentlerinde alt tür `Basic` olur, diğer üreticilerde boş kalır. Snapmaker filamentinin alt türünü de boş bırakmak için `-` veya `none` girin.

**Etiket Alt Türünü Koru** ayarı etkinken (varsayılan), `variant` boşsa ve taranan etikette alt tür varsa etiketteki değer kullanılır. `variant`, `-` ve `none` yine önceliklidir. Ayar `extended2.cfg` dosyasının `[spoolman]` bölümünde `keep_tag_subtype` anahtarıdır.

### Renkler {#colors}

Yazıcı en fazla 5 renk saklar. Spoolman filamentindeki diğer renkler atlanır.

**Spoolman Saydamlığı ve Renk Geçişleri** ayarı etkinken (varsayılan) iki değer daha uygulanır:

- **Saydamlık.** Spoolman rengi `RRGGBB` veya `RRGGBBAA` biçiminde saklar. Alfa değeri son iki basamaktır.
  `ALPHA` olarak uygulanır. 6 basamaklı renk opaktır (`0xFF`). Yazıcı filament başına bir alfa değeri tutar. Çok renkli filamentte ilk rengin alfa değeri kullanılır.
- **Çok renkli filamentte renk yönü.** Spoolman'daki `multi_color_direction` şu değeri belirler:
  `MULTI_MODE`: `coaxial` için `1` (renk geçişi), `longitudinal` için veya değer belirtilmediyse `0` (bölümlü).

Ayar devre dışıyken `ALPHA` değeri `0xFF`, `MULTI_MODE` değeri `0` olur. Ayar `extended2.cfg` dosyasının `[spoolman]` bölümünde `extended_colors` anahtarıdır.

## Yinelenen Etiket Koruması {#duplicate-tag-guard}

RFID okuyucu yan yuvadaki makaranın etiketini algılayabilir. **Spoolman Yinelenen Etiket Koruması** etkinken (varsayılan), SpoolLink başka bir baskı kafasındaki etiketi yok sayar ve uyarı kaydeder. Böylece ilk baskı kafasının makarası ikinci kez atanmaz. Makarayı taşıdıktan sonra önceki baskı kafasının ataması temizlenince etiket çözümlenir. Elle makara atama hiçbir zaman engellenmez.

Koruma, SpoolLink'in atadığı verileri kapsar. Klipper'ın doğrudan etiketten uyguladığı filament verileri bu denetimden geçmez.

Aynı etiketi kullanarak bir makarayı birden çok baskı kafasına atamak için korumayı kapatın. Ayar `extended2.cfg` dosyasının `[spoolman]` bölümünde `duplicate_uid_guard` anahtarıdır.

## Fluidd'de Makara Seçme {#selecting-a-spool-in-fluidd}

Fluidd veya Mainsail'in Spoolman panelinde makara seçmek, Moonraker'ın etkin makarasını ayarlar. SpoolLink, varsayılan olarak etkin makarayı etkin baskı kafasının makarasına döndürür.

**Fluidd'de Seçilen Makarayı Ata** ayarı etkinken (varsayılan olarak kapalı), seçilen makara `SET_SPOOL_ID` ile olduğu gibi etkin baskı kafasına atanır. Filament verileri uygulanır ve baskı kafasındaki etiket makaraya bağlanır.

- Bir baskı kafasına zaten takılı makara başka bir baskı kafasına atanmaz
- Etkin makarayı temizlemek, baskı kafasının atamasını temizlemez.
  Bunun için `SET_SPOOL_ID SPOOL_ID=0` veya Filament Yöneticisi'ni kullanın
- Makara atanamazsa etkin makara tekrar baskı kafasının makarası olur.
  Hata `moonraker.log` içinde bulunur

Ayar `extended2.cfg` dosyasının `[spoolman]` bölümünde `fluidd_assign` anahtarıdır.

## Konumu Eşitleme {#location-mirroring}

**Spoolman Konumunu Eşitle** seçeneği etkinken (**Ayarlar > Entegrasyonlar** altında, varsayılan olarak kapalı), SpoolLink makaranın Spoolman konumunu takıldığı baskı kafasına göre günceller:

- `T<n>` ekstrüderine makara yüklemek,
  Spoolman konumunu `<printer> T<n>` yapar. Elle girilen konumlar dahil önceki konumun üzerine yazılır. OrcaSlicer kapalıyken etiket doğrudan yazıcıda taransa bile Spoolman ve Spoolman uygulamalarındaki konum sütunu makaranın fiziksel yerini gösterir.
- Makara boşaltılırken konum yalnızca hâlâ o baskı kafasını gösteriyorsa temizlenir
  (`<printer> T<n>`). Elle ayarlanan konumlar (örneğin «Çekmece», raf veya başka bir yazıcının yuvası) makara boşaltıldığında korunur.
- Hangi makaranın hangi baskı kafasına takılı olduğunu öğrenmek için `print_task_config.filament_spool_id` esas alınır.
  Bu özellik yalnızca Spoolman'ın konum sütununu yazar. Spoolman'a yazma hataları kaydedilir. Hata, eşleştirmeyi kesintiye uğratmaz.
- Spoolman bağlantısı geri geldiğinde takılı makaraların konumları yeniden yazılır.
  Arada çıkarılan makaranın eski konumu korunur.

Yazıcı adı varsayılan olarak yazıcının ana makine adıdır. Ayarı etkinleştirirken başka bir ad girin veya ana makine adına dönmek için alanı boş bırakın. Ad `extended2.cfg` dosyasının `[spoolman]` bölümünde `printer_name` olarak saklanır. İşlem yazıcının Moonraker hizmetinde yürüdüğü için RFID taramalarını, `SET_SPOOL_ID` ve OrcaSlicer üzerinden yapılan eşleştirmeleri kapsar. OrcaSlicer için u1control eklentisi aynı isteğe bağlı özelliği sunar ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)) ancak yalnızca OrcaSlicer açıkken çalışır.

## Uygulamalar {#apps}

ForgeU1 ve Spoolman ile çalışan OrcaSlicer eklentileri ve yardımcı donanımlar (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`) için [Yardımcı Eklentiler ve Araçlar](plugins.md) sayfasına bakın.

Bu topluluk uygulamaları SpoolLink'i destekler. Filament yüklenirken etiket taranınca makara otomatik olarak bulunur. Spoolman yerleşik etiketlerini desteklemeyen uygulamalar [desteklenmeyen uygulamalar](#not-supported-apps) bölümünde listelenir.

| Uygulama | Geliştirici | Platform | Okuyabildiği etiketler | SpoolLink desteği | Eski makaralar | Spoolman etiketleri | Kaynak | Geliştiriciyi destekleyin |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([sürümler](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) veya kaynaktan derleme) | OpenSpool, UID ile herhangi bir etiket (NTAG, Mifare Classic) | Referans uygulama. Etiketleri UID ile makaralara bağlar, OpenSpool etiketlerinden formu doldurur | ✅ (notlara bakın) | ✅ (notlara bakın) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ([sürümlerdeki](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA'yı AltStore veya benzeri bir araçla yükleyin. Kaynaktan derleme, NFC yetkisi için ücretli Apple Developer hesabı gerektirir) | OpenSpool, UID ile herhangi bir etiket (iOS'ta yalnızca NTAG, Mifare Classic yok) | Referans uygulama. Etiketleri UID ile makaralara bağlar, OpenSpool etiketlerinden formu doldurur | ✅ (notlara bakın) | ✅ (notlara bakın) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool, Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo ve Creality (üreticinin etiketini çözüp formu doldurur. Bambu Lab ve Creality marka başına bir anahtar gerektirir), eşleştirme için UID ile herhangi bir etiket | Etiketleri makaralara bağlar. Makara oluşturup eşleştirebilir, birden çok etiketi bağlayabilir ve üretici etiketlerini eşleştirebilir | ✅ (notlara bakın) | ✅ (notlara bakın) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![ABD](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![AB](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Küresel](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker davet kodu: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([TestFlight beta](https://testflight.apple.com/join/Y4BmejQk) veya kaynaktan derleme) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE, UID ile diğer etiketler (Mifare Classic dahil) | Etiket UID'lerini makaralara bağlar. Mifare Classic ve içeriğini okuyamadığı diğer etiketleri yalnızca UID ile bağlayabilir | – | ✅ (notlara bakın) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, notlara bakın) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([sürümler](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool, Bambu Lab (kullanıcının verdiği anahtarla), eski Spool Studio etiketleri (dönüştürmek için), UID ile herhangi bir etiket | Etiketleri NFC kart UID'siyle makaralara bağlar. Paxx12 uyumlu OpenSpool etiketleri yazar ve yazıcının bildirdiği baskı kafası durumunu gösterir | ✅ (notlara bakın) | ✅ (notlara bakın) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Okurken ve yazarken etiketleri UID ile makaralara bağlar. Bağlantıları `card_uids` içinde ve Spoolman 0.27.0 veya sonrasında yerleşik etiket olarak kaydeder. Paxx12 uyumlu OpenSpool etiketleri yazar. Makara başına birden çok etiket ekler. Bir etiket başka makarada yeniden kullanılırsa UID'sini taşır | ✅ (notlara bakın) | Geliştiriciye göre ✅ (notlara bakın) | Kapalı kaynak | — |

### Desteklenmeyen Uygulamalar {#not-supported-apps}

Bu uygulamalar Spoolman'ın yerleşik etiketlerini desteklemez ve bağlantıları yalnızca `card_uids` içinde saklar. Yalnızca [Kart UID'lerinin Saklanması](#card-uid-storage) ayarı **Kart UID'leri** (varsayılan) olduğunda çalışır. **Spoolman yerleşik etiketleri** seçilince makaraları bulamazlar.

| Uygulama | Geliştirici | Platform | Okuyabildiği etiketler | SpoolLink desteği | Eski makaralar | Spoolman etiketleri | Kaynak | Geliştiriciyi destekleyin |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (masaüstü, ACR122U USB NFC okuyucu, [sürümler](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG), yalnızca UID ile Mifare Classic | Etiketleri makaralara bağlar (makara başına en fazla 2 etiket) | ✅ (notlara bakın) | **Desteklenmez**, yalnızca `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Kendi sunucunuzda (Windows, [sürümler](https://github.com/MKloberg/3dmrp/releases/latest)), telefonda Android Chrome üzerinden | UID ile herhangi bir etiket (seçmek için Web NFC ile tarar, içeriği ayrıştırmaz) | Baskı çiftliği yöneticisi. Etiketleri makaralara bağlar, NFC taramasıyla makara seçer. Ayrıca AFC kanallarını denetler ve U1 dokunmatik ekranını yansıtır | – (notlara bakın) | **Desteklenmez**, yalnızca `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (kaynak var, lisans yok) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Uygulama Notları {#app-notes}

- **Eski makaralar**, uygulamanın eski bir etiketi SpoolLink bağlantısına dönüştürdüğünü gösterir.
  Böylece SpoolLink'ten önce etiketlenmiş makaralar tanınmaya devam eder:
  - **SpoolLink uygulamaları** (Android ve iOS) - Taranan etiket
    OpenSpool `spool_id` içeriyorsa ilgili makaraya otomatik bağlanır.
  - **SpoolPainter** - Taranan etiket OpenSpool `spool_id` içeriyorsa
    uygulama makarayı bulur ve yeniden eşleştirmeyi önerir.
  - **SpoolTagger** - Spoolman kitaplığının tamamını açılışta
    tek seferde taşır.
  - **FilaSpool** - OpenSpool, OpenPrintTag ve OpenTag3D etiketlerini okur.
    Taranan etiket, uygulamanın Spoolman'a bağlı makaralarından birine ait `spool_id` içeriyorsa
    etiketin UID'si o makaraya kaydedilir. Böylece önceden yazılmış etiketleri
    yeniden yazmak gerekmez. `spool_id` içermeyen etiketlerin
    (OpenTag3D dahil) filament verileri okunur ancak etiketler makaraya bağlanmaz.
  - **3DMRP** - v0.8.1'den beri geçerli biçimde yazar.
    Daha eski bağlantılar bir sonraki taramada güncellenir.
  - **Spool Studio** - v3, uygulamanın SpoolLink öncesi
    makara kimliği biçimiyle yazdığı etiketleri onay aldıktan sonra dönüştürür.
    SpoolLink'ten önceki aygıt yazılımı için kararlı v2 sürümü kullanılabilir.
- **Spoolman etiketleri**, uygulamanın Spoolman'ın yerleşik NFC ve RFID etiketlerini okuyup yazdığını belirtir.
  Bu destek Spoolman v0.27.0 veya üstünü gerektirir. [Kart UID'lerinin Saklanması](#card-uid-storage) ayarını **Spoolman yerleşik etiketleri** yaparsanız uygulama çalışmayı sürdürür. Aksi belirtilmedikçe uygulamada yazıcıyla aynı kayıt yöntemini seçin. Yazıcı yalnızca bir depoyu okur.
  - **SpoolLink uygulamaları** (Android ve iOS) - v0.2.0'dan itibaren **Ayarlar → Etiket
    Depolama** bölümünde **Kart UID'leri** (varsayılan) veya **Spoolman yerleşik etiketleri** seçilir.
    Yalnızca seçilen depo okunur ve yazılır.
  - **SpoolPainter** - v2.5.0'dan itibaren **Ayarlar → Spoolman etiket depolama** bölümünde
    **Kart UID'leri** (varsayılan) veya **Spoolman yerleşik etiketleri** seçilir. Yalnızca seçilen depo
    okunur ve yazılır. Depoyu değiştirince bağlantılar yeni depoya kopyalanır
    ve eski bağlantılar korunur.
  - **SpoolKid** - v0.24'ten itibaren iki depo için ayrı anahtarlar bulunur.
    Okurken yerleşik etiket önceliklidir. Ayarlar'dan bağlantıları iki depo arasında kopyalayabilirsiniz.
    v0.37'den itibaren yazıcının okuduğu depoyu etkinleştirir ve bağlantıları oraya kopyalar.
  - **Spool Studio** - v3.1.0'dan itibaren desteklenir. v3.1.3'ten itibaren her sunucu için
    iki depo birden (varsayılan, okurken yerleşik etiket öncelikli),
    yalnızca `card_uids` veya yalnızca yerleşik etiketler seçilebilir. Ayarlar üzerinden `card_uids` bağlantıları
    yerleşik etiketlere de kopyalanabilir.
  - **FilaSpool** - Spoolman v0.27.0 veya üstünde iki depoya da yazar.
    Böylece yazıcıdaki iki ayarla da çalışır. Bu bilgi uygulamanın geliştiricisine aittir.
    Uygulama kapalı kaynak olduğu için doğrulanamadı.
- **Kaynak**: FilaSpool dışındaki tüm uygulamaların son sürümünün
  kaynak kodu herkese açıktır.
  - **SpoolKid** - v0.9'a kadar MIT lisansıyla açık kaynaklıydı. Ardından kapalı olarak geliştirildi.
    v0.34'ten (Kasım 2026) itibaren kaynak kodu AGPL-3.0 lisansıyla yeniden açıktır.
  - **3DMRP** - Deposu herkese açık ancak lisans dosyası yok.
- 3DMRP, Android'de Chrome üzerinden çalışan mobil NFC istemcisiyle (Web NFC
  API) kullanılabilir. Baskı çiftliği sunucusu yalnızca Windows'ta çalışır.
- Etiketlere filament verisi (malzeme, renk ve sıcaklıklar) yazan uygulamalar
  [RFID Biçimi ve Okuyucu Tasarımı](design/rfid.md#apps) sayfasında listelenir.

## Harici Okuyucular {#external-readers}

Topluluğun donanım okuyucuları, algıladıkları etiketleri yazıcının dahili okuyucularıyla aynı `filament_detect/set` uç noktasına gönderir. Spoolman makarasının UID ile bulunabilmesi için okuyucu, içeriğini okuyamadıkları dahil algıladığı her etiketin UID'sini bildirmelidir. [OpenRFID](design/rfid.md#enabling-openrfid) de etiketi ayrıştıramazsa yalnızca UID'yi gönderir. `info` içermeyen çağrı, yuvadaki mevcut kartı korur. Yuvayı temizlemek için boş `info` ve `"clear": 1` gönderin. [Ayarların uygulanma biçimine](design/filament_detect.md#set-semantics) bakın.

| Proje | Geliştirici | SpoolLink desteği | Kaynak | Geliştiriciyi destekleyin |
|---------|--------|--------------------|--------|---------------------|
| Harici - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Kısmi. Yalnızca içeriği OpenSpool JSON olarak doğrulanan etiketleri bildirir. Okunamayan, boş veya üretici biçimindeki etiketler bildirilmez. Bu makaralar UID ile bulunamaz | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Harici - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Tam. Varsayılan «yalnızca UID» modunda algıladığı her etiketin UID'sini bildirir. OpenSpool verilerini de gönderen tam okuma moduna geçebilir ancak o modda geçerli OpenSpool biçiminde olmayan etiketleri atlar | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

İki okuyucunun da donanım ve kurulum ayrıntıları [RFID Biçimi ve Okuyucu Tasarımı](design/rfid.md#readers) sayfasında bulunur.

## G Kodu Komutları {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Ekstrüder kanalına bir Spoolman makarası atar. Kanalın RFID kart UID'sini okur ve makaraya bağlar. Böylece sonraki taramada makara otomatik bulunur. Filament verilerini de kanala uygular:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parametre | Varsayılan | Açıklama |
|-----------|---------|-------------|
| `LANE` | — | Kanal adı (örneğin `E0`). Etkinse [AFC-Lite](afc-lite.md) üzerinden, değilse addan doğrudan çözümlenir |
| `CHANNEL` | — | `LANE` yerine kullanılan ekstrüder kanal numarası (`0`-`3`) |
| `SPOOL_ID` | `0` | Spoolman makara kimliği. `0` atamayı temizler ve kanalın kartını Spoolman'dan ayırır. Sonraki taramada kart yeniden atanmaz |

Makroyu Spoolman entegrasyonu sağlar. AFC-Lite etkin olmasa da Spoolman etkinken kullanılabilir. Kendi `SET_SPOOL_ID` makrosunu sağlayan AFC-Klipper-Add-On kuruluysa (Klipper'ın `extras` içinde `AFC_utils.py`) bu makro eklenmez.

Bir G kodu komutu olduğundan filament yükleme gibi sürmekte olan komutların tamamlanmasını bekler. [Atama uç noktası](#assign-endpoint) bu komutları beklemez.

## Atama Uç Noktası {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`), `SET_SPOOL_ID` ile aynı işlemi G kodu kullanmadan yapar. Ekstrüder filament yüklerken de çalışır. Filament Yöneticisi bu uç noktayı kullanır.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parametre | Varsayılan | Açıklama |
|-----------|---------|-------------|
| `channel` | — | Ekstrüder kanal numarası (`0`-`3`) |
| `spool_id` | — | Spoolman makara kimliği. `0` atamayı temizler ve kartı ayırır |
| `card_uid` | `""` | RFID kart UID'si (onaltılık). Boşsa kanaldaki kart kullanılır |

Makara uygulandığında `channel`, `spool_id` ve kullanılan `card_uid` değerini döndürür. Başarısız olursa hata döndürür. `SET_SPOOL_ID SPOOL_ID=0` komutundan farklı olarak, atamayı temizlemek ekstrüderin akış kalibrasyonunu sıfırlamaz.

Makara Spoolman'da bulunmalıdır. Spoolman istenen makarayı döndürmezse kart başka makaraya bağlı olsa bile hiçbir değişiklik uygulanmaz.

## Makara Ataması Kaybı Kaydı {#spool-drop-log}

Baskı kafasının makara atamasını neden kaybettiğini öğrenmek için **Spoolman Makara Ataması Kayıplarını Kaydet** ayarını etkinleştirin (`extended2.cfg` dosyasının `[spoolman]` bölümünde `log_spool_drops`, varsayılan olarak kapalı). Baskı kafasının makara kimliği `0` olduğunda, Klipper yeniden başlatmaları dahil, `moonraker.log` dosyasına bir satır yazılır:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` kanalı (`0`-`3`), `spool_id` ise daha önce atanmış makarayı gösterir. Diğer değerler atamanın kaybedildiği ana aittir.

## Sorun giderme {#troubleshooting}

### Fluidd'de Spoolman'ın Canlı Güncellemeleri Çalışmıyor {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd «Live updates from Spoolman aren't working» uyarısını gösterir ve Spoolman `Refused a websocket handshake from an untrusted origin` hatasını kaydeder. Tarayıcı güncellemeler için doğrudan Spoolman'a bağlanır. Spoolman, başka adresten sunulan sayfalardan gelen istekleri reddeder.

Spoolman ortamındaki `SPOOLMAN_CORS_ORIGIN` değişkenine Fluidd veya Mainsail'i açtığınız adresi `http://` dahil yazın ve Spoolman'ı yeniden başlatın. Birden fazla adresi virgülle ayırın:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` tüm adreslere izin verir. Böylece ziyaret ettiğiniz herhangi bir web sitesi Spoolman verilerinizi okuyup değiştirebilir. Yalnızca güvenilir bir ağda kullanın. [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703) kaydına bakın.

## Bilinen Çakışmalar {#known-conflicts}

- **SpoolLink öncesinden kalan Spoolman makroları.** Spoolman,
  SpoolLink'e geçmeden önce elle bağlandıysa (örneğin `CHANGE_SPOOL` ve ilgili makroları içeren topluluğa ait `spoolman_multi_tool` türü Klipper dosyasıyla), bu dosya entegrasyonla çakışır. Klipper şu tür bir hatayla başlayamayabilir:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Buradan Spoolman'ı etkinleştirmeden önce eski ek dosyayı yeniden adlandırın (örneğin sonuna `.bak` ekleyin) veya kaldırın. Bildirilen bir örnek ve geçici çözüm için [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) kaydına bakın.

## Sınırlamalar {#limitations}

- Yazıcı Spoolman'a HTTP üzerinden ulaşabilmelidir.
- Makara oluşturma ve RFID ataması, Spoolman'ın güncel v1 API'sini gerektirir.
- UID'nin hangi makaraya ait olduğunu denetlerken SpoolLink ile aynı 1000 aday makara sınırı uygulanır.
- Makaraya bağlanmamış bir kart tarandığında bildirim yalnızca
  `moonraker.log` içine yazılır. Klipper konsolunda gösterilmez.

İletim biçimi, özel alanlar ve bileşenler arasındaki akış için [tasarım notlarına](design/spoolman.md) bakın. `spool_id` değerini gösteren AFC kanal durumuyla ilgili ayrıntılar için [AFC-Lite](afc-lite.md) sayfasına bakın.
