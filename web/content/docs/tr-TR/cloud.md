---
title: "Bulut Üzerinden Uzaktan Erişim (Deneysel)"
---

# Bulut Üzerinden Uzaktan Erişim (Deneysel) {#cloud-remote-access-experimental}


Bulut tabanlı uzaktan erişim sağlayıcılarıyla yazıcınızı uzaktan denetleyin.

> **Not:** Bulut sağlayıcıları, kullanıcı etkinleştirdiğinde indirilir. Harici bileşenlerin nasıl yönetildiği [üçüncü taraf entegrasyon tasarımı](design/third_party.md) sayfasında açıklanır.

> **Uyarı:** Bu özellik deneyseldir. Bulut hizmetlerinin ek işlemci ve bellek kullanımı, devam eden baskıların kalitesini veya güvenilirliğini etkileyebilir. Sistem performansını yakından izlemeniz önerilir.

## Desteklenen Sağlayıcılar {#supported-providers}

- **none** - Bulut erişimi devre dışı (varsayılan)
- **octoeverywhere** - [OctoEverywhere.com](https://octoeverywhere.com) üzerinden uzaktan erişim

## OctoEverywhere {#octoeverywhere}

- Yazıcınıza her yerden uzaktan erişim
- Yapay zekâ ile baskı hatası algılama ve bildirimler
- Kamera yayını ve hızlandırılmış çekim
- Bağlantı noktası yönlendirmesi veya VPN yapılandırması gerekmez

### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde Uzaktan Erişim bölümüne gidin ve Bulut Sağlayıcısı altında OctoEverywhere'i seçin. OctoEverywhere eklentisi otomatik olarak indirilip kurulur ve hesap bağlama adımları gösterilir.

### Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

**1. adım:** OctoEverywhere'i indirin (internet bağlantısı gerekir):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**2. adım:** `extended/extended2.cfg` dosyasını düzenleyip `cloud` ayarını yapın:
```ini
[remote_access]
cloud: octoeverywhere
```

**3. adım:** Bulut hizmetini başlatın:
```bash
/etc/init.d/S99cloud restart
```

**4. adım:** Hesap bağlama URL'sini bulmak için Mainsail veya Fluidd'den `octoeverywhere.log` dosyasını indirin. Yazıcınızı OctoEverywhere.com hesabınıza bağlamak için URL'yi tarayıcınızda açın.

**Yardıma mı ihtiyacınız var?** [Snapmaker U1 için OctoEverywhere Desteği](https://octoeverywhere.com/s/snapmaker-u1) sayfasına gidin.
