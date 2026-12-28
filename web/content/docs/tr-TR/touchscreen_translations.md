---
title: "Dokunmatik Ekran Çevirileri"
---

# Dokunmatik Ekran Çevirileri {#touchscreen-translations}

Hazır bir çeviri seçin veya kendi dokunmatik ekran metinlerinizi ve hata mesajlarınızı yükleyin. Yazıcı varsayılan olarak fabrika dillerini kullanır.

| Seçenek | Dil |
|---|---|
| `stock` | Fabrika aygıt yazılımının dilleri (varsayılan) |
| `pl-PL` | Polski (Lehçe) |
| `it-IT` | Italiano (İtalyanca) |
| `pt-PT` | Português (Portekiz Portekizcesi) |

## Dil Seçme {#selecting-a-language}

1. [U1 Studio'yu](firmware_config.md) açın.
2. Snapmaker Bileşenleri altında **Dokunmatik Ekran Dili** menüsünden dili seçin.
   Dokunmatik ekran arayüzü yeniden başlar.
3. Dokunmatik ekranda İngilizceyi seçin. Ekran artık seçtiğiniz dili gösterir.

Dili [SSH](ssh_access.md) üzerinden `extended/extended2.cfg` içinde elle de ayarlayabilirsiniz. Ardından yazıcıyı yeniden başlatın:

```ini
[components]
gui_language: pl-PL
```

## Dil Yükleme {#uploading-a-language}

1. `/home/lava/resource/locales/en-GB.json` konumundaki fabrika İngilizcesi dosyalarını
   ve `/home/lava/resource/text/exception_en-GB.json` dosyasını temel alın. Özgün İngilizce metinleri almak için dosyaları kopyalamadan önce **Fabrika dillerini kullan** seçeneğini seçin.
2. Dosyalarınızı `<code>.json` ve `exception_<code>.json` olarak adlandırın.
   İkisinde de aynı dil etiketini kullanın. Örnekler: `cs-CZ` ve `sr-Latn-RS`. İngilizcenin (`en-GB`) ve hazır çevirilerin üzerine yazılamaz. U1 Studio'da gösterilecek adı dokunmatik ekran dosyasındaki `language_name` alanına yazın.
3. U1 Studio ayarlarında **Dokunmatik ekran dil dosyaları** bölümünü açın. İki dosyayı da seçip
   **Dil dosyalarını yükle** seçeneğine, ardından kayıtlı dil için **Etkinleştir** düğmesine basın. Dokunmatik ekran yeniden başlar. Dokunmatik ekranda İngilizceyi seçin.

Benzersiz anahtarlara, fabrika dosyasındaki değer türlerine ve her dizgede aynı sayıda `#` ve `%` yer tutucusuna sahip UTF-8 JSON kullanın. Dosya başına sınır 256 KiB'dir. Her dosyada fabrika metin girdilerinin en az yarısını sağlayın. Eksik girdiler için geçerli fabrika İngilizcesi kullanılır. En fazla 32 dil yükleyip saklayabilirsiniz.

Etkin bir yüklemeyi değiştirmeden önce başka bir dil seçin veya **Fabrika dillerini kullan** seçeneğini seçin. Etkin bir yüklemeyi silmek önce fabrika dillerine döner. **Etkin Baskıları Koru** ayarı, baskı sürerken veya duraklatılmışken dil değiştirmeyi ve silmeyi engeller.

U1 Studio'yu açamıyorsanız [kurulum kılavuzundaki](install.md) USB `extended-recover.txt` veya `full-recover.txt` işlemini kullanın. Kurtarma, dil seçimini fabrika ayarına döndürür. Yüklenen dosyalar diskte kalır ve daha sonra yeniden seçilebilir.

## Sınırlar {#limits}

- Seçilen dil yalnızca İngilizcenin yerini alır.
  Diğer fabrika dilleri değişmez. Yüklenen dili görmek için dokunmatik ekranda İngilizceyi seçin.
- Çeviri yalnızca Snapmaker'ın fabrika arayüzüne uygulanır.
  [HelixScreen](helixscreen.md), web arayüzleri ve diğer uygulamalar bu çeviriyi kullanmaz. Dokunmatik arayüz olarak HelixScreen seçili olduğu sürece ayar etkisizdir.
- [Anlık bildirimler](notifications.md) hata mesajlarını aynı İngilizce dosyasından alır.
  Bu yüzden bildirimler de seçilen dilde gönderilir.
- Yüklenen dillerin çoğu fabrika Roboto yazı tiplerini kullanır. `ar-SA` ve `ro-RO` etiketleri,
  Arapça ve Rumence için paketteki yazı tiplerini kullanır. Desteklenmeyen başka karakterler yanlış görüntülenebilir.

## Dil Ekleme {#adding-a-language}

Çeviri katkılarını çekme isteği olarak gönderebilirsiniz. Özelliğin çalışma biçimi ve dil ekleme veya güncelleme adımları [genişletme katmanının README dosyasında](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md) açıklanır.

## Katkıda Bulunanlar {#credits}

Mekanizmayı ve Lehçe çeviriyi xtronets hazırladı ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). İtalyanca ve Portekizce çeviriler u1lab'a aittir ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). Dil yükleme özelliği ve ek yazı tipleri kaynak projenin [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) değişikliğini temel alır.
