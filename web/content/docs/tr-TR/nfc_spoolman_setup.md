---
title: "NFC Etiketleri ve Spoolman Kurulum Kılavuzu"
---

# NFC Etiketleri ve Spoolman Kurulum Kılavuzu {#nfc-tags--spoolman-setup-guide}

<sub>Yazar: [ni4223](https://github.com/ni4223)</sub>

Makaraya NFC etiketi takarsanız yazıcı makarayı yüklediğiniz anda tanır ve marka, malzeme ve rengi otomatik doldurur. [Spoolman](https://github.com/Donkie/Spoolman) kalan filament miktarını izler.

**Yalnızca yazıcının makaralarınızı tanımasını mı istiyorsunuz?** Spoolman gerekmez. 1. bölümü uygulayın. 3. bölümde Filament Algılama'yı OpenRFID olarak ayarlayın ve Spoolman Entegrasyonu'nu kapalı bırakın. Ardından doğrudan [5. bölüme](#5-writing-tags-without-spoolman) geçin.

## İçindekiler {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Spoolman ve filament algılamayı etkinleştirme](#3-enable-spoolman-and-filament-detection)
- [4. Uygulamayla etiket yazma](#4-writing-tags-with-the-app)
- [5. Spoolman olmadan etiket yazma](#5-writing-tags-without-spoolman)
- [6. Filament Yöneticisi](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Aygıt yazılımını [ForgeU1 Sürümleri sayfasından](https://github.com/bloodf/ForgeU1/releases) alın. **Assets** bölümünü açın ve adı `_upgrade.bin` ile biten yaklaşık 260 MB boyutundaki dosyayı indirin. Kaynak kod dosyalarını indirmeyin.

OrcaSlicer'ı RFID profilleri ve Spoolman ile kullanmak için [Yardımcı Eklentiler ve Araçlar](plugins.md) sayfasına bakın (`u1control`, `spooler`, `spoolancer`).

***Bu kılavuz için ForgeU1 (veya kaynak projenin v1.6.0 ya da daha yeni sürümü) gerekir.***

![GitHub sürüm dosyaları](screenshots/github-releases.png)

### Aygıt Yazılımını Kurma {#installing-the-firmware}

Adımlar [Kurulum Kılavuzu'nda](install.md) açıklanır.

Yazıcının başındayken Gelişmiş Modu açın. Varsayılan olarak kapalıdır ve daha sonra ayarlar sayfası için gerekir. Dokunmatik ekranda **Ayarlar** menüsüne gidip **Bakım** bölümünü açın:

![Bakım bölümünün vurgulandığı Ayarlar ekranı](screenshots/advanced-mode-1-maintenance.png)

**Gelişmiş Mod** seçeneğini açın ve yazıcıyı yeniden başlatın:

![Gelişmiş Mod seçeneğinin vurgulandığı Bakım ekranı](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Yalnızca yazıcının makaralarınızı tanımasını istiyorsanız bu bölümü atlayın. Başlangıçtaki nota bakın.

Spoolman, filamentlerinizin veritabanıdır. Aygıt yazılımından bağımsızdır ve kendiniz çalıştırırsınız. Ben Raspberry Pi kullanıyorum. NAS, eski bir dizüstü bilgisayar, mini bilgisayar veya masaüstü bilgisayar da olur. Yazıcının kayıtları sorgulayabilmesi için Spoolman'ın çalıştığı aygıt baskı sırasında açık olmalıdır.

Devam etmeden önce [Spoolman kurulum kılavuzunu](https://github.com/Donkie/Spoolman/wiki/Installation) izleyin. Kurulumu `http://<server-ip>:7912` adresindeki web sayfasına erişebileceğiniz noktaya kadar tamamlayıp buraya dönün.

Yazıcı Spoolman'a ağınız üzerinden bağlanır. Spoolman'a hem dizüstü bilgisayarınızdan hem yazıcıdan erişilebilmelidir. Spoolman'ın çalıştığı aygıta sabit IP verin veya yönlendiricide bir adres ayırın. Adres değişirse yazıcı makaralarınızı bulamaz ve uyarı göstermez.

## 3. Spoolman ve Filament Algılamayı Etkinleştirme {#3-enable-spoolman-and-filament-detection}

Tarayıcıda `http://<printer-ip>/firmware-config/` adresini açın. Yazıcının `192.168.1.50` biçimindeki IP adresini dokunmatik ekrandaki ağ ayarlarından öğrenebilirsiniz. Sayfa açılmıyorsa Gelişmiş Mod henüz açık değildir. 1. bölüme dönün.

![Yazıcının IP adresini bulma](screenshots/printer-ip.png)

Aygıt Yazılımı Yapılandırması'nda **Ayarlar** > **Entegrasyonlar** bölümüne gidin.

![Aygıt Yazılımı Yapılandırması ayarları](screenshots/snapmaker-components.png)

**Filament Algılama.** **OpenRFID** seçeneğini seçin. Bambu, Elegoo ve Creality dahil çeşitli üreticilerin fabrika etiketlerini, ayrıca fabrika okuyucusundan çok daha fazla etiket biçimini okur. Ayrıntılar için [RFID Biçimi ve Okuyucu Tasarımı](design/rfid.md) sayfasına bakın.

**Fluidd/Mainsail ile AFC Lite.** **Etkin** seçeneğini seçin. Fluidd veya Mainsail'de dört kanalı görür ve hangi makaranın nerede takılı olduğunu bilirsiniz. [AFC-Lite](afc-lite.md) sayfasına bakın.

**Spoolman Entegrasyonu.** **Etkin** seçeneğini seçin. 2. bölümdeki Spoolman adresini `http://` ve bağlantı noktasıyla birlikte girin:

```
http://192.168.1.100:7912
```

Yazıcı kaydetmeden önce Spoolman'a ulaşabildiğini doğrular. Hata alırsanız adres yanlıştır veya Spoolman çalışmıyordur. Doğrulama geçerse Klipper ve Moonraker yeniden başlar ve birkaç saniye içinde hazır olur. Yazıcıyı yeniden başlatmanız gerekmez.

## 4. Uygulamayla Etiket Yazma {#4-writing-tags-with-the-app}

**NTAG215** veya **NTAG216** etiketleri alın.

***U1'le gelen SnapSpeed makarasında Snapmaker etiketi bulunur. Kendi etiketleriniz gelmeden okuma ve eşleştirme adımlarını deneyebilirsiniz.***

Aşağıdaki adımlarda geliştirdiğim [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app) uygulamasını kullanıyorum.

Benzer işlevler sunan diğer topluluk uygulamaları [topluluk uygulamaları sayfasında](spoolman.md#apps) listelenir.

### Uygulamayı Spoolman'a Bağlama {#point-the-app-at-spoolman}

**Ayarlar** bölümünü açın, Spoolman adresinizi yapıştırın ve **Kaydet** düğmesine basın.

### Yeni Makarayı Etiketleme {#tag-a-new-spool}

1. **Marka**, **malzeme** ve **renk** alanlarını doldurun.
2. Boş etiketi telefona yaklaştırın.

Makara Spoolman'da oluşturulur ve etiket aynı işlemde yazılır.

### Spoolman'da Kayıtlı Makarayı Etiketleme {#tag-a-spool-thats-already-in-spoolman}

1. Makara seçiciyi açın ve arama kutusuna yazın.
   Malzeme, marka veya renge göre arayabilirsiniz.
2. Makarayı seçin ve etiketi telefona yaklaştırın.

| Ayarlar | Yeni makara | Arama |
|---|---|---|
| ![SpoolPainter ayarlarında Spoolman URL'si](screenshots/spoolpainter-settings.png) | ![SpoolPainter ana ekranı](screenshots/spoolpainter-main.png) | ![Makara seçicide arama](screenshots/spoolpainter-search.png) |

### Her İki Tarafa da Etiket Takın {#put-a-tag-on-each-side}

Okuyucu yazıcı kasasının içindedir. Etiket yalnızca okuyucuya bakıyorsa okunur. İlk etiketi yazdıktan sonra uygulama ikinci etiketi eşleştirmeyi önerir.

*Etiketler yeniden kullanılabilir. Önceki eşleştirmeyi önceden kaldırmanız gerekmez. Etiket başka bir makaraya aitse uygulama yazma sırasında onay ister ve eşleştirmeyi yeni makaraya taşır.*

### Üretici Etiketleri {#vendor-tags}

Uygulama Bambu, Snapmaker, QIDI, Anycubic, Elegoo ve Creality etiketlerini okur ve formu doldurur. Eşleştirme UID üzerinden yapılır. Çipe veri yazılmaz.

Bambu ve Creality için önce **Ayarlar** bölümünde marka başına bir kez kurulum gerekir.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="Üretici etiketi okunarak doldurulan form">

## 5. Spoolman Olmadan Etiket Yazma {#5-writing-tags-without-spoolman}

Makaraların tanınması için Spoolman gerekmez. **Ayarlar** bölümünde Spoolman adresini boş bırakın. Makara ve filament seçicileri gizlenir. Yalnızca filament alanları kalır.

Alanları doldurun, **NFC'ye Yaz** düğmesine basın ve etiketi telefona yaklaştırın. Yazıcı filament ayrıntılarını doğrudan etiketten okur. Bu kullanımda Spoolman envanteri ve kalan ağırlık takibi kullanılamaz.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="Spoolman yapılandırılmamışken SpoolPainter">

## 6. Filament yöneticisi {#6-filament-manager}

Yazıcının hangi filamentleri takılı gördüğünü öğrenmek için `http://<printer-ip>/filament/` adresini açın. Her ekstrüderin kartında algılanan marka, malzeme ve renk gösterilir. Rozet verinin etiketten, Spoolman'dan veya elle girilen bilgilerden geldiğini belirtir.

![Filament Yöneticisi](screenshots/filament-manager.png)

**Makara etiketlerini oku**, dört kanalı yeniden okur. Makarayı değiştirdikten sonra etiketin algılandığını kontrol etmek için kullanın. Spoolman bağlıysa her kartta elle makara seçmek için **⊕ Makara** düğmesi de görünür.
