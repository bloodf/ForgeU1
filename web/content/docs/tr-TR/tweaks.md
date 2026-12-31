---
title: "Klipper ince ayarları"
---

# Klipper ince ayarları {#klipper-tweaks}

Klipper yapılandırması ve yazıcı özellikleri için gelişmiş deneysel ayarlar. Bu ayarlar [Aygıt yazılımı yapılandırması](firmware_config.md) web arayüzünden yapılır. **Isıtmalı Tabla Türü**, **Ayarlar → Snapmaker Bileşenleri** altındadır. **Nesne Bazlı Baskıda Güvenli Duraklatma** ile **Uyarlamalı Ağ İçin Nesne İşleme**, **Ayarlar → Baskı Tercihleri** altındadır. Bu sayfadaki diğer ayarlar **Ayarlar → İnce Ayarlar** altındadır. Klipper'ı yeniden başlatan ayarlar etkin baskı sırasında engellenir.

> **Uyarı**: Bunlar düşük seviyeli yazıcı ayarlarını değiştirebilen deneysel özelliklerdir. Dikkatli kullanın ve etkinleştirdikten sonra yazıcınızı yakından izleyin.

## `gd32h757` yongalı anakartlar {#mainboards-with-the-gd32h757-chip}

Bazı yazıcılarda `gd32h757` yongalı anakart bulunur. Bu yazıcılar `printer.cfg` yerine `printer_v2.cfg` yükler ve X, Y, Z motorlarını TMC sürücüsü olmadan çalıştırır. Kontrol etmek için sistem günlüğünde `Main MCU model:` girdisini arayın.

Bu anakartlarda **TMC Otomatik Ayarı**, **Azaltılmış TMC Akımı**, **Sürücü Fanı Hız Artışı** ve **En Yüksek Hız** gizlenir. Bu ayarlar TMC anakartı içindir. AFC-Klipper-Add-On eklentisinin tam sürümü de gizlenir. Diğer ayarlar ve `extended/klipper/` içindeki dosyalarınız her zamanki gibi çalışır.

`extended/klipper/` içindeki dosyalar `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` veya `[tmc2209 stepper_z]` kullanmamalıdır. Aksi takdirde Klipper açılmaz. Önceden kalan `tmc_autotune.cfg`, `tmc_current.cfg` veya `10_max_speed.cfg` varsa silin.

Ayrıntılar için [yazıcı sürümleri](design/printer_versions.md) belgesine bakın.

## TMC otomatik ayarı {#tmc-autotune}

X ve Y TMC2240 adım motoru sürücülerinin SpreadCycle akım kıyıcı ve gecikme yazmaçlarını ayarlar.

