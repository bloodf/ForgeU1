---
title: "AFC-Lite Uyumluluk Katmanı"
---

# AFC-Lite Uyumluluk Katmanı {#afc-lite-stub-implementation}

**DENEYSEL:** Bu özellik deneyseldir ve önceden haber verilmeden kaldırılabilir.

## Genel bakış {#overview}

Fluidd ve Mainsail'de AFC panellerini göstermek için [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) eklentisini taklit eden küçük bir uyumluluk katmanıdır. Yalnızca durum bildirir. AFC donanımını doğrudan denetlemez.

## Amaç {#why-this-exists}

U1 ekstrüderlerini `Fluidd/Mainsail` arayüzünden yönetmeyi sağlar.

## Özellikler {#what-it-provides}

**Durum entegrasyonu:**

- Fluidd ve Mainsail arayüzleri için AFC uyumlu durum uç noktaları
- U1'in 4 ekstrüderini AFC kanallarına eşler (E0–E3)
- `print_task_config` üzerinden filament bilgilerini gösterir
- Fluidd'nin baskı başlatma penceresinde her baskı kafası için kanal seçimi (Moonraker
  `filament_weights` ve `filament_colors` üst verilerini bildirir. Güncellemeden önce yüklenen dosyaların üst verilerini yeniden tarayın)

**Makrolar:**

- `CHANGE_TOOL` - `AUTO_FEEDING` komutunu saran makro
- `LANE_UNLOAD` - `AUTO_FEEDING UNLOAD=1` komutunu saran makro
- `SET_COLOR` - `SET_PRINT_FILAMENT_CONFIG` komutunu saran makro
- `SET_MATERIAL` - `SET_PRINT_FILAMENT_CONFIG` komutunu saran makro
- `SET_MAP` - `SET_PRINT_EXTRUDER_MAP` komutunu saran makro

## Sınırlamalar {#limitations}

**Desteklenmeyenler:**

- Spoolman entegrasyonu (gelecek sürümler için planlanıyor)
- Filament takibi ve veritabanları
- Filament bitişi için kanal yapılandırması
- Tek ekstrüderi birden fazla mantıksal baskı kafasına eşleme
- AFC donanımı (dağıtıcılar, tamponlar ve fiziksel aygıtlar)

**Teknik sınırlamalar:**

- AFC.cfg yapılandırma ayarları AFC-Lite için geçerli değildir
- RFID ile yüklenen filamentin rengini, malzemesini veya diğer özelliklerini AFC üzerinden değiştirmek desteklenmez ve hata verir
- Ağırlık değiştirilemez ve 1000 g olarak sabitlenmiştir
- Filament bitişi için kanal değişikliği desteklenmez
- Tüm filament işlemleri U1'in yerleşik `AUTO_FEEDING` işlevini kullanır
- Yalnızca durum bildirir, AFC donanımını denetlemez

## Etkinleştirme ve Devre Dışı Bırakma {#enablingdisabling}

> **AFC Lite ve tam AFC-Klipper-Add-On eklentisi aynı anda etkin olamaz.**
> Tam eklentiyi etkinleştirmek önce AFC Lite'ı kapatır.
> Tam eklenti etkinken AFC Lite'ı etkinleştirme isteği reddedilir.
> Önce tam eklentiyi devre dışı bırakın.

Fluidd veya Mainsail ayarlarında **Entegrasyonlar > Fluidd/Mainsail ile AFC Lite** altında veya elle etkinleştirin:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Devre dışı bırakmak için:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Örnekler {#examples}

**Snapmaker Orca eşitlemesi:**

![AFC Snapmaker Orca eşitlemesi](images/afc_snpamaker_orca.gif)

**Baskı kafalarını yeniden eşleme:**

![AFC baskı kafalarını yeniden eşleme](images/afc_tools.gif)

## Ayrıca Bakın {#see-also}

- [Spoolman Entegrasyonu](spoolman.md) - SpoolLink bileşeni üzerinden otomatik makara arama, kart UID eşleştirmesi ve etkin makara takibi
