---
title: "Yardımcı eklentiler ve araçlar"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Yardımcı eklentiler ve araçlar {#companion-plugins-and-tools}

Bu açık kaynaklı eklentiler ve donanım araçları, **ForgeU1** ve Snapmaker U1 ile birlikte kullanılmak üzere tasarlanmıştır.

## OrcaSlicer eklentileri {#orcaslicer-plugins}

| Proje | Amaç | ForgeU1 ile nasıl çalışır? |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Baskı kafası eşleme, canlı kamera yayınları, RFID filament profilleri, Spoolman eşitlemesi, dosya yöneticisi ve aygıt yazılımı ayarlarıyla baskı hazırlamak için OrcaSlicer 2.5+ eklentisi | `GET /firmware-config/api/capabilities` verisini okur ve [Wave 7 API'lerini](u1_apis.md) kullanır (`X-Api-Key`, Bearer, çerez veya `?token=` ile kimlik doğrulaması) |
| [Spooler](https://github.com/bloodf/spooler) | Otomatik eşitlenen filament profilleri ve canlı yazıcı yuvası bilgileriyle OrcaSlicer için Spoolman envanteri | Dilimleyici hazır ayarlarını yüklü makaralarla eşleştirmek için [SpoolLink](spoolman.md) ile birlikte çalışır |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Spoolman'daki filament maliyeti, enerji, işçilik, ücretler, seri fiyatlandırma ve tekliflerle her baskı plakasının fiyatını hesaplar | Filament maliyeti verilerini ForgeU1'in kullandığı Spoolman örneğinden okur |
| [Embedder](https://github.com/bloodf/embedder) | OrcaSlicer 2.5+ için otomatik baskı duraklatmalarıyla mıknatıs ve NFC yuvaları oluşturur | Klipper `PAUSE`/`RESUME` ve ForgeU1'in nesne bazlı baskıda güvenli duraklatma özelliğiyle çalışır |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | İçbükey parçalar birbirinin boşluklarına sığacak şekilde baskı plakalarını parçaların gerçek geometrisine göre düzenler | Dilimleyici tarafında çalışan ve ForgeU1 baskı işleriyle uyumlu bir yerleşim aracı |

## Yardımcı donanım ve masaüstü araçları {#companion-hardware-and-desktop-tools}

| Proje | Amaç | ForgeU1 ile nasıl çalışır? |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | NFC, yerel web envanteri, isteğe bağlı Spoolman ve basılabilir CAD modelleriyle açık kaynaklı ESP32-S3 filament tartısı | ForgeU1 [OpenRFID](design/rfid.md#enabling-openrfid) ve [Spoolman](spoolman.md) ile birlikte kalan makara ağırlığını ve etiketleri takip eder |
| [PeekForge](https://github.com/bloodf/peekforge) | 3B baskı ve CAD dosyaları (STL, çok renkli 3MF, STEP, IGES, GLB, OBJ) ve Markdown için macOS Hızlı Bakış uzantısı | Dışa aktarılan U1 plakalarını ve depo kılavuzlarını macOS'te yerel olarak önizler |

## U1 Control'ü ForgeU1 ile kullanma {#using-u1-control-with-forgeu1}

1. OrcaSlicer 2.5+ içine [U1 Control](https://github.com/bloodf/u1control) kurun.
2. Yazıcınızın adresini girin (`http://<printer-ip>`).
3. [Aygıt Yazılımı Yapılandırması'nda](firmware_config.md) **Oturum Açmayı Zorunlu Kıl** (`force_logins: true`) etkinse Moonraker API anahtarınızı (`X-Api-Key`) girin veya oturum açın. Böylece `/firmware-config/`, `/screen/` ve `/webcam*/` yollarındaki nginx kimlik doğrulama denetimleri geçilir.
4. `u1control`, `brand: "ForgeU1"` değerini, etkin katmanın sürümünü, kameraları, ekran arayüzünü, yalnızca görüntüleme modunu ve kullanılabilir uç noktaları algılamak için `GET /firmware-config/api/capabilities` çağrısını yapar.

Tüm uç noktalar için [ForgeU1 API'leri ve sözleşmeleri](u1_apis.md) belgesine bakın.
