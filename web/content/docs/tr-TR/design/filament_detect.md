---
title: "Harici RFID desteği"
---

# Harici RFID desteği {#external-rfid-support}

Bu belge ForgeU1'in harici RFID entegrasyon sözleşmesini tanımlar. Derleme ve genişletme katmanı iş akışı için bkz. [Kaynaktan derleme](../development.md).

## `filament_detect` alanları {#filament_detect-fields}

`filament_detect` nesnesi, `FILAMENT_INFO_STRUCT` içinde kanal başına filament durumunu tutar. Aynı alan adları:

- `result.status.filament_detect.info[channel]` konumunda `GET /printer/objects/query?filament_detect` tarafından döndürülür
- `info` nesnesinde `POST /printer/filament_detect/set` tarafından kabul edilir (yalnızca yazılabilir alt küme kabul edilir, bilinmeyen anahtarlar reddedilir)

Yazılabilir alanlar:

| Alan | Tür | Kabul edilen değerler / biçim | Notlar |
|---|---|---|---|
| `VENDOR` | `string` | Herhangi bir dize | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Diğer değerler kabul edilir ancak RFID protokolüyle eşlenmez |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Diğer değerler kabul edilir ancak RFID protokolüyle eşlenmez |
| `RGB_1` | `int` | Tamsayı RGB değeri | |
| `RGB_2` | `int` | Tamsayı RGB değeri | Okumada `COLOR_NUMS` >= 2 gerekir |
| `RGB_3` | `int` | Tamsayı RGB değeri | Okumada `COLOR_NUMS` >= 3 gerekir |
| `RGB_4` | `int` | Tamsayı RGB değeri | Okumada `COLOR_NUMS` >= 4 gerekir |
| `RGB_5` | `int` | Tamsayı RGB değeri | Okumada `COLOR_NUMS` >= 5 gerekir |
| `MULTI_MODE` | `int` | `0` = bölüm, `1` = renk geçişi | Çok renkli gösterim modu (Snapmaker değerleri). `filament_color_multi[channel].mode` olarak bildirilir |
| `ALPHA` | `int` | 0..255 aralığında tamsayı | |
| `HOTEND_MIN_TEMP` | `int` | Tamsayı | |
| `HOTEND_MAX_TEMP` | `int` | Tamsayı | |
| `BED_TEMP` | `int` | Tamsayı | |
| `CARD_UID` | `list[int]` | Bayt değerlerinden oluşan tamsayı dizisi | Fiziksel bir etiketin bulunduğunu gösterir. Filament verilerinden bağımsızdır |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Etiketin donanım türü. Filament verilerinden bağımsızdır |
| `SKU` | `int` | Tamsayı | |

Salt okunur alanlar (sorguda döndürülür, `set` tarafından kabul edilmez):

