---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing, G kodu gibi dosyaları güvenilir aygıtlar arasında paylaşır. Deneyseldir, varsayılan olarak kapalıdır ve ForgeU1 v1.1.0 Base aygıt yazılımını gerektirir. Etkinleştirdiğinizde ForgeU1, sabitlenmiş kararlı Linux arm64 sürümünü indirir.

## Syncthing Kurulumu {#set-up-syncthing}

1. [Aygıt Yazılımı Yapılandırması'nda](firmware_config.md) Web Kimlik Doğrulaması'nı etkinleştirin ve Fluidd veya Mainsail'de oturum açın. Güvenilir bir ağ kullanın.
2. Yazıcı boştayken Aygıt Yazılımı Yapılandırması'nda **Entegrasyonlar** bölümünü açın ve **Syncthing** seçeneğini etkinleştirin. İndirme için internet bağlantısı gerekir.
3. **Syncthing** bağlantısını açın veya aynı yazıcı adresinde `/syncthing/` yoluna gidin. **İşlemler → Ayarlar → Arayüz** altında hemen bir arayüz kullanıcı adı ve parolası ayarlayın. Syncthing'in ilk açılışında kendi arayüz kimlik bilgileri yoktur. Web Kimlik Doğrulaması kapalıyken Moonraker'ın güvendiği istemciler siz parola ayarlamadan önce arayüze erişebilir.
4. Her aygıtı aygıt kimliğiyle ekleyin ve paylaşım için ayrı bir klasör seçin. Yazıcı yapılandırmasını, kimlik bilgilerini ve devam eden baskının gerektirdiği dosyaları paylaşılan klasörlerin dışında tutun. Yalnızca güvendiğiniz aygıtlarla eşleştirin.

Arayüz `127.0.0.1:8384` adresinde dinler. Fluidd ve Mainsail `/syncthing/` isteklerini iletir ve Moonraker yetkisini denetler. Web Kimlik Doğrulaması açıkken tarayıcı, ayarladığınız Syncthing oturum bilgilerine ek olarak geçerli bir Moonraker oturumuna ihtiyaç duyar. Aygıt Yazılımı Yapılandırması'ndaki hizmet değişiklikleri **Etkin Baskıları Koru** ayarına uyar.

## Kaynak Kullanımı ve Kurtarma {#resource-use-and-recovery}

Syncthing, yazıcıda `lava` olarak, tek işlemciye bağlanarak, `nice 10` ve `192 MiB` cgroup bellek sınırıyla çalışır. Yükseltmeleri ForgeU1 yönetir. Büyük taramalar ve aktarımlar yine de işlemci, depolama ve ağ bant genişliği kullanır.

Aygıt anahtarları, yapılandırma, veritabanı ve günlükler dahil durum verileri `/oem/printer_data/syncthing/` içinde saklanır. Syncthing devre dışı bırakıldığında indirilen program kaldırılır. Durum verileri ve paylaşılan dosyalar korunur. Syncthing etkinken açılışta program yoksa ForgeU1 arka planda programı geri yüklemeyi dener. İndirme hataları için `/run/syncthing-download.log` dosyasına bakın.

Her iki USB kurtarma işlemi de Syncthing'i varsayılan kapalı durumuna döndürür. `extended-recover.txt`, Syncthing'in durumunu ve paylaşılan dosyalarını da korur. `full-recover.txt` kullanmadan önce verilerinizi yedekleyin.

## Sürüm Güvenliği {#release-security}

ForgeU1 şu anda `2.2.0` sürümüne sabitlenmiştir. [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) kaydında izlenen dosya sistemi yalıtımı düzeltmesi bu sürümde yoktur. ForgeU1 kararlı sürümler kullanır. Düzeltme kararlı bir sürüme girene kadar eşitlemeyi bunun için ayrılmış klasörlerle ve güvendiğiniz aygıtlarla sınırlayın.
