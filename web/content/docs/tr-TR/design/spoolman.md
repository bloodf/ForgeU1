---
title: "Spoolman entegrasyon tasarımı"
---

# Spoolman entegrasyon tasarımı {#spoolman-integration-design}

# Spoolman özel alanları {#spoolman-custom-fields}

| Varlık | Anahtar | Amaç |
|--------|-----|---------|
| `spool` | `card_uids` | Makarayla ilişkili NFC UID'leri. Virgülle ayrılmış, büyük harfli onaltılık değerler |
| `filament` | `variant` | Filament alt türü veya çeşidi (ör. "Silk", "Matte") |

İki alan da Spoolman'in çift serileştirilmiş dize biçimini kullanır. İç değer saklanmadan önce JSON olarak kodlanır. Örneğin tek bir `"AABBCCDD"` UID'si `"\"AABBCCDD\""` olarak saklanır. `spoollink` okurken kodu çözer, yazarken yeniden kodlar.

## `card_uids` özel alanı {#card_uids-custom-field}

NFC etiket UID'leri, Spoolman makara varlığındaki `card_uids` adlı özel alanda saklanır.

### Alan tanımı (ilk bağlantı denemesinde oluşturulur) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### Aktarım biçimi {#wire-format}

`extra.card_uids` değeri **JSON olarak kodlanmış bir dizedir**. İstemci, dize değerini göndermeden önce JSON tırnakları içine alır. Böylece başka bir JSON dizesi içeren JSON dizesi olarak ulaşır:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Çözümlenen iç dize, virgülle ayrılmış büyük harfli onaltılık UID listesidir:

```
AABBCCDD,11223344
```

### Kodlama kuralı {#encoding-rule}

