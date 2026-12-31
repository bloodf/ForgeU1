---
title: "Baskı sırasında baskı kafası değiştirme"
---

# Baskı sırasında baskı kafası değiştirme {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER`, devam eden bir baskıyı elle başka bir baskı kafasına taşır; örneğin beyaz PETG bir baskıyı, ilk makara bitmeden ikinci bir beyaz PETG makarasıyla tamamlamak için.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Komutu baskı sürerken veya duraklatılmışken Fluidd ya da Mainsail konsolundan gönderin. Komut:

1. Baskı sürüyorsa duraklatır. Duraklatma, baskı kafasını normal bir duraklatmadaki gibi park eder.
2. Yeni baskı kafasına eskisinin sıcaklığını verir ve eskisini kapatır.
3. Baskının geri kalanında eski kafanın bastığı her rengi yeni kafaya eşler.
4. Filament bittikten sonra fabrika otomatik yedeklemesinin yaptığı gibi devam eder: baskı kafasını değiştirir, filamenti yükleyip temizleme akışı yapar, nozulu siler ve baskıyı sürdürür.

Fabrika otomatik yedeklemesiyle (`INNER_AUTO_REPLENISH_FILAMENT`) aynı adımları kullanır; baskı kafası filament ve renge göre seçilmek yerine sizin tarafınızdan verilir.

## Parametreler {#parameters}

| Parametre | Açıklama |
|-----------|-------------|
| `EXTRUDER` | Devam edilecek baskı kafası, `0` ile `3` arası (ekranda T1 ile T4) |
| `FORCE` | `1`, filament türü veya alt türü farklı ya da ayarlanmamış bir baskı kafasına izin verir. Yeni kafa yine eskisinin sıcaklığını alır |

## Komutun reddedildiği durumlar {#when-it-refuses}

Komut şu durumlarda hiçbir şeyi değiştirmez ve hata bildirir:

- devam eden bir baskı yoksa veya baskı bitiyorsa
- filament yükleniyor veya boşaltılıyorsa
- seçilen baskı kafası zaten basıyorsa
- baskı kafasının nozul çapı veya nozul türü farklıysa
- baskı kafasında filament yoksa veya filamenti yüklü değilse
- filament türü veya alt türü farklıysa ya da ayarlanmamışsa ve `FORCE=1` verilmemişse
- komut konsol yerine bir G-code dosyasından gönderilmişse
- baskı duraklamıyorsa, örneğin hariç tutulan bir nesnenin içindeyken
