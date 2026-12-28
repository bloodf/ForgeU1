---
title: "Anlık bildirimler"
---

# Anlık bildirimler {#push-notifications}

ntfy, Pushover, Gotify, Telegram, Discord, e-posta veya webhook üzerinden kamera görüntülü baskı, ilerleme, hata ve filament bildirimleri alabilirsiniz. Her bildirimin metnini ve görüntüsünü düzenleyebilir, kendi bildirimlerinizi ekleyebilirsiniz.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="ntfy uygulamasında baskı tamamlandı bildirimi ve yazıcı park etmeden önce çekilen görüntü">

*Baskı tamamlandı bildirimi*

[pushraker](https://github.com/noon92/pushraker) aygıt yazılımına dahildir ancak kurulana kadar bildirim göndermez. [Aygıt Yazılımı Yapılandırması](firmware_config.md) (`http://<printer>/notifications/`) sayfasının üstündeki bağlantılar listesinden **Anlık Bildirimler** bölümünü açın.

<img src="screenshots/pushraker-editor.png" alt="Baskı başladı bildiriminin düzenleyicisi. Başlık, içerik, kullanılabilen değerler, görsel ve önizleme">

*Bildirim şablonu düzenleyicisi*

<img src="screenshots/pushraker-email.png" width="600" alt="Yetersiz filament e-postasında makaralar ve yazıcının bunları kullanacağı sıra">

*E-postayla yetersiz filament bildirimi*

## Bilinen Sorunlar {#known-issues}

1. Hata (`pushraker` 0.4.7 dahil): Yalnızca e-posta bildirim hedefi etkinse ayarlar arayüzü kaydetmeyi reddeder.\
   Geçici çözüm: `Push` altında anlık bildirimleri etkinleştirin. `https://example.invalid` gibi kullanılmayan bir `ntfy` sunucusu ekleyin veya `Use public server` düğmesine tıklayın. Ardından anlık bildirimleri kapatıp kaydedin. ntfy üzerinden bildirim gönderilmediği günlüklerden doğrulandı.

## pushraker Belgeleri {#pushraker-documentation}

- [Kurulum](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Hizmet seçme](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Bildirimleri düzenleme](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Özel bildirimler](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Tam kılavuz](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- Soru ve öneriler için Snapmaker Discord'daki [pushraker kanalını](https://github.com/noon92/pushraker/blob/main/docs/guide.md) kullanın.

Soru ve fikirler için Snapmaker Discord sunucusundaki [pushraker kanalı](https://discord.com/channels/1086575708903571536/1561488591228510308).
