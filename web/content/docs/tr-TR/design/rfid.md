---
title: "RFID Biçimi ve Okuyucu Tasarımı"
---

# RFID Biçimi ve Okuyucu Tasarımı {#rfid-format--reader-design}

Snapmaker U1, makaralardaki RFID etiketlerini okuyarak filament özelliklerini otomatik algılar. Filament besleyiciye yüklenince etiket okunur. Filament çıkarılınca veriler temizlenir.

**Aygıt yazılımı desteği:**
- **Fabrika:** Snapmaker'a özgü biçimde Mifare Classic 1K
- **Genişletilmiş:** OpenSpool, OpenRFID veya harici okuyucularla özel etiket desteği

OpenSpool veri biçimi ve alanları için [OpenSpool Biçimi Tasarımı](openspool.md) sayfasına bakın.

## Okuyucular {#readers}

Algılama sistemlerinin ve donanım okuyucularının tanıyabildiği etiketler.

| Okuyucu | Geliştirici | Donanım | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Destek |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (dahili, varsayılan) | [Snapmaker](https://github.com/Snapmaker) | Dahili | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Dahili | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Harici - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Harici, ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Harici - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Harici, ESP32-C3 + PN532, tarayıcıdan yazılım yüklenebilir, [yazdırılabilir kasa](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Notlar:**

- **SpoolLink**, okuyucunun etiket içeriğini ayrıştıramadığında da
  (biçim bilinmiyorsa, etiket şifreliyse veya boşsa) UID'yi yazıcıya bildirdiğini gösterir. Böylece makara [SpoolLink](../spoolman.md#apps) bağlantısı üzerinden UID ile bulunabilir.
- Bambu ve Creality için şifreleme anahtarları gerekir.
  Aşağıdaki [Bambu / Creality Makara Yapılandırması](#enabling-openrfid) bölümüne bakın.
- Harici okuyucular yazıcının dışında, örneğin kuru saklama kutusunda bulunur
  ve etiket bilgilerini ağ üzerinden U1'e gönderir. Kullanmak için RFID algılama sistemini **Harici** yapın. Lisanslar wasikuss için MIT, baze için CC BY-NC 4.0'dır.

## Uygulamalar {#apps}

Bu topluluk uygulamaları filament etiketleri oluşturup yazar. En hızlı yol PrintTag-Web'dir. Android'de Chrome ile açın, filament ayrıntılarını girin ve NTAG215/216 etiketini telefona yaklaştırın. JSON içeren NDEF (MIME türü `application/json`) yazabilen herhangi bir uygulama da çalışır.

| Uygulama | Geliştirici | Platform | Okuma | Yazma | Üretici etiketleri | Kaynak | Destek |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, U1'e özgü tüm ek alanlar dahil | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (kaynak) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![ABD](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![AB](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Küresel](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker davet kodu: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([TestFlight beta](https://testflight.apple.com/join/Y4BmejQk), kaynaktan derleme) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE. Mifare Classic ve tanınmayan etiketlerde yalnızca UID | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool uygulaması](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (temel alanlar) | OpenSpool (temel alanlar) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (kaynak) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (kaynak) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, her tür NDEF | OpenPrintTag, OpenTag3D, OpenSpool, her tür NDEF | – | Kapalı kaynak | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (masaüstü, ACR122U USB NFC okuyucu önerilir) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Kapalı kaynak | — |
| [SpoolSense iOS Uygulaması](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Kapalı kaynak | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Kapalı kaynak | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (`spool_id` ve `subtype` dahil) | – | Kapalı kaynak | — |

**Notlar:**

- U1 özel etiketleri yalnızca ForgeU1 veya kaynak projenin genişletilmiş aygıt yazılımıyla okuyabilir.
- PrintTag-Web, Android'de Chrome (Web NFC API) gerektirir.
  iOS, masaüstü Chrome veya diğer tarayıcılarda etiket okuyamaz ve yazamaz.
- Mevcut bir etiketin türünü ve NDEF kayıtlarını incelemek için **NFC Tools** kullanın.
- Etiketleri Spoolman makaralarına da bağlayabilen uygulamalar
  [Spoolman Entegrasyonu](../spoolman.md#apps) sayfasında listelenir.

## OpenRFID'yi etkinleştirme {#enabling-openrfid}

OpenRFID algılama sistemi, Snapmaker'ın dahili filament etiketi algılayıcısına [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) projesini temel alan bir alternatiftir. Birden çok üreticinin etiketli makaralarını destekler.

Etkinleştirmek için [Aygıt Yazılımı Yapılandırması](../firmware_config.md) web arayüzünü açın. **Snapmaker Bileşenleri > Filament Algılama** bölümüne gidin ve **OpenRFID** veya **OpenRFID (genel üreticiye zorla)** seçeneğini seçin.

- **OpenRFID** - Filament marka ve türüne göre tanınır. Snapmaker Orca'nın tanımadığı makaralar Snapmaker Orca'da gizlenir.
- **OpenRFID (genel üreticiye zorla)** - OpenRFID ile aynı şekilde çalışır. Makaralar Snapmaker Orca'da her zaman görünmeleri için Generic olarak etiketlenir.
- **Harici** - Dahili okuyucuları tamamen kapatır. [Harici okuyucular](#readers) için kullanın.

| Sistem | Varsayılan olarak etkin | Açıklama |
|--------|-------------------|---------|
| Bambu | Hayır | Ek yapılandırma gerekir (aşağıya bakın) |
| Creality | Hayır | Ek yapılandırma gerekir (aşağıya bakın) |
| Anycubic | Evet | - |
| Snapmaker | Evet | - |
| Elegoo | Hayır | RFID etiketli Elegoo makaraları güvenilir okunmaz |
| [OpenSpool](https://openspool.io/) | Evet | - |
| [OpenTag3D](https://opentag3d.info/) | Evet | - |
| TigerTag | Evet | Tamamen çevrimdışı çalışır |
| Qidi | Evet | - |
| [SpoolEase](https://spoolease.io/) | Hayır | NTAG NDEF etiketleri. Kullanmak için etiket işleyiciyi etkinleştirin |

**Bambu / Creality Makara Yapılandırması**

Bambu ve Creality etiketli makaralar kimlik doğrulama anahtarları gerektirir. Bunları OpenRFID kullanıcı yapılandırma dosyasına ekleyin:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

**Bambu** makaraları için:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bambu «Support» makaraları etikette belirtilen temel malzemeyle (`PETG`, `ABS`, `PA` veya `PLA`) ve `Support` alt türüyle yüklenir. Malzeme adı yoksa `PLA` kullanılır.

**Creality** makaraları için:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Dosyayı düzenledikten sonra yazıcıyı yeniden başlatın.

**Varsayılan Olarak Kapalı Etiket Sistemlerini Etkinleştirme**

Bazı etiket biçimleri, örneğin güvenilir okunmadığı için varsayılan olarak devre dışıdır. Etkinleştirmek için `/oem/printer_data/config/extended/openrfid_user.cfg` içinde etiket işleyicinin başındaki `#` önekini kaldırın:

```
# [elegoo_tag_processor]
```

[SpoolEase](https://spoolease.io/) etiketleri (NTAG NDEF) de desteklenir ancak varsayılan olarak etkin değildir. Kullanmak için etiket işleyiciyi aynı dosyaya ekleyin:

```ini
[spoolease_tag_processor]
```

## RFID tutucu eşlemesi {#rfid-holder-mapping}

**Filament Algılama** bölümündeki dört kutucuk, önden (dokunmatik ekran tarafından) bakıldığında fiziksel makara tutucularını ve onlara atanmış baskı kafalarını gösterir. Yeni atamaları önizlemek için iki tutucu seçin ve **Yer Değişikliğini Uygula** düğmesine basın. Her baskı kafasına tam olarak bir tutucu atanır. Sayfa eşlemeyi yeniden okuyana kadar denetimler kullanılamaz. Günlük ayarın kaydedildiğini ancak bir hizmetin yeniden başlayamadığını söylüyorsa sayfayı yenileyin ve baskıdan önce yazıcıyı yeniden başlatın. Yer değiştirmeyi tekrarlarsanız önceki eşlemeye dönersiniz.

Eşleme `extended2.cfg` içinde saklanır. Seçilen algılama sağlayıcısından ve multiACE modundan bağımsızdır.

- **Snapmaker:** Bir baskı kafası için istek geldiğinde ona eşlenen fiziksel tutucu okunur
  ve sonuç o baskı kafası için saklanır.
- **OpenRFID:** Oluşturulan okuyucu yuvası ayarları seçilen fiziksel anteni eşlenen baskı kafasına yönlendirir.
  Ayarlar `openrfid_user.cfg` sonrasında yüklenir. Böylece Aygıt Yazılımı Yapılandırması'ndaki eşleme, o dosyadaki özel `slot_0_reader` ile `slot_3_reader` arasındaki bölümlere göre önceliklidir. Etiket işleyici anahtarları gibi diğer OpenRFID seçenekleri etkilenmez.
- **Harici:** **Harici Okuyucu Kanalları** seçeneği yalnızca harici algılama seçildiğinde görünür.
  Harici okuyucular normalde hedef baskı kafasını API'nin `channel` alanında gönderir. Varsayılan ayar bu davranışı korur. **Fiziksel tutucu (eşlemeyi uygula)** seçeneğini yalnızca harici okuyucu tutucu numarasını gönderiyorsa seçin.

Eşleme değişince kaydedilir ve Klipper yeniden başlar. OpenRFID etkinse o da yeniden başlar. Değişiklikleri yalnızca baskı yapılmıyorken uygulayın.

## RFID Okuyucu Gücü {#rfid-reader-power}

Kullanılacak ayar için [önerilere](../firmware_config.md#rfid-reader-power-slots-3-and-4) bakın.

3 ve 4. yuvalar bir okuyucu çipini paylaşır. Aynısı 1 ve 2. yuvalar için de geçerlidir. Yalnızca bobin seçimi farklıdır. 3. yuva seçildiğinde 4. yuvanın bobini yine de 4. yuvadaki etiketi uyandırabilir. Bu etiket doğru etiketle çakışabilir veya onun yerine yanıt verebilir. [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) kaydında 4. yuvadaki etiketli makaranın 3. yuvayı etkilediği NTAG, Mifare Classic (Bambu Lab) ve Snapmaker etiketleriyle görüldü. Etiket, makaranın göbeğine bakan yüzdeyken tersi görülmedi. Ancak 3. yuvada Snapmaker makarası varken yalnızca 3. yuvanın gücünü azaltmak 4. yuvanın okumayı bırakmasına yol açtı. Bu yüzden iki yuvanın gücü birlikte azaltılır. Yalnızca 3. ve 4. yuvalar için bildirim var.

`reduced`, 3. ve 4. yuvaların fabrika `rf_power` seçeneğini `low` yapar (tam sürüşün yaklaşık dörtte biri: CWGsP 0x10 ve CWGsN 0x4, donanımda çalıştığı bildirilen değerler). `stock` ayarları değiştirmez. Snapmaker ve OpenRFID algılamasına uygulanır ve `extended2.cfg` içinde saklanır:

```ini
[rfid_power]
slot34: reduced
```

Ayarlanmamış veya geçersiz değerler `stock` olarak yorumlanır (uyarı kaydedilir). Klipper her başladığında `extended/klipper/rfid_slot34_reduced.cfg` kaydedilmiş düşük güç yapılandırmasına sembolik bağlantı olarak eklenir (yalnızca Snapmaker algılamasında) veya kaldırılır. Güç düşürüldüğünde OpenRFID, tutucular iki taraf arasında değiştirilmiş olsa dahi 3. ve 4. fiziksel tutuculara atanan baskı kafalarına güç ayarlarını uygular. Bu ayarlar `openrfid_user.cfg` öncesinde yüklenir. Özel güç değerleri önceliğini korur.

Aygıt yazılımı 2.2.0'dan beri Klipper'ın `[fm175xx_reader]` bölümünde kanal başına `rf_power` seçenekleri (`max`, `high`, `medium`, `low`) bulunur. `reduced`, `soc_ch_2_rf_power` (3. yuva) ve `soc_ch_1_rf_power` (4. yuva) değerlerini `low` yapar. Fabrika yapılandırmaları tüm kanalları `max` değerine ayarlar. Bunun istisnası olan `printer_v2.cfg`, 3. yuvayı `medium` değerine ayarlar. Dolayısıyla bu kartlarda Snapmaker algılaması kullanılırken `stock`, 3. yuva için `medium` anlamına gelir. OpenRFID okuyucusu bu seçenekleri okumaz ve `stock` için tam güç kullanır.

Gelişmiş: Snapmaker algılamasında `extended/klipper/` içine adı `rfid_slot34_reduced.cfg` sonrasında sıralanan bir dosya koyarak tek tek değerleri, örneğin `[fm175xx_reader]` altındaki `soc_ch_2_rf_power: medium` değerini değiştirebilirsiniz. OpenRFID için `openrfid_user.cfg` içinde `[gpio_enabled_rfid_reader slot_N_reader]` üzerinde `cw_gsp` / `cw_gsn` değerlerini ayarlayın.

## Elle Çalıştırılan Komutlar {#manual-commands}

- Etiketi oku: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Etiket verisini temizle: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Geçerli etiketi denetle: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Etiketi tanımak veya yazmak için [Etiket yazma](#writing-tags) bölümüne bakın

## Etiketsiz Makara Atamasını Temizleme {#clearing-a-spool-without-a-tag}

Filament yüklendiğinde etiket bulunmazsa yuva, önceki etiketten veya Spoolman'dan aldığı makarayı korur. Yuvayı bunun yerine boşaltmak için **Snapmaker Bileşenleri > Filament Algılama** altında **Etiketsiz Makarayı Temizle** ayarını **Etkin** yapın. Ayar `extended2.cfg` dosyasının `[components]` bölümünde `rfid_clear_stale` olarak bulunur ve varsayılan olarak kapalıdır.

- Ayar Snapmaker algılamasında, filament yüklenirken ve Klipper her başladığında uygulanır.
  Bu nedenle Spoolman üzerinden atanmış etiketsiz makara, Klipper her başladığında temizlenir
- Yanıt veren ancak okunamayan etiket yuvayı boşaltmaz
- Kullanıcının ayarladığı filament korunur

## Etiket Yazma {#writing-tags}

Aşağıdaki komutlar varsayılan olarak kapalıdır. [Aygıt Yazılımı Yapılandırması'nda](../firmware_config.md) **Snapmaker Bileşenleri > Filament Algılama** altında **RFID Etiket Yazıcısı** ayarını **Etkin** yapın. Klipper yeniden başlar. Ayar `extended2.cfg` dosyasının `[components]` bölümünde `rfid_tag_writer` olarak saklanır.

Snapmaker algılaması kullanıldığında yazıcı, kendi okuyucusuyla NTAG215 ve NTAG216 üzerine OpenSpool etiketi yazar. Klipper okuyucusu devre dışı olan OpenRFID veya Harici algılamada bu işlev kullanılamaz. Bu durumda komutlar `built-in RFID reader is disabled` yanıtını verir. `CHANNEL` değeri `0` ile `3` arasındadır ve `FILAMENT_DT_UPDATE` ile aynı kanalı belirtir.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>`, etiketin `UID` değerini, türünü,
  içeriğini (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` veya `other data`) ve yazılabilir olup olmadığını bildirir. Okuyucu işlemi 60 sn sonra durdurur. Kanalda etiket yoksa `channel <n>: no tag` yanıtını verir. Etiket bulunamaması, okuma hatası ve süre sınırı konsola yazılır. Bunlar komut hatası olarak bildirilmez, çünkü komut hatası U1 ekranında makine hatası oluşturur. Yalnızca okuyucunun meşgul olması veya baskının sürmesi gibi nedenlerle reddedilen komut, komut hatası üretir
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>`,
  tek bir OpenSpool kaydı yazar. İsteğe bağlı parametreler: `BRAND` (varsayılan `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (0–255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (en fazla 4, virgülle ayrılmış `RRGGBB`), `OVERWRITE=1`. `UID` ve renkler yalnızca onaltılık basamak kabul eder. Renklerde isteğe bağlı `#` öneki, `UID` için isteğe bağlı `:` ayırıcıları kullanılabilir. Etiket kontrolleri geçip sayfa yazma başladığında komut `writing tag <UID> (<n> pages)` ile döner. İstek reddedilirse ret nedenini döndürür. İşlem tamamlandığında tek sonuç konsola yazılır. Kontroller 30 sn'yi aşarsa komut `checking tag <UID>` ile döner ve sonuç aynı şekilde bildirilir. Okuyucu, 120 sn geçtikten sonraki ilk adımda yazmayı sonlandırır ve işlem başarısız olur. Son sayfası zaten yazılmış bir işlem, yazılmış olarak tamamlanır. Süre sınırı nedeniyle durdurulan inceleme veya yazma `state` `failed` ile biter
- `FILAMENT_TAG_CANCEL`, devam eden yazmayı sonraki sayfadan önce durdurur.
  İnceleme iptal edilemez ve bitene kadar G kodu kuyruğunu tutar

Zaman aşımından sonra bile okuyucu önceki işi bitirene kadar yeni komut reddedilir.

İlerleme `filament_tag_writer` yazıcı nesnesinde gösterilir: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` ve `message`.

Yazılan etiket filament yuvasına yüklenmez. Normal etiket olarak okutmak için `FILAMENT_DT_UPDATE CHANNEL=<n>` çalıştırın.

Kurallar:

- `print_stats`, `standby` veya `complete`,
  ya da `cancelled` veya `error` bildirmedikçe komutlar reddedilir. Komut çalıştığında, her etiket seçiminden ve her inceleme okumasından önce ve her sayfa yazılmadan hemen önce durum, süre sınırı ve `FILAMENT_TAG_CANCEL` denetlenir. Baskıyı başlatmayı engelleyen bir kilit yoktur. Bir sayfa yazılırken başlayan baskı bir sonraki yazmadan önce algılanır. Bu nedenle son 4. sayfa yazımı dahil bir sayfa yazımı baskının başlangıcıyla çakışabilir
- `UID`, `FILAMENT_TAG_PEEK` tarafından bildirilen değer olmalıdır.
  Yalnızca okuyucu çipinin zamanlayıcısıyla biten, yanıtsız ve hatasız uyandırma girişimi etiket bulunamadığı anlamına gelir. Zamanlayıcıyla birlikte bildirilenler dahil çakışma, ana makinenin kendi süre sınırında biten uyandırma, etiket yanıt verdikten sonra oluşan zaman aşımı veya başka bir hata, yeniden deneme yapılmadan işlemi sona erdirir
- Sayfa yazma veya yazılanı geri okuma, NAK, yanıtsızlık veya yanlış veri okunması durumunda yeniden denenir.
  Bu aşamada çakışma veya başka hata oluşursa işlem yeniden denenmeden biter ve etiket aşağıda açıklanan durumda kalır
- `0` ve `1` kanalları bir okuyucu çipini paylaşır. `2` ve `3` için de durum aynıdır.
  Çiftin diğer kanalı ya yanıt vermemeli ya da başka bir etiketin `UID` değerini vermelidir. Aynı etiket, çakışma veya hata görülürse istek reddedilir
- Yalnızca NTAG215 ve NTAG216 etiketlerine yazılır. `GET_VERSION` için geçerli değerler
  `0004040201001103` veya `0004040201001303`, yetenek kapsayıcısı içinse `E1 10 3E 00` veya `E1 10 6D 00` değerleridir. NTAG213, NTAG benzeri diğer etiketler, MIFARE Classic, kilit bitleri ayarlanmış etiketler, yetenek kapsayıcısının veri alanı içinde başlayan parola koruması (NTAG215'te 128. sayfanın, NTAG216'da 222. sayfanın altı), UID veya sayaç yansıtmasının açık olması, okunamayan yapılandırma sayfaları veya `E1` ile başlayan `UID` yazma isteğinin reddedilmesine yol açar
- Yazma yeniden denendiğinde etiket yeniden seçilir ve diğer kanal tekrar denetlenir.
  `GET_VERSION`, 0–3. sayfalar, kilit ve yapılandırma sayfaları ilk incelemeyle eşleşmelidir. Veri alanı incelenen verileri ve o ana kadar yazılan sayfaları içermelidir. Yeniden denenmekte olan sayfa eski veya yeni verisini içermelidir. Başka bir değer görülürse etiket farklı kabul edilir
- Yalnızca 4–127. sayfalar yazılır. Bu, iki etiket türünde de kayıt boyutunu
  496 baytla sınırlar. 0–3. sayfalar, kilit baytları, yapılandırma ve parola sayfalarına hiçbir zaman yazılmaz
- `OVERWRITE=1` yoksa veri içeren etikete yazma isteği reddedilir.
  Boş etiket, sonlandırıcıya kadar yalnızca NULL TLV'ler, uzunluğu 3 olan bir baytlık uzunluk alanına sahip kilit ve bellek denetim TLV'leri ve boş NDEF mesaj TLV'leri içerir. Ayrıca etiket OpenSpool olarak ayrıştırılamaz. Yalnızca 4–127. sayfalara yazılsa da inceleme yetenek kapsayıcısında belirtilen tüm veri alanını okur: NTAG215'te 496, NTAG216'da 872 bayt
- İlk yazmadan önce yeni kayıt, etiketin 0–3. sayfaları ve kaydın sonrasındaki
  verilerle birlikte ayrıştırılır. Önce 4. sayfa boşaltılır, 5. sayfadan sonrası yazılır, en son 4. sayfa yazılır. Planlanan her sayfa yazımı için sayfanın eski ve yeni baytlarının her birleşimi normal etiket taraması gibi ayrıştırılır (0–134. sayfalar). Sonuç önceki içerik, boş içerik veya yeni kayıt olmalıdır. 4. sayfa için sırasıyla `03 00 FE 00`, `FE 00 00 00`, `FE FE FE FE` ve sayfayı sona kadar olduğu gibi bırakma seçeneklerinden ilk geçerli olan uygulanır. Yeni kayıt ayrıştırılamazsa veya hiçbir boşaltma yöntemi geçerli olmazsa işlem etiketi değiştirmeden durur
- Her sayfa yazıldıktan sonra geri okunur. Sonunda kaydın tamamı
  geri okunup ayrıştırılır. Yarıda kesilen yazma, bir sayfa kısmen yazılmış olsa bile önceki içerik, boş içerik veya yeni kayıt olarak okunan bir etiket bırakır. `filament_protocol_ndef`, tam etiket görüntüsünün 3. sayfasındaki yetenek kapsayıcısını okur. Böylece ona benzeyen `UID` baytları atlanır. Ayrıştırıcı ayrılmış TLV türünde veya uzunluğu 3 olmayan kilit ya da bellek denetim TLV'sinde durur. Yetenek kapsayıcısındaki veri alanından taşan NDEF mesajını reddeder. NDEF mesajı veri alanı içindeyse ancak okunan veriyi aşıyorsa (NTAG216'nın normal taramasında 520 bayttan uzun) tam kayıtları döndürür
- WRITE çerçevesi etiket yanıtını 25 ms bekler.
  NTAG EEPROM yazımı 10 ms'ye kadar sürebilir
- Etiket erişimi, normal okumalar arasında okuyucu iş parçacığında yürütülür.
  Filament yuvasını veya `CARD_EVENT_TIME` değerini değiştirmez

## Sorun giderme {#troubleshooting}

**Etiket algılanmıyor:**
- Etiketin NTAG213/215/216 veya Mifare Classic 1K olduğunu doğrulayın.
  U1 donanımı ISO15693 etiketlerini (OpenPrintTag) desteklemez
- Etiketi okuyucu antenine 1–3 cm uzaklıkta yerleştirin
- Etiketi makaranın U1 kasasına yakın yüzüne koyun. Bu yüz, makarayı yazıcının hangi tarafına yüklediğinize bağlıdır
- Bambu Lab filament etiketi gibi bir üretici etiketi varsa eklediğiniz etiketin okunmasını genellikle engeller. Üretici etiketini folyo bantla kapatabilirsiniz
- Etiketi elle okuyun: önce `FILAMENT_DT_UPDATE CHANNEL=<n>`, sonra `FILAMENT_DT_QUERY CHANNEL=<n>`
- OpenRFID sorunlarında Fluidd'de **Günlükler** bölümünü açın ve `openrfid.log` dosyasını alın

**NTAG etiketleri okunmuyor:**
- NTAG213/215/216 desteği ForgeU1 gerektirir. Fabrika aygıt yazılımı
  yalnızca Snapmaker'a özgü biçimde Mifare Classic 1K'yı destekler
- NTAG213'ün veri alanı 144 bayttır. Etikette yazıcının okuyabildiği bir kayıt olmasa bile
  etiket `CARD_UID` değerini bildirir
