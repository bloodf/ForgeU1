---
title: "Ayrı modüler aygıt yazılımı güncellemeleri"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Ayrı modüler aygıt yazılımı güncellemeleri {#split-modular-firmware-updates}

ForgeU1, güncellemeleri üç katmana böler. Temel `.bin` imajını yükledikten sonra genişletilmiş özellikleri ve birlikte gelen uygulamaları [ForgeU1 sürümlerinden](https://github.com/bloodf/ForgeU1/releases) ayrı ayrı güncelleyebilirsiniz.

## Katmanlar {#layers}

| Katman | Sürüm dosyası | Tipik boyut | Ne zaman güncellenir? |
|---|---|---|---|
| Temel `.bin` | `U1_<profile>_<version>_upgrade.bin` | Yaklaşık 260 MB | Orijinal Snapmaker işletim sistemi, çekirdek veya modüller güncellendiğinde, MCU'lara yazıldığında ya da erken açılış ve kurtarma betikleri değiştiğinde |
| Genişletme katmanı | `U1_layer_<profile>_<version>.tar.gz` | Yaklaşık 8–15 MB | Aygıt Yazılımı Yapılandırması arayüzü veya arka ucu, SpoolLink, Filament Yöneticisi, OpenRFID yapılandırmaları, Fluidd/Mainsail, nginx parçaları, kancalar veya yamalanmış Klipper/Moonraker Python dosyaları değiştiğinde |
| Bağımsız uygulamalar | `U1_apps_manifest_<version>.json` + `extended-pkg` | Her biri 2–25 MB | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Bildirim dosyası yalnızca kurulu temel imajda tanımlı uygulamaları günceller. [Syncthing](syncthing.md) için ForgeU1 Base `v1.1.0` veya üzeri, MultiACE için `extended-multiace` profili gerekir.

Temel açılış, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` ve kurtarma betikleri her zaman salt okunur SquashFS temel imajında kalır. Modüler katman bunların üzerine yazamaz.

## Nasıl çalışır? {#how-it-works}

1. Aygıt Yazılımı Yapılandırması'nda (**Genel Bakış** veya **Güncellemeler ve Yedekleme**) **Modüler Güncellemeyi Kontrol Et** seçeneğine tıklayın (`[components] fork_upgrade` kullanır, varsayılan `auto`).
   - Sürüm `U1_apps_manifest_<version>.json` içeriyorsa `extended-module`, depo URL önekini, bayt boyutunu ve SHA256 özetini doğrular. Her girdinin HTTPS ana makine adını temel paket tanımıyla karşılaştırır ve yalnızca veri içeren geçersiz kılma ayarlarını `/oem/modules/extended-pkg/<name>.override` konumuna yazar.
   - Sürüm, `/etc/BUILD_PROFILE` ile eşleşen daha yeni bir `U1_layer_<profile>_<version>.tar.gz` içeriyorsa `extended-module`, `/run/modular-upgrade/pending-layer.json` dosyasını yazar.
2. **Modüler Genişletme Katmanını Kur** seçeneğine tıklayın. Katman indirilir, boyutu ve SHA256 özeti doğrulanır, `/oem/modules/extended/layer-<version>` içine güvenli biçimde açılır, `manifest.json` (`profile` ve `base_version`) doğrulanır, `active`/`previous` simgesel bağlantıları atomik olarak güncellenir ve yazıcı yeniden başlatılır.
3. Açılışta `S49modular-layer`, `extended-module boot-activate` komutunu `S49extended-config` sonrasında ve `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` ve `S90lmd` öncesinde çalıştırır.
   - Salt okunur bind mount'lar `bind_dirs` ve `bind_files` öğelerinin yerini alır. `etc/nginx/fluidd.d` için önce tmpfs destekli, yazılabilir bir `overlayfs` denenir, böylece `bespok3d-pkg`, `web-location` simgesel bağlantılarını yerleştirebilir. `overlayfs` yoksa salt okunur bind mount kullanılır.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) önce tmpfs destekli yazılabilir `overlayfs`, sonra salt okunur `overlayfs` dener. `overlayfs` yoksa dosya başına salt okunur bind mount kullanılır.
4. `S99modular-confirm` arka planda yoklama yapar (3 saniye arayla 30 deneme, toplam yaklaşık 90 saniye). Moonraker `http://127.0.0.1:7125/server/info` üzerinde HTTP `200` veya `401`, Aygıt Yazılımı Yapılandırması `http://127.0.0.1:9091/api/enabled` üzerinde HTTP `200` ile yanıt verince (`[web] firmware_config` değeri `true` ise ve `/oem/printer_data/.fluidd` varsa) ve Klipper (`klippy.py`) çalışıyorsa `extended-module confirm-boot` komutunu çalıştırır. Klipper'ın `ready` olmasını gerektirmez, `S50nginx` veya `S90lmd` kontrolü yapmaz. Bu denetimler geçmesine rağmen başka bir hizmet çalışmazsa **Modüler Katmanı Geri Al** seçeneğini veya `extended-module rollback` komutunu elle kullanın.

## Güvenlik ve kurtarma {#safety-and-recovery}

- **Temel sürüm kilidi:** Katmanların `/etc/BASE_VERSION` ile tam eşleşmesi gerekir. Farklı bir temel sürüme sahip daha yeni bir tam `.bin` imajı yüklerseniz `boot-activate` eski katmanı devre dışı bırakıp temel imajı açar.
- **Açılış döngüsüne karşı koruma:** Ardışık iki açılış `confirm-boot` aşamasına ulaşamazsa `S49modular-layer`, `active` öğesini otomatik olarak `previous` sürümüne geri alır. `previous` yoksa temel imajı açmak için katmanı devre dışı bırakır.
- **Elle geri alma:** Aygıt Yazılımı Yapılandırması'nda **Modüler Katmanı Geri Al** seçeneğine tıklayın veya SSH üzerinden `extended-module rollback` komutunu çalıştırın.
- **USB ile kurtarma:** `extended-recover.txt`, `active`, `.boot-pending` ve `/oem/modules/extended-pkg/*.override` öğelerini temizler. `full-recover.txt`, `/oem/modules` öğesini tamamen kaldırır.
- **Geçersiz kılma güvenliği:** `extended-pkg`, `.override` dosyalarına hiçbir zaman `source` uygulamaz. Yalnızca `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 onaltılık hane) ve `PKG_STRIP_COMPONENTS` (`0` veya `1`) değerlerini ayrıştırır.

## Modüler dosyaları yerelde derleme {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Modüler güncellemeleri devre dışı bırakma {#disabling-modular-updates}

**Entegrasyonlar → Modüler Güncellemeler (Katman ve Uygulamalar)** ayarını **Devre Dışı** olarak değiştirin (`extended2.cfg` içinde `[components] modular_updates: false`).
