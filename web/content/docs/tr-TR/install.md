---
title: "Kurulum kılavuzu"
---

# Kurulum kılavuzu {#installation-guide}

ForgeU1'i bir USB bellekten Snapmaker U1'inize kurun.

> **Uyarı**: Özel aygıt yazılımı yüklemek ürün garantisini otomatik olarak geçersiz kılmaz. Özel aygıt yazılımının kurulması veya kullanılması nedeniyle oluşan ya da bunlara atfedilen hasarlar garanti kapsamında değildir. Kullanım sorumluluğu size aittir. Ayrıntılar için [Snapmaker Kullanım Koşullarına](https://www.snapmaker.com/terms-of-use) bakın.
>
> Özel aygıt yazılımı, gerekli teknik bilgiye sahip kullanıcılar içindir. Devam etmeden önce sonuçlarını anladığınızdan emin olun.

## Ön koşullar {#prerequisites}

- FAT32 biçimli USB bellek
- [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) üzerinden indirilen `.bin` aygıt yazılımı dosyası

## Kurulum adımları {#installation-steps}

1. **Aygıt yazılımını indirin**
   - [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) sayfasından profilinize uygun en güncel `.bin` dosyasını alın:
     - Standart kurulum için `U1_extended_<version>_upgrade.bin`
     - CAN üzerinden tam AFC donanımı için `U1_extended-afc_<version>_upgrade.bin` (deneysel)
     - multiACE üzerinden Anycubic ACE için `U1_extended-multiace_<version>_upgrade.bin` (deneysel)

2. **USB belleği hazırlayın**
   - Bir USB belleği FAT32 olarak biçimlendirin
   - İndirilen `.bin` dosyasını USB belleğin kök dizinine kopyalayın

3. **Yazıcıya kurun**
   - USB belleği yazıcıya takın
   - Yazıcının dokunmatik ekranında şu yolu izleyin: `Settings` > `About` > `Firmware Version` > `Local Update`
   - USB bellekten `.bin` dosyasını seçin
   - Kurulumu onaylayın
   - Güncellemenin tamamlanmasını bekleyin (yazıcı yeniden başlatılır)

## Kurulumdan sonra {#post-installation}

Kurulumdan sonra yazıcı otomatik olarak yeniden başlatılır.

**Sonraki adımlar:**
- [SSH erişimi](ssh_access.md) - Yazıcıya SSH üzerinden erişin
- [Aygıt yazılımı yapılandırması](firmware_config.md) - ForgeU1'i U1 Studio veya `extended2.cfg` üzerinden özelleştirin
- [Ayrı modüler güncellemeler](modular_updates.md) - Temel `.bin` imajını ilk kez yükledikten sonra daha küçük katman güncellemeleri uygulayın
- [Kamera desteği](camera_support.md) - WebRTC kamera yayınını yapılandırın
- [Uzak ekran](remote_screen.md) - Uzaktan ekran erişimini ve yalnızca görüntüleme modunu etkinleştirin
- [NFC etiketleri ve Spoolman kurulum kılavuzu](nfc_spoolman_setup.md) - Makaralarınızı etiketleyin ve Spoolman'da izleyin
- [Yardımcı eklentiler ve araçlar](plugins.md) - `u1control`, `spooler` ve diğer yardımcı araçları kurun

## Mevcut kurulumları güncelleme {#updating-existing-installations}

ForgeU1 derlemeleri `/etc/FIRMWARE_SOURCE_URL` içine `https://github.com/bloodf/ForgeU1` ekler ve Snapmaker ile `paxx12` kaynaklı OTA kontrollerini engeller. Önceki `bloodf/SnapmakerU1-Extended-Firmware` URL'si üzerinden aygıt yazılımı yüklenmiş yazıcılar da `bloodf/ForgeU1` sürüm dosyalarını indirebilir. Aygıt Yazılımı Yapılandırması üzerinden güncellemek için:

1. `http://<printer-ip>/firmware-config/` adresini açın ve **Genel Bakış** ya da **Güncellemeler ve Yedekleme** bölümüne gidin.
2. Aynı temel işletim sistemi üzerinde yaklaşık 8–15 MB'lık katman güncellemeleri için **Modüler Güncellemeyi Kontrol Et**, tam `.bin` imajı için **Aygıt Yazılımı Güncellemesini Kontrol Et** seçeneğine tıklayın. Varsayılan olarak `auto` kullanılır: sürüm derlemelerinde `stable`, sürekli geliştirme derlemelerinde `rolling`.
3. Derleme profiliniz için bir güncelleme listeleniyorsa **Modüler Genişletme Katmanını Kur** veya **Aygıt Yazılımı Güncellemesini Kur** seçeneğine tıklayın. Güncelleyici, aygıt yazılımını yüklemeden önce depo önekini, dosya boyutunu ve SHA256 sağlama toplamını doğrular.

[ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) üzerinden alınan uygun `.bin` dosyasıyla USB üzerinden yerel güncelleme yapmaya da devam edebilirsiniz.

## Orijinal aygıt yazılımına dönme {#reverting-to-stock-firmware}

Orijinal Snapmaker aygıt yazılımına dönmeniz gerekirse:

1. [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes) üzerinden resmî `.bin` dosyasını indirin
2. Yukarıdaki kurulum adımlarını izleyin

## Aygıt yazılımı yükleyerek kurtarma {#flash-recovery}

Yukarıdaki kurtarma seçeneklerinin hiçbiri işe yaramadıysa ve bir hata yazıcıyı çalışmaz durumda bıraktıysa (örneğin [#1028 numaralı sorunda](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028) belirtildiği gibi kurulum ekranında takılı kaldıysa), [U1 aygıt yazılımı kurtarma](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery) adımlarını izleyerek aygıt yazılımını doğrudan yazıcının anakartına yükleyebilirsiniz. Bunu yalnızca Snapmaker müşteri desteğiyle görüşmek de dahil olmak üzere diğer tüm olası çözümleri denedikten sonra yapın.

**Not**: Bu kurtarma yöntemi, anakartta fiziksel hasar veya işlem sırasında yanlış müdahale nedeniyle yazıcıya daha yüksek zarar verme riski taşır. `.bin` dosyasını doğrudan anakarta yükleyen kullanıcılar, Snapmaker'ın belgelediği işlemlerin ve sorun giderme kılavuzlarının dışına çıkar. Kullanım sorumluluğu size aittir.

## Sorun giderme {#troubleshooting}

- **Güncelleme başarısız oluyor**: USB belleğin FAT32 biçiminde olduğundan emin olun
- **Dosya bulunamadı**: `.bin` dosyasının USB belleğin kök dizininde olduğundan emin olun
- **Yazıcı açılmıyor**: Orijinal aygıt yazılımına dönmeyi deneyin
- **Klipper başlatılamadı**: `http://IP/firmware-config` adresinden Aygıt Yazılımı Yapılandırması'nı açın, **İşlemler** / **Kurtarma** bölümüne gidin ve **Genişletilmiş Ayarları Sıfırla** seçeneğini seçin. Bu işlem genişletilmiş ayarları sıfırlar ve yazıcıyı yeniden başlatır.
- **Web arayüzüne erişemiyorsanız veya kurulum takıldıysa**: FAT32 biçimli bir USB belleğe boş bir tetikleyici dosya koyun ve yazıcıyı yeniden başlatın. [Aygıt yazılımı yapılandırması](firmware_config.md) belgesindeki [Kurtarma ve sıfırlama](firmware_config.md#recovery--reset) bölümüne bakın:
  - `extended-recover.txt` — genişletilmiş yapılandırmayı varsayılanlara döndürür
  - `full-recover.txt` — `extended-recover.txt` yeterli olmadığında `/oem/.printer_data` ve `/oem/.debug` öğelerini de temizler ve yazıcıyı yeniden başlatır
  - `enable-ssh.txt` — açılışta `[remote_access]` `ssh` erişimini yeniden etkinleştirir (`extended-recover.txt` veya `full-recover.txt` ile birlikte kullanılabilir)
- **Web arayüzü veya Wi-Fi bağlantısı sorunları**: Dokunmatik ekrandaki orijinal yazıcı Wi-Fi ayarlarında **Enable Maximum Compatibility** (En Yüksek Uyumluluğu Etkinleştir) seçeneğini açın ve yeniden bağlanın
- Daha fazla yardım için [ForgeU1 GitHub deposunda](https://github.com/bloodf/ForgeU1/issues) bir sorun kaydı açın
