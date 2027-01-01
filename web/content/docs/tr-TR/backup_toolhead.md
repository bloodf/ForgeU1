---
title: "Yedek baskı kafası"
---

# Yedek baskı kafası {#backup-toolhead}

Makara takıldığında veya bittiğinde baskıya başka bir baskı kafasıyla devam eder.

Orijinal aygıt yazılımı yalnızca bir makara bittiğinde ve yalnızca eşleşen bir filamente kendiliğinden geçer. Makara dolandığında duraklatır ve bekler. Bu özellik dolanan makarayı da kapsar ve başka renk veya markada bir yedek seçmenizi sağlar.

Varsayılan olarak devre dışıdır.

## Kurulum {#setup}

1. Dokunmatik ekranda **Auto-Refill** ve **Air Printing Detection** özelliklerini açın
2. Bir yedek makara yükleyin ve filamentini dokunmatik ekranda ayarlayın
3. Firmware Config'de **Snapmaker Components → Backup Toolhead** bölümünü açın ve bir mod seçin

![Firmware Config ayarlarında Backup Toolhead](images/backup_toolhead_setting.png)

| Mod | Ne yapar |
|---|---|
| Disabled | Orijinal davranış |
| Automatic | Aynı marka, tür ve alt türe sahip bir baskı kafasına geçer. Aynı renk tercih edilir. Başka bir renk yalnızca orijinal otomatik yeniden doldurma ayarı izin veriyorsa kullanılır |
| Touchscreen | Yukarıdaki gibidir ve aynı makara yoksa dokunmatik ekranda bir yedek sorar |

## Dokunmatik ekranda seçim {#choosing-on-the-touchscreen}

Daire içindeki sayı baskı kafası numarası, renk ise içine yüklü filamentin rengidir. Metin dokunmatik ekranda seçili dildedir.

![İki baskı kafası yazdırıyor, her biri için bir yedek seçili](images/backup_toolhead_start.png)

- **Baskı başladığında** her satır, yazdıran bir baskı kafasını ve onun yerini alabilecekleri gösterir. Biri zaten işaretliyse, dokunmadan devralan odur: orijinal otomatik yeniden doldurma onu seçerdi. Onaylamak veya başkasını seçmek için dokunun. Baskı yanıtı beklemez ve soru bir dakika sonra kapanır. Yedek olarak aynı makara yüklü olan bir baskı kafası için sorulmaz
- **Baskıyı duraklattığınızda** diğer baskı kafaları 20 saniye boyunca sunulur. Onunla devam etmek için birine dokunun veya baskının duraklatılmış kalması için bekleyin. Yeni baskı kafası, başlangıçta seçtiğiniz yedeği de devralır

  ![Baskı duraklatıldı, baskı kafası 2'deki beyaz seçili](images/backup_toolhead_pause.png)

- **Bir makara durduğunda ve bilinen bir yedek olmadığında** baskı duraklatılır ve soru 10 dakika açık kalır
- **Geçiş sırasında** ekran hangi baskı kafasının devraldığını gösterir. Kapatmak için dokunun

  ![Baskı kafası 2 durdu, baskı kafası 4'e geçiliyor](images/backup_toolhead_switch.png)

Yedeğin aynı filament türüne (örneğin PLA ve PLA) ve aynı nozula sahip olması gerekir. Seçim yalnızca geçerli baskı için uygulanır.

Soru gösterilirken orijinal dokunmatik ekran arayüzü durdurulur ve sonrasında devam eder. Dosyaları değiştirilmez. Soru [HelixScreen](helixscreen.md) ile kullanılamaz; orada özellik otomatik moddaki gibi çalışır.

## Bilmeniz gerekenler {#good-to-know}

> Baskı kafaları duraklatmadan sonra kendiliğinden hareket etmeye başlar. Ellerinizi yazıcıdan uzak tutun.

- Dolanan bir makara baskıda iz bırakabilir. Yazıcı bunu yaklaşık 6 mm filamentten sonra fark eder, bu nedenle geçişten önceki son çizgiler ince olabilir veya boşluk içerebilir
- Durmuş bir baskı kafası aynı baskıda yeniden yedek olarak kullanılmaz
- Baskı sürerken dolanma iletisi dokunmatik ekranda kalabilir

## `SWITCH_PRINT_EXTRUDER` ile {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md), baskıyı konsoldan başka bir baskı kafasına taşır. İkisi birlikte kullanılabilir:

- Komutun yaptığı duraklatma dokunmatik ekrandaki soruyu açmaz
- Bir soru açıkken komut gönderilirse, komut başladıktan sonra dokunmak artık baskı kafasını değiştirmez
- Başlangıçta seçtiğiniz yedek eski baskı kafasında kalır. Yenisi durursa eşleşen bir baskı kafası kullanılır veya Touchscreen modunda size sorulur
- Backup Toolhead yalnızca aynı filament türünü sunar. Başka bir türle devam etmek için komutu `FORCE=1` ile kullanın

## Çalıştığını kontrol etme {#checking-that-it-works}

Günlük `/var/run/backup-toolhead.log` dosyasındadır. SSH üzerinden bu komut, makaraya dokunmadan yazdıran baskı kafasını dolanmış sayar:

```bash
/etc/init.d/S99backup-toolhead test
```

Yazıcı duraklatır, yedeğe geçer ve devam eder.