Virgülle ayrılmış UID dizesi yazılmadan önce JSON olarak kodlanmalıdır:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Kod çözme kuralı {#decoding-rule}

Okuma sırasında varsa dıştaki JSON tırnaklarını kaldırın. Hem kodlanmış hem ham biçimi işleyin:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### `card_uids` için PATCH gövdesi {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID biçimi {#uid-format}

NFC etiket UID'leri **ayraçsız, büyük harfli onaltılık** biçimdedir:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Eşitleme mantığı ("Geçerli makaraya ekle, diğerlerinden kaldır") {#sync-logic-add-to-current-remove-from-others}

NFC etiketi tarandığında veya bir makaraya atandığında:

1. `GET api/v1/spool/{id}` üzerinden hedef makarayı **alın**.
2. Henüz listede yoksa etiket UID'sini `extra.card_uids` alanına **ekleyin**.
3. Güncellenen UID listesini `PATCH api/v1/spool/{id}` üzerinden **yazın**.
4. Aynı UID'yi içeren diğer etkin makaraları **arayın**. Makaraları
   `limit` ve `offset` kullanarak 1.000 öğelik sayfalar hâlinde alın, ardından `card_uids` ile filtreleyin. Eksik dolu bir sayfa aramayı sonlandırır. Yinelenen makara kimliği sonucu geçersiz kılar.
5. Diğer her makaranın `card_uids` alanından UID'yi **kaldırın** ve `PATCH` ile geri yazın.

Önbellek uzlaştırması aynı sayfalanmış anlık görüntüyü kullanır. Bir sayfa alınamazsa önbelleğe dokunulmaz. Filament Yöneticisi de etkin makaraları sayfa sayfa alır ve her makara kimliğini bir kez gösterir. Taşıma aracı arşivlenmiş makaraları da kapsar.

---

## `variant` özel alanı (filament) {#variant-custom-field-filament}

Filament çeşidi (ör. "Silk", "Matte"), Spoolman filament varlığındaki `variant` adlı özel alanda saklanır.

### Alan tanımı (ilk bağlantı denemesinde oluşturulur) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

Değer, `card_uids` ile aynı JSON kodlu dize biçimini kullanır:

```
extra.variant = "\"Silk\""
```

### Çeşit içeren filament oluşturma isteğinin gövdesi {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Spoolman'in yerleşik etiketleri {#spoolman-native-tags}

Spoolman v0.27.0, donanım UID'sini anahtar olarak kullanan NFC/RFID etiketleri ekledi ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Etiket yalnızca bir makaraya veya filamente bağlıdır. UID, `card_uids` ile aynı biçimde, ayraçsız ve büyük harfli onaltılık değere dönüştürülür.

| İşlem | İstek |
|-----------|---------|
| Ara | `GET api/v1/spool?tag={uid}` |
| Bağla | `{"uid": "{uid}"}` ile `POST api/v1/spool/{id}/tag`. Başka bir makara etiketi tutuyorsa `spool_id` ile `409` |
| Bağlantıyı kaldır | `DELETE api/v1/spool/{id}/tag/{uid}` |

Makara yanıtları bağlantılı etiketleri `tags: [{"uid": ...}]` olarak içerir.

## Depolama yöntemini seçme {#choosing-the-store}

SpoolLink ve Filament Yöneticisi tek bir depolama yöntemi kullanır. Bu yöntem, `extended2.cfg` dosyasının `[spoolman]` bölümünde `tag_store` ile seçilir ve Moonraker'ın `[spoollink]` bölümüne yazılır:

- `card_uids` (varsayılan) - Her Spoolman sürümünde `card_uids` özel alanı.
- `native` (deneysel) - Yerleşik etiketler. SpoolLink, `GET api/v1/info` uç noktasını başlangıçta ve her
  kart çözümlemesinden önce, `0.27.0` veya daha yeni bir sürüm bildirene dek denetler. Daha eski bir sunucuda başka bir yönteme dönmek yerine kart çözümlemesi hatayla sonuçlanır.

## Yöntem değiştirme ve veri taşıma {#switching-and-migration}

Firmware-config içindeki **Spoolman etiket depolama** ayarı depolama yöntemini değiştirir. Moonraker'ı durdurur, `spoollink_migrate.py --host {url} {store}` çalıştırır, yalnızca taşıma başarılıysa `tag_store` değerini ayarlar ve Moonraker'ı yeniden başlatır. Betik, tüm makaraları (`limit=1000&offset=...&allow_archived=true`, her sayfayı alarak) listeler ve her bağlantıyı seçilen depoya taşır.

`native` yöntemine geçerken, her `card_uids` girdisi için:

- Etiketi yerleşik etiket olarak bağlar, sonra `card_uids` alanından kaldırır.
- Başka bir makara etiketi zaten tutuyorsa bağlamadan `card_uids` alanından kaldırır
  (`409`). Yerleşik etiket, daha yeni bağlantıyı temsil eder.
- Girdiyi `card_uids` alanında bırakıp bildirir. Bu durum, aynı UID birden çok makarada bulunuyorsa veya
  bağlama başarısız olursa geçerlidir.

`card_uids` yöntemine geçerken, makaranın her etiketini `card_uids` alanına ekler (alan yoksa oluşturur), UID'yi diğer makaraların `card_uids` alanından kaldırır ve sonra etiketin bağlantısını keser. `0.27.0` sürümünden eski Spoolman sürümlerinde yerleşik etiket olmadığı için veri taşınmaz.

**Spoolman etiket taşımasını yeniden dene** işlemi (firmware-config Sorun Giderme bölümü), geçerli depolama yöntemi için betiği yeniden çalıştırır ve yerinde kalan girdileri taşımayı tekrar dener.

# `spoollink` bileşen akışı {#spoollink-component-flow}

`spoollink`, Moonraker yapılandırmasında `[spoollink]` bölümü varsa yüklenen bir Moonraker bileşenidir (`moonraker/components/spoollink.py`). Moonraker olay döngüsünde çalışır ve yerleşik `http_client`, `klippy_apis` ve `spoolman` bileşenlerini doğrudan kullandığı için ayrı bir WebSocket bağlantısı tutmaz.

1. Oluşturulurken `spoollink`, `server.register_remote_method("spoollink_resolve_spool", ...)` çağrısını yapar.
   Moonraker her Klippy `ready` olayında bileşeni Klipper'a yeniden kaydeder. Böylece bağlantı Klipper yeniden başlatıldığında korunur.
2. Başlangıçta (`component_init`) `spoollink`, `GET api/v1/field/spool` ve
   `GET api/v1/field/filament` çağrılarını yaparak `card_uids` ve `variant` özel alanlarının varlığını doğrular. Eksik alanları `POST api/v1/field/{entity}/{key}` üzerinden oluşturur (`card_uids` yalnızca [kart UID deposu](#choosing-the-store) olarak kullanıldığında oluşturulur). `tag_store: native` kullanıldığında önce `GET api/v1/info` ile yerleşik etiket desteğini kontrol eder.
3. Klipper (veya AFC), `spoollink_resolve_spool` çağrısını `channel`, `spool_id` ve/veya `card_uid` ile yapar.
   `POST /server/spoollink/assign` aynı adımı G-code kullanmadan doğrudan çalıştırır. `spool_id: 0` verilirse işlem değişir. `spoollink/set`, `status: "clear"` ile çağrılır ve kart bağlantısı kaldırılır.
4. `spoollink` makarayı Spoolman üzerinden bulur:
   - Kimliğe göre: `GET api/v1/spool/{id}`
   - Kart UID'sine göre: Yerleşik etiketlerle `GET api/v1/spool?tag={uid}`, diğer yöntemde
     `GET api/v1/spool?limit=1000` sonuçları istemci tarafında `extra.card_uids` ile filtrelenir
     (virgülle ayrılmış, JSON olarak kodlanmış büyük harfli onaltılık UID'ler).
5. Hem `spool_id` hem `card_uid` verilirse önce diğer makaralardan aynı
   UID kaldırılır. Bir UID aynı anda yalnızca bir makaraya ait olabilir. Kart makaraya henüz bağlanmamışsa `spoollink` bağlantıyı kurar. Yerleşik etiketlerle `POST api/v1/spool/{id}/tag`, diğer yöntemde `{"extra": {"card_uids": "\"UID1,UID2\""}}` ile `PATCH api/v1/spool/{id}` kullanılır (Spoolman özel alan API'sinin gerektirdiği JSON kodlu dize).
6. İşlem başarılı olursa `spoollink`, çözümlenen filament bilgisini Klipper'a iletmek için
   `spoollink/set` uç noktasını çağırır. Klipper `[spoollink]` yönlendiricisinin kaydettiği bu uç nokta verileri `filament_protocol.FILAMENT_INFO_STRUCT` ile birleştirip `print_task_config` öğesine uygular.
7. SpoolLink `force_generic_vendor` etkinleştirildiğinde Snapmaker dışındaki filamentlerin
   Klipper'a gönderilen üst verilerinde üretici olarak `Generic` kullanılır ve çeşit alanı temizlenir. Çözümlenen Spoolman nesnesi, makara kimliği, kart UID'si, önbellek verileri, etkin makara izlemesi ve kullanım raporları değişmez.
8. Klipper üst verileri `print_task_config` içinde saklar ve aboneleri bilgilendirir.
   `AFC_lane.get_status()`, `spool_id` verisini Fluidd/Mainsail'e sunar.
9. `clear_missing_card` etkin olduğunda (varsayılan), bir `filament_detect`
   güncellemesinde `CARD_EVENT_TIME` daha yeniyse, `CARD_UID` ve `CARD_TYPE` yoksa ve `OFFICIAL` yanlışsa okuma sırasında kart bulunmamıştır. Kanalın makarası `spoollink` tarafından kart okumasıyla atanmışsa ve `print_task_config` hâlâ o makara kimliğini tutuyorsa `spoollink`, `spoollink/set` üzerinden boş bilgi gönderip kanalı temizler. İşlemler kanal kilidiyle sıralanır. Stok Klipper da filament çıkarıldığında aynı işlemi yapar. Spoolman'deki makaraya dokunulmaz ve kart bağlantısı korunur. Kart yeniden okunduğunda makara tekrar yüklenir. Kartsız atanan makarada (boş kanalda `SET_SPOOL_ID`), yanıt veren ancak okunamayan etikette (`CARD_TYPE` ayarlı), kanalın makarası başka bir yerden değiştirildiğinde veya `/server/spoollink/assign` üzerinden doğrudan temizlendiğinde kanal temizlenmez. Makara atayan kart yalnızca Moonraker belleğinde izlendiği için Klipper yeniden başlatıldıktan sonraki ilk okumada da kanal temizlenmez.


# Test {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh`, her sürüm için yeni bir `ghcr.io/donkie/spoolman` kapsayıcısında `spoolman_test.py` çalıştırır (varsayılan `0.27.0` ve `0.26.1` veya belirtilen sürümler). Test, Moonraker'ın bazı parçalarını taklit ederek gerçek `spoollink` bileşenini yükler. `spoollink_migrate.py` ve firmware-config komutlarını geçici bir `extended2.cfg` üzerinde çalıştırır. Her iki kart UID deposunu, iki yönde taşımayı ve eski Spoolman sürümünde yerleşik etiketlerin reddedilmesini kapsar. Docker ve Python 3, firmware-config kontrolleri için de PyYAML gereklidir.

Aynı dizindeki `spoollink_assign_test.py` ise `/server/spoollink/assign` ve `spoollink/set` temizleme işlemini Docker olmadan, bellek içi Spoolman ile test eder.
