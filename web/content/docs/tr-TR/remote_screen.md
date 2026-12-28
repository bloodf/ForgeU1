---
title: "Uzaktan Ekran Erişimi"
---

# Uzaktan Ekran Erişimi {#remote-screen-access}


Yazıcınızın dokunmatik ekranını herhangi bir web tarayıcısından görüntüleyip denetleyin.

## Özellikler {#features}

- Dokunma denetimli tam ekran yansıtma
- Masaüstü, tablet ve telefon tarayıcılarında çalışır
- Fluidd veya Mainsail kimlik doğrulamasını kullanır
- Aşamalı Web Uygulaması (PWA) desteği

## Erişim {#access}

Etkinleştirdikten sonra: `http://<printer-ip>/screen/`

## Uzaktan Ekranı Etkinleştirme {#enabling-remote-screen}

Uzaktan ekran varsayılan olarak devre dışıdır.

### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünün Web bölümüne gidin ve Uzaktan Ekran Erişimi'ni etkinleştirin.

### Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

**1. adım:** `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyip remote_screen değerini true yapın:
```ini
[web]
remote_screen: true
```

**2. adım:** `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` dosyasını düzenleyip enabled değerini true yapın:
```ini
[webcam gui]
enabled: true
```

**3. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

**Fluidd veya Mainsail ile düzenleme:**
1. Yazıcı ayarlarında **Gelişmiş Modu** etkinleştirin
2. Fluidd veya Mainsail'in Yapılandırma sekmesini açın
3. Yapılandırma dosyalarını düzenleyin
4. Kaydedip yazıcıyı yeniden başlatın

**SSH ile düzenleme:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Sorun giderme {#troubleshooting}

**Uzaktan ekrana erişilemiyor:**
- Uzaktan ekranın iki yapılandırma dosyasında da etkin olduğunu doğrulayın
- Etkinleştirdikten sonra yazıcıyı yeniden başlatın
- Fluidd ve Mainsail web arayüzlerinin çalıştığını denetleyin

**Ekran donmuş görünüyor:**
- Tarayıcı sayfasını yenileyin
- Yazıcının fiziksel ekranının yanıt verip vermediğini denetleyin
- Hizmeti yeniden başlatın: önce `ssh lava@<printer-ip>`, sonra `sudo /etc/init.d/S99fb-http restart`

## Salt Görüntüleme Modu {#view-only-mode}

`Control (Touch Enabled)` ile `View Only (Touch Blocked)` arasında geçiş yapmak için [Aygıt Yazılımı Yapılandırması'nda](firmware_config.md) **Web** altındaki **Uzaktan Ekran Modu** ayarını değiştirin. Ayar `extended2.cfg` içinde `[web] remote_screen_view_only` olarak saklanır ve `/run/remote-screen-view-only` öğesini denetler:

- `GET /screen/mode`, kimlik doğrulandıktan sonra `{"view_only":true}` veya `{"view_only":false}` döndürür.
- Salt görüntüleme modunda `/screen/touch`, `403` döndürür. `/screen/snapshot` ve `/screen/stream` görüntü karelerini sunmaya devam eder.

## Teknik Ayrıntılar {#technical-details}

Uzaktan ekran, ekran arabelleğinin görüntüsünü alan ve dokunma girdisini işleyen küçük bir Python HTTP sunucusu (`fb-http.py`) kullanır. Sunucuya nginx üzerinden erişilir. Uygulama ayrıntıları için [genişletme katmanının README dosyasına](../overlays/firmware-extended/61-app-remote-screen/README.md) bakın.
