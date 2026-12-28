---
title: "Modlar"
---

# Modlar {#mods}

`overlays/mods/<name>/`, bakımı yapılan `firmware-extended` derlemesine dahil olmayan kişisel ve deneysel genişletme katmanlarına ayrılmıştır. Kendi çatallamasını veya özellik kümesini sürdüren kişiler, ayrı bir çatallamanın tamamını taşımak yerine çalışmalarını diğer katmanlarla birleştirilebilen tek bir dizinde saklayabilir.

## Adlandırma {#naming}

Kişisel modlarda dizine eklenen özelliğin adını değil, GitHub kullanıcı adınızı verin:

```text
overlays/mods/<username>/
```

Bu kural, kişisel modların adlarının çakışmasını önler ve kimin bakım yaptığını gösterir. Projenin bakımını üstlendiği modlar, proje o mod için özel bir profil yayımlıyorsa özelliğin adını kullanabilir. Güncel örnekler `devel`, `qemu`, `afc` ve `multiace`.

## Mod ekleme {#adding-a-mod}

1. Numaralı genişletme katmanlarınızı içeren `overlays/mods/<username>/` dizinini oluşturun
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`). Diğer genişletme katmanı kategorileriyle aynı dizilimi kullanın. Bkz. [Genişletme katmanı yapısı](development.md#overlay-structure).
2. Bu modla kendi aygıt yazılımınızı derleyin:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Modlar verilen sırayla uygulanır. Bu sayede
   birbirleriyle ve bakımı yapılan modlarla zincirlenebilirler. Örnek: `extended-<username>-devel`.

### Dizin düzeni {#directory-layout}

Mod, diğer genişletme katmanı kategorileri gibi, kullanıcı adınızın altında bulunan numaralı genişletme katmanlarından oluşan bir dizindir. Örneğin, özel bir MOTD ekleyen ve stok hizmetlerden birini devre dışı bırakan `alice` adlı mod şöyle düzenlenebilir:

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Her numaralı dizinde (`01-custom-motd/`) şu sıra izlenir: önce `pre-scripts/`, ardından `patches/` uygulanır, sonra `root/` kopyalanır ve son olarak `scripts/` çalıştırılır. Aynı modda birden çok numaralı dizin varsa bu sıra her dizin için numara sırasıyla tekrarlanır.

### Yamalar {#patches}

`patches/` altındaki dosyalar, aygıt yazılımının kökünden `patch -p1` ile uygulanan birleşik fark dosyalarıdır (`diff -u` / `git diff` biçimi). `patches/` içindeki yol, aygıt yazılımındaki yolu yansıtır. Böylece `patches/etc/init.d/S50motd.patch`, `$ROOTFS_DIR/etc/init.d/S50motd` dosyasını yamalar:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Stok dosyaya göre bir yama oluşturun (örneğin `./dev.sh make extract` içinden, bkz. [Aygıt yazılımını çıkarma](development.md#extract-firmware)), ardından yalnızca gereken bölümleri bırakın.

### Kök dosyaları {#root-files}

`root/` altındaki dosyalar, yolları ve izin kipleri korunarak aygıt yazılımının kök dosya sistemine olduğu gibi kopyalanır. Örneğin `root/etc/motd`, `$ROOTFS_DIR/etc/motd` olur. Yeni dosyalar için bu yöntemi, stok aygıt yazılımında bulunan dosyaları değiştirmek için `patches/` kullanın. Başlatma betiklerinin ve çalıştırılabilir dosyaların kopyalanmadan önce modun `root/` ağacında `chmod 755` iznine sahip olduğundan ve bu izinle commit'lendiğinden emin olun. Kopyalama sırasında izinler düzeltilmez.

### Betikler {#scripts}

`scripts/` altındaki dosyalar ve `patches/` ile `root/` uygulanmadan önce çalışan `pre-scripts/` altındaki dosyalar, `$ROOTFS_DIR` değişkenini dışa aktaran `create_firmware.sh` ortamında çalıştırılan yürütülebilir kabuk betikleridir:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

`scripts/` dizinini, basit bir dosya kopyasının veya yamanın yapamayacağı işlemler için kullanın. Örneğin, yalnızca derleme sırasında bilinen değerleri işlemek, bir bağımlılığı indirip kök dosya sistemine derlemek veya bir paket kurmak için kullanın. Sabit dosyaları `root/` dizinine koyun.

## Kurallar {#rules}

- Bu proje kişisel modların bakımını üstlenmez. Modun
  en yeni aygıt yazılımıyla çalışmasından modun yazarı sorumludur.
- Modların birlikte çalışacağı garanti edilmez. İki modun birlikte kullanılması
  bir soruna yol açarsa sorunu ilgili modların sahipleri giderir.
- Modlar varsayılan olarak kararlı sürümlere dahil edilmez. Bakımı yapılan
  `afc` ve `multiace` profilleri, kararlı sürümlerde ve sürekli derlemelerde ayrı deneysel aygıt yazılımı kalıpları olarak sunulur.
- Yeterli olgunluğa ulaşan bir mod, normal bir PR aracılığıyla
  `overlays/firmware-extended/` kapsamına alınabilir.
