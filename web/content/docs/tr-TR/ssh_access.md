---
title: "SSH erişimi"
---

# SSH erişimi {#ssh-access}

v1.2.0'dan itibaren yazıcının kendi arayüzü SSH erişimini destekler.

`Settings` > `Maintenance` > `Root Access` > Agree (kabul etmek için aşağı kaydırın) > `Open` yolunu izleyin.

SSH'yi yazıcının web arayüzünden açıp kapatın:

1. Tarayıcıda `http://<printer-ip>/firmware-config/` adresini açın.
2. SSH erişimi bölümüne inin ve şunlardan birini seçin:
   - `Enabled` - Parola ve açık anahtarla oturum açma
   - `Enabled (Public key only)` - Yalnızca açık anahtarla oturum açma, parola ile oturum açma kapalı
   - `Disabled`

## USB üzerinden SSH'yi etkinleştirme {#enabling-ssh-via-usb}

İlk kurulum tamamlanamıyorsa veya dokunmatik ekrana ya da web arayüzüne erişemiyorsanız (örneğin `[remote_access]` `ssh` ayarını `false` değerine döndüren `extended-recover.txt` veya `full-recover.txt` kullanıldıktan sonra), FAT32 biçimli bir USB bellekle açılışta SSH'yi etkinleştirebilirsiniz:

