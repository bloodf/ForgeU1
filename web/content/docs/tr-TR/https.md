<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS varsayılan olarak kapalıdır. **Aygıt Yazılımı Yapılandırması → Ayarlar → Uzaktan Erişim → HTTPS sertifikası** altında etkinleştirin. HTTPS, Fluidd, Mainsail, Aygıt Yazılımı Yapılandırması ve kameralar, Syncthing ve Yapay Zekâ Asistanı dahil bunların nginx vekil uç noktalarını sunar. Mevcut web kimlik doğrulama ayarları geçerliliğini korur.

HTTPS etkinken yazıcıyı 443 numaralı bağlantı noktasında `https://` ve sunucu sertifikasının kapsadığı bir adla açın. ACME doğrulama istekleri dışındaki 80 numaralı bağlantı noktasına gelen harici istekler HTTPS'ye yönlendirilir. Yazıcının yerel hizmetleri geri döngü üzerinden HTTP kullanmaya devam edebilir.

HTTPS ayarları değiştirilince nginx yeniden başlar ve değişikliği gönderen sayfanın bağlantısı kesilebilir. Bağlantı kesilirse yazıcıyı yeni URL'sinden açın. HTTP'ye dönmek ve istemci sertifikası zorunluluğunu kaldırmak için **Devre dışı** seçeneğini kullanın. Ayarlar ve sertifika güncelleme işlemi baskı sırasında kullanılamaz. Otomatik ACME yenilemeleri, nginx'i yeniden başlatmadan sertifikayı yeniden yükler.

Bu korumalar yalnızca nginx'in işlediği trafiğe uygulanır. Moonraker'ın 7125 numaralı bağlantı noktası ve RTSP kamera yayınları gibi doğrudan hizmet bağlantı noktaları mevcut protokollerini ve erişim kurallarını korur. Tüm Moonraker istemcileri nginx üzerinden bağlanabiliyorsa Moonraker'ın **Yalnızca Yazıcı** ayarını kullanın. Dilimleyicileri ve diğer istemcileri HTTPS URL'sini kullanacak ve sertifikaya güvenecek şekilde güncelleyin.

## Sertifika Dosyaları {#certificate-files}

Dizini oluşturmak ve seçilen modun gerektirdiği dosyaları kurmak için yetkili bir root SSH oturumu kullanın. Kaynak anahtar ve kimlik bilgisi dosyalarını paylaşılan veya eşitlenen depolama alanlarına koymayın.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

`/oem/forgeu1-https` altındaki tüm girdi dosyaları root kullanıcısına ait, `0600` izin modunda normal dosyalar olmalıdır. Dizinde doğrudan JSON dosyası oluşturmadan önce `umask 077` ayarını yapın. Dizin, etkin sertifikayı ve ACME hesap anahtarlarını da içerir. Dizini paylaşılan depolama alanlarına veya başkalarının okuyabileceği yedeklere koymayın.

### Kendinden imzalı {#self-signed}

Bir yıl geçerli sertifika oluşturmak için **Kendinden imzalı** seçeneğini seçin. Sertifika, yazıcının ana makine adını, `.local` adını ve geri döngü adresini kapsar. Etkinleştirmeden önce kullandığınız diğer DNS adlarını ve sabit IP adreslerini `settings.json` içine ekleyin:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Açık sertifikayı güvenilir SSH bağlantınız üzerinden `/oem/forgeu1-https/active/fullchain.pem` konumundan kopyalayın. Destekleniyorsa tarayıcınızın veya aygıtınızın güven deposuna aktarın. SHA-256 parmak izini tarayıcının gösterdiği sertifikayla karşılaştırabilirsiniz:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Ad ekledikten sonra veya sertifikanın süresi dolmadan yeniden oluşturmak için **İşlemler → Hizmetler → HTTPS sertifikasını güncelle** seçeneğini kullanın. Her istemcide yeni sertifikaya güvenin.

### Elle {#manual}

`fullchain.pem` dosyasına önce sunucu sertifikasını, ardından ara sertifikaları, `key.pem` dosyasına ise eşleşen şifresiz PEM anahtarını kurun. İstemcilerin kullandığı adları veya IP adreslerini sertifikanın Subject Alternative Name uzantısına ekleyin. Aygıt Yazılımı Yapılandırması'nın kabul etmesi gereken özel ana makine adlarını `settings.json` dosyasında `names` altında listeleyin. **Elle sertifika** seçeneğini seçin. Dosyaları değiştirdikten sonra yeni sertifika ve anahtar çiftini yüklemek için **HTTPS sertifikasını güncelle** işlemini çalıştırın.

### ACME {#acme}

