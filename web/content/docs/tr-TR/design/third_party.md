---
title: "Üçüncü taraf entegrasyonları"
---

# Üçüncü taraf entegrasyonları {#third-party-integrations}

Bu aygıt yazılımı, üçüncü taraf entegrasyonlarını kriptografik olarak doğrulanan isteğe bağlı indirmelerle sağlar.

## Tasarım ilkeleri {#design-principles}

Yazıcının temel işlemleri için şart olmayan ve çok yer kaplayan harici bileşenler aygıt yazılımı kalıbına dahil edilmez. Bu bileşenler:

1. Kullanıcı etkinleştirdiğinde indirilir
2. Belirli sürümlere sabitlenir
3. SHA256 sağlama toplamlarıyla doğrulanır

Bu yöntem aygıt yazılımı kalıbını küçültür, bileşenlerin bağımsız olarak güncellenmesini sağlar ve temel işlevlerle isteğe bağlı işlevleri ayrı tutar.

## Uygulama düzeni {#implementation-pattern}

Harici bileşenleri tüm entegrasyonların ortak paket yöneticisi `extended-pkg` kurar. Paket yöneticisi arşivi indirir, sağlama toplamını doğrular, dosyaları çıkarır ve `latest` hedefini günceller. Entegrasyon yalnızca *hangi paketin* indirileceğini, `extended-pkg` aracının `/usr/local/share/extended-pkg/<name>` içinden yüklediği bir tanım dosyasında belirtir.

`extended-pkg`, `01-system-utils` genişletme katmanıyla gelir. Her tanım dosyası, uygulamaya ait genişletme katmanında bulunur.

### Örnek {#example}

VPN entegrasyonu (`extended-pkg tailscale`) bu düzeni örnekler:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Özellikler:
- Sürüm `1.92.5` değerine sabitlendi
- Kaynak projenin paket deposundan indirilir
- Doğrulama için SHA256 sağlama toplamı doğrudan kodda belirtilir
- Aygıt yazılımı kalıbına dahil edilmez
- `/oem/apps/tailscale/tailscale-${PKG_VERSION}` konumuna kurulur ve `/oem/apps/tailscale/latest` burayı gösterir

### Tanım başvurusu {#definition-reference}

Üç değişken zorunludur:

| Değişken | Anlamı |
| --- | --- |
| `PKG_VERSION` | Sabitlenen sürüm. |
| `PKG_URL` | Arşiv URL'si. Arşiv bir `.zip` veya gzip ile sıkıştırılmış tar dosyasıdır. |
| `PKG_SHA256` | Arşivin beklenen sağlama toplamı. |

Diğer değişkenler isteğe bağlıdır ve varsayılan değerleri `<name>` üzerinden türetilir:

| Değişken | Varsayılan | Anlamı |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | İletilerde kullanılan okunabilir ad. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Kurulum kök dizini. |
| `PKG_PREFIX` | `<name>` | Sürüme özgü dizin adı, `-$PKG_VERSION` hariç. Arşiv `<name>-<version>` konumuna açılmıyorsa bu değeri ayarlayın. |
| `PKG_STRIP_COMPONENTS` | `1` | Arşiv açılırken yolun başından atılan dizin sayısı, `1` veya `0`. Arşiv dosyaları tek bir dizinin içinde değil, arşivin en üst düzeyindeyse `0` ayarlayın. |
| `PKG_BINARIES` | *(yok)* | Paketin kurulu sayılması için kurulum dizinine göre var olması ve çalıştırılabilir olması gereken yollar. Değer boşsa kurulum dizininin varlığı yeterlidir. |
| `PKG_CLEAN_PATHS` | *(yok)* | `clean` tarafından kaldırılan ek yollar. Örneğin kurulum kök dizini dışında tutulan durum dizinleri. |
| `PKG_LEGACY_DIR` | *(yok)* | `latest` öncesine ait kurulum dizini. Bir yükseltmeyle değiştirilene kadar kullanılır, ardından kaldırılır. |

İndirmenin ötesinde işlem gerektiren bir tanım şunu belirtebilir:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Arşiv çıkarıldıktan sonra, kurulum nihai konumuna taşınmadan önce hazırlık dizininde çalışır. Sıfırdan farklı çıkış kodu kurulumu başarısız kılar. OctoEverywhere bunu sanal ortamını oluşturmak için kullanır.

### Entegrasyon ekleme {#adding-an-integration}

1. Bir tanım dosyasını şu konuma yerleştirin:
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>`. En az `PKG_VERSION`, `PKG_URL` ve `PKG_SHA256` değerlerini ayarlayın.
2. `check` aracının tam kurulumu kısmi kurulumdan ayırt edebilmesi için `PKG_BINARIES` ayarlayın.
3. Genişletme katmanının firmware-config işleminden `extended-pkg <name> download` çağırın
   ve uygulamanın başlatıldığı her yerde `extended-pkg <name> exec <binary>` çağırın.
4. Bileşeni aşağıdaki gereksinimlere göre belgeleyin.

`extended-pkg` aracının kendisini değiştirmek gerekmemelidir. Değişiklik gerekirse uygulama adına bağlı özel durum eklemek yerine yeni bir `PKG_*` ayarıyla denetlenmesini sağlayın.

## Katı sürümlendirme {#strict-versioning}

Her harici bileşen belirli bir sürüme sabitlenir:
- Sürüm numaraları paket tanımında doğrudan belirtilir
- Otomatik güncelleme yapılmaz
- Yükseltme için yeni sürüm ve sağlama toplamı içeren bir aygıt yazılımı güncellemesi gerekir
- Aynı aygıt yazılımı sürümü, harici bileşenin aynı sürümünü indirir

İndirmeler SHA256 sağlama toplamlarıyla doğrulanır. Doğrulama başarısız olursa kurulum durdurulur.

## Paket yöneticisi arayüzü {#package-manager-interface}

`extended-pkg <name> <command>` şu işlemleri sunar:

- `check` - Bileşenin kurulu olup olmadığını doğrular
- `needs_upgrade` - Kurulu sürümün sabitlenen sürümden farklı olup olmadığını bildirir
- `download` - Bileşeni indirir, doğrular ve kurar
- `upgrade` - Bileşeni yeniden indirir ve mevcut kurulum üzerine kurar
- `clean` - Kurulu bileşeni kaldırır
- `exec <binary> [args...]` - Kurulu bileşendeki bir ikili dosyayı çalıştırır

## Belgeleme gereksinimleri {#documentation-requirements}

Üçüncü taraf bileşenleri ilgili kategori dosyasında (ör. `docs/vpn.md`, `docs/cloud.md`) şu bilgilerle belgelenmelidir:

1. **Tarafsız teknik açıklama** - Bileşenin ne yaptığını tanıtım dili kullanmadan açıklayın
2. **Kurulum talimatları** - Bileşeni nasıl etkinleştirip indireceğinizi açıklayın
3. **Yapılandırma** - Gereken hazırlık ve yapılandırma adımlarını belirtin
4. **Kullanım** - Kurulumdan sonra bileşenin nasıl kullanılacağını açıklayın
5. **Sınırlamalar** - Bilinen kısıtları veya sorunları belirtin
6. **Bu belgeye başvuru** - Teknik ayrıntılar için bu tasarım belgesine bağlantı verin

Belgelerde olgulara dayalı, tarafsız bir dil kullanın. Pazarlama metinleri ve öznel iddialar eklemeyin.
