---
title: "İzleme"
---

# İzleme {#monitoring}


Yazıcı ölçümlerini Grafana, Home Assistant veya DataDog gibi izleme sistemlerinde kullanıma açın. Baskı ilerlemesini, sıcaklıkları ve çalışma verilerini izleyin.

## Kullanılabilir Özellikler {#available-features}

### Moonraker API'nin Yerleşik Ölçümleri {#moonraker-api-built-in-metrics}

Moonraker çalıştıran tüm yazıcılarda her zaman etkindir. Şu istemci uygulamaları bu temel özelliği kullanır:
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Home Assistant Moonraker entegrasyonu

Moonraker API üzerinden kendi ölçüm toplama düzeninizi kurabilirsiniz.

### Klipper ölçümleri dışa aktarıcısı {#klipper-metrics-exporter}

[Klipper ölçümlerini](https://github.com/scross01/prometheus-klipper-exporter) [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) sistemleri için bir HTTP uç noktası üzerinden sunar. Paketteki `prometheus-klipper-exporter` (`v0.18.0`), Snapmaker U1 üst kapak ölçümleri için isteğe bağlı `snapmaker_purifier` modülünü içerir (Klipper nesnesi `purifier`).

Varsayılan olarak devre dışıdır.

#### Aygıt Yazılımı Yapılandırması Web Arayüzünü Kullanma (Önerilen) {#using-firmware-config-web-ui-preferred}

[Aygıt Yazılımı Yapılandırması](firmware_config.md) web arayüzünde İzleme bölümüne gidin ve Klipper Ölçüm Dışa Aktarıcısı'nı etkinleştirin.

#### Elle Kurulum (Gelişmiş) {#manual-setup-advanced}

**1. adım:** Dışa aktarıcıyı açmak için `/home/lava/printer_data/config/extended/extended2.cfg` dosyasını düzenleyin:
```ini
[monitoring]
klipper_exporter: :9101
```

**2. adım:** Değişikliklerin uygulanması için yazıcıyı yeniden başlatın.

## Home Assistant ile Ölçüm Toplama {#collecting-metrics-with-home-assistant}

**Kurulum:**
1. [Home Assistant Community Store'u (HACS)](https://www.hacs.xyz/docs/use/) kurun
2. HACS ile [Moonraker Entegrasyonu'nu](https://github.com/marcolivierarsenault/moonraker-home-assistant) kurun
   - [Kurulum yönergeleri](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Moonraker entegrasyonunu ekleyip Snapmaker U1'e bağlanın

Kurulumdan sonra ölçümleri Home Assistant'ta görebilir veya [DataDog](https://github.com/kamaradclimber/datadog-integration-ha) gibi başka sistemlere iletebilirsiniz.

## AllMyPrinters ile İzleme {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com), Android, iOS ve tarayıcı için bir uygulamadır. İsteğe bağlı aracı kendi sisteminizde çalıştırabilirsiniz (Docker, Home Assistant eklentisi, Windows, macOS). U1'e Moonraker API üzerinden bağlanır. Baskı ilerlemesini, sıcaklıkları, kamera görüntüsünü ve her baskı kafasındaki makarayı gösterir.

ForgeU1 ile şu özellikleri de kullanır:
- USB kameraya geçiş dahil [kamera hizmetleri](camera_support.md)
- `card_uids` içinde saklanan etiketler dahil [Spoolman](spoolman.md) makaraları
- U1 ekranını görüntüleyip ekrana dokunmak için [uzaktan ekran](remote_screen.md) (yalnızca aracı ile)

Uygulama ve aracı ücretsiz kullanılabilir. Aracının bazı özellikleri ücretli plan gerektirir.

## OpenMetrics/Prometheus ile Ölçüm Toplama {#collecting-metrics-with-openmetricsprometheus}

### Prometheus ve Grafana {#prometheus-and-grafana}

Etkinleştirildiğinde prometheus-klipper-exporter yazıcınızda çalışır. Kurulum yönergeleri: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

Prometheus'a yazıcınızın IP adresini ve bağlantı noktasını verin. Yazıcıda Docker kurulumu gerekmez.

Bu metrikler Base `1.1.0` gerektirir. Dışa aktarıcıya erişimi güvenilir bir ağla sınırlayın. `<printer>` yerine yazıcının ana bilgisayar adını yazın. Besleyicileri atlamak için `&modules=snapmaker_filament_feed` bölümünü kaldırın.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` T0 sıcaklığını göstermeye devam eder. `klipper_extruders_temperature` T0 ile T3 arasındaki tüm araçları kapsar. `klipper_toolhead_active_extruder_info` etkin aracı belirtir. `filament_info` son makaranın verilerini saklasa bile `filament_detected` değerinin `0` olması kanalın boş olduğunu gösterir.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

Prometheus ölçümlerini toplamak için DataDog'un [OpenMetrics entegrasyonunu](https://docs.datadoghq.com/integrations/openmetrics/) kullanın.

**Kurulum:**
1. DataDog Agent'ın çalıştığı bilgisayarda `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` dosyasını oluşturun
   - Örnek yapılandırma: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. Yapılandırmayı düzenleyip yazıcınızın IP adresini ayarlayın
3. DataDog Agent'ı yeniden başlatın

**Örnek gösterge paneli:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
