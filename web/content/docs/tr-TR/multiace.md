---
title: "multiACE ile Anycubic ACE"
---

# multiACE ile Anycubic ACE {#anycubic-ace-via-multiace}

Bu deneysel entegrasyon, ForgeU1'in `extended-multiace` profilinde sunulur (hem ForgeU1 sürümlerinde hem `rolling` derlemelerinde). multiACE sağlayıcı paketi yalnızca Aygıt Yazılımı Yapılandırması'nda seçildiğinde indirilir. Aygıt yazılımı kalıbına dahil değildir.

Bu entegrasyon, [Decay (@decay71)](https://github.com/decay71) tarafından oluşturulan ve katkıda bulunanlarla geliştirilen Anycubic ACE uygulaması [multiACE'yi](https://github.com/decay71/multiACE) paketler. İlk U1 paketini `@paxx12` hazırladı. ACE uygulamasını multiACE projesinin yazarları geliştirdi.

Entegrasyon, `extended-multiace` kalıbında donanım doğrulaması için yayımlanmış bir multiACE sürümüne sabitlenir. İlk yazıcı testinde, seri aygıt izin sorunu giderildikten sonra ACE 2 Pro'nun hazır duruma gelebildiği doğrulandı. Filament işlemleri ve yeniden bağlanma davranışı hâlâ sınanıyor. Sağlayıcı sürümü normal bir sürüm olsa da entegrasyon deneyseldir.

multiACE, ForgeU1'deki diğer isteğe bağlı üçüncü taraf uygulamalarla aynı yöntemi izler. Sağlayıcı sürümü aygıt yazılımı kaynağında sabitlenir, gerektiğinde indirilir ve SHA256 sağlama toplamıyla doğrulanır.

## Etkinleştirme {#enable-it}

1. [ForgeU1 Sürümleri'nden](https://github.com/bloodf/ForgeU1/releases) `extended-multiace` kalıbını kurun.
2. **Aygıt Yazılımı Yapılandırması'nı**, ardından **Entegrasyonlar** bölümünü açın.
3. **multiACE Entegrasyonu** ayarını **Etkin** yapın.
4. İşlemi onaylayın ve yazıcının yeniden başlamasını bekleyin.

ForgeU1'in `stable` ve `rolling` kanalları, karşılık gelen `extended-multiace` kalıbını içerir.

Bu seçeneği etkinleştirmeden önce ayrı kurulmuş veya elle başlatılmış multiACE kopyalarını kaldırın. İki kopya aynı Klipper modüllerini veya web bağlantı noktasını sağlamaya çalışabileceği için aynı anda etkin olmamalıdır.

ACE 2 Pro ile sınanan adaptör (USB kimliği `1a86:7523`) için `/home/lava/printer_data/config/extended/ace.cfg` dosyasındaki mevcut `[ace]` bölümüne `v2_extra_usb_ids: 1a86:7523` ekleyin. Varsayılan ayar her genel seri adaptörü ACE olarak kabul etmez. ForgeU1 bu USB kimliğine özel kalıcı bir udev kuralı kurar. Böylece `lava` hesabı açılıştan ve USB'yi yeniden taktıktan sonra seri aygıtı açabilir. Kural, zincirleme bağlantılarda kullanılan dört bağlantı noktalı CH9104 adaptörünü (USB kimliği `1a86:55d5`) de kapsar. Bu değişikliği yükledikten sonra davranışı doğrulayın. Test yazıcısında ACE hazır duruma gelmeden önce izinleri bir kez elle düzeltmek gerekti.

multiACE etkinleştirildiğinde ForgeU1, kurulu paketin aygıt yazılımında incelenip sabitlenen sürümden farklı olup olmadığını denetler ve gerekirse yükseltir. multiACE zaten etkinse **Sabitlenen multiACE Paketini Yükselt** hızlı işlemi aynı yükseltmeyi yapıp yazıcıyı yeniden başlatır.

İlk kurulum, sağlayıcının sürüm kısıtları olan web bağımlılıklarını da sürümlü MultiACE paketine kurar. Bu işlem sonraki başlatmalardan uzun sürebilir. Yazıcı hem paketi hem bağımlılıkları indirebilmelidir. Bağımlılıklar, aygıt yazılımının hata ayıklama kalıcılığı modu gerekmeden yeniden başlatmadan sonra korunur.

## ForgeU1'in Yönettiği Bileşenler {#what-forgeu1-manages}

Aygıt yazılımı entegrasyonu, sağlayıcı ise ACE davranışını yönetir:

- Sağlayıcı sürümünün tam URL'si ve SHA256 sağlama toplamı
  aygıt yazılımındaki paket tanımında sabitlenir.
- Sürüm `/oem/apps/multiace/` altına `latest` bağlantısıyla kurulur.
- Sağlayıcının Klipper modülleri yalnızca
  `components ace: multiace` seçildiğinde fabrika yollarının üzerine salt okunur bağlanır.
- Fabrika dosyalarının üzerine yazılmaz. Bileşeni devre dışı bırakmak bağlamaları kaldırır.
  Klipper yeniden başladığında fabrika yolları geri gelir.
- Kalıcı yapılandırma şu konumda saklanır:
  `/home/lava/printer_data/config/extended/multiace/`.
- Sağlayıcı yapılandırması, genişletilmiş Klipper yapılandırmalarının bulunduğu olağan dizine
  yalnızca yönetilen entegrasyon etkinken sembolik bağlantıyla eklenir.
- Web arayüzü, kimlik doğrulamalı Fluidd veya Mainsail adresinde
  `/multiace/` yolundan sunulur. Arka uç yalnızca localhost üzerinde dinler.
- Yönetilen sağlayıcı paketi bağımsız kurulum, kaldırma, kendi kendini güncelleme
  ve dosya kopyalayarak mod değiştirme işlevlerini kapatır. Çalışma sırasında multiACE ile doğrudan baskı kafası modu arasında geçiş yapılabilir. ForgeU1 paketleri incelenip sabitlenen sürüm ve sağlama toplamına göre yükseltir.
- ForgeU1, eski test arşivinin oluşturduğu kalıcı yapılandırmalarda kalan
  güncelleme sarmalayıcı makrolarını kaldırır. Temizleme birden çok kez güvenle çalıştırılabilir. Eski güncelleme kapatma ortam bayrağı aktarılmaz. Yönetilen paket bu sarmalayıcıları içermez ve yönetilen modu kendi uygular.

Entegrasyon, kalıcı durum dizininde platformdan bağımsız `.multiace-managed` işaretini kullanır. Decay'in yönetilen paket çekme isteği şu sağlayıcı sözleşmesini tanımlar:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (`printer.cfg` öğesini içeren dizin,
  U1'de `/home/lava/printer_data/config`)
- `MULTIACE_PRINTER_DATA`

İşaret ve yollar, multiACE'nin sağlayıcı kodunu aygıt yazılımına özgü yol veya adlara bağlamadan platformun yönettiği kurulumu bağımsız kurulumdan ayırt etmesini sağlar. ForgeU1 beş değişkenli sözleşmeyi yönetilen web hizmetine aktarır ve sağlayıcının Klipper için varsayılan U1 yollarını korur.

## Devre Dışı Bırakma veya Kaldırma {#disable-or-remove-it}

Aygıt Yazılımı Yapılandırması'nda **multiACE Entegrasyonu** ayarını **Devre dışı** yapın ve yeniden başlatmayı onaylayın. ForgeU1 hizmeti web arayüzünü durdurur, sağlayıcı bağlamalarını ve indirilen paketi kaldırır. Kalıcı ACE yapılandırması saklanır. Böylece incelenebilir veya entegrasyon yeniden açıldığında kullanılabilir.

Paket mevcut ama etkinleştirilemiyorsa etkinleştirme kancası işlemi güvenli biçimde durdurur. Kısmen yapılmış sağlayıcı bağlamalarını kaldırır ve fabrika Klipper yollarını kullanılabilir bırakır. Çakışan bir dosya veya sağlayıcının web bağlantı noktasının kullanımda olması hata sayılır. Başka bir kurulumun üzerine yazılmaz.

## Sabitlenen Sürüm ve Kapsam {#current-pin-and-scope}

ForgeU1, [`v2.01.1` ön sürümünden](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (`release1.99` için acil düzeltme) multiACE `2.01.1` sürümünü sabitler. Bu paket [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5) kaynak commit'inden derlenmiştir. Yönetilen arşivin tam URL'si ve SHA256 değeri paket tanımında sabitlenir. Yükleyici, hedefi değişebilen bir `latest` sürümünü veya doğrulanmamış bir dalı izlemez. Bu sürüm, 1. nesil tünelini, web ön denetim aracını ve ayrılmış Klipper modüllerini (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` ve diğerleri) yönetilen paketin zorunlu dosyaları olarak içerir. ForgeU1 bunların her birini Klipper'ın `extras` dizin ağacına bağlar.

multiACE etkinken `filament_feed_ace.py` ve `extruder_ace.py`, `filament_feed.py` ve `extruder.py` yerine kullanılır. Bu nedenle şu ForgeU1 yamaları etkin değildir:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (yalnızca `extruder.py` bölümü)
- `18_filament_feed_phase3_duty_ramp`
- `39-feature-filament-feeders` kaynaklı daha yüksek `preload_length` üst sınırı

Yönetilen `v2.01.1` arşivi `tools/merge_ace_cfg.py` içerir. ForgeU1 paket yenilenirken sağlayıcının bu aracını çalıştırıp yeni şablon seçeneklerini mevcut kullanıcı `ace.cfg` dosyasına ekler.

Bu entegrasyon, donanım testi için hazırlanmış bir taslaktır. Paket yapısı, sağlama toplamı doğrulaması, kabuk sözdizimi ve sağlayıcının yönetilen kurulum sınırı testleri denetlendi. ACE yükleme, boşaltma, baskı kafası değiştirme, kurtarma ve uzun baskı davranışı bağlı bir yazıcıda hâlâ sınanmalıdır.

ACE protokolü, aygıt algılama ve multiACE arayüzü sorunlarını https://github.com/decay71/multiACE/issues. adresindeki multiACE takip sistemine bildirin. Aygıt yazılımının paketlenmesi, bileşen seçimi, aygıt izinleri ve etkinleştirme sorunlarını https://github.com/bloodf/ForgeU1/issues. adresindeki ForgeU1 takip sistemine bildirin.

`extended-multiace` kalıbı AFC profilinden ayrıdır. İkisini birleştiren kalıp yoktur.
