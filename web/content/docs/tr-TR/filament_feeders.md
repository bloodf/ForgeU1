---
title: "Filament besleyiciler"
---

# Filament besleyiciler {#filament-feeders}

U1'in kullandığı filament besleyici düzenini seçer. Düzenler arasındaki ana fark **ön yükleme uzunluğudur**. Bu değer, filament takıldığında besleyicinin filamenti baskı kafasına doğru ne kadar ittiğini belirler. Fabrika değeri 950 mm'dir ve U1'in dahili besleyicilerine uygundur. Besleyiciler baskı kafasından daha uzağa taşındığında daha uzun bir ön yükleme gerekir. Aksi halde filament baskı kafasına ulaşamaz.

Daha uzun yollar için `klippy/extras/filament_feed.py` içindeki `preload_length` üst sınırı 1500 mm'den 2500 mm'ye yükseltilir. Bu değişiklik her zaman uygulanır. Fabrika varsayılanı 950 mm olarak kaldığından daha uzun değer ayarlanana kadar davranışı etkilemez.

## Yapılandırma {#configuration}

Besleyici düzenini Aygıt Yazılımı Yapılandırması web arayüzünde **Snapmaker Bileşenleri → Filament Besleyicileri** bölümünden seçin:

| Seçenek | Ön yükleme uzunluğu | Kullanım |
|---|---|---|
| Varsayılan | 950 mm (fabrika) | U1'in dahili besleyici yerleşimi |
| BIQU PopStation mini | 2000 mm | [BIQU PopStation mini](#biqu-popstation-mini) içine kurulu besleyiciler |

**Varsayılan** dışında bir seçenek seçildiğinde `extended/klipper/` içine bir yapılandırma dosyası sembolik bağlantıyla eklenir. Dosya hem `[filament_feed left]` hem `[filament_feed right]` için `preload_length` değerini değiştirir. Ardından Klipper yeniden başlar. `printer.cfg` değiştirilmez. Bu özelliği içermeyen bir aygıt yazılımına dönerseniz bağlantı sonraki açılışta otomatik silinir.

> **Varsayılan dışı seçeneği yalnızca eşleşen donanım kuruluysa seçin.**
> Fabrika besleyici yerleşiminde daha uzun ön yükleme, filamenti baskı kafasına
> fazla kuvvetle itebilir.

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/), U1'in altına yerleştirilen bir filament saklama ve besleme istasyonudur. U1'in besleyicileri istasyonun çekmecesine taşınır.

BIQU kurulum kılavuzu SSH ile bağlanmanızı, `touch /oem/.debug` işlemini yapmanızı, `filament_feed.py` içindeki sınırı 2500'e çıkarmanızı ve `printer.cfg` içinde `preload_length: 2000` ayarını yapmanızı ister. Fabrika aygıt yazılımı güncellemeleri bu değişikliklerin üzerine yazar. ForgeU1 ile bu adımları atlayıp **Snapmaker Bileşenleri → Filament Besleyicileri → BIQU PopStation mini** seçeneğini seçin.

## Özel Ön Yükleme Uzunluğu {#custom-preload-length}

Seçeneklerden hiçbiri filament yoluna uymuyorsa **Filament Besleyicileri** ayarını **Varsayılan** olarak bırakın. Fluidd veya Mainsail üzerinden `extended/klipper/` içine kendi dosyanızı ekleyin. [Klipper İçin Ek Yapılandırmalar](klipper_includes.md) bölümüne bakın:

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

600 ile 2500 arasındaki değerler kabul edilir. Kaydettikten sonra Klipper'ı yeniden başlatın.

## Sorun giderme {#troubleshooting}

**Filament baskı kafasına ulaşmadan duruyor:** **Filament Besleyicileri** ayarının donanımınızla eşleştiğini denetleyin. Özel dosya kullanıyorsanız `extended/klipper/` içinde bulunduğunu ve `.cfg` uzantılı olduğunu doğrulayın.

**Klipper `preload_length` hatasıyla başlamıyor:** Değer 600–2500 mm aralığının dışındadır.
