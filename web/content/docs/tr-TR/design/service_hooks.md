---
title: "Hizmet kancaları"
---

# Hizmet kancaları {#service-hooks}

Bu sözleşme, aygıt yazılımı genişletme katmanlarının hizmetleri nasıl genişleteceğini belirler. Her özellik, stok hizmet başlatma betiklerini yamalamak yerine kendi kanca dosyalarını kullanır.

Klipper, Moonraker ve LMD başlatma betikleri, bir hizmet işlemini yerine getirmeden önce isteğe bağlı kabuk kancalarını yükler. Kancalar, stok başlatma betiklerine yeni yamalar eklemeden aygıt yazılımı özelliklerine ve yerel genişletme katmanlarına kararlı bir genişletme noktası sağlar.

| Hizmet | Kanca dizini |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Okunabilen her `*.sh` dosyası sözlük sırasına göre mevcut kabuğa yüklenir. Kanca, hizmet işlemini `$1` olarak alır: `start`, `stop` veya `restart`. Kancalar başlatma betiğinin kabuk ortamını paylaştığından hizmet başlatılmadan önce dışa aktarılan ortam değişkenlerini veya hizmet değişkenlerini ayarlayabilir.

Sıra önemliyse dosya adlarında sayısal önek kullanın. Örneğin `20-camera-selection.sh`, `10-firmware-imposter.sh` sonrasında çalışır.

## Örnek {#example}

`/etc/hooks/moonraker.d/10-example.sh` dosyasını oluşturun:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Bir işlemi bilerek engellemesi gereken kancalar `exit 0` kullanabilir. Bu komut, kancayı çağıran başlatma betiğini başarılı durum koduyla sonlandırır. Olağan hazırlık işlemlerinde `exit` kullanmayın. Bu komut sonraki kancaların ve stok hizmet işleminin çalışmasını engeller.
