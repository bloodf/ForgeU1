---
title: "Yazıcının Ana Makine Adı"
---

# Yazıcının Ana Makine Adı {#printer-hostname}

Yazıcı IP adresi isterken (DHCP) yönlendiricinize fabrika ana makine adını (`U1`), ayarlanmış yazıcı adını veya özel bir adı gönderebilir. Çoğu ev yönlendiricisi bu adı yerel DNS'e ekler. Böylece yazıcıya IP adresi yerine `http://workshop-u1.home.lan` gibi bir adresle ulaşabilirsiniz.

ForgeU1 varsayılan olarak **Fabrika (U1)** seçeneğini kullanır. Aygıt Yazılımı Yapılandırması'nda otomatik veya özel ana makine adını etkinleştirene kadar davranış fabrika yazılımıyla aynıdır.

## Modlar {#modes}

Modu [Aygıt Yazılımı Yapılandırması](firmware_config.md) içindeki **Ayarlar > Ağ > Ana makine adı** menüsünden veya `extended/extended2.cfg` dosyasındaki `[network]` bölümünden ayarlayın:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Fabrika (U1)** (`stock`, varsayılan) - Sistem ana makine adını `U1` olarak korur. Arka planda ad değişikliğini izlemez. `auto` veya `custom` modundan dönülürse `U1` adı geri yüklenir ve DHCP kirası yenilenir.
- **Otomatik (Yazıcı Adı)** (`auto`) - Dokunmatik ekranda veya Fluidd'de ayarlanan yazıcı adını geçerli bir ana makine adına dönüştürür ve ad değişikliklerini izler. Ad değiştikten sonra birkaç saniye içinde ana makine adı güncellenir ve yazıcı DHCP kirasını yeniler.
- **Özel…** (`custom`) - `[network] hostname` içinde saklanan sabit ana makine adını kullanır (1–63 harf, rakam veya kısa çizgi).

## Yazıcıyı Yeniden Adlandırma {#renaming-the-printer}

**Otomatik (Yazıcı Adı)** seçildiğinde yazıcı adı RFC 1123 uyumlu bir ana makine adı etiketine dönüştürülür:

- Harfler küçültülür
- Kesme işaretleri kaldırılır
- Boşluk ve diğer karakterler `-` ile değiştirilir
- Art arda gelen `-` karakterleri teke indirilir, baştaki ve sondaki `-` karakterleri kesilir
- Sonuç 63 karakterle sınırlandırılır

| Yazıcı adı | Ana makine adı |
|--------------|----------|
| `U1` (varsayılan) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (kullanılabilir karakter kalmaz) |

## Aygıt Yazılımı Yapılandırması'ndan Ayarlama {#configuring-in-firmware-config}

1. [Aygıt Yazılımı Yapılandırması'nı](firmware_config.md) açın.
2. **Ayarlar > Ağ > Ana makine adı** bölümüne gidip **Fabrika (U1)**, **Otomatik (Yazıcı Adı)** veya **Özel…** seçeneğini seçin.
3. **Özel…** için 1–63 harf, rakam veya kısa çizgiden oluşan bir ana makine adı girin.

![Aygıt Yazılımı Yapılandırması'ndaki ana makine adı ayarı](screenshots/hostname-setting.png)

![Özel ana makine adı girme](screenshots/hostname-custom.png)

Mevcut özel adı değiştirmek için **Fabrika (U1)** veya **Otomatik (Yazıcı Adı)** seçeneğine geçin ve tekrar **Özel…** seçeneğini seçin.

Aygıt Yazılımı Yapılandırması'nın üstündeki **Ağ** bölümü geçerli ana makine adını gösterir. Yönlendirici DNS alan adı sağlıyorsa o ad da eklenir. Örneğin `workshop-u1.home.lan`.

![Ağ durumu bölümünde görünen geçerli ana makine adı](screenshots/hostname-status.png)

Ad çözümlenemiyorsa yönlendirici ayarlarını kontrol edin. Bazı yönlendiriciler DHCP ana makine adlarını DNS'e kaydetmez. Bazılarında ise «DHCP ana makine adı kaydı» veya «Yerel DNS» seçeneğini açmak gerekir.
