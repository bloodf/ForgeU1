---
title: "Aygıt yazılımı güncelleme kanalları"
---

# Aygıt yazılımı güncelleme kanalları {#firmware-upgrade-channels}

ForgeU1, Aygıt Yazılımı Yapılandırması üzerinden doğrudan [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) GitHub Releases sayfasından güncellenir. Snapmaker ve `paxx12` kaynaklı OTA kontrollerini engeller.

## ForgeU1 GitHub Releases güncellemeleri {#forgeu1-github-releases-updates}

`bloodf/ForgeU1` için tüm derlemeler (yerel, çekme isteği, sürekli geliştirme ve sürüm) `https://github.com/bloodf/ForgeU1` öğesini `/etc/FIRMWARE_SOURCE_URL` içine ekler, `/etc/FIRMWARE_UPGRADE_URL` öğesini dahil etmez ve ana projeye ait `paxx12` ayna URL'lerini derleme sırasında (`01_store_version.sh`) ve açılışta (`10-firmware-imposter.sh`) reddeder. Önceki `bloodf/SnapmakerU1-Extended-Firmware` kaynak URL'siyle aygıt yazılımı yüklenmiş yazıcılar `bloodf/ForgeU1` üzerinden doğrulanmış sürüm dosyalarını indirmeye devam edebilir.

Aygıt Yazılımı Yapılandırması'nda **Entegrasyonlar → Aygıt Yazılımı Güncelleme Kanalı** altında kanalı ayarlayın. Ayar `extended/extended2.cfg` dosyasına kaydedilir:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (varsayılan) — `/etc/FULLVERSION` değeri `-develop-` içeriyorsa `rolling` kanalını, sürüm derlemelerinde `stable` kanalını kontrol eder.
- **stable** — En son kararlı derleme için `https://api.github.com/repos/<owner>/<repo>/releases/latest` sorgusunu yapar.
- **testing** — `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` sorgusunu yapar ve `rolling` dışında, taslak olmayan en yeni sürümü seçer.
- **rolling** — Sürekli yayımlanan `develop` derlemesi için `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` sorgusunu yapar.
- **none** — ForgeU1 güncelleme denetimlerini kapatır ve **Aygıt Yazılımı Güncellemesini Kontrol Et** işlemini gizler.

Bu güncelleyici, Aygıt Yazılımı Yapılandırması'ndan (`fork-firmware-upgrade.py`) `--proto =https --proto-redir =https` ile birlikte `/usr/local/bin/curl` aracılığıyla (kuruluysa) çalışır. Snapmaker Cloud gerekmez ve kanal değiştirirken yazıcı yeniden başlatılmaz:

1. **Aygıt Yazılımı Güncellemesini Kontrol Et**, `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` veya `extended-multiace`) ve `/etc/FULLVERSION` değerlerini okur. Geçerli profile uygun `U1_<profile>_*_upgrade.bin` dosyasını bulur ve indirme URL'sinin izin verilen `bloodf/ForgeU1` önekiyle (veya cihazda yapılandırılan GitHub deposunun önekiyle) eşleştiğini doğrular. Sürüm notlarındaki `## Checksums` tablosundan bayt cinsinden boyutu ve SHA256 özetini alır. Sürümü `/etc/FULLVERSION` ile karşılaştırır ve güncelleme varsa `/run/fork-upgrade/pending.json` dosyasını `0700` izinli bir dizine yazar.
2. **Aygıt Yazılımı Güncellemesini Kur**, `/run/fork-upgrade/pending.json` mevcutsa görünür. `pending.json` değerinin `/etc/BUILD_PROFILE` ve `github.com` üzerindeki izinli `releases/download/` depo önekiyle eşleştiğini doğrular. Eşleşen `.bin` dosyasını yalnızca HTTPS üzerinden indirir. Tam bayt boyutunu ve SHA256 özetini denetlenen sürüm meta verileriyle karşılaştırır. Bir uyuşmazlık varsa geçici dosyayı silip işlemi keser. Doğrulama geçerse `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin` komutunu çalıştırır.

