---
title: "監視"
---

# 監視 {#monitoring}


プリンターの指標を公開し、Grafana、Home Assistant、DataDog などの監視システムと連携できます。造形の進捗、温度、稼働データを追跡できます。

## 利用できる機能 {#available-features}

### Moonraker API の組み込み指標 {#moonraker-api-built-in-metrics}

Moonraker を実行しているすべてのプリンターで常に有効です。次のクライアントで必要となる基本機能です。
- Fluidd、Mainsail
- Orca、Snapmaker Orca
- Mobileraker、Octoapp、OctoPrint、AllMyPrinters
- Home Assistant の Moonraker 連携

Moonraker API を使って独自に指標を収集できます。

### Klipper メトリクスエクスポーター {#klipper-metrics-exporter}

[Klipper の指標](https://github.com/scross01/prometheus-klipper-exporter)を HTTP エンドポイントで公開し、[OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) 対応システムから取得できるようにします。同梱の `prometheus-klipper-exporter`（`v0.18.0`）には、Snapmaker U1 の上部カバーの指標（Klipper オブジェクト `purifier`）を扱うオプションの `snapmaker_purifier` モジュールが含まれます。

既定では無効です。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)のウェブ画面を開き、「監視」で「Klipper メトリクスエクスポーター」を有効にします。

#### 手動設定（上級者向け） {#manual-setup-advanced}

**手順 1**：`/home/lava/printer_data/config/extended/extended2.cfg` を編集し、エクスポーターを有効にします。
```ini
[monitoring]
klipper_exporter: :9101
```

**手順 2:** プリンターを再起動して変更を反映します。

## Home Assistant で指標を収集する {#collecting-metrics-with-home-assistant}

**設定手順**
1. [Home Assistant Community Store（HACS）](https://www.hacs.xyz/docs/use/)をインストールします。
2. HACS 経由で [Moonraker Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) をインストールします。
   - [インストール手順](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Moonraker 連携を追加し、Snapmaker U1 に接続します。

設定後は、Home Assistant で指標を表示したり、[DataDog](https://github.com/kamaradclimber/datadog-integration-ha) などに転送したりできます。

## AllMyPrinters で監視する {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com) は Android、iOS、ブラウザー向けのアプリです。任意で自己ホスト型のエージェント（Docker、Home Assistant アドオン、Windows、macOS）を使用できます。Moonraker API 経由で U1 に接続し、造形の進捗、温度、カメラ、各ツールヘッドのスプールを表示します。

ForgeU1 では次の機能も使えます。
- USB カメラへの切り替えを含む[カメラ機能](camera_support.md)
- `card_uids` に保存されたタグを含む [Spoolman](spoolman.md) のスプール
- U1 の画面を表示し操作する[リモート画面](remote_screen.md)（エージェントのみ）

アプリとエージェントは無料で使えます。エージェントの一部の機能には有料プランが必要です。

## OpenMetrics/Prometheus で指標を収集する {#collecting-metrics-with-openmetricsprometheus}

### Prometheus と Grafana {#prometheus-and-grafana}

有効にすると、プリンター上で prometheus-klipper-exporter が稼働します。設定手順は https://github.com/scross01/prometheus-klipper-exporter/tree/main/example を参照してください。

Prometheus にプリンターの IP アドレスとポートを指定します。プリンター上で Docker を設定する必要はありません。

これらのメトリクスには Base `1.1.0` が必要です。エクスポーターへのアクセスは信頼できるネットワークに限定してください。`<printer>` をプリンターのホスト名に置き換えます。フィーダーを除外するには `&modules=snapmaker_filament_feed` を削除します。

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` は引き続き T0 の温度を示します。`klipper_extruders_temperature` は T0～T3 の温度を、`klipper_toolhead_active_extruder_info` は使用中のツールを示します。`filament_info` に直前のスプールの情報が残っていても、`filament_detected` が `0` ならチャンネルは空です。

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

DataDog の [OpenMetrics 連携](https://docs.datadoghq.com/integrations/openmetrics/)を使用して、Prometheus の指標を収集します。

**設定手順**
1. DataDog Agent を実行しているコンピューターに `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` を作成します。
   - 設定例：[overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. 設定を編集し、プリンターの IP アドレスを指定します。
3. DataDog Agent を再起動します。

**ダッシュボード例**：https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
