---
title: "HelixScreen Dokunmatik Arayüzü (Deneysel)"
---

# HelixScreen Dokunmatik Arayüzü (Deneysel) {#helixscreen-touchscreen-gui-experimental}

Snapmaker'ın fabrika dokunmatik arayüzünü, Klipper için üçüncü taraf dokunmatik arayüzü olan [HelixScreen](https://github.com/prestonbrown/helixscreen) ile değiştirin.

> **Not:** HelixScreen, kullanıcı seçtiğinde indirilir.
> [Üçüncü taraf entegrasyon tasarımı](design/third_party.md) belgesi,
> harici bileşenlerin nasıl yönetildiğini açıklar.

> **Uyarı:** Bu özellik deneyseldir ve fabrika arayüzünün yerini tamamen alır.
> HelixScreen etkinken HelixScreen'in içermediği Snapmaker ekran özellikleri kullanılamaz.
> Aynı ayardan fabrika arayüzüne dönebilirsiniz.

## Seçenekler {#options}

- **snapmaker** - Snapmaker'ın fabrika dokunmatik arayüzü (varsayılan)
- **helixscreen** - HelixScreen

## Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Snapmaker Bileşenleri bölümüne gidin ve Dokunmatik Arayüz altında HelixScreen'i seçin. Yazıcı, HelixScreen'i indirip `/oem/apps/helixscreen` konumuna kurar (yaklaşık 46 MB). Ardından değişikliği uygulamak için yeniden başlar. Arayüz yalnızca `lmd` başlarken değiştirilir.

Tekrar Snapmaker'ı seçmek `/oem/apps/helixscreen` öğesini kaldırır ve yazıcıyı yeniden başlatır. Daha sonra HelixScreen'e geçerseniz yeniden indirilir.

## Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

Yazıcıya [SSH erişimi](ssh_access.md) gerekir.

**1. adım:** HelixScreen'i indirin (internet bağlantısı gerekir):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**2. adım:** `extended/extended2.cfg` dosyasını düzenleyip `gui` ayarını yapın:

```ini
[components]
gui: helixscreen
```

**3. adım:** Yazıcıyı yeniden başlatın.

## Nasıl çalışır? {#how-it-works}

Fabrika arayüzü `/usr/bin/gui` programıdır. `/usr/bin/lmd` bu programı çalıştırılabilir dosyaya derlenmiş bir yoldan başlatır ve izler. Yönlendirilebilecek bir başlatma betiği veya başlatıcı yoktur. Bu nedenle `/etc/hooks/lmd.d/30-helixscreen.sh` kancası, `lmd` başlamadan önce `helix-screen` çalıştırılabilir dosyasını `/usr/bin/gui` üzerine bağlar. Böylece `lmd`, HelixScreen'i fabrika arayüzü gibi çalıştırır ve izler. Fabrika arayüzü hiç başlatılmadığı için DRM ana denetimini almaz ve görüntü denetimi HelixScreen'e sorunsuz geçer.

Bağlama `lmd` her başladığında uygulanır ve yalnızca bellekte kalır. `snapmaker` seçilirse veya ayar olmadan yeniden başlatılırsa diskte bir işlem gerekmeden fabrika davranışı geri gelir.

[Uzaktan Ekran](remote_screen.md) çalışmaya devam eder. HelixScreen görüntüyü DRM üzerinden çizer ve `fb-http` tarafından okunan ekran arabelleğine yazmaz. Bu nedenle çizilen her kareyi `/dev/fb0` içine yansıtması istenir.

## Ayarlar {#settings}

HelixScreen ayarlarını, temalarını ve makara atamalarını `printer_data/config/extended/helixscreen/` içine yazar. Bunlar yeniden başlatma ve aygıt yazılımı yükseltmesinden sonra korunur. Varsayılan olarak bu verileri kendi kurulum dizinine yazardı. Yeni sürüm indirildiğinde o dizin değiştirilir.

`extended-recover` bu dizini genişletilmiş yapılandırmanın kalanıyla birlikte başka konuma taşır. `full-recover` dizini kaldırır. [Veri Kalıcılığı](data_persistence.md) sayfasına bakın.

## Yapay Zekâ ile Kusur Algılama {#ai-defect-detection}

Yazıcının yerleşik yapay zekâ ile kusur algılaması (`defect_detection.py` ve `lmd` kamera arka ucu), `gui: helixscreen` seçildiğinde etkin kalır. HelixScreen fabrika yapay zekâ menüsünü göstermediği için genel algılamayı, spagetti algılamasını, tabla denetimlerini ve nozulda filament birikimi algılamasını Aygıt Yazılımı Yapılandırması'nda **Yapay Zekâ ile Kusur Algılama** bölümünden veya `/server/ai_detection/status` ve `/server/ai_detection/config` üzerinden açıp kapatın. [U1 Genişletilmiş API'leri ve Sözleşmeleri](u1_apis.md) sayfasına bakın.

## Bilinen Sınırlamalar {#known-limitations}

- **Kamera Devre dışı olarak ayarlanmamalıdır.** Bu durumda `lmd` hiç başlamaz.
  Arayüzü bu hizmet başlatır. Aynı durum fabrika arayüzü için de geçerlidir.
