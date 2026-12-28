---
title: "Klipper Baskı Kancaları"
---

# Klipper Baskı Kancaları {#klipper-print-hooks}

ForgeU1, `PRINT_START`, `PRINT_END` ve `CANCEL_PRINT` için kanca sistemi eklemek üzere `fluidd.cfg` üzerinde yama uygular. Özellikler ve özel makrolar, fabrika makrolarını değiştirmeden baskı yaşam döngüsü olaylarına yanıt verebilir.

## Çalışma Biçimi {#how-it-works}

`print_hooks` yüklüyse yamalanan makro `PRINT_START` sonunda, `PRINT_END` içinde ve `CANCEL_PRINT` içinde `klippy/extras/print_hooks.py` tarafından sağlanan `RUN_PRINT_HOOKS` işlevini çağırır. Eşleşen her `gcode_macro` ayrı çalışır. Bir kanca başarısız olursa hata kaydedilir ve konsola mesaj yazılır. Sonraki kancalar, `TURN_OFF_HEATERS` veya `CANCEL_PRINT_BASE` durdurulmaz.

| Olay | Kanca öneki | Çağrılma zamanı |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | Asıl makrodan **sonra** |
| `PRINT_END` | `_PRINT_END_` | Asıl makrodan **önce** |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | `CANCEL_PRINT_BASE`, `M400` ve `TURN_OFF_HEATERS` işlemlerinden **sonra** |

`_PRINT_END_`, park etmeden ve ısıtıcıları kapatmadan önce çalışır. Böylece temizlik kancaları kapanmadan önce tamamlanabilir. `_CANCEL_PRINT_`, `CANCEL_PRINT_BASE`, `M400` ve `TURN_OFF_HEATERS` sonrasında çalışır. İptal kancaları çalıştığında ısıtıcılar kapalıdır.

Özellik Aygıt Yazılımı Yapılandırması'nda **İnce Ayarlar > Klipper Yaşam Döngüsü Kancaları** altında etkinleştirilebilir veya devre dışı bırakılabilir (`extended/klipper/01_print_hooks.cfg` içinde `[print_hooks] enabled`).

## Kanca Kaydetme {#registering-a-hook}

Klipper'ın yüklediği herhangi bir `.cfg` dosyasında eşleşen önekle bir `gcode_macro` oluşturun. Önerilen konum `extended/klipper/` dizinidir.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Mevcut makroları değiştirmeniz gerekmez. Kancalar çalışma sırasında etkin yapılandırmadan bulunur.

## Kanca Sıralaması {#hook-ordering}

Kancalar `printer.lookup_objects('gcode_macro')` üzerinden bulunur ve makro adına göre alfabetik sırayla çalıştırılır. Kancaların çalışma sırası önemliyse makro adında sayısal bir önek kullanın (örneğin `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Parametre Aktarma {#passing-parameters}

Kancalar parametre almaz. Bir kanca dilimleyiciden gelen değerlere (örneğin tabla sıcaklığına) ihtiyaç duyuyorsa bunları `printer.configfile.settings` üzerinden veya paylaşılan bir `gcode_macro` değişkeninden okuyun.

## Örnek: Kabin İçi LED {#example-cavity-led}

Baskı başladığında kabin içi LED'i yakın. Baskı bittiğinde veya iptal edildiğinde söndürün.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
