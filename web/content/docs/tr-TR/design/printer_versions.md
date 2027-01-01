---
title: "Yazıcı sürümleri"
---

# Yazıcı sürümleri {#printer-versions}

U1 iki farklı anakartla gelir. `S60klipper` ana MCU'nun yonga modelini okur ve Klipper yapılandırmasını seçer. `S99firmware-config` aynı modeli okuyup bir işaret dosyası oluşturur. Özellikler bu dosyayı kullanarak anakartları ayırt eder.

| İşaret | Ana MCU | Klipper yapılandırması | X, Y ve Z sürücüleri |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

Yonga modeli, `/home/lava/bin/systemUpgrade.sh show-model mcu0` komutunun yazdırdığı modeldir. Aygıt yazılımı dosyasının adından farklı olabilir. `printer-v1` için stok dosyanın adı `at32f403a.bin` iken bildirilen model `stm32f103xe` olabilir.

## Diğer modeller {#other-models}

Diğer modeller için işaret dosyası oluşturulmaz. Model bilgisi içeren bir uyarı günlüğe yazılır. `S60klipper` yine de o kartta Klipper'ı `printer.cfg` ile başlatır. Yeni bir anakartı desteklemek için modelini `S99firmware-config` içindeki `detect_printer_version` öğesine ve yukarıdaki tabloya ekleyin.

## İşaret dosyalarının oluşturulma zamanı {#when-the-flags-exist}

- `S99firmware-config` her başlatıldığında, web arayüzünden önce bu dosyalardan birini oluşturur. Yeniden başlatma sonrasında işaret dosyaları silinir.
- Örneğin Klipper durdurulmuş ve MCU kapalı olduğu için model okunamazsa yaklaşık 5 saniye boyunca tekrar dener.
  Tanımadığı modeller için yeniden deneme yapmaz.
- Anakartı belirleyemezse günlüğe bir uyarı yazar ve varsa önceki başlatmadan kalan işaret dosyasını korur.
- İşaret dosyası yoksa tek bir sürüme özgü özellikler gizli kalır.
- Klipper, işaret dosyaları oluşturulmadan önce başlar. Bu dosyaları `klipper.d` kancalarında kullanmayın.

## Bir özelliği anakarta bağlama {#marking-a-feature}

Özelliği yalnızca bir sürümde göstermek için `firmware-config` işlevinde `if` ayarlayın:

```yaml
if: test -e /var/run/printer-v1
```

`gd32h757` anakartına özgü özelliklerde `printer-v2` kullanın. Diğer işaretin yokluğunu değil, gerekli işaret dosyasının varlığını sınayın. Diğer koşullarla bir listede veya `any`/`all` ile birleştirin (bkz. [Firmware Config işlevleri](../development.md#firmware-config-functions)).

`if` yalnızca ayarı gizler. Ayarın daha önce oluşturduğu dosyaları kaldırmaz.

## Klipper yapılandırmasını değiştirme {#changing-the-klipper-config}

`printer.cfg` yamaları `printer_v2.cfg` dosyasına uygulanmaz. İki dosyayı da yamalayın ve pinleri her stok dosyadan ayrı ayrı alın. `extended/klipper/` içindeki dosyalar her iki anakartta da yüklenir. Bu dosyaları oluşturan ayar tek bir sürümle sınırlı değilse yalnızca iki yapılandırmada da bulunan bölümleri kullanmaları gerekir.