1. FAT32 biçimli bir USB bellekte `enable-ssh.txt` adlı boş bir dosya oluşturun
   (Windows'ta dosya uzantıları gizliyse `enable-ssh.txt.txt` adı da tanınır).
2. USB belleği yazıcıya takın ve yazıcıyı yeniden başlatın.
3. Açılış sırasında `S49extended-config`, `[remote_access]` `ssh` ayarına `true` değerini yazar. Bunun için
   `extended2.cfg`, tetikleyici dosyayı yalnızca `[remote_access]` `ssh` ayarı `true` olarak okunursa siler. USB bellekteki `enable-ssh-log.txt` dosyasına bir tanılama günlüğü (UTC zaman damgası, SSH etkinleştirme sonucu ve `eth0` ile `wlan0` üzerindeki IPv4 adresleri) yazar ve bellekteki yazma işlemlerini diske aktarır. `extended2.cfg` ayrıştırılamazsa veya `ssh` değeri `true` olarak okunmazsa `enable-ssh.txt` USB bellekte kalır, `enable-ssh-log.txt` hatayı kaydeder ve `extended-recover.txt` önerir.
4. Yazıcı arka planda Dropbear yanıtını ve IPv4 adresi atanmasını en fazla 90 saniye bekler. Günlükte `dropbear` hizmetin yanıt verip vermediğini, `ssh_enable` ise ayarın uygulanıp uygulanmadığını gösterir. USB belleği çıkarmadan önce tam 2 dakika bekleyin.
5. USB belleği çıkarın ve gerekirse `enable-ssh-log.txt` dosyasını kontrol edin.
   Bu dosyadan sonucu doğrulayabilir veya yazıcının IP adresini öğrenebilirsiniz.

`enable-ssh.txt`, `ssh` ayarını her zaman `true` yapar. `ssh` değeri `pubkey_only` idiyse tetikleyici bu değeri değiştirir ve web arayüzünde `Enabled (Public key only)` değerini yeniden ayarlayana kadar parola ile oturum açılabilir.

SSH erişimini kaybetmeden yapılandırmayı sıfırlamak için `enable-ssh.txt` dosyasını aynı USB bellekte `extended-recover.txt` dosyasının yanına koyabilirsiniz. Ayrıntılar için [USB üzerinden SSH'yi yeniden etkinleştirme](firmware_config.md#re-enabling-ssh-via-usb) bölümüne bakın.

## Oturum açma bilgileri {#credentials}

- Kullanıcı: `root` / Parola: `snapmaker`
- Kullanıcı: `lava` / Parola: `snapmaker`

`Enabled (Public key only)` ayarında bu parolalar kabul edilmez. Anahtarla oturum açın.

## Açık anahtarla oturum açmayı ayarlama {#setting-up-public-key-login}

Açık anahtarınızı yüklemek için parola ile oturum açma gerekir. `Enabled (Public key only)` seçeneğine geçmeden önce şu adımları izleyin:

1. Web arayüzünde SSH ayarını `Enabled` olarak değiştirin.
2. Yukarıdaki parolayı kullanarak açık anahtarınızı ihtiyaç duyduğunuz her kullanıcı için yazıcıya kopyalayın:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id`, anahtarı yazıcıdaki `~/.ssh/authorized_keys` dosyasının sonuna ekler. Bu dosya kalıcı depolamadaki bir dosyaya bağlantıdır (bkz. [yetkili anahtarlar](#authorized-keys)).
3. Anahtarın çalıştığını doğrulamak için anahtarla oturum açın:

   ```bash
   ssh root@<printer-ip>
   ```

4. Web arayüzünde SSH ayarını `Enabled (Public key only)` olarak değiştirin.

Anahtar yüklenmeden `Enabled (Public key only)` seçeneğine geçerseniz artık SSH üzerinden oturum açamazsınız. Web arayüzünden SSH ayarını tekrar `Enabled` yapıp bir anahtar yükleyin.

## Bağlanma {#connecting}

```bash
ssh root@<printer-ip>
```

`<printer-ip>` yerine yazıcınızın IP adresini yazın.

## Yetkili anahtarlar {#authorized-keys}

Açık anahtarlar her kullanıcı için ayrı bir dizinde saklanır:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

`/oem/dropbear/` dizinini yalnızca `root` açabilir. Orijinal aygıt yazılımı her açılışta `/oem/printer_data/` içindeki her şeyin sahipliğini `lava` kullanıcısına verir, bu yüzden `root` anahtarları bu dizinin dışında tutulur.

SSH ilk kez başlatıldığında her kullanıcının `~/.ssh/authorized_keys` dosyası, yukarıda belirtilen dosyaya simgesel bağlantı olarak oluşturulur ve eklenen anahtarlar yeniden başlatmalarda korunur. `~/.ssh/authorized_keys` zaten normal bir dosya olarak varsa olduğu gibi bırakılır ve `/oem` konumuna taşınmaz.

Önceki sürümler `root` anahtarlarını `/oem/printer_data/dropbear/` içindeki `authorized_keys_root` dosyasında saklıyordu. Güncellemeden sonra SSH ilk kez başlatıldığında bu dosya `/oem/dropbear/` konumuna taşınır ve eski yola işaret eden `/root/.ssh/authorized_keys` simgesel bağlantısı yeni yola işaret edenle değiştirilir. Taşıma bir kez yapılır. `lava` eski dosyaya yazabiliyordu, bu nedenle `/oem/dropbear/authorized_keys_root` dosyasında yalnızca tanıdığınız anahtarların bulunduğunu kontrol edin.

SSH kurulumu, simgesel bağlantı olan anahtar dosyalarını veya dizinlerini atlar ve yolu günlüğe kaydeder.

## Ana makine anahtarı {#host-key}

Ed25519 ana makine anahtarı `/oem/dropbear/dropbear_ed25519_host_key` konumunda saklanır ve yalnızca `root` okuyabilir. Bu konumda anahtar yoksa `dropbearkey` ile oluşturulur. Önceden `/oem/printer_data/dropbear/` içinde bulunan `dropbear_ed25519_host_key` anahtarı, güncellemeden sonra SSH ilk kez başlatıldığında bir kez buraya taşınır. Böyle bir anahtar yoksa onun yerine `/etc/dropbear/dropbear_ed25519_host_key` konumundaki anahtar taşınır. Her iki durumda da yazıcı aynı ana makine anahtarını korur ve SSH istemcileri anahtar değişikliği uyarısı göstermez.

Önceki derlemelerden yükseltmelerde, taşınan ana makine anahtarı daha önce `lava` kullanıcısının okuyabildiği `/oem/printer_data/dropbear/` konumunda saklanıyordu. Yeni bir anahtar oluşturmak için `/oem/dropbear/dropbear_ed25519_host_key` dosyasını ve varsa `/etc/dropbear/dropbear_ed25519_host_key` dosyasını silip SSH'yi yeniden başlatın. Bundan sonra SSH istemcileri anahtar değişikliği uyarısı gösterir.

## Parolaları değiştirme {#changing-passwords}

Parola değişikliklerinin yeniden başlatmalarda korunması için veri kalıcılığını etkinleştirin. [Veri kalıcılığı](data_persistence.md) belgesine bakın.

## Güvenlik {#security-considerations}

- SSH, yazıcınızın sistemine tam erişim sağlar
- SSH'yi yalnızca güvenilir ağlarda etkinleştirin
- Gereksiniminiz olmadığında SSH'yi devre dışı bırakmayı değerlendirin
- İlk oturum açmada varsayılan kimlik bilgilerini değiştirin veya açık anahtarla kimlik doğrulaması kullanın