Orijinal `2.2.0` aygıt yazılımı, X ve Y TMC2240 sürücülerini SpreadCycle modunda çalıştırır (StealthChop ve CoolStep eşikleri etkin değildir). Referans konumuna aldıktan sonra `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` ve `SLOPE_CONTROL=2` değerlerini `SET_TMC_FIELDS` üzerinden uygular. StealthChop (`driver_PWM_*`) ve CoolStep (`driver_SE*`) yazmaçları orijinal SpreadCycle modunda etkisiz olduğundan `tmc_autotune.cfg` bunları atlar ve yalnızca etkin SpreadCycle parametrelerini (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` ve `driver_IRUNDELAY`) korur.

**Ne yapar?**
- `stepper_x` ve `stepper_y` üzerinde `driver_HEND` değerini orijinal `8` seviyesinden `9` seviyesine çıkarır. Referans konumuna alma sonrasında çalışan `SET_TMC_FIELDS` makrosu da bu değeri alır
- `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` ve `driver_IRUNDELAY: 0` değerlerini ayarlar
- Orijinal `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` ve `driver_TPFD: 2` değerlerini korur

**Riskler:**
- Motor rezonansını değiştirebilir veya motorların daha sıcak çalışmasına neden olabilir
- Ağır yük altında torku düşürebilir veya adım atlamalarına neden olabilir
- Orijinal varsayılanları geçersiz kılan düşük seviyeli sürücü parametrelerini değiştirir

**Öneri:**
- Bu ince ayarı etkinleştirdikten veya devre dışı bıraktıktan sonra motor titreşim telafisi (giriş şekillendirici / `SHAPER_CALIBRATE`) kalibrasyonunu yeniden çalıştırın
- İlk kullanımda motor sıcaklıklarını izleyin
- Üretim işlerinden önce basit baskılarla deneyin
- Sorun yaşarsanız ayarı yeniden devre dışı bırakın

**Yapılandırma:** Aygıt yazılımı yapılandırması web arayüzünde **Ayarlar → İnce Ayarlar → TMC Otomatik Ayarı** altında yapılandırın. Etkin baskı sırasında engellenir.

## Sürücü fanı hız artışı {#driver-fan-boost}

**Ayarlar → İnce Ayarlar → Sürücü Fanı Hız Artışı** varsayılan olarak kapalıdır. TMC2240 anakartlarda X ve Y sürücülerinin sıcaklığına göre güç kaynağı fanının hızını artırır. Daha sıcak olan sürücü, 55 °C'de fan hızının alt sınırını %40 yapar. Bu sınır 75 °C'de %100'e çıkar. Sıcaklık 52 °C'nin altına inerse veya iki sürücünün de sıcaklığı okunamazsa alt sınır kalkar. Orijinal nozul kuralları daha yüksek hız istemeye devam edebilir.

Her iki sıcaklığı, hız artışını ve güç kaynağı fanı hızını görmek için Klipper konsolunda `DRIVER_FAN_STATUS` çalıştırın. Sürücüler sıcakken fan daha gürültülü çalışabilir.

## Azaltılmış TMC akımı {#tmc-reduced-current}

X ve Y eksenlerinin adım motoru çalışma akımını 1,2 A'dan 1,0 A'ya düşürür.

**Ne yapar?**
- X ve Y eksenlerinin motor akımını 1,0 A'ya düşürür
- Motorların daha az ısınmasını sağlar
- Motorların daha sessiz çalışmasını sağlar

**Riskler:**
- Ağır yük veya hızlı hareketlerde adım atlamasına neden olabilir
- Zorlu baskılarda katman kaymasına yol açabilir
- Yüksek ivmede konumlandırma doğruluğunu düşürebilir

**Öneri:**
- Bu ince ayarı etkinleştirdikten veya devre dışı bıraktıktan sonra motor titreşim telafisi (giriş şekillendirici / `SHAPER_CALIBRATE`) kalibrasyonunu yeniden çalıştırın
- Etkinleştirdikten sonra baskı kalitesini izleyin
- Katman kaymasına veya konumlandırma sorunlarına dikkat edin
- Hareket sorunları yaşarsanız devre dışı bırakın

**Yapılandırma:** Aygıt yazılımı yapılandırması web arayüzünde **Ayarlar → İnce Ayarlar → Azaltılmış TMC Akımı** altında yapılandırın. Etkin baskı sırasında engellenir.

## En yüksek hız {#max-speed}

XY hareket sınırlarını yükseltir ve takım değişimlerini hızlandırır. Yalnızca hareket ayarları değişir. Adım motoru sürücüsü yazmaçları değiştirilmediğinden sensörsüz referans konumuna alma etkilenmez.

Her iki düzey de yazıcıyı Snapmaker'ın teslim ettiği hareket sınırlarının üzerinde çalıştırır. Aşağıdaki `Stock` sütunu nominal yapılandırmadır ve sağındaki tüm değerler makinenin belirtilen sınırlarını aşar. Bu değerleri topluluk denemiştir. Üretici doğrulaması yoktur ve daha yüksek hız aşınmayı artırır.

Değerler [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config) tarafından sağlanan verilere dayanır.

**İki düzey:**

| | Orijinal | Dengeli | Agresif |
|---|---|---|---|
| En yüksek XY hızı | 500 mm/sn | 600 mm/sn | 750 mm/sn |
| En yüksek ivme | 20000 mm/sn² | 22000 mm/sn² | 25000 mm/sn² |
| Takım değişim hızı | 400 mm/sn | 550 mm/sn | 700 mm/sn |
| Yavaş istasyon giriş hızı | 60 mm/sn | 40 mm/sn | 60 mm/sn |
| İstasyondan takım alma hızı | 10 mm/sn | 30 mm/sn | 50 mm/sn |
| Takım değişim ivmesi | 5000 mm/sn² | 12000 mm/sn² | 25000 mm/sn² |

**Düzey seçimi:** `Balanced` ile başlayın ve takım değişimleri güvenilir hâle gelince `Aggressive` düzeyine geçin. `Balanced` düzeyinde istasyona giriş hızı bilerek orijinal değerin altında tutulur. Bu hareket kısa olduğundan istasyona biraz daha yavaş yaklaşılması beklenen davranıştır.

**Gereksinimler:**
- İstasyon konumlarının doğru kalibre edilmesi
- Kayış gerginliğinin doğru olması
- Giriş şekillendiricinin yazıcınız için kalibre edilmesi (`SHAPER_CALIBRATE` komutunu çalıştırın)
- Takım değişimlerinin orijinal yapılandırmada güvenilir biçimde çalışması

**Riskler:**
- Yazıcı nominal sınırlarının üzerinde çalıştığı için daha hızlı aşınma
- İstasyon konumları hatalıysa takım istasyonlarına çarpma
- Ağır yük altında katman kayması ve adım atlama
- Daha yüksek sürücü ve motor sıcaklıkları
- Giriş şekillendirici kalibre edilmemişse titreşim izleri ve diğer baskı kusurları

**Öneri:**
- Etkinleştirmeden önce yazıcının kalibrasyonunu tamamlayın
- `Balanced` ile küçük bir deneme baskısı yapın ve ilk takım değişimlerini izleyin
- İstasyon hizalama sorunları veya katman kayması görürseniz devre dışı bırakın

**Not:** Bu ayar [Azaltılmış TMC Akımı](#tmc-reduced-current) ile birlikte kullanılamaz. X/Y motorlarını bu yükseltilmiş hız sınırlarıyla 1,0 A'da çalıştırmak denenmemiştir. Aygıt Yazılımı Yapılandırması bu birleşimi reddeder ve önce hangi ayarı devre dışı bırakmanız gerektiğini gösterir. [TMC Otomatik Ayarı](#tmc-autotune), En Yüksek Hız ile birlikte kullanılabilir. İkisi artık aynı ayarları değiştirmez.

**Yapılandırma:** Bu özellik **yalnızca** aygıt yazılımı yapılandırması web arayüzünden ayarlanabilir. Elle yapılandırma desteklenmez.

## Isıtmalı tabla türü {#heated-bed-type}

Takılı ısıtmalı tabla için yapılandırmayı seçer. Varsayılan `Stock` değeridir. `R3men Graphite Bed` seçeneğini yalnızca o tabla takılıysa seçin.

**Ne yapar?**
- En yüksek 120 °C sıcaklık dahil R3men termistör tanımını ve tabla ısıtıcısı ayarlarını uygular
- Z ekseni sınır anahtarı konumunu ve azami konumu 265 mm yapar, park hareketlerini 260,5 mm ile sınırlar
- Seçim değiştikten sonra Klipper'ı yeniden başlatır

**Termistör notu:** Orijinal ve R3men tablaların ikisi de standart 100K NTC termistör kullanır. R3men yapılandırması, sıcaklık ölçümünde bilerek bir ofset oluşturmak için farklı bir beta değeri (`4157.62`) kullanır. Bu nedenle tabla gösterilen sıcaklıktan daha sıcaktır. R3men, tabla köşelerinin hedef sıcaklığa ulaşmasına yardımcı olmak için bu ofseti eklemiş ve değeri [kurulum talimatlarında](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1) yayımlamıştır. Orijinal sensör tablosuna göre hesaplanan değerler:

| Gösterilen | Gerçek |
|-------|--------|
| 50 °C | 51,5 °C |
| 60 °C | 62,2 °C |
| 80 °C | 82,9 °C |
| 100 °C | 103,7 °C |
| 120 °C (sınır) | 123,9 °C |

R3men, tablanın 130 °C'ye kadar çalışabileceğini belirtir. R3men yapılandırmasını seçmek isteğe bağlıdır. Seçildiğinde `sensor_type: R3men_bed` kullanılır ve bunun için R3men termistör tanımı gerekir. R3men seçeneği, yukarıda açıklanan ısıtıcı ve Z ekseni ayarlarını da değiştirir.

Diğer R3men ayarlarını koruyarak beta değeri ofsetini kaldırmak için:
1. Aygıt yazılımı yapılandırmasında `R3men Graphite Bed` seçeneğini seçin
2. Fluidd veya Mainsail'de `extended/klipper/r3men_bed.cfg` dosyasını açın
3. `sensor_type: R3men_bed` yerine `sensor_type: Generic 3950` yazın
4. Dosyayı kaydedip Klipper'ı yeniden başlatın

`Generic 3950` yerleşik Klipper termistör türüdür ve özel tanım gerektirmez. Aygıt yazılımı yapılandırması termistörü ayrı seçemez. `R3men Graphite Bed` yeniden seçilirse dosyanın üzerine yazılır ve `sensor_type: R3men_bed` geri yüklenir. Gerekirse düzenlemeyi tekrarlayın.

**Riskler:**
- Farklı bir tabla için R3men yapılandırmasını seçmek, yanlış donanıma ait ısıtıcı ve Z ekseni ayarlarını uygular
- Yanlış ısıtıcı veya Z ekseni ayarları, güvenli olmayan ısıtmaya veya harekete yol açabilir

**Öneri:**
- Dilimleyicinin yazıcı ayarlarında **Baskı yüksekliği** değerini 260,5 mm yapın. R3men tabla daha kalındır ve Z hareket mesafesi daha kısadır
- R3men grafit ısıtmalı tablayı seçmeden önce takılı olduğunu doğrulayın
- Tablayı ilk kez ısıtırken ve Z eksenini hareket ettirirken yazıcıyı dikkatle izleyin
- Orijinal tablayı yeniden takarken ısıtmadan veya eksenleri referans konumuna almadan önce `Stock` seçeneğini seçin. O zamana kadar 120 °C sınırı, sıcaklık ofseti ve 265 mm Z yüksekliği etkin kalır

**Yapılandırma:** Aygıt yazılımı yapılandırması web arayüzünde **Ayarlar → Snapmaker Bileşenleri → Isıtmalı Tabla Türü** altında takılı tablayı seçin. Uyarıyı onaylayın. Seçimi uygulamak için Klipper yeniden başlatılır.

## Nesne bazlı baskıda güvenli duraklatma {#print-by-object-safe-pause}

Nesne bazlı baskıyı duraklatırken veya sürdürürken baskı kafasının daha yüksek tamamlanmış nesnelere çarpmasını önler.

**Ne yapar?**
- `PRINT_START` içinde `INNER_PAUSE.max_printed_z` değerini `0.0` olarak sıfırlar
- Geçerli Z, saklanan değeri her aştığında `SET_PRINT_STATS_INFO` içinde `max_printed_z` değerini yalnızca yukarı yönde günceller. Böylece her nesne için `CURRENT_LAYER` değerini sıfırlayan dilimleyiciler izlenen yüksekliği temizlemez
- Duraklatmada tablayı, orijinal 5 mm düşüş ile `max_printed_z` değerini ve ayarlı boşluğu (varsayılan `2.0` mm veya `5.0` mm) aşmak için gereken mesafeden büyük olanı kadar alçaltır. `move_z_max_heigh` üst sınırdır
- Baskı sürdürülürken `XY_FIRST=1` değerini `RESUME_BASE` öğesine aktarır. Böylece baskı kafası, tabla yükselmeden önce etkin nesnenin üzerinde yatay olarak hareket eder
- `Disabled` değeri seçildiğinde orijinal duraklatma ve sürdürme davranışına dönmek için `INNER_PAUSE` içindeki ek Z boşluğunu ve `INNER_RESUME` içindeki `XY_FIRST=1` öğesini atlar

**Seçenekler:**
- `Enabled — 2 mm clearance` (varsayılan): En yüksek basılmış nesneyle 2 mm boşluk bırakır
- `Enabled — 5 mm clearance`: En yüksek basılmış nesneyle 5 mm boşluk bırakır
- `Disabled`: Orijinal duraklatma düşüşünü ve çapraz sürdürme hareketini kullanır

**Yapılandırma:** Aygıt yazılımı yapılandırması web arayüzünde **Ayarlar → Baskı Tercihleri → Nesne Bazlı Baskıda Güvenli Duraklatma** altında yapılandırın. Etkin baskı sırasında engellenir.

## Klipper yaşam döngüsü kancaları {#klipper-lifecycle-hooks}

`_PRINT_START_`, `_PRINT_END_` ve `_CANCEL_PRINT_` önekleriyle kaydedilen özel `gcode_macro` kancalarını, Klipper'ın `print_hooks` eklentisi (`RUN_PRINT_HOOKS`) üzerinden çalıştırır. Makro örnekleri için [Klipper baskı kancaları](klipper_hooks.md) belgesine bakın.

**Ne yapar?**
- Eşleşen kancaları makro adına göre alfabetik sırayla yürütür
- Her kancayı ayrı hata işleyicisinde çalıştırır. Bir kanca başarısız olursa hata günlüğe ve konsola yazılır, diğer kancalar ve çağıran makro devam eder
- İptal kancaları çalışmadan önce ısıtıcıların kapatılması için `CANCEL_PRINT` içinde `_CANCEL_PRINT_` kancalarını `TURN_OFF_HEATERS` sonrasında çalıştırır
- Eksik yapılandırmanın bilinmeyen komut hatasına yol açmaması için `fluidd.cfg` içindeki kanca çağrılarını `{% if 'print_hooks' in printer %}` ile korur

**Seçenekler:**
- `Enabled (Error-Isolated)` (varsayılan): `extended/klipper/01_print_hooks.cfg` içinde `enabled: True` değerini ayarlar
- `Disabled`: Tüm yaşam döngüsü kancalarının atlanması için `extended/klipper/01_print_hooks.cfg` içinde `enabled: False` değerini ayarlar

**Yapılandırma:** Aygıt yazılımı yapılandırması web arayüzünde **Ayarlar → İnce Ayarlar → Klipper Yaşam Döngüsü Kancaları** altında yapılandırın. Etkin baskı sırasında engellenir.

## Uyarlamalı ağ için nesne işleme {#object-processing-for-adaptive-mesh}

Uyarlamalı ağ özelliklerini desteklemek için Moonraker dosya yöneticisinde nesne işlemeyi etkinleştirir.

**Ne yapar?**
- Nesne bilgilerini çıkarmak için G kodu dosyalarını işler
- Uyarlamalı ağ seviyeleme için sınırlar oluşturur
- Nesne başına baskı ayarlarına ve kontrollere izin verir

**Riskler:**
- Büyük G kodu dosyalarında (> 100 MB) çok uzun işlem sürelerine neden olabilir
- Dosya yüklemelerinde uzun gecikmelere yol açabilir
- Baskı gönderilirken Snapmaker Orca uzun süre %100'de kalabilir
- Dosya işlenirken bellek kullanımı yüksektir
- Baskının başlamasını geciktirebilir

**Önemli:**
- Uyarlamalı ağı kullanmak için bu ayarı etkinleştirmek tek başına yeterli değildir
- Dilimleyicinizin başlangıç G kodunu da `BED_MESH_CALIBRATE ADAPTIVE=1` kullanacak şekilde güncellemelisiniz
- Bu, Klipper'a yalnızca nesnelerin basılacağı alan için ağ oluşturmasını söyler

**Öneri:**
- **Tercih edilen yöntem:** Bu seçenek yerine dilimleyici ayarlarında `Exclude Object` seçeneğini etkinleştirin
- Dilimleyicinin ürettiği nesne etiketleri daha güvenilirdir ve sunucu tarafında işleme gerektirmez
- Moonraker nesne işlemeyi yalnızca dilimleyiciniz nesneyi hariç tutmayı desteklemiyorsa etkinleştirin
- Sık sık büyük G kodu dosyaları basıyorsanız devre dışı bırakın
- Etkinleştirdikten sonra dosya yükleme sürelerini izleyin
- İşleme çok yavaşsa büyük modelleri daha küçük baskılara bölmeyi değerlendirin

**Yapılandırma:** Bu özellik **yalnızca** aygıt yazılımı yapılandırması web arayüzünden ayarlanabilir. Elle yapılandırma desteklenmez.

## Otomatik tabla seviyelemeyi zorunlu kıl {#force-auto-bed-leveling}

Her baskı başlamadan önce tabla ağı oluşturmak için yazıcının tabla ağı kalibrasyonu tercihini geçersiz kılar.

- **Tam ağı zorunlu kıl**: Her baskıdan önce tam tabla ağı oluşturur (`extended/klipper/bed_leveling_force.cfg`).
- **Uyarlamalı ağı zorunlu kıl**: Yalnızca basılan nesnelerin kapladığı alanı ölçer (`extended/klipper/bed_leveling_adaptive_force.cfg`). Klipper'ın nesne sınırı verilerini alabilmesi için dilimleyicide **Nesneyi Hariç Tut** etkin olmalıdır. Aksi takdirde uyarlamalı ağ yerine tam ağ kullanılır.
- **Devre dışı** (varsayılan): Snapmaker'ın normal baskı tercihini izler.

**Ayarlar → Baskı Tercihleri → Tabla Ağı Kalibrasyonunu Zorunlu Kıl** altında yapılandırın. Etkin baskı sırasında engellenir.

## Hızlandırılmış çekimi zorunlu kıl {#force-timelapse}

`TIMELAPSE_START`, Snapmaker'ın hızlandırılmış çekim tercihini geçersiz kılabilir ve dilimleyici hızlandırılmış çekim makrolarını (`extended/klipper/timelapse_force.cfg`) her çağırdığında kayıt yapabilir.

Dilimleyici iki yöntemi de sunuyorsa geleneksel mod her katman değişiminde bir kare çeker. Akıcı mod önce baskı kafasını park eder. Kaydı zorlamak yöntem seçmez ve eksik makroları eklemez.

Dilimleyicinin G kodu `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` ve `TIMELAPSE_STOP` makrolarını çağırmalıdır.

**Ayarlar → Baskı Tercihleri → Hızlandırılmış Çekimi Zorla** altında yapılandırın (varsayılan `disabled`). Baskı sırasında değiştirilemez.

## Akıllı Akış Kalibrasyonu {#smart-flow-calibration}

Son başarılı akış kalibrasyonundan bu yana takılı filamenti boşaltılmamış, çıkarılmamış, düzenlenmemiş veya yeniden atanmamış baskı kafalarında baskı öncesi akış kalibrasyonunu atlar.

**Ne yapar?**
- Kanal durumunu ve filament imzasını izler (`print_task_config` üzerinde tanımlıysa `filament_spool_id` dahil, böylece SpoolLink'ten yapılan doğrudan atamalar kanalı geçersiz kılar)
- Kanal doğrulamasını hem `_PRINT_START_SMART_FLOW` üzerinden hem de kalibrasyon ve ön ısıtmayı saran işlevlerin içinden çalıştırır. Böylece Klipper yaşam döngüsü kancaları devre dışıyken de çalışır
- Bir kanalı yalnızca akış kalibrasyonu başarılı olduğunda (`flow_calibrator.py` üzerinden `SUCCESS=1`) geçerli olarak kaydeder. Böylece geri dönüş için kullanılan varsayılan değerler önbelleğe alınmaz
- `klipper.d/20-smart-flow-vars.sh` tarafından yönetilen ayrı bir `smart_flow_save_variables.cfg` sembolik bağlantısı kullanır. Başka bir etkin yapılandırma (örneğin `multiACE`) zaten bir tane tanımlıyorsa yönetici `[save_variables]` eklemez
- Her biri isteğe bağlı `EXTRUDER=0..3` parametresi kabul eden `SMART_FLOW_RESET` ve `SMART_FLOW_MARK_VALID` makrolarını sağlar

**Yapılandırma:** **Ayarlar → Baskı Tercihleri → Akıllı Akış Kalibrasyonu** altında yapılandırın (varsayılan `disabled`). Baskı sırasında değiştirilemez.

## Hızlı Nozul Soğutma {#fast-nozzle-cooldown}

Z ekseni hassas referanslamasından önce nozulun son soğutma aşamasında parça soğutma fanını kullanan deneysel özellik. **Ayarlar → Baskı Tercihleri → Hızlı Nozul Soğutma** altında etkinleştirin. Varsayılan olarak devre dışıdır ve baskı sırasında değiştirilemez.

Dilimleyicinin başlangıç G kodunda `FINELY_CLEAN_NOZZLE_STAGE_2` komutundan sonra, hassas `G28 Z` işleminden önce etkin nozul için verilen son `M109` komutunu bulun. Dilimleyicinin hedef sıcaklığını koruyarak yalnızca bu bekleme komutunu `FAST_NOZZLE_COOLDOWN S=<temperature>` ile değiştirin. Örneğin `M109 S130` yerine `FAST_NOZZLE_COOLDOWN S=130` yazın. Nozul temizliğinin iki aşamasını, yardımcı fan komutlarını ve tüm referanslama ve ölçüm adımlarını koruyun.

Komut, aynı sıcaklıkta fabrika ayarındaki `M109` beklemesini çalıştırır. Ayar etkinken soğutma sırasında parça soğutma fanını da çalıştırır ve sıcaklık hedefin yaklaşık 5 °C üzerine düştüğünde fanı önceki hızına döndürür. `[fast_nozzle_cooldown]` yapılandırmasındaki `settle_margin` seçeneği bu farkı °C cinsinden belirler. Baskı kafası değişimi ve akış kalibrasyonu beklemeleri dahil diğer `M109` komutlarını olduğu gibi bırakın.

## Egzoz Fanı Denetimleri {#exhaust-fan-controls}

Isıyı koruyan kabin modları sırasında hava temizleyicinin egzoz fanına isteğe bağlı elle hız kilidi ve asgari hava akışı denetimi ekler.

**Ne yapar?**
- **Elle Ayarlanan Egzoz Fanı Hızını Kilitle:** Bir kabin modu etkinken `exhaust_fan` üzerinden (`0%` dahil) veya `control/purifier` aracılığıyla elle ayarlanan hız, mod boşta durumuna dönene, baskı durana veya `SET_PURIFIER EXHAUST_LOCK=0` çalıştırılana kadar korunur. Kabin kritik sıcaklığa ulaşırsa fan yine tam hıza çıkar ve kritik sıcaklık alarmı baskıyı duraklatır
- **Asgari Egzoz Fanı Hızı:** Elle hız kilidi etkin değilken ön ısıtma ve sıcak kabin modlarında egzoz fanını `0%` yerine `10%`, `20%` veya `30%` hızında tutar

**Yapılandırma:** **Ayarlar → Baskı Tercihleri → Elle Ayarlanan Egzoz Fanı Hızını Kilitle** ve **Asgari Egzoz Fanı Hızı** altında yapılandırın (varsayılanlar `disabled` ve `0%`). Baskı sırasında değiştirilemez.

## Baskı başlangıcı adımları {#print-start-steps}

OrcaSlicer U1 profilleri, baskının başında stok donanım yazılımının üç komutunu çağırır. Bu komutlar baskının kullandığı takım kafaları üzerinde çalışır. Yazıcı bunları dosyadan okur, bu nedenle baskıyı OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca veya dokunmatik ekrandan başlatmanız fark etmez, komutlar aynı şekilde çalışır.

| Komut | Ne yapar |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Her takım kafasını bir kez alır, her biri yaklaşık 5 saniye sürer |
| `SM_PRINT_AUTO_FEED` | Besleyicide olup takım kafasında olmayan filamenti yükler |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Bir takım kafasının ilk kullanımında 20 mm filament temizler, her biri yaklaşık 15 saniye sürer |

OrcaSlicer'ın karma `0.4+0.6 nozzle` profilinde bu komutlar yoktur. Kullanmak için başlangıç ve filament değiştirme G-code'unu 0,4 mm profilinden kopyalayın.

Her komutun **Ayarlar → Baskı Tercihleri** altında varsayılan olarak açık bir ayarı vardır. Baskı sırasında değiştirilemez.

| Ayar | Kapalıyken |
|---|---|
| Baskı başında takım kafası kontrolü | Alınamayan bir takım kafası, baskıdaki ilk kullanımında ortaya çıkar |
| Baskı başında filament yükle | Filament yüklü olmayan bir takım kafasının ilk kullanımında baskı duraklar. Filament bittikten sonra sürdürme yine yeni makarayı yükler |
| İlk kullanımda temizleme | Her takım kafasının ilk çizgileri ince çıkabilir |

Temizleme kapalıyken nozul, baskıdan önce bunun için baskı sıcaklığına ısınıp tekrar soğumaz; bu işlem yaklaşık bir dakika sürer. İlk `G28 Z` komutundan önce ekstrüzyon yapan bir başlangıç G-code değiştirilmez.

## Anakart sıcaklık sensörü {#mainboard-temperature-sensor}

Ana işlemcinin sıcaklığını gösterge panelinde göstermek için Klipper'ın `temperature_host` sensörünü kullanan bir `[temperature_sensor Mainboard]` girdisi ekler.

- Sınırlar: `0` ile `100` °C arası (Klipper `100` °C üzerinde durur)
- **Ayarlar → İnce Ayarlar → Anakart Sıcaklık Sensörü** altında yapılandırın (varsayılan `disabled`). Baskı sırasında değiştirilemez.

## Z ivmesi {#z-acceleration}

Z sıçramalarını sessizleştirmek için `[printer] max_z_accel` değerini fabrika ayarı olan `500` mm/s² yerine `300`, `200` veya `100` mm/s² yapar.

- **Ayarlar → İnce Ayarlar → Z İvmesi** altında yapılandırın (varsayılan `stock`). Baskı sırasında değiştirilemez.

## Boşta kalma zaman aşımı {#idle-timeout}

`[idle_timeout] timeout` değerini fabrika ayarı olan `5` dakikadan (`300` sn) `10`, `20`, `30` veya `60` dakikaya (`600`, `1200`, `1800` veya `3600` sn) çıkarır.

- **Ayarlar → İnce Ayarlar → Boşta Kalma Zaman Aşımı** altında yapılandırın (varsayılan `stock`). Baskı sırasında değiştirilemez.

## Yay çözünürlüğü {#arc-resolution}

Yayları daha küçük parçalara bölmek için `[gcode_arcs] resolution` değerini fabrika ayarı olan `0.5` mm yerine `0.1` mm yapar. Çok sayıda yay hareketi sırasında ana işlemciyi biraz daha fazla kullanır.

- **Ayarlar → İnce Ayarlar → Yay Çözünürlüğü** altında yapılandırın (varsayılan `stock`). Baskı sırasında değiştirilemez.

## Giriş şekillendirici grafikleri {#input-shaper-graphs}

`[resonance_tester] debug: 1` seçeneğini etkinleştirir. Böylece `SHAPER_CALIBRATE` ve `TEST_RESONANCES`, titreşim telafisi sonuçlarını CSV olarak, Python'da `matplotlib` kuruluysa grafikleri de PNG olarak yazar.

- Anahtar açıldığında `python3` içinde `matplotlib` aranır ve PNG çıktısı alınıp alınamayacağı bildirilir
- `TEST_RESONANCES` sırasında `debug: 1` artık `TypeError` hatasıyla kapanmaya yol açmasın diye Klipper yaması `14_resonance_tester_debug_shapers.patch` eklenir
- **Ayarlar → İnce Ayarlar → Titreşim Telafisi Grafikleri** altında yapılandırın (varsayılan `disabled`). Baskı sırasında değiştirilemez.

## Yapılandırma {#how-to-configure}

1. Yazıcının web arayüzünü (Fluidd veya Mainsail) açın
2. Menüden **Aygıt Yazılımı Yapılandırması** bölümüne gidin
3. **Ayarlar → İnce Ayarlar** bölümüne gidin
4. Her ince ayar için istediğiniz seçeneği belirleyin
5. Uyarı penceresi açılırsa onaylayın
6. Klipper, değişiklikleri uygulamak için otomatik olarak yeniden başlar

Değişiklikler Klipper yeniden başlar başlamaz uygulanır. Yazıcıyı yeniden başlatmanız gerekmez.

## Teknik Ayrıntılar {#technical-details}

Bu ince ayarlar `/oem/printer_data/config/extended/` içindeki yapılandırma dosyalarını ekleyerek, güncelleyerek veya kaldırarak çalışır:
- `klipper/01_print_hooks.cfg` - Klipper yaşam döngüsü kancalarını etkinleştirme veya devre dışı bırakma ayarı (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - Nesneye Göre Baskıda Güvenli Duraklatma ayarını geçersiz kılan sembolik bağlantı (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, varsayılan 2 mm için oluşturulmaz)
- `klipper/smart_flow_calibration.cfg` ve `klipper/smart_flow_save_variables.cfg` - Akıllı Akış Kalibrasyonu makroları ve gerektiğinde oluşturulan `[save_variables]` sembolik bağlantısı
- `klipper/fast_nozzle_cooldown.cfg` - `FAST_NOZZLE_COOLDOWN` için fan desteğini etkinleştirir
- `klipper/purifier_exhaust_manual_lock.cfg` ve `klipper/purifier_exhaust_min_*.cfg` - Egzoz fanı kilidi ve asgari hız ayarları
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - İsteğe bağlı Klipper ince ayarları
- `klipper/tmc_autotune.cfg` - TMC AutoTune SpreadCycle parametreleri
- `klipper/tmc_current.cfg` - Düşürülmüş akım ayarları
- `klipper/10_max_speed.cfg` - Azami Hız için hareket sınırları ve baskı kafası değiştirme hızları (iki kademe de bu dosyaya kurulur)
- `klipper/r3men_bed.cfg` - R3men grafit tabla ısıtıcısı ve Z ekseni ayarları
- `moonraker/object_processing.cfg` - Moonraker nesne işleme ayarları
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - kapatılan baskı başlangıcı adımları

Bu dosyalar varsa ana yazıcı yapılandırmasına otomatik olarak dahil edilir. Aygıt Yazılımı Yapılandırması arayüzü, elle yapılan değişikliklerin üzerine yazabilir.

R3men termistörünün tanımı aygıt yazılımıyla ayrı olarak sağlanır ve Klipper yapılandırmasına dahil edilir.
