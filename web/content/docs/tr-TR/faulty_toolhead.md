---
title: "Arızalı baskı kafasını devre dışı bırakma"
---

# Arızalı baskı kafasını devre dışı bırakma {#faulty-toolhead-bypass}

Bu aygıt yazılımı, baskı kafası arızalı Snapmaker U1 yazıcılar için Aygıt Yazılımı Yapılandırması'na iki kurtarma seçeneği ekler:

- **Termistörü devre dışı bırak**: Baskı kafasında `0003-0523-0000-0002` hatası varsa ve kafanın
  MCU'su çalışıp USB üzerinden haberleştiği hâlde termistör arızalıysa kullanılır. Snapmaker'ın resmî kılavuzunu temel alır: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **MCU'yu devre dışı bırak (bağlantı yok)**: Baskı kafasının MCU'su çalışmadığında veya
  USB kablosu tamamen çıkarıldığında, Klipper kafayla hiçbir şekilde haberleşemez. Orijinal Klipper bunu tüm yazıcı için ölümcül hata sayar. Bu ayar olmadan bir baskı kafasının kartı bozulursa dört kafa da çalışmaz. Bu ayar, ilgili kafanın `[mcu]` değerini gerçek kart yerine bir yazılım benzeticisine yönlendirir (bkz. [baskı kafası MCU benzeticisi](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)). Böylece Klipper açılabilir.

## Uyarı {#warning}

Bu iki seçenek yalnızca arızalı parça değiştirilene veya yeniden bağlanana kadar yazıcının açılmasını ve kalan baskı kafalarının kullanılmasını sağlamak içindir.

- **Termistörü devre dışı bırak**: Bu ayar etkinken arızalı baskı kafasını
  ısıtmayın veya baskıda kullanmayın.
- **MCU'yu devre dışı bırak (bağlantı yok)**: Bu ayar etkinken baskı kafasının adım motoru ve ısıtıcısı
  tamamen devre dışı kalır. Kafa hareket edemez, filament süremez veya ısınamaz. **Ayarlamadan önce baskı kafasını istasyonuna oturtun veya yazıcıdan çıkarın. Bu ayar etkinse Klipper, kafayı daima park edilmiş olarak algılar.**
- Onarım tamamlandıktan sonra ayarı devre dışı bırakın.

## Yapılandırma {#configure}

1. Yazıcı ekranında Gelişmiş Mod'u etkinleştirin.
2. `http://<printer-ip>/firmware-config/` adresini açın.
3. **Ayarlar → Sorun Giderme** bölümüne gidin.
4. Etkilenen her baskı kafasının satırını kullanın:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` veya `Faulty Toolhead 4`.
5. Satırın ayarını **Normal** yerine **Termistörü Devre Dışı Bırak** (MCU çalışıyor,
   termistör arızalı) veya **MCU'yu Devre Dışı Bırak (Bağlantı Yok)** (MCU çalışmıyor veya kablosu çıkarılmış) olarak değiştirin.
6. Aygıt Yazılımı Yapılandırması, baskı kafası benzeticisini (varsa) ve
   Klipper'ı otomatik olarak yeniden başlatır.

Arızalı parçayı değiştirdikten sonra işlemi geri almak için etkilenen her baskı kafasının satırını yeniden **Normal** olarak ayarlayın.

## Termistörü devre dışı bırakmanın etkileri {#what-bypass-thermistor-changes}

Seçilen baskı kafası için bu ayar:

- Ekstrüder sıcaklığı `sensor_pin` değerini `PC5` değerine eşler
- Ekstrüderin `max_temp` değerini `999` seviyesine çıkarır
- Klipper `0` değerini reddettiği için ekstrüderin `max_power` değerini `0.000001` yapar
- İlgili nozul soğutma fanının `heater_temp` değerini `999` yapar
- İlgili nozul soğutma fanının `fan_speed` değerini `0` yapar
- Son `stepped_temp_table` girdisini `260, 0.9` değerinden `260, 0` değerine değiştirir

Baskı kafası eşlemesi:

- Baskı kafası 1 → `[extruder]` ve `[heater_fan e0_nozzle_fan]`
- Baskı kafası 2 → `[extruder1]` ve `[heater_fan e1_nozzle_fan]`
- Baskı kafası 3 → `[extruder2]` ve `[heater_fan e2_nozzle_fan]`
- Baskı kafası 4 → `[extruder3]` ve `[heater_fan e3_nozzle_fan]`

## MCU'yu devre dışı bırakmanın (bağlantı yok) etkileri {#what-bypass-mcu-disconnected-changes}

Seçilen baskı kafası için bu ayar:

- `[mcu eN]` kafasının `serial` değerini fiziksel USB seri aygıtına değil,
  onun yerine kullanılan MCU benzeticisi işlemine yönlendirir
- `[park_detector extruderN]` kafasının istasyon sensörü `pin` değerini benzeticiye yönlendirir.
  Böylece baskı kafası yazıcıdan fiziksel olarak çıkarılmış olsa bile park edilmiş görünür ("Toolhead Swapping Anomaly ... detached" hatası önlenir)
- Ekstrüderin `max_temp` değerini `999` seviyesine çıkarır
- Klipper `0` değerini reddettiği için ekstrüderin `max_power` değerini `0.000001` yapar
- İlgili nozul soğutma fanının `heater_temp` değerini `999` yapar
- İlgili nozul soğutma fanının `fan_speed` değerini `0` yapar
- Son `stepped_temp_table` girdisini `260, 0.9` değerinden `260, 0` değerine değiştirir

Baskı kafası eşlemesi:

- Baskı kafası 1 → `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Baskı kafası 2 → `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Baskı kafası 3 → `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Baskı kafası 4 → `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Benzeticinin nasıl çalıştığını öğrenmek için [baskı kafası MCU benzeticisi](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) belgesine bakın.

## Uygulama notu {#implementation-note}

Resmî kılavuzdan ve orijinal U1 `printer.cfg` dosyasından çıkarım:

- Resmî kılavuz, sıcaklık sensörü pin sonekinin `PC5` olarak değiştirilmesini söyler.
- Orijinal U1 yapılandırmaları her baskı kafası için ayrı MCU pin adları kullanır (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Bu nedenle aygıt yazılımı, seçilen baskı kafasına göre yeniden eşlemeyi `e0:PC5`, `e1:PC5`,
  `e2:PC5` veya `e3:PC5` olarak uygular.

Etkin geçersiz kılma ayarının kurulduğu konum:

```text
/oem/printer_data/config/extended/klipper/
```

Dosya adı kalıbı:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Aynı anda her baskı kafası için yalnızca bir geçersiz kılma ayarı etkindir. **Termistörü Devre Dışı Bırak** ile **MCU'yu Devre Dışı Bırak (Bağlantı Yok)** arasında geçiş yapınca diğer ayarın işaret dosyası kaldırılır. Farklı baskı kafalarında farklı ayarlar aynı anda etkin olabilir.
