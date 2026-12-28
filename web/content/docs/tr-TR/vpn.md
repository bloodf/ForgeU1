---
title: "VPN Üzerinden Uzaktan Erişim (Deneysel)"
---

# VPN Üzerinden Uzaktan Erişim (Deneysel) {#vpn-remote-access-experimental}

Bir VPN sağlayıcısı üzerinden yazıcınızı uzaktan denetleyin.

> **Not:** VPN sağlayıcıları, kullanıcı etkinleştirdiğinde indirilir. Harici bileşenlerin nasıl yönetildiği [üçüncü taraf entegrasyon tasarımı](design/third_party.md) sayfasında açıklanır.

> **Uyarı:** Bu özellik deneyseldir. VPN hizmetlerinin ek işlemci ve bellek kullanımı, devam eden baskıların kalitesini veya güvenilirliğini etkileyebilir. Baskı sırasında VPN'i kapatmanız veya sistem performansını yakından izlemeniz önerilir.

## Desteklenen Sağlayıcılar {#supported-providers}

- **none** - VPN devre dışı (varsayılan)
- **tailscale** - Yazıcınıza kendi [Tailnet ağınızdan](https://tailscale.com) erişim

## Tailscale {#tailscale}

- Yazıcınıza her yerden tam erişim
- Bağlantı noktası yönlendirmesi gerekmez

### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünün Uzaktan Erişim bölümüne gidin ve VPN Sağlayıcısı altında Tailscale'i seçin. Tailscale otomatik olarak indirilip kurulur.

### Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

Tailscale kurulumu için yazıcıya [SSH erişimi](ssh_access.md) gerekir.

**1. adım:** Tailscale'i indirin (internet bağlantısı gerekir):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**2. adım:** `extended/extended2.cfg` dosyasını düzenleyip `vpn` ayarını yapın:
```ini
[remote_access]
vpn: tailscale
```

**3. adım:** VPN hizmetini başlatın:
```bash
/etc/init.d/S99vpn restart
```

**4. adım:** [tailscale up komutuyla](https://tailscale.com/kb/1241/tailscale-up) Tailnet ağınızda oturum açın:
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Not: `tailscale up --ssh` ile [Tailscale SSH'yi](https://tailscale.com/kb/1193/tailscale-ssh) etkinleştirirseniz SSH parolası veya anahtarı kullanmanız gerekmez.

### İsteğe Bağlı SSL Sertifikaları {#optional-enable-ssl-certificates}

Tailscale, [Tailscale Serve](https://tailscale.com/kb/1312/serve) üzerinden yazıcınız için Let's Encrypt SSL sertifikaları oluşturabilir:

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Güvenli bağlantıyı şu adresten açın: `https://lava.${YOUR_TAILNET}.ts.net/`

Not: Adresi ilk açtığınızda sertifikanın oluşturulması yaklaşık bir dakika sürer.

Not: İleri düzey kullanıcılar Fluidd veya Mainsail'i genel internete açmak için [Funnel](https://tailscale.com/kb/1223/funnel) özelliğini etkinleştirebilir. Güvenliği nasıl sağlayacağınızı kesin olarak biliyorsanız kullanın.
