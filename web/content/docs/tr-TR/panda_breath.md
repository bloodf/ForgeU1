---
title: "DragonBreath ve Panda Breath Kabin Isıtıcısı"
---

# Kabin ısıtıcısı {#chamber-heater}

Snapmaker U1, [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) kartını şu iki aygıt yazılımından biriyle kullanarak Klipper üzerinden harici kabin ısıtıcısını denetleyebilir:

- **[DragonBreath](#dragonbreath) (önerilen).** Topluluğun geliştirdiği, Panda Breath kartına yüklenen açık kaynaklı aygıt yazılımı.
  Etkin olarak bakımı yapılır, güvenlik denetimlerini aygıtta yürütür ve ForgeU1 bu seçeneği esas alır.
- **[Panda Breath](#panda-breath).** BIQU'nun fabrika çıkışı aygıt yazılımı.
  WebSocket API üzerinden denetlenir.

İki seçenekte de HEPA ve karbon hava filtreli, 300 W gücünde bir PTC kabin ısıtıcısı kullanılır. Klipper her ikisini de standart `heater_generic` olarak görür. Böylece dilimleyicinin kabin sıcaklığı komutları (`M141`/`M191`) ek ayar gerektirmeden çalışır. **Aynı anda yalnızca biri etkinleştirilebilir.**

Panda Breath kullanıyorsanız USB gerekmeden Wi-Fi üzerinden DragonBreath'e [geçebilirsiniz](#migrating-from-panda-breath-no-usb).

## Riskler ve Garanti {#risks-and-warranty}

> Bu riskler **her iki** kabin ısıtıcısı için de geçerlidir.
> Riskler belirli bir aygıttan değil, U1 kabinini yüksek sıcaklıkta çalıştırmaktan kaynaklanır.

### Garanti {#warranty}

Kabin ısıtıcısını kurup çalıştırmak, kabin içindeki sürekli çalışma sıcaklığını önemli ölçüde yükseltir. Elektronik bileşenler, motorlar ve diğer parçalar tasarım sıcaklıklarının dışında kaldığından daha hızlı yıpranır. Isıl zorlanmadan kaynaklanan hasarların garanti kapsamında karşılanması beklenmez. **Riski kabul ederek kullanın.**

### Anakartın Aşırı Isınması {#motherboard-overheating}

U1 anakartı, kabinin uzun süre yüksek sıcaklıkta kalmasına dayanacak soğutma kapasitesine sahip değildir. Anakartın aşırı ısınması nedeniyle yarıda kalan baskılar belgelenmiştir. RK3562 ana işlemci 85 °C'de termal hız kısıtlamasına başlar. Bu durum Klipper'ın gerçek zamanlı performansını düşürür ve hareket veya iletişim hatalarına yol açar.

**Kabin ısıtıcısı kullanmadan önce anakarta ek etkin soğutma uygulanmalıdır.**

MakerWorld'deki yazdırılabilir soğutma çözümleri:

- [Snapmaker U1 MCU anakartı için soğutma fanı tutucusu](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder), RK3562 ana işlemci dahil tüm anakartı soğutur (**önerilen**).
- [Snapmaker U1 sürücüleri için soğutma (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015), yalnızca adım motoru sürücülerini soğutur. RK3562 ana işlemciyi **soğutmaz** ve tek başına yeterli değildir.

Ayrıca [Snapmaker U1 fan değişikliklerine kısa bakış](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) başlıklı topluluk tartışmasında başka fan değişiklikleri ele alınıyor. Bu yöntemler henüz değerlendirilmedi.

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath), Panda Breath kartı için topluluğun geliştirdiği açık kaynaklı aygıt yazılımıdır. Aynı PTC ısıtıcıyı ve filtre fanını sürer. Sensör kontrolleri, hedef sıcaklık sınırı, ısıtıcı gücünü kısma, aşırı sıcaklıkta kapanma, soğuma sırasında hava akışı ve iletişim zaman aşımı denetimi aygıt üzerinde çalışır. Klipper'a `heater_generic` olarak bağlanır.

> ⚠️ **Güvenlik.** DragonBreath, **şebeke gerilimiyle çalışan** bir ısıtıcıyı sürer.
> **Garanti verilmez.** Arıza, aşırı ısınmaya, yangına veya hasara yol açabilir. Riski kabul ederek kullanın
> ve **asla gözetimsiz çalıştırmayın.** Ek anakart soğutması gerekir. Ayrıntılar için
> [Riskler ve Garanti](#risks-and-warranty) bölümüne bakın.

## Ön koşullar {#prerequisites}

1. **Anakart soğutması kurun.** [Riskler ve Garanti](#risks-and-warranty) bölümüne bakın.
2. **DragonBreath aygıt yazılımı yüklenmiş ve ağınıza bağlanacak şekilde yapılandırılmış** bir Panda Breath kartı gerekir.
   [Aygıt kurulumu](#device-setup) bölümüne bakın veya mevcut Panda Breath kartınızı [DragonBreath'e geçirin](#migrating-from-panda-breath-no-usb).
3. DragonBreath aygıtı için **sabit DHCP adresi** ayırın.
   Klipper her baskıda aygıta IP adresiyle bağlanır, bu yüzden adres değişmemelidir.

## Etkinleştirme {#enabling}

`http://<printer-ip>/firmware-config/` adresindeki Aygıt Yazılımı Yapılandırması web arayüzünde **Entegrasyonlar → PandaBreath / DragonBreath Kabin Isıtıcısı** bölümünü açın ve **DragonBreath (Önerilen)** seçeneğini seçin.

Arayüz sizden şunları ister:

- Uyarıyı okuyup **`I UNDERSTAND`** yazarak kabul edin.
- DragonBreath aygıtının **IP adresini** girin.

Etkinleştirme, Klipper yapılandırmasını yazar ve Klipper'ı yeniden başlatır. Aygıtta **değişiklik yapmaz**. DragonBreath yazıcı bağlantısını kendisi sürdürdüğünden aygıt yazılımı önceden yüklenmiş, aygıt da yapılandırılmış olmalıdır. [Kullanım](#usage) bölümüne bakın.

> Panda Breath etkinken DragonBreath etkinleştirilemez.
> Önce ayarı **Devre dışı** yapın veya
> [DragonBreath'e Geçiş](#migrating-from-panda-breath-no-usb) işlemini kullanın.

![DragonBreath kabin ısıtıcısı ayarı](screenshots/dragonbreath-setting.png)

## Panda Breath'ten Geçiş (USB Gerektirmez) {#migrating-from-panda-breath-no-usb}

Panda Breath zaten yapılandırılmışsa Aygıt Yazılımı Yapılandırması'ndaki **DragonBreath'e Geç** işlemi, USB bağlantısı veya elle yükleme gerektirmeden aygıtı Wi-Fi üzerinden dönüştürür:

1. Pakette bulunan DragonBreath aygıt yazılımını kartın **etkin olmayan** OTA bölümüne yükler
   ve aygıtı bu bölümden yeniden başlatır. Fabrika yazılımı diğer bölümde kaldığı için **geri dönülebilir**.
2. Wi-Fi ve Moonraker ayarları, ilk açılışta fabrika yapılandırmasından **devralınır**.
   Böylece aygıtı yeniden yapılandırmadan ağınıza bağlayabilirsiniz.
3. Panda Breath bağlantısı kaldırılır.
   Yerine DragonBreath Klipper yapılandırması yazılır.

![DragonBreath'e Geç](screenshots/dragonbreath-migrate.png)

Geri dönmek için aygıtı fabrika yazılımının bulunduğu bölümden başlatın. Aygıtta **Ayarlar → Bakım → Etkin olmayan bölümden başlat** yolunu izleyin. Bir sonraki DragonBreath güncellemesi o bölümün üzerine yazana kadar çalışır.

## Aygıt Kurulumu {#device-setup}

Geçiş yapmıyorsanız aygıtı doğrudan kurun:

1. **DragonBreath'i yükleyin.** Panda Breath'in **fabrika yazılımındaki** web arayüzünde **Aygıt Yazılımı
   Güncellemesi** bölümünü açın ve [DragonBreath sürümlerinden](https://github.com/plastikman/DragonBreath/releases) `dragonbreath-<version>.bin` dosyasını yükleyin. Fabrika yazılımı dosyayı etkin olmayan bölüme yazar ve aygıtı bu bölümden başlatır.
2. **Wi-Fi.** DragonBreath, ilk açılışta Wi-Fi kimlik bilgilerini fabrika yapılandırmasından devralır.
   Bağlanamazsa (örneğin ağ değişmişse) **`DragonBreath_XXXX`** adlı erişim noktasını açar (parola **`987654321`**). Bağlandığınızda kurulum sayfası otomatik açılır. Sayfayı `http://192.168.4.1` adresinden de açabilirsiniz.
3. **Denetim kaynağı.** Aygıtın **`/setup`** sayfasında (erişim noktası portalında da bulunur)
   **Denetim kaynağı** olarak **Klipper / Moonraker** seçeneğini (varsayılan) belirleyin ve yazıcınızın Moonraker sunucusunu girin. Aynı anda yalnızca bir kaynak (Klipper / Moonraker, Bambu, Home Assistant veya Klipper-MQTT) seçilebilir.
4. **Sabit DHCP.** Aygıtın IP adresini ayırın.
   Klipper her baskıda aygıta IP adresiyle bağlanır.

Aygıt belgelerinin tamamı için [DragonBreath deposuna](https://github.com/plastikman/DragonBreath) bakın.

## Yapılandırma Dosyası {#configuration-file}

Etkinleştirme, sizin yönetebileceğiniz bir bağlantı yapılandırması yazar:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

IP adresini veya bağlantı noktasını değiştirmek için dosyayı Fluidd, Mainsail veya SSH üzerinden düzenleyin. Ardından Klipper'ı yeniden başlatın:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` yalnızca aygıtta bir **denetim belirteci** ayarladıysanız gerekir. Belirteç aygıtın NVS belleğinde saklanır.
  Klipper belirteci `X-DragonBreath-Auth` başlığıyla gönderir. Belirteç ayarlamadıysanız ilgili satırı yorum olarak bırakın.
- Isıtıcı, **aygıt yazılımının yönettiği** bir dosyada tanımlanır
  (`dragonbreath_heater.cfg`). Dosya otomatik olarak dahil edilir. **Dosyayı düzenlemeyin.** Aygıt yazılımı yükseltmelerinde üzerine yazılır. Ayarlanabilen kabin hedefini **70 °C** ile sınırlar. DragonBreath aygıt yazılımı bu sınırı zorunlu kılar.

## Kullanım {#usage}

DragonBreath, Fluidd ve Mainsail'de kabin ısıtıcısı (`heater_generic dragonbreath`) ve filtreleme anahtarı olarak görünür. Standart G kodlarını kullanın:

| Komut | Etki |
|---------|--------|
| `M141 S45` | Kabin hedefini 45 °C yapar |
| `M191 S45` | Kabin hedefini 45 °C yapar ve bu sıcaklığa ulaşılmasını bekler |
| `M141 S0` | Kabin ısıtmasını kapatır |

Kabin sıcaklığını dilimleyicideki filament profilinde her zamanki gibi ayarlayın. Başlangıç G kodundaki `M141`/`M191` komutları otomatik işlenir. Başlangıç makrosu örnekleri, tabla ve kabin ısıtma sırası ve OrcaSlicer'daki komut sıralaması sorunu için [Kabin Isıtıcısını Kullanma](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) bölümüne bakın.

**Filtre fanı.** Fan bir açma kapama çıkışıdır (`output_pin dragonbreath_filter`). Açmak için `SET_PIN PIN=dragonbreath_filter VALUE=1`, kapatmak için `VALUE=0` kullanın. Güvenlik için aygıt, ısıtma veya soğuma sırasında fanın **açılmasına** izin vermez. Fanı **kapatmaya** her zaman izin verilir.

**Denetimin çalışma biçimi.** Ayrı otomatik ve elle denetim modları yoktur. Klipper hedefi iletir ve aygıta düzenli olarak bağlantının sürdüğünü bildirir. DragonBreath hedef sıcaklığı kendi denetleyicisiyle korur. **Klipper durur veya çökerse iletişim denetimi ısıtıcıyı kapatır ve yeniden açılmasını kilitler.** Kabin, dilimleyicinin veya makroların verdiği komutları izler. Arıza durumunda güvenliği aygıt sağlar.

### Aygıt Komutu {#native-command}

| Komut | Açıklama |
|---------|-------------|
| `DRAGONBREATH_RESET` | DragonBreath aygıtında kilitli kalan arıza durumunu temizler |

## Devre Dışı Bırakma {#disabling}

**Entegrasyonlar → PandaBreath / DragonBreath Kabin Isıtıcısı → Devre dışı** seçeneğini seçin. Klipper yapılandırması kaldırılır ve Klipper yeniden başlar. Aygıtın yazılımı aynı kalır. Kartı fabrika yazılımından başlatmak için [Panda Breath'ten Geçiş](#migrating-from-panda-breath-no-usb) bölümüne bakın.

## Sorun giderme {#troubleshooting}

**Klipper ısıtıcı hatası veya `verify_heater` hatası gösteriyor.** DragonBreath yavaş ısınır ve sıcaklığı 1 °C adımlarla bildirir. Yönetilen yapılandırmada `verify_heater` için daha geniş toleranslar kullanılır. Hata sürerse yazıcıyla aygıt arasındaki Wi-Fi bağlantısını denetleyin.

**Aygıta ulaşılamıyor.** Sabit bir DHCP adresi ayırın ve `dragonbreath.cfg` içinde IP adresini kullanın. mDNS güvenilir çalışmayabilir.

**Isıtıcı baskı sırasında kapandı ve kilitlendi.** Klipper bağlantısından bir süre bildirim gelmeyince aygıtın iletişim denetimi ısıtıcıyı kapatır. Wi-Fi bağlantısının kararlılığını kontrol edin. Ardından kilitli arıza durumunu `DRAGONBREATH_RESET` ile temizleyin.

**Aygıta erişilemiyor veya ağ bağlantısı kayboldu.** Ağ ve yapılandırma bilgilerini silip kurulum erişim noktasına dönmek için aygıttaki **Power ve Auto düğmelerini 5 sn basılı tutun**. Aygıt yazılımı korunur ve ısıtıcı kapatılır.

**Yüksek sıcaklıkta uzun süren baskılarda baskı başarısız oluyor veya yazıcı yeniden başlıyor.** Bu, anakartın aşırı ısındığını gösterir. [Anakartın Aşırı Isınması](#motherboard-overheating) bölümüne bakın.

---

# Panda Breath {#panda-breath}

**Fabrika** aygıt yazılımını çalıştıran [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) aygıtını bağlar. ForgeU1, tersine mühendislikle çözümlenen Panda Breath WebSocket API'sini kullanır ve aygıtı Klipper'a standart `heater_generic` olarak sunar. Böylece dilimleyicinin kabin sıcaklığı komutları (`M141`/`M191`) ek ayar gerektirmeden çalışır.

> Yeni aygıt kuruyorsanız veya bakımı süren seçeneği istiyorsanız
> [DragonBreath](#dragonbreath) kullanın.

## Ön koşullar {#prerequisites-1}

1. **Anakart soğutması kurun.** [Riskler ve Garanti](#risks-and-warranty) bölümüne bakın.
2. **v1.0.3 veya v1.0.4** aygıt yazılımını çalıştıran Panda Breath gerekir.
   v1.0.4 yalnızca isteğe bağlı bir Home Assistant MQTT arayüzü ekler. Bu entegrasyonun kullandığı WebSocket denetimi değişmediği için iki sürüm de burada aynı şekilde çalışır.
3. Yönlendiricinizde hem yazıcı hem Panda Breath aygıtı için **sabit DHCP adresi** ayırın.
   Yazıcının IP adresi kurulum sırasında Panda Breath aygıtına kaydedilir ve yeniden başlatınca değişmemelidir. Klipper her baskıda Panda Breath'e IP adresiyle bağlanır.
4. Etkinleştirmeden önce Panda Breath'in gücünü kesip yeniden verin ve en az 5 saniye bekleyin.

## Etkinleştirme {#enabling-1}

Aygıt Yazılımı Yapılandırması web arayüzünde **Entegrasyonlar → PandaBreath / DragonBreath Kabin Isıtıcısı → Panda Breath** altında etkinleştirin.

Kurulum sırasında web arayüzü Panda Breath'in IP adresini ister ve aygıtı yazıcıyla otomatik eşleştirir.

Panda otomatik modu, Klipper denetiminde kabini hedef sıcaklığa kadar ısıtır. Ardından sıcaklığı korumayı ve soğutmayı Panda'nın kendi otomatik moduna devreder (aygıt yazılımı v1.0.3 veya v1.0.4 gerekir). Yalnızca `heater_generic` kullanan eski **Elle Denetim** modu da vardır ancak gizlidir. Baskı sırasında aygıta veya ağa erişim kesilirse daha az güvenlidir ve önerilmez.

## Yapılandırma Dosyası {#configuration-file-1}

Etkinleştirdikten sonra yapılandırma dosyası şu konuma yazılır:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

IP adresini veya bağlantı noktasını değiştirmek için dosyayı Fluidd, Mainsail veya SSH üzerinden doğrudan düzenleyin:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Kaydettikten sonra Klipper'ı yeniden başlatın.

## Kullanım {#usage-1}

Panda Breath, etkinleştirildikten sonra Fluidd ve Mainsail'de kabin ısıtıcısı olarak görünür. Denetlemek için standart G kodu komutlarını kullanın:

| Komut | Etki |
|---------|--------|
| `M141 S45` | Kabin hedefini 45 °C yapar |
| `M191 S45` | Kabin hedefini 45 °C yapar ve bu sıcaklığa ulaşılmasını bekler |
| `M141 S0` | Kabin ısıtmasını kapatır |

Dilimleyicide filament profilinin kabin sıcaklığını her zamanki gibi ayarlayın. Başlangıç G kodundaki `M141`/`M191` komutları otomatik işlenir.

### Tabla ve Kabini Birlikte Isıtma {#heating-the-bed-and-chamber-together}

Kabin ısınırken tablayı da ısıtmak için yazıcının başlangıç G kodunda önce tabla ısıtmasını başlatın. Ardından bekleme yapmayan `M141` ile kabin hedefini ayarlayın:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature`, OrcaSlicer'ın kabin sıcaklığı yer tutucusudur. `M191` bekleme yapar, dolayısıyla kabin ısınana kadar sonraki komutlar çalışmaz. G kodunuzda bu satırlardan önce `M191` varsa onu dilimleyici eklemiştir. Filament profilindeki kabin sıcaklığı denetimini kapatın. Aksi durumda kabin ısınana kadar tabla ısıtması başlamaz.

### Soğumayı Bekleme {#waiting-for-cool-down}

Baskı başladığında kabin hedeften sıcaksa `M191`, kabinin soğumasını bekler. Hemen başlamak için Aygıt Yazılımı Yapılandırması'nda **Entegrasyonlar → Panda Breath Soğuma Beklemesi** ayarını **Devre dışı** yapın. Bu ayar Panda Breath etkinken görünür. Kabinin ısınmasını bekleme davranışı değişmez.

PLA gibi malzemeler sıcak kabinde yumuşayıp nozulu tıkayabilir. Bu malzemelerle kabin ısıtmalı bir baskının hemen ardından baskı alacaksanız beklemeyi açık bırakın.

### Aygıt Komutları {#native-commands}

Aygıtı doğrudan denetlemek için ek komutlar:

| Komut | Parametreler | Açıklama |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Panda'nın kendi otomatik modunu etkinleştirir veya devre dışı bırakır |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Aygıtın filament kurutma döngüsünü başlatır |
| `PANDA_BREATH_DRY_STOP` | — | Sürmekte olan kurutma döngüsünü durdurur |

## Devre Dışı Bırakma {#disabling-1}

**Entegrasyonlar → PandaBreath / DragonBreath Kabin Isıtıcısı → Devre dışı** yoluyla devre dışı bırakın. Aygıtın yazıcıyla eşleştirmesi otomatik olarak kaldırılır ve yapılandırma dosyası silinir.

## Sorun giderme {#troubleshooting-1}

**Klipper ısıtıcı hatası veya verify_heater hatası gösteriyor**

Panda Breath, sıcaklığı 1 °C adımlarla bildiren yavaş bir harici ısıtıcıdır. Varsayılan `verify_heater` yapılandırması yanlış alarmları önlemek için sıcaklık artışını denetleme ve hata sürelerini daha geniş tutar. Hatalar sürerse yazıcıyla Panda Breath aygıtı arasındaki Wi-Fi bağlantısını denetleyin.

**`PandaBreath.local` adresindeki aygıta ulaşılamıyor**

mDNS ad çözümleme güvenilir çalışmayabilir. Sabit bir DHCP adresi ayırın ve IP adresini doğrudan `panda_breath.cfg` içinde kullanın.

**Yüksek sıcaklıkta uzun süren baskılarda baskı başarısız oluyor veya yazıcı yeniden başlıyor**

Bu, anakartın aşırı ısındığını gösterir. Soğutma çözümleri için [Anakartın Aşırı Isınması](#motherboard-overheating) bölümüne bakın.

---

## İlgili belgeler {#related-documentation}

- [Aygıt Yazılımı Yapılandırması](firmware_config.md) - Kabin ısıtıcısını web arayüzündeki Entegrasyonlar bölümünden etkinleştirin
- [Klipper ve Moonraker İçin Ek Yapılandırmalar](klipper_includes.md) - Oluşturulan `dragonbreath.cfg` / `panda_breath.cfg` dosyalarını özelleştirin
- [DragonBreath](https://github.com/plastikman/DragonBreath) - Aygıt yazılımı, güvenlik denetimleri ve kurulum
- [Kabin Isıtıcısını Kullanma](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) - Denetim adımları ve dilimleyicinin başlangıç G kodu için yönergeler
