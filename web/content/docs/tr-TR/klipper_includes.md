---
title: "Klipper ve Moonraker İçin Ek Yapılandırmalar"
---

# Klipper ve Moonraker İçin Ek Yapılandırmalar {#klipper-and-moonraker-custom-includes}


Fluidd veya Mainsail web arayüzü üzerinden özel Klipper ve Moonraker yapılandırma dosyaları ekleyin.

Yapılandırma dosyaları şu konumlardan otomatik olarak yüklenir:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Kullanım {#usage}

1. Fluidd veya Mainsail'i (`http://<printer-ip>`) açın
2. **Yapılandırma** sekmesine gidin
3. **extended/klipper/** veya **extended/moonraker/** klasörüne gidin
4. Özel yapılandırmanızı içeren `.cfg` dosyalarını oluşturun
5. Değişikliklerden sonra ilgili hizmeti yeniden başlatın

### Örnek: Özel Klipper Makrosu {#example-custom-klipper-macro}

`extended/klipper/custom-macros.cfg` dosyasını oluşturun:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Kamera yapılandırma örnekleri için [Kamera Desteği](camera_support.md#configuration) sayfasına bakın.

## Önemli notlar {#important-notes}

- `extended/klipper/` ve `extended/moonraker/` içindeki tüm `.cfg` dosyaları otomatik olarak dahil edilir
- Yapılandırma dosyaları yeniden başlatmadan sonra korunur
- `00_keep.cfg` yer tutucu dosyalarını değiştirmeyin veya silmeyin
- Geçersiz yapılandırma Klipper veya Moonraker'ın başlamasını engeller
- Baskıdan önce değişiklikleri dikkatle sınayın

## Yapılandırmayı Kurtarma {#configuration-recovery}

Geçersiz bir yapılandırma Moonraker'ı bozarsa (yazıcı Wi-Fi ağına bağlanamazsa) kurtarma adımları için [Aygıt Yazılımı Yapılandırması - Kurtarma ve Sıfırlama](firmware_config.md#recovery--reset) bölümüne bakın.

## Ayrıca Bakın {#see-also}

- [Klipper Baskı Kancaları](klipper_hooks.md) - Ek yapılandırmalarınızdan `PRINT_START`, `PRINT_END` ve `CANCEL_PRINT` olaylarına yanıt verin
