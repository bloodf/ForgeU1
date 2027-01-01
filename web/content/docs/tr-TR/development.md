---
title: "Kaynak Koddan Derleme"
---

# Kaynak Koddan Derleme {#building-from-source}

## Genişletme Katmanları {#understanding-overlays}

ForgeU1, Snapmaker'ın fabrika aygıt yazılımını genişletme katmanlarıyla değiştirir. Her katman aşağıdaki işlerden birini veya birkaçını yapabilir.

- Mevcut aygıt yazılımı dosyalarını değiştirmek için yamalar ekleme
- Aygıt yazılımının kök dosya sistemine ek dosyalar kopyalama
- Bileşenleri kurmak için derleme sırasında betik çalıştırma
- Temel aygıt yazılımının kaynak kodunu değiştirmeden özellik ekleme

Her genişletme katmanı kendi başına çalışır ve uygulanma sırasını belirleyen bir numara taşır. Bu düzen şu işlemleri kolaylaştırır:
- Katmanları dahil ederek veya çıkararak özellikleri açma ya da kapatma
- Çakışma yaratmadan özel değişiklik ekleme

Harici üçüncü taraf bileşenleri için [Üçüncü Taraf Entegrasyonları](design/third_party.md) sayfasına bakın.

Harici RFID API'si ve eşleme ayrıntıları için [Harici RFID Desteği](design/filament_detect.md) sayfasına bakın.

Anakarta bağlı özellikler için [Yazıcı Sürümleri](design/printer_versions.md) sayfasına bakın.

## Ön koşullar {#prerequisites}

- Alt modül destekli Git
- Arka plan hizmeti çalışan Docker

`./dev.sh` betiği, aygıt yazılımı derlemesinde kullanılan yerel derleme araçları ve ARM64 çapraz derleyicileriyle bir Debian Trixie kapsayıcısı oluşturup çalıştırır. ARM64 Debian sistemi çalıştırmaz.

Windows'ta Docker Desktop entegrasyonuyla WSL2 kullanın ve çalışma kopyasını `~/src` gibi WSL Linux dosya sistemi içinde tutun. `./dev.sh` başlatıcısı çalışma kopyasının dosya sistemi türünü denetler. WSL, Windows'tan bağlanan bir dosya sistemi (`drvfs` veya `9p`) kullanıyorsa Docker'ı başlatmadan durur. Depoyu WSL Linux dosya sistemine taşıyıp komutu yeniden çalıştırın. Git, uzantısız betikler dahil metin dosyalarını LF satır sonlarıyla alır. Bir betiğin yorumlayıcı satırı CRLF ile bitiyorsa veya dosya sistemi taraması tamamlanamazsa derleyici, SquashFS kalıbı oluşturulmadan önce durur.

## Kaynak Deposu {#source-repository}

