---
title: "rsync ve OpenSSL"
---

# rsync ve OpenSSL {#rsync-and-openssl}

ForgeU1'in neden hazır bir rsync ikilisi sunmak yerine rsync'i kaynak koddan derlediği ve derlemenin koruması gereken koşullar.

## Dosya konumları {#where-it-lives}

- Kurucu: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (rsync 3.2.9'u kaynak projenin tar arşivinden derler ve ikili dosyayı `/usr/local/bin/rsync` konumuna kurar).
- Genişletme katmanı notları: `overlays/firmware-extended/01-system-utils/README.md`.
- Test: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (stok kök dosya sistemine göre bağlama kontrolleri ve `qemu-aarch64` çalıştırması, yazıcı gerekmez).

## Hata (#632) {#the-bug-632}

Aygıt yazılımında OpenSSL 3.2.1 bulunur. Stok kök dosya sisteminde yalnızca `libcrypto.so.3` vardır. `libcrypto.so.1.1` bulunmaz. Bu durum, stok `U1_2.1.2.159` aygıt yazılımı `scripts/extract_squashfs.sh` ile çıkarılarak doğrulandı.

Genişletme katmanının eskiden kurduğu rsync ikili dosyası, `download.samba.org` üzerindeki hazır CentOS 8 aarch64 arşivinden geliyordu (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8, OpenSSL 1.1 ile geldiği için ikili dosya OpenSSL 1.1'e karşı derlenmişti:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

ve `OPENSSL_1_1_0` sürüm gereksinimini kaydediyordu. Yazıcıda tam olarak #632'de bildirilen hatayı verdi:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

`libcrypto.so` konumundan `libcrypto.so.1.1` konumuna bir sembolik bağlantı oluşturulduğunda ise:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

Sembolik bağlantı sorunu çözmez. İkili dosyanın istediği sürümlü semboller OpenSSL 3'te yoktur. `download.samba.org` üzerinde OpenSSL 3'e karşı derlenmiş hazır bir aarch64 rsync ikilisi bulunmaz (daha yeni derlemeler yalnızca x86_64/macOS/Cygwin içindir). İndirme URL'sini değiştirmek sorunu çözmez. İkili dosya derlenmelidir.

## Düzeltme sonrası davranış {#behaviour-after-the-fix}

`rsync_install.sh`, kaynak projenin **kaynak kodu** arşivini indirir (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, kaynak projenin `v3.2.9` sürüm arşivi için yayımladığı karma değeriyle aynı). Arşivi `rsync-src-3.2.9.tar.gz` olarak önbelleğe alır. Bu giriş eski hazır `rsync-3.2.7.tar.gz` önbellek girişinden ayrıdır. Depodaki aarch64 araç zinciriyle, derleme kalıbındaki arm64 OpenSSL 3 geliştirme dosyalarını kullanarak çapraz derler (`libssl-dev:arm64`, `.github/dev/Dockerfile` tarafından zaten kurulmuş).

Üç koşul (tümü betik veya test tarafından doğrulanır):

1. **İkili dosya, aygıt yazılımıyla gelen OpenSSL'e bağlanır.** Derlenen
   ikili dosya `NEEDED libcrypto.so.3` (ve yalnızca `libc.so.6`) bağımlılığını ve stok `libcrypto.so.3` (OpenSSL 3.2.1) tarafından sağlanan `OPENSSL_3.0.0` sürüm gereksinimini kaydeder. Kurucu, `libcrypto.so.3` ile bağlanmayan veya hâlâ `libcrypto.so.1.1` ile bağlanan bir ikili dosyayı kurmaz. Derleme ortamı ileride değişirse çalışamayan bir ikili dosya yayımlanması yerine derleme başarısız olur.
2. **Derleme makinesinden başka kitaplık bağlanmaz.** Aygıt yazılımında
   bulunmayan isteğe bağlı kitaplıklar (xxhash, zstd, lz4, ACL, xattrs) yapılandırma sırasında açıkça devre dışı bırakılır. Paketle gelen popt ve zlib, `--with-included-popt --with-included-zlib` ile seçilir. Böylece derleme, ana bilgisayarın dinamik `libpopt` veya `libz` kitaplıklarına bağlanmaz. Eski hazır ikili dosya da bu kitaplıkları kullanmadığından özellikler değişmez. `rsync --version`, eskisi gibi `openssl-crypto` ve `md5 md4 sha1 none` sağlama toplamı listesini bildirir.
3. **İkili dosya küçük kalır ve yalnızca hedefte çalışır.** İkili dosyadaki gereksiz semboller,
   `60-app-camera` içindeki `01-v4l2-mpp.sh` ile aynı yönteme göre çapraz `strip` ile kaldırılır. `create_firmware.sh` içindeki son kök dosya sistemi denetimi, ARM dışındaki ikili dosyaları reddeder.

Derlemeye ilişkin bir ayrıntı: Debian'ın `libcrypto.so.3` bileşeni bağlama sırasında `libz` ve `libzstd` ister. Bu nedenle derleme `-Wl,-rpath-link,<multiarch-lib-dir>` seçeneğini geçirir. Bu seçenek yalnızca bağlama sırasında geçerlidir. İkili dosya rpath kaydetmez. Çalışma zamanında aygıt yazılımının kendi (Buildroot) `libcrypto.so.3` kitaplığı yüklenir ve yalnızca `libc.so.6` gerektirir.

## Doğrulama {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` yazıcı olmadan çalışır. `NEEDED` girişlerini ve her `GLIBC_*` / `OPENSSL_*` sürüm gereksinimini stok kök dosya sisteminin kitaplıklarına göre denetler. Stok kök dosya sistemini sysroot olarak kullanıp `rsync --version` komutunu `qemu-aarch64` altında çalıştırır ve işlevsel bir `rsync -a --checksum` eşitlemesi yapar (içerik, sembolik bağlantı, temiz yeniden çalıştırma). Eski ikili dosya üçüncü argüman olarak verilirse olumsuz kontrol de çalışır. Eski ikili dosya aynı test ortamında #632 `libcrypto.so.1.1` hatasını vermelidir. Bu kontrol, testin hatayı yakaladığını doğrular.
