---
title: "Yapay zekâya sor"
---

# Yapay zekâya sor {#ask-ai}

Yapay Zekâya Sor, Snapmaker U1 için deneysel bir sorun giderme panelidir. Yazıcının salt okunur anlık durumunu ve ForgeU1 belgelerinden alınan kısa kılavuzları gösterir. Bu kılavuzlar internet erişimi veya tarayıcıda çalışan bir model olmadan kullanılabilir.

## Paneli Etkinleştirme {#enable-the-panel}

1. **Aygıt Yazılımı Yapılandırması → Ayarlar → Entegrasyonlar** bölümünü açın.
2. Yazıcı boştayken **Yapay Zekâya Sor (Deneysel)** seçeneğini etkinleştirin.
3. Fluidd, Mainsail veya Aygıt Yazılımı Yapılandırması'nı yeniden yükleyin ve **Yapay Zekâya Sor** panelini açın.

Ayar varsayılan olarak devre dışıdır. Paneli kaldırmak için ayarı kapatın ve açık yazıcı sekmelerini yeniden yükleyin.

## Yerel yardım bul {#find-local-guidance}

Duraklatılmış baskı, baskı kafası hatası, kamera yayını, ilk katman veya RFID etiketi hakkında soru sorun. Geçerli sekmede yazıcının durumunu denetlemek için **Yerel Kılavuz Bul** seçeneğini seçin. Soruyu boş bırakırsanız anlık durum gösterilir. Baskı duraklatılmışsa veya başarısız olmuşsa bir kılavuz önerilebilir.

Anlık durum, baskı durumunu, etkin baskı kafasını ve ısıtıcıların ölçülen ve hedef sıcaklıklarını içerir. Hedefin altında bir değer normal ısınmadan kaynaklanabilir. Gösterge panelindeki canlı sıcaklık eğrisiyle karşılaştırın. Hata oluşursa yazıcının ekranındaki kodu eksiksiz kaydedin.

Kılavuzlar panel dilindeki ve İngilizce anahtar sözcükleri tanır. `standby` durumunda Klipper etkin bir baskı bildirmez. Kalibrasyon hâlâ devam ediyor olabilir.

Web Kimlik Doğrulaması etkinken paneli kullanmadan önce oturum açın. Moonraker veya Klipper durum bildiremese bile panel yüklendikten sonra yerel kılavuzlar kullanılabilir.

## Tarayıcı Modeline Sorma {#ask-the-browser-model}

**Aygıttaki Yapay Zekâya Sor**, soruyu, gereksiz alanlardan arındırılmış anlık durumu ve ilgili yerel kılavuzu tarayıcının yerleşik `LanguageModel` API'sine verir. Her tıklama bir isteğe izin verir. Tarayıcı, API'yi güvenli bir sayfada sunmalı ve model önceden hazır olmalıdır. Yazıcının yerel ağ adresine şifrelenmemiş HTTP üzerinden bağlandığınızda da yerel kılavuzları kullanabilirsiniz.

Asistan indirme başlatmaz. Tarayıcıda model kurulu değilse, tarayıcı isteği reddederse veya model için 20 saniyelik süre dolarsa yerel kılavuzu kullanın. Model yanıtları hatalı olabilir. Yanıtları yazıcının ekranıyla ve belirtilen ForgeU1 kılavuzuyla karşılaştırın.

## Veri ve Kaynak Kullanımı {#data-and-resource-use}

Sorular en fazla 480 karakter olabilir. Asistan her istek için Moonraker'a tek bir sabit durum sorgusu gönderir. Dosya adları, günlükler ve serbest metin durum mesajları dahil tanımadığı alanları atar. Sorulara parola veya başka gizli bilgi yazmayın.

Yazıcı statik dosyaları sunar ve durum isteğini mevcut web sunucusu üzerinden iletir. Kılavuz arama ve model çıkarımı tarayıcınızda çalışır. Asistanın sağlayıcı hesabı, API anahtarı veya bulut bağlantısı yoktur. Konuşma geçmişi saklanmaz ve panel kapanınca temizlenir. Asistan yazıcıya komut gönderemez veya ayar değiştiremez.

Tarayıcı modelinin bellek kullanımı, kullandığınız aygıta ve tarayıcıya bağlıdır. Diğer isteğe bağlı bileşenler açıkken yazıcının bellek kullanımı ölçülmedi.