Derlemeyi [ForgeU1 deposundan](https://github.com/bloodf/ForgeU1) yapın. Vercel'deki Next.js sitesi `web/` kullanır ve [forgeu1.vercel.app](https://forgeu1.vercel.app) adresine dağıtılır. Yazıcıdaki çevrimdışı **Yardım ve Belgeler** paketleri, `scripts/build_docs_bundle.py` aracılığıyla `docs/` içinden hazırlanır.

### Codeberg Yansısını Kullanma {#using-codeberg-mirror}

Üçüncü taraf `paxx12` kamera ve ekran bağımlılıklarını [Codeberg'den](https://codeberg.org/paxx12-snapmaker-u1) almak için Git'i `paxx12` URL önekini yeniden yazacak şekilde ayarlayın.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Bu genel ayar, belirtilen öneki kullanan tüm depoları etkiler.

## Hızlı Başlangıç {#quick-start}

Araçları derleyin ve aygıt yazılımını indirin:

```bash
./dev.sh make tools
./dev.sh make firmware
```

Derleme, indirmeleri sabitlenmiş SHA256 değerleriyle doğrular. Önbellekteki indirilmiş dosya, yeni dosya doğrulamadan geçtikten sonra değiştirilir.

ForgeU1 `extended` profilini derleyin.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Sürüm iş akışları `FIRMWARE_SOURCE_URL` değerini çalıştıkları deponun URL'sine ayarlar. Kalıp bu değeri `/etc/FIRMWARE_SOURCE_URL` içinde saklar. Diğer derlemelerde bu dosya yoktur.

Geliştirme ortamında bir kabuk açın:

```bash
./dev.sh bash
```

## Testler {#tests}

Fabrika aygıt yazılımını indirmeden indirme ve önbellek testlerini çalıştırın:

```bash
./dev.sh make test-downloads
```

Tüm testleri çalıştırın:

```bash
./dev.sh make test
```

Tam test hedefi indirme, önbellek ve derleme koruması gerileme testlerini çalıştırır. Aygıt yazılımı araçlarını derler ve sabitlenmiş fabrika kalıbının açılıp yeniden paketlendiğinde bayt düzeyinde aynı kaldığını doğrular. Fabrika kalıbı önbellekte yoksa indirilir. Derleme koruması testleri WSL dosya sistemi reddini ve derleme için hazırlanan betiklerde CRLF ile biten yorumlayıcı satırlarının algılanmasını kapsar.

Çekme isteği CI iş akışı, güncel sürekli derleme profillerinden önce bu testleri çalıştırır. Aynı çekme isteği için daha yeni bir çalışma eskisini iptal eder. Farklı çekme istekleri bağımsız çalışır.

## Modlar {#mods}

`PROFILE` bağımsız değişkeni `<firmware>[-<mod>]*` biçiminde ayrıştırılır. Zorunlu tek bir aygıt yazılımı adının ardından sıfır veya daha fazla isteğe bağlı mod adı gelir. Adlar `-` ile birleştirilir. Aygıt yazılımı adı `overlays/firmware-<firmware>/` içindeki genişletme katmanlarını seçer. Her mod adı `overlays/mods/<mod>/` içinden katman ekler. Modları serbestçe birleştirebilirsiniz, örneğin `extended-devel`, `extended-qemu` veya `extended-devel-qemu`.

Kullanılabilir aygıt yazılımlarını ve modları listelemek için `make mods` çalıştırın.

Adlandırma ve kendi modunuzla katkıda bulunma kuralları için [Modlar](mods.md) sayfasına bakın.

## Genişletme Katmanları {#overlays}

Genişletme katmanları, kapsamlarına ve derleme modlarına göre gruplandırılır. Her katmanın numarası, kendi kategorisindeki uygulanma sırasını gösterir.

### Katman Kategorileri {#overlay-categories}

- **common/** - Tüm aygıt yazılımı derlemelerine uygulanan temel değişiklikler
- **firmware-\<name\>/** - Belirli bir aygıt yazılımına özgü değişiklikler, örneğin `firmware-extended/`
- **mods/\<name\>/** - `PROFILE` girdisine `-<name>` ekleyerek etkinleştirilen, birleştirilebilir isteğe bağlı katmanlar, örneğin `mods/devel/`

## Derleme Seçenekleri {#build-options}

- `extended-devel` - `overlays/mods/devel/` içindeki `devel` mod katmanlarını ekler
  - Örneğin `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - `overlays/mods/qemu/` içindeki `qemu` mod katmanlarını ekler (QEMU geliştirme ortamı için eth0 çalışırken takma desteği ve virtio-touch hwdb eşlemesi)
  - Örneğin `./dev.sh make build PROFILE=extended-qemu`
  - Sabitlenmiş emülatör çekirdeği Zstandard kalıplarını bağlayamadığı için QEMU profillerinde SquashFS için gzip kullanılır. Yazıcı profilleri Zstandard kullanmaya devam eder.
  - QEMU, tarayıcının yeni oturumları kabul etmesi için sanal saatten aldığı ana bilgisayar saatini korur.
- `extended-afc` - **Deneysel. ForgeU1 sürümlerine dahildir.** `overlays/mods/afc/` içindeki `afc` mod katmanlarını ekler. CAN veri yolu üzerinden fiziksel AFC donanımı (dağıtıcı, tampon ve kanal denetimi) için tam [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) eklentisini kurar. Aşağıdaki [Deneysel AFC Modu](#experimental-afc-mod) bölümüne bakın.
  - Örneğin `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Deneysel. ForgeU1 sürümlerine dahildir.** Anycubic ACE desteği için `overlays/mods/multiace/` içindeki, bakımı sürdürülen `multiace` modunu ekler. Bu profil `extended-afc` profilinden ayrıdır.
  - Örneğin `./dev.sh make build PROFILE=extended-multiace`

### Devel Modu Özellikleri {#devel-mod-features}

`devel` moduyla derlenen aygıt yazılımında ek geliştirme araçları bulunur:

**Entware Paket Yöneticisi**

> Entware, güven düzeyi çok düşük bir bileşen olarak değerlendirilir.
> İleride haber verilmeden kaldırılabilir.

Devel modu, ek paketler kurmak için Entware desteği içerir. Devel aygıt yazılımıyla açtıktan sonra Entware'i başlatın:

```bash
entware-ctrl init
```

Bu işlem `/userdata/extended/entware` konumunda Entware ortamını hazırlar ve başlangıç paketlerini kurar.

Diğer entware-ctrl komutları:

- `entware-ctrl start` - Entware'i etkinleştirir (/opt dizinini bağlar)
- `entware-ctrl stop` - Entware'i devre dışı bırakır (/opt bağlantısını kaldırır)
- `entware-ctrl nuke` - Entware kurulumunu tamamen kaldırır

İlk kurulumdan sonra Entware deposundan paket kurmak için `opkg` kullanın.

### Deneysel AFC Modu {#experimental-afc-mod}

> **Deneysel:** `afc` modunun bakımını ForgeU1 yürütmez.
> [Modlar](mods.md#rules) sayfasına bakın. Mod herhangi bir zamanda
> haber verilmeden bozulabilir veya kaldırılabilir. ForgeU1 sürümlerinde isteğe bağlı profil olarak sunulur.
> Aygıt Yazılımı Yapılandırması'nda açıkça etkinleştirilene kadar devre dışıdır.

Olağan `extended` derlemesindeki [AFC-Lite uyumluluk katmanı](afc-lite.md) yalnızca durum bildirir. `afc` modu, CAN veri yolu üzerinden fiziksel AFC donanımı (dağıtıcılar, tamponlar ve kanal denetimi) kullananlar için **tam** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) eklentisini ekler. Mod şu işlemleri yapar:

- Derleme sırasında kaynak projedeki `AFC-Klipper-Add-On` deposunu şu konuma klonlar:
  `/home/lava/AFC-Klipper-Add-On`.
- Kart üzerindeki CAN yongasını 1 Mbps hızında başlatan udev kuralları ekler.
  Böylece harici AFC mikrodenetleyicilerine ulaşılabilir. Kablolama ve mikrodenetleyiciye yazılım yükleme için [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) sayfasına bakın.
- Moonraker'ın G kodu üst veri ayrıştırıcısını ve Klipper'ın ekstrüder işleyişini
  AFC'nin sanal kanal ekstrüderleriyle uyum için yamalar.
- Fluidd veya Mainsail'deki Aygıt Yazılımı Yapılandırması'nın
  **Entegrasyonlar** bölümüne **AFC-Klipper-Add-On Eklentisini Etkinleştir** anahtarı ekler. Bu anahtar, eklentiyi Klipper'a bağlamak için kendi kurulum aracını çalıştırır. `extended-afc` derlemelerinde bile varsayılan olarak kapalıdır. AFC Lite ile tam eklenti aynı anda çalışamaz. Tam eklentiyi etkinleştirmek AFC Lite yapılandırmasını kaldırır. Tam eklenti etkinken AFC Lite etkinleştirilemez. Önce tam eklentiyi kapatın.

### Dizin yapısı {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Genişletme katmanı yapısı {#overlay-structure}

Her genişletme katmanı dizini şunları içerebilir:

- `patches/` - Çıkarılan aygıt yazılımına uygulanan yama dosyaları
- `root/` - Aygıt yazılımının kök dosya sistemine kopyalanan dosyalar
- `scripts/` - Aygıt yazılımı derlenirken çalıştırılan betikler
- `pre-scripts/` - Ana derleme işleminden önce çalıştırılan betikler

### Uygulama sırası {#application-order}

Genişletme katmanları şu sırayla uygulanır:

1. `common/` içindeki tüm genişletme katmanları (numara sırasıyla)
1. `firmware-${firmware}/` içindeki aygıt yazılımına özgü genişletme katmanları (numara sırasıyla)
1. `PROFILE` içindeki her `-${mod}` için, verilen sırayla `mods/${mod}/` içindeki moda özgü genişletme katmanları (numara sırasıyla)

### Firmware Config işlevleri {#firmware-config-functions}

Genişletme katmanları, `/usr/local/share/firmware-config/functions/` içindeki YAML dosyalarıyla Firmware Config sayfasına girdi ekler. Her sayfa yüklemesinde her girdinin `get_cmd` ve `if` değeri değerlendirilir ve Firmware Config 96 MB bellek sınırı içinde çalışır; bu yüzden süreç başlatmayan biçimleri tercih edin:

- Tam olarak `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` biçimindeki bir `get_cmd` süreç içinde okunur (betikle aynı ayrıştırıcı ve varsayılanlar).
- `config` kullanan bir `if`, komut çalıştırmadan bir `extended2.cfg` değerini karşılaştırır.

Durum bölümleri, ayarlar, eylemler, hızlı eylemler ve bağlantılar yalnızca isteğe bağlı `if` koşulları sağlandığında gösterilir. Bir koşul şunlardan biridir:

```yaml
# Bir kabuk komutu; 0 ile çıkarsa doğrudur
if: test -e /var/run/printer-v1

# Bir yapılandırma değeri. Anahtar ayarlanmamışsa `default` geçerlidir (belirtilmezse boş),
# `file` extended2.cfg dışında bir yapılandırma dosyasını okur ve mutlak yol olmalıdır
if: {config: [components, upgrade], default: none, is: stable}

# `is` listedeki herhangi bir değerle eşleşir, `not` hiçbiriyle eşleşmez
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: listedeki her koşul sağlanır. `all:` düz bir listeyle aynı işi yapar
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: en az biri sağlanır. `any` ve `all` iç içe kullanılabilir
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` ve `all`, sonucu belirleyen ilk koşulda durur; bu yüzden yapılandırma denetimlerini komutlardan önce yazın. Düz listeye yalnızca en üst düzeyde izin verilir; `any` veya `all` içinde `all:` kullanın.

Değerler metin olarak karşılaştırılır. YAML mantıksal değerleri `true` ve `false` olur; yapılandırma dosyasında bu sözcükler varsa `yes`, `no`, `on` ve `off` değerlerini tırnak içine alın.

Koşulu geçersizse veya değerlendirilemiyorsa girdi gizlenir ve nedeni günlüğe yazılır; örneğin bilinmeyen bir anahtar, boş bir liste, 5 saniyeden uzun süren bir komut veya ayrıştırılamayan bir yapılandırma dosyası. `if` içeren bir durum bölümü, öğelerinden hiçbirinin değeri yokken de gizlenir.

Bir ayar veya eylem çalıştırılmadan önce koşul yeniden denetlenir; böylece açık kalmış bir sayfa artık kullanılamayan bir girdiyi çalıştıramaz. `if`; `if_cmd`, `if_config` ve bağlantıların `condition` anahtarının yerini alır. Bu anahtarlardan birini hâlâ içeren bir girdi gizlenir ve günlüğe yazılır.

### Kaynak Klipper yamalarını entegre etme {#integrating-upstream-klipper-patches}

`firmware-extended/` içindeki `11-patch-klipper` genişletme katmanı, kaynak Klipper commit'lerini eski sürüme uyarlar. Yeni yamalar eklemek için:

1. **Commit'i GitHub'dan yama olarak indirin:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub, commit URL'sinin sonuna `.patch` eklendiğinde commit'i yama olarak sunar.

2. **Dosya adında sıra öneki ve commit karmasını kullanın:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Dosyayı genişletme katmanındaki hedef yola yerleştirin:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   `patches/` dizini aygıt yazılımının köküne karşılık gelir. Bu nedenle `patches/home/lava/klipper/`, yamaları Klipper'ın kurulu olduğu `/home/lava/klipper/` dizinine uygular.

4. **İlgisiz bölümleri yamadan çıkarın:**
   Kaynak commit'lerde çoğu zaman burada geçerli olmayan `docs/` ve yapılandırma değişiklikleri bulunur. Bu bölümleri çıkarıp yalnızca `klippy/` içindeki Python kodu değişikliklerini bırakın.

5. **Değişiklikleri genişletme katmanının README dosyasında belgeleyin:**
   `11-patch-klipper/README.md` dosyasına kaynak commit'lerin bağlantılarını ekleyin.

## Proje yapısı {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Yapılandırma {#configuration}

Temel aygıt yazılımını ve çekirdeği yapılandırmak için `vars.mk` dosyasını düzenleyin.

## Aygıt yazılımını çıkarma {#extract-firmware}

Temel aygıt yazılımını çıkarmak ve incelemek için:

```bash
./dev.sh make extract
```

Çıktı: `tmp/extracted-<version>/` (`vars.mk` içindeki `FIRMWARE_VERSION`)

## Aygıt yazılımını yükseltme {#upgrade-firmware}

Aygıt yazılımını derleyip doğrudan bağlı bir yazıcıya yüklemek için:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Örnek:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Betik varsayılan olarak SSH parolası olarak `snapmaker` kullanır. Farklı bir parola kullanmak için:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Sürüm yayımlama süreci {#release-process}

Proje, sürümleri yayımlamak için GitHub Actions ve Semantik Sürümleme (`vMAJOR.MINOR.PATCH`) kullanır:

1. [CHANGELOG.md](../CHANGELOG.md) dosyasına sürüm için bir bölüm ekleyin veya önceki SemVer etiketinden sonraki commit'leri `scripts/generate_changelog.py` aracının sınıflandırmasını bekleyin
2. `main` dalına `v1.0.0` gibi bir sürüm etiketi gönderin veya `.github/workflows/release.yaml` iş akışını elle başlatın
3. ForgeU1 profilleri (`extended`, `extended-afc`, `extended-multiace`), modüler katmanlar ve uygulama manifesti oluşturulur
4. Sınıflandırılmış sürüm notları ve sağlama toplamları oluşturulur ve GitHub Releases'ta yayımlanır

## Araçlar {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Android aygıt yazılımı paketleme aracı
- `img_maker` - Rockchip kalıpları oluşturur
- `img_unpack` - Rockchip kalıplarını açar
- `mkkrnlimg` - Çekirdek kalıpları oluşturur

### upfile {#upfile}

Snapmaker güncelleme dosyalarından aygıt yazılımını çıkaran araç.
