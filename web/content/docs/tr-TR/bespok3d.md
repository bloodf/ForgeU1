---
title: "Bespok3d eklentileri"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d eklentileri {#bespok3d-plugins}

ForgeU1, bağımsız olarak geliştirilmiş GPL-3.0 lisanslı `bespok3d-pkg` paket yöneticisini içerir. Aygıt Yazılımı Yapılandırması'ndan çıkmadan [Bespok3d](https://github.com/Bespok3d) kataloğundaki uyumlu topluluk `.b3` eklentilerine göz atıp bunları kurabilirsiniz.

`.b3` biçimi ve dizini, Bespok3d katkıcıları tarafından `AGPL-3.0-or-later` kapsamında geliştirilir. ForgeU1, Bespok3d kaynak kodu veya `.b3` arşivi içermez. Yazıcı paketleri gerektiğinde HTTPS üzerinden indirir.

## ForgeU1'de nasıl çalışır? {#how-it-works-on-forgeu1}

[Aygıt Yazılımı Yapılandırması'nda](firmware_config.md) **Güncellemeler ve Eklentiler** görünümünü açın ve **Bespok3d** bölümünü seçin:

1. `Bespok3d/main-index` üzerinden `index.json` dizinini almak için **Kataloğu Yenile** seçeneğine tıklayın.
2. `panda-pwr`, `u1-audio` veya `layer-intervalometer` gibi **Uyumlu** olarak işaretlenen girdilere göz atın.
3. Doğrudan web arayüzünden kurun, güncelleyin, hizmetleri yönetin (`start`, `stop`, `restart`) veya kaldırın.

ForgeU1, orijinal `S90lmd` öğesine dokunmaz. Eklenti arka plan hizmetlerini `S99bespok3d-plugins` altında, `96M` cgroup bellek sınırı ve isteğe bağlı `fake-service` denetimiyle çalıştırır.

## Çakışma denetimi ve doğrulama {#conflict-guards-and-verification}

Herhangi bir `.b3` arşivini kurmadan önce `bespok3d-pkg` şunları yapar:

- ForgeU1'e zaten yerleşik olan eklentileri reddeder (`fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` ve `rfid-*` dahil).
- `install.instrument` farklarını, `kernel-module` konumuna dosya yerleştirmeyi ve pakete ait olmayan yollarla dosya çakışmalarını reddeder.
- HTTPS dışı URL'leri, boyut sınırını aşan arşivleri (`> 48 MB`), mutlak yolları, `..` ile dizin dışına çıkmayı, ZIP simgesel bağlantılarını ve `manifest.json["files"]` içinde listelenmeyen dosyaları (`manifest.json` ve `manifest.json.sig` hariç) reddeder.
- Varsa kataloğun değişiklik saptamak için kullanılan `fingerprint` özetini ve `manifest.json["files"]` içinde listelenmiş her `sha256` girdisini doğrular. Ayrı GPG imzaları (`manifest.json.sig`) henüz doğrulanmaz.

Kurulan her dosya ve hizmet tanımlayıcısı `/oem/bespok3d/installed/<name>.json` içinde kaydedilir. Böylece kaldırma işlemi yerleştirilen tüm simgesel bağlantıları ve tanımlayıcıları temizler.

## Etkin modüler katman gereksinimi ve nginx denetimleri {#active-modular-layer-requirement-and-nginx-checks}

- **Yazılabilir rootfs üst katmanları:** `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) veya `/home/lava/moonraker/moonraker/components` (`moonraker-component`) konumlarına dosya yerleştirmek için etkin bir [modüler genişletme katmanı](modular_updates.md) gerekir. Böylece `extended-module boot-activate`, bu dizinleri tmpfs destekli yazılabilir bir `overlayfs` ile bağlar. Etkin modüler katman olmadan temel SquashFS açılırsa dizinler salt okunur kalır ve `bespok3d-pkg` yazılabilirlik ön denetiminde kurulumu reddeder.
- **Nginx doğrulaması:** `bespok3d-pkg`, kurulum ve güncelleme sırasında nginx yapılandırmasını `nginx -t` ile doğrular ve hata olursa geri alır. Açılışta `S49zbespok3d-relink` sırasında da doğrulama yapar. `/var/log/nginx` ve `/var/cache/nginx` yoksa oluşturur. Doğrulama başarısızsa `S50nginx` başlayabilsin diye `bespok3d-*` parçalarının bağlantısını kaldırır. Kurulum veya kaldırmadan sonra çalışan `nginx` otomatik olarak yeniden yüklenmez. Eklenen veya kaldırılan yolları uygulamak için `S50nginx` hizmetini yeniden yükleyin ya da yazıcıyı yeniden başlatın.

## Yapılandırma {#configuration}

Bespok3d eklenti desteğini **Ayarlar → Entegrasyonlar → Bespok3d Eklentileri (.b3)** altında veya `extended2.cfg` içinde açıp kapatın:

```ini
[components]
bespok3d_plugins: true
```

Yazıcıdaki komut satırı komutları:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
