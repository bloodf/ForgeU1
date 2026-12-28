---
title: "Eksen Diklik Düzeltmesi"
---

# Eksen Diklik Düzeltmesi {#skew-correction}

U1 için Klipper derlemesi, Klipper'ın `skew_correction` modülünü içerir ([Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper) deposunda `klippy/extras/skew_correction.py`). Genişletilmiş aygıt yazılımıyla bu modülü `extended/klipper/` üzerinden etkinleştirebilir ve her baskının başında bir [baskı kancasıyla](klipper_hooks.md) yükleyebilirsiniz.

## Ölçüm {#measure}

`extended/klipper/skew_correction.cfg` dosyasını yalnızca bu satırla oluşturun ve Klipper'ı yeniden başlatın:

```cfg
[skew_correction]
```

Bu işlem modülü düzeltme uygulamadan yükler ve eksen dikliği komutlarını ekler. Klipper'ın [eksen dikliği düzeltme kılavuzunda](https://www.klipper3d.org/Skew_Correction.html) açıklandığı gibi bir kalibrasyon karesi yazdırın ve köşegenleri `AC` ve `BD` ile `AD` kenarını kumpasla ölçün. Ardından konsolda şu komutu milimetre cinsinden ölçümlerinizle çalıştırın:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Eksenlerin dik açıdan sapmasını radyan ve derece cinsinden gösterir. Ayarları değiştirmez.

## Yapılandırma {#configure}

Aynı dosyaya, `xy_skew` içinde radyan cinsinden değeri içeren bir profil ve kancaları ekleyin:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Klipper'ı yeniden başlatın. Düzeltme `PRINT_START` sonundan `PRINT_END` veya `CANCEL_PRINT` başlangıcına kadar etkindir. Denetlemek için baskı sırasında `GET_CURRENT_SKEW` çalıştırın.

## Notlar {#notes}

- Kancada `SET_SKEW XY=...` yerine `SKEW_PROFILE LOAD` kullanın. U1 modülünde `SET_SKEW XY=...`, `gcode_move` konumunu sıfırlamaz. Bu nedenle `X` ve `Y` eksenlerinin ikisini birden belirtmeyen sonraki hareket, baskı kafasını X ekseninde kaydırabilir. `SKEW_PROFILE LOAD` ve `SET_SKEW CLEAR=1` konumu sıfırlar
- `extruder.py` içindeki baskı kafası değişimlerinde kafa `toolhead.manual_move` ile hareket eder. Bu işlem `gcode_move` dönüşümlerini atladığından bu hareketlere düzeltme uygulanmaz
- Baskı hatasında `[virtual_sdcard]`, `CANCEL_PRINT` komutunu çalıştırır (`fluidd.cfg` içinde `on_error_gcode`). Böylece iptal kancası düzeltmeyi temizler. Baskı duraklatıldığında düzeltme korunur
- Yeniden ölçmek için `_PRINT_START_SKEW` makrosunu kaldırın, Klipper'ı yeniden başlatın ve kalibrasyon karesini yazdırın

## Ayrıca bakın {#see-also}

- [Klipper ve Moonraker İçin Ek Yapılandırmalar](klipper_includes.md)
- [Klipper Baskı Kancaları](klipper_hooks.md)