`settings.json` içine bir `acme` nesnesi ekleyin ve **ACME** seçeneğini seçin. Varsayılan dizin Let's Encrypt'tir. Yazıcının çalışan DNS'e, doğru saate ve ACME dizinine erişime ihtiyacı vardır. Özel bir sertifika yetkilisi kendi HTTPS dizin URL'sini kullanabilir. Özel bir güven zinciri için sertifika yetkilisi paketini `/oem/forgeu1-https/acme-ca.pem` olarak kurun ve her istemcide sunucu sertifikasını imzalayan yetkiliye güvenin.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01, sertifika yetkilisinin alan adı için DNS'te yayımlanan her adres üzerinden yazıcının 80 numaralı bağlantı noktasına ulaşabilmesini gerektirir. HTTP üzerinden erişilemiyorsa veya joker karakterli sertifika gerekiyorsa DNS-01 kullanın. Joker karakterli sertifika için Aygıt Yazılımı Yapılandırması'nın kabul etmesi gereken yazıcının tam ana makine adını üst düzey `names` listesine ekleyin. DNS-01 için `challenge` değerini `dns-01` yapın ve RFC 2136 güncellemelerini kabul eden bir DNS sunucusu yapılandırın. Yalnızca ilgili `_acme-challenge` TXT kayıtları için yetkilendirilmiş bir TSIG anahtarı kullanın. Sertifika yetkilisi bu kayıtları sorgulayabilmelidir. Harici Hesap Bağlama (EAB) gerektiren özel bir sertifika yetkilisi için iki EAB alanını da ekleyin. İlgili alanları `acme-secrets.json` içine kaydedin:

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

Yenileme günde iki kez çalışır. ACME dizini, adlar veya doğrulama ayarı değiştiğinde, otomatik yenilemeden önce değişiklikleri uygulamak için **HTTPS sertifikasını güncelle** işlemini kullanın. Yenileme mevcut kimlik bilgisi dosyalarını okur. Yeni sertifika alınamazsa etkin sertifika yerinde kalır.

## İstemci sertifikaları {#client-certificates}

mTLS, nginx üzerinden sunulan HTTPS'ye istemci sertifikası doğrulaması ekler. Denetiminizdeki bir sertifika yetkilisinden istemci sertifikası ve özel anahtar alın. Bunları tarayıcıya veya istemciye, genellikle parola korumalı bir PKCS#12 dosyası olarak aktarın. `/oem/forgeu1-https/client-ca.pem` olarak yalnızca nginx'in güvenmesi gereken açık sertifika yetkilisi paketini kurun.

1. HTTPS'yi açın ve tarayıcının sunucu sertifikasına güvendiğini doğrulayın.
2. **İstemci sertifikaları → Ön denetim** seçeneğini seçin. Yazıcıyı yöneteceğiniz tarayıcıdan `https://<printer-name>/https-check` adresini açın. Adres, yalnızca doğrulama denetimini sunan 4443 numaralı bağlantı noktasına yönlendirir.
3. İstendiğinde istemci sertifikanızı seçin. Yalnızca denetim `Client certificate verification: SUCCESS` sonucunu bildirirse devam edin. mTLS'yi zorunlu kılmadan önce erişmesi gereken her tarayıcıyı ve istemciyi doğrulayın.
4. **Zorunlu** seçeneğini seçin ve olağan HTTPS URL'sini yeniden açın. 4443 numaralı bağlantı noktası kapanır. HTTPS istemcilerine ön denetimde doğrulanan sertifika yetkilisi paketinin güvendiği bir sertifika ve mevcut web kimlik doğrulama kurallarının gerektirdiği kimlik bilgileri gerekir.

İstemci sertifika yetkilisini değiştirmeden önce çalışan bir yönetim oturumunuz olduğundan emin olun. **Kapalı** seçeneğini seçin, yeni paketi yükleyin ve **Zorunlu** seçeneğini seçmeden önce ön denetimi tekrarlayın.

## Kurtarma {#recovery}

HTTPS veya mTLS erişimi engellerse USB sürücünün kök dizinine `https-recover.txt` adında boş bir dosya koyun ve sürücüyü yazıcıya takın. nginx çalışmıyorsa sürücü takılıyken yazıcıyı yeniden başlatın. Kurtarma HTTPS ve mTLS'yi kapatıp HTTP'yi geri yükler. Yazıcı, kurtarmayı uyguladıktan sonra işaret dosyasını siler. Sertifika girdi dosyaları sorun giderme ve yeniden yapılandırma için saklanır.

Root SSH erişiminiz varsa USB sürücüsü olmadan HTTP'ye dönmek için `/usr/local/sbin/forgeu1-https recover` komutunu çalıştırabilirsiniz.
