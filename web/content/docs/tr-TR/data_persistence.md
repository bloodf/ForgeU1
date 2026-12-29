---
title: "Veri kalıcılığı"
---

# Veri kalıcılığı {#data-persistence}

Snapmaker aygıt yazılımı, kararlılığı korumak için varsayılan olarak yeniden başlatmada tüm sistem değişikliklerini sıfırlar.

## USB aygıt kuralları {#usb-device-rules}

USB hub veya seri bağlantı adaptörü için sistem kalıcılığını ve dokunmatik ekranın hata ayıklama modunu kapalı tutun. `/oem/printer_data/config/extended/udev.d/` dizinini oluşturup oraya adı `.rules` ile biten bir düz metin dosyası kaydedin. Aşağıdaki satırlardan birini veya ikisini kullanın. `2148` ve `7022` yerine hub'ın dört basamaklı, küçük harfli onaltılık üretici ve ürün kimliklerini yazın.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

İlk satır, eşleşen USB aygıtlarının otomatik askıya alınmasını devre dışı bırakır. İkinci satır, `lava` grubuna USB seri bağlantı noktaları için okuma ve yazma izni verir. Boşlukları, alan sırasını ve tırnak işaretlerini aynen koruyun. Boş satırlara ve `#` ile başlayan yorumlara izin verilir. Her biri en fazla 4096 bayt olan en çok 16 normal dosya ve toplamda en çok 16 farklı kural kullanın. Bağlantı, çalıştırılabilir komut veya başka kural bulunursa kural kümesinin tamamı atlanır.

Yazıcı boştayken Aygıt Yazılımı Yapılandırması'nda **Ayarlar > İnce Ayarlar > USB aygıt kuralları** seçeneğini etkinleştirin ve yeniden başlatın. Ayar başlangıçta devre dışıdır. Etkinleştirdiğinizde dosyalar denetlenir ve `/oem/.persist_udev` ayarlanır. Her açılışta Klipper başlamadan dosyalar yeniden denetlenir ve kurallar `/run/udev/rules.d/` konumuna yazılır. Değişiklikler ve devre dışı bırakma, yeniden başlatınca uygulanır. USB kurtarma ve sorun giderme sıfırlamaları bu işareti kaldırır.

## Sistem kalıcılığını etkinleştirme {#enable-system-persistence}

`/etc` üzerindeki sistem değişikliklerini (SSH parolaları, yetkili anahtarlar vb.) kalıcı kılmak için:

```bash
touch /oem/.debug
```

Sistemi değişiklik yapılmamış hâline döndürmek için:

```bash
rm /oem/.debug
reboot
```

## Yazıcı verileri {#printer-data}

`/home/lava/printer_data` dizini `/oem/.debug` değerinden bağımsız olarak her zaman korunur.

## SSH anahtarları {#ssh-keys}

SSH anahtarları `/oem/.debug` değerinden bağımsız olarak yeniden başlatmalarda ve aygıt yazılımı güncellemelerinde korunur:

- `/oem/dropbear/`, `root` kullanıcısının yetkili anahtarlarını ve ed25519 ana makine anahtarını tutar. Bu dizini yalnızca `root` açabilir
- `/oem/printer_data/dropbear/authorized_keys_lava`, `lava` kullanıcısının yetkili anahtarlarını tutar

Önceki sürümler bunların tümünü `/oem/printer_data/dropbear/` içinde saklıyordu. `root` anahtarları ve ana makine anahtarı, güncellemeden sonra SSH ilk kez başlatıldığında bir kez `/oem/dropbear/` konumuna taşınır. [SSH erişimi](ssh_access.md#authorized-keys) belgesine bakın.

## Aygıt yazılımı güncellemeleri {#firmware-upgrades}

**Aygıt yazılımı yükseltmeleri sistemin genişletme katmanını temizler ve `/oem/.debug` dosyasını siler.**

Güncellemeden sonra gerekirse kalıcılığı yeniden etkinleştirebilirsiniz:

```bash
touch /oem/.debug
```