| Alan | Notlar |
|---|---|
| `ARGB_COLOR` | Türetilen değer: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `info`, `CARD_UID` dışında en az bir filament alanı içerdiğinde `true` |
| `CARD_EVENT_TIME` | Kanal kaydı `filament_detect/set` veya yerel M1/NTAG donanım okuması tarafından son yazıldığında geçerli olan `float`, `self.reactor.monotonic()` |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Türetilen değer: Verilen `RGB_x` alanlarının sayısı (en az 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## API sözleşmesi: `filament_detect/set` {#api-contract-filament_detectset}

Uç nokta:

- `POST /printer/filament_detect/set`

İstek biçimi:

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| Alan | Zorunlu | Tür | Kabul edilen değerler |
|---|---|---|---|
| `channel` | Evet | `int` | `0..3` |
| `info` | Hayır | `object` | Aşağıdaki ayarlama davranışına bakın |
| `clear` | Hayır | `int` veya `bool` | `0` (varsayılan) veya `1`. `1` ile birlikte filament alanı verilmezse `print_task_config` içindeki yuva da boşaltılır |

Yanıt:

- Başarılı: `{"state": "success"}`
- Hata: `{"state": "error", "message": "..."}`

### Ayarlama davranışı {#set-semantics}

Uç noktanın dört modu vardır. Modu, `info` içindeki filament alanları belirler. `CARD_UID` bu seçimden bağımsızdır ve etiket filament verisi taşımasa bile fiziksel varlığını kaydetmek için herhangi bir modda verilebilir:

| Mod | `info` içeriği | `OFFICIAL` | Güncelleme yolu |
|---|---|---|---|
| Tam güncelleme | Bir veya daha fazla filament alanı (± `CARD_UID`) | `true` | `_filament_info_update` çağrılır ve `print_task_config` eşitlenir |
| Etiket var, veri yok | Yalnızca `CARD_UID` | `false` | Doğrudan atama. `print_task_config` değişmez |
| Filament verisi yok | Boş (`{}`) | `false` | Doğrudan atama. Filament alanları `FILAMENT_INFO_STRUCT` varsayılanlarına döner. `print_task_config` değişmez |
| Etiket okunmadı | Eksik | Değişmez veya `false` | Yuvada sıfırdan farklı `CARD_UID` varsa yalnızca `state` boşta durumuna alınır ve kayıt korunur. Diğer durumlarda boş `info` ile aynı davranır |

`clear: 1` son üç modu değiştirir. Yuva `print_task_config` içinde resmî olarak kayıtlıysa orada da boşaltmak için `_filament_info_update` çağrılır. Kullanıcının ayarladığı filament resmî kayıt sayılmaz ve hiçbir zaman kaldırılmaz. `clear: 1` varsa ve `info` yoksa kayıt, `CARD_UID` içerdiğinde bile temizlenir.

Yuvayı boşaltmak isteyen okuyucu `clear: 1` göndermelidir:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Etiket bulamayan okuyucu `info` alanını göndermez. Tek bir başarısız okuma, daha önce okunan kartı kaldırmaz. Kayıt, filament çıkarıldığında `FILAMENT_DT_CLEAR` ile veya boş `info` ya da `clear: 1` içeren bir çağrıyla temizlenir.

`has_params` hesaplanmadan önce hem `CARD_UID` hem `CARD_TYPE` nesneden çıkarılır. Bu alanlar `OFFICIAL` hesabına hiçbir zaman katılmaz. Donanım okumalarında `CARD_TYPE` otomatik doldurulur (`filament_protocol_ndef` üzerinden `NTAG`, `filament_protocol` üzerinden `M1`).

`channel` normalde hedef baskı kafasını tanımlar. Harici okuyucu için isteğe bağlı RFID tutucu eşlemesi etkinleştirildiğinde fiziksel makara tutucuyu tanımlar ve filament durumu güncellenmeden önce yapılandırılan baskı kafasına eşlenir. Varsayılan harici modda mevcut API istemcileri aynı şekilde çalışır.

## openrfid entegrasyonu {#openrfid-integration}

OpenRFID, `filament_detect/set` uç noktasını Moonraker üzerinden çağırır. Aktarım yöntemi, `extended2.cfg` içindeki `[components] openrfid_transport` ile veya [firmware-config](../firmware_config.md) içindeki **OpenRFID Moonraker aktarımı** ayarıyla seçilir:

| Değer | Dışa aktarıcı | Yapılandırma dosyaları | Moonraker `force_logins` ile |
|---|---|---|---|
| `socket` (varsayılan) | `moonraker_socket_exporter`, `/oem/printer_data/comms/moonraker.sock` üzerinde JSON-RPC `printer.filament_detect.set` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Çalışır, soket oturum açmayı gerektirmez |
| `http` (eski yöntem) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | 401 durum koduyla reddedilir |

İki yöntem de aynı verileri gönderir. `openrfid_user.cfg` içinde yukarıdaki bir bölümün yalnızca bazı anahtarları değiştirilecekse dışa aktarıcı bölümüne seçilen aktarımın bölüm adı verilmelidir. Örneğin `[moonraker_socket_exporter success_exporter]`.

Dışa aktarıcılar:

| Dışa aktarıcı | Olay | Yük | Etki |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Yalnızca UID ayarlanır. Etiket yükünün kodu çözülemese bile donanım UID'si alınır |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Etiket okunmadı. Algılama sonlandırılır ve yuvadaki mevcut kart korunur |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Etiketin filament verileriyle tam güncelleme |

İstek üzerine okuma modunda boş bir UID, etiketin algılanmadığı bir deneme sayılır. Deneme hakkı kalmadığında OpenRFID `TAG_NOT_PRESENT` olayını gönderir.

İşleyici `color_mode` `gradient` bildirirse `success_exporter`, `MULTI_MODE` `1` gönderir. Diğer durumlarda `0` gönderir. `05-openspool-gradient-color-mode.patch` yaması, OpenRFID'nin OpenSpool işleyicisine `color_mode` ile `color_type` ve `additional_color_hexes` okuma desteğini ekler. `19-snapmaker-color-mode.patch` yaması, Snapmaker işleyicisine `color_mode` desteği ekler: Snapmaker M1 etiketlerinde `MULTI_MODE` değeri `0` ise `segment`, diğer tüm değerlerde `gradient` olur. Diğer işleyiciler `0` bildirir.

## OpenSpool U1 Extended Format girdisi {#openspool-u1-extended-format-input}

Bu aygıt yazılımı, **OpenSpool U1 Extended Format** adlı bir OpenSpool çeşidi kullanır.

Asgari yük:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Genişletilmiş yük:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

OpenSpool U1 Extended eşleme profili:

| OpenSpool alanı | `filament_detect/set.info` | `print_task_config` hedefi | Kural |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | Dizeyi olduğu gibi aktar |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | Büyük harf önerilir |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | Dizeyi olduğu gibi aktar |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | `RRGGBB` biçimine getir ve tamsayıya dönüştür. Alfa daha sonra eklenir |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | Tamsayıyı olduğu gibi aktar. `RGB_1` ile birleştirilip `RRGGBBAA` elde edilir |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | Yalnızca `filament_detect` içinde saklanır |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | Yalnızca `filament_detect` içinde saklanır |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | Tek bir tabla sıcaklığına indirgenir |
| `protocol` | `N/A` | `N/A` | Yalnızca ayrıştırıcı doğrulamasında kullanılır |
| `version` | `N/A` | `N/A` | Uç noktada karşılık gelen alan yok |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | `RGB_2`..`RGB_5` alanlarına eşlenir. `COLOR_NUMS` toplam renk sayısından türetilir |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer değerlerinden Snapmaker değerlerine dönüşüm: `0` (renk geçişi) `1` olur. `1` veya eksik değer (varsayılan) `0` olur |
| `diameter` | `N/A` | `N/A` | Uç noktada karşılık gelen alan yok |
| `weight` | `N/A` | `N/A` | Uç noktada karşılık gelen alan yok |

### Örnek {#example}

Kaynak OpenSpool U1 Extended yükü:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

İlk çağrı (harici köprü veya istemcide dönüştürme ve yazma):

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

İlk çağrının yanıtı:

```json
{
  "state": "success"
}
```

İkinci çağrı (`filament_detect` okuma):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

İkinci çağrının yanıtı (ilgili alt küme):

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

Üçüncü çağrı (`print_task_config` okuma):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Üçüncü çağrının yanıtı (ilgili alt küme):

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

Bu örnekteki dönüşüm adımları:

| Kaynak | Dönüştürülen değer | Hedef alan |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| Türetilen | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` kuralı | Boş olmayan `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| Eşitlenen kimlik | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Kaynaklar {#references}

Depodaki genişletme katmanları:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper kaynak kodu:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