Aygıt Yazılımı Yapılandırması ve dokunmatik ekranın güncelleme API’si, `## Notice` bölümündeki paragrafları ve liste öğelerini sürüm değişikliklerinden önce gösterir. Temel imajı veya modüler katmanı kurmadan önce bu uyarıları okuyun.

Eski **Aygıt Yazılımı Güncellemesini Kur** işlemini içeren derlemelerde yazıcı, `curl` komutunu çalıştırmadan önce kayıtlı indirme URL’sini denetler. Yalnızca `/etc/FIRMWARE_SOURCE_URL` dosyasında belirtilen GitHub deposunda HTTPS üzerinden sunulan sürüm dosyalarını kabul eder. Yapılandırma dosyası yoksa varsayılan olarak `bloodf/ForgeU1` deposunu kullanır.

Hem `firmware-upgrade-install` hem `fork-firmware-upgrade-install`, Aygıt Yazılımı Yapılandırması'nın etkin baskı sırasında güncelleme başlatmayı reddetmesi için `block_while_printing: true` değerini ayarlar.

Uygulama ayrıntıları için [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) dosyasına bakın.

Tam `.bin` imajını yeniden yüklemeden yaklaşık 8–15 MB boyutunda daha küçük güncellemeler uygulamak için [ayrı modüler aygıt yazılımı güncellemeleri](modular_updates.md) belgesine bakın.

## MCU aygıt yazılımı {#mcu-firmware}

Orijinal aygıt yazılımı her güncellemede ana MCU'ya ve tüm baskı kafası MCU'larına yazar. **Entegrasyonlar → Güncel MCU'ya Yazmayı Atla** etkinse (`extended/extended2.cfg` içinde `[components] skip_current_mcu_flash: true`), `systemUpgrade.sh` önce her MCU'nun çalışan sürümünü okur ve güncelleme dosyasındaki sürümü zaten çalıştıranları atlar. Böylece aynı orijinal tabana ait derlemeler arasındaki güncellemeler hızlanır. Sürümü farklı olan veya okunamayan MCU'lara yazılmaya devam edilir.

Varsayılan olarak (`skip_current_mcu_flash: false`), `systemUpgrade.sh` orijinal aygıt yazılımı gibi tüm MCU'lara yazar.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

Güncellemeyi o anda çalışan aygıt yazılımı yapar. Bu seçenek, etkinleştirildikten sonraki ilk aygıt yazılımı güncellemesinde devreye girer.

Uygulama ayrıntıları için [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) dosyasına bakın.

## Dokunmatik ekran OTA uç noktası {#touchscreen-gui-ota-endpoint}

Orijinal aygıt yazılımı, Snapmaker Cloud oturumu açıkken yeni derleme olup olmadığını düzenli olarak `https://id.snapmaker.com/api/device/firmware/latest` adresine sorar.

ForgeU1, `unisrv` güncelleme denetimlerini `libfirmware-imposter.so` (`10-firmware-imposter.sh`) üzerinden `https://forgeu1.vercel.app/api/device/firmware/latest` adresine yönlendirir (`[components] fork_upgrade` değeri `none` değilse). Yalnızca kişisel olmayan derleme parametrelerini gönderir: `channel`, `version`, `fullversion` (temel `/etc/FULLVERSION`), `build_version` ve `build_profile`. `libfirmware-imposter.so`, hem yeniden yazılmış `/latest` isteğinden hem de aynı kaynağa yapılan sonraki isteklerden (`/api/device/firmware/upgrade_desc` ve `/api/device/firmware/current` gibi) `Authorization` üst bilgisini çıkarır.

ForgeU1, `/etc/FIRMWARE_UPGRADE_URL` öğesini dahil etmez, Aygıt Yazılımı Yapılandırması'nda eski `components.upgrade` seçeneğini gizler ve `paxx12` / `snapmakeru1-extended-firmware.pages.dev` ayna URL'lerini hem derleme sırasında hem açılışta reddeder.
