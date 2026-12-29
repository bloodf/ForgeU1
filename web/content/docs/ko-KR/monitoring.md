---
title: "모니터링"
---

# 모니터링 {#monitoring}


프린터 지표를 제공해 Grafana, Home Assistant, DataDog 같은 모니터링 시스템과 연동합니다. 출력 진행률, 온도 및 작동 데이터를 추적할 수 있습니다.

## 제공 기능 {#available-features}

### Moonraker API 내장 지표 {#moonraker-api-built-in-metrics}

Moonraker를 실행하는 모든 프린터에서 항상 활성화됩니다. 다음 클라이언트 앱에 필요한 기본 기능입니다.
- Fluidd, Mainsail
- Orca, Snapmaker Orca
- Mobileraker, Octoapp, OctoPrint, AllMyPrinters
- Home Assistant Moonraker 통합

Moonraker API로 원하는 지표를 수집할 수 있습니다.

### Klipper 지표 내보내기 {#klipper-metrics-exporter}

[OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics) 시스템에서 쓸 수 있도록 HTTP 엔드포인트를 통해 [Klipper 지표](https://github.com/scross01/prometheus-klipper-exporter)를 제공합니다. 함께 제공되는 `prometheus-klipper-exporter`(`v0.19.0`)에는 Snapmaker U1 상단 커버 지표(Klipper 객체 `purifier`)에 필요한 선택적 `snapmaker_purifier` 모듈이 포함되어 있습니다.

기본적으로 비활성화되어 있습니다.

#### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면에서 모니터링 섹션으로 이동해 Klipper 지표 내보내기를 켜세요.

#### 수동 설정(고급) {#manual-setup-advanced}

**1단계:** 내보내기를 켜려면 `/home/lava/printer_data/config/extended/extended2.cfg`을 편집하세요.
```ini
[monitoring]
klipper_exporter: :9101
```

**2단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

## Home Assistant로 지표 수집하기 {#collecting-metrics-with-home-assistant}

**설정**
1. [Home Assistant Community Store(HACS)](https://www.hacs.xyz/docs/use/)를 설치하세요.
2. HACS를 통해 [Moonraker 통합](https://github.com/marcolivierarsenault/moonraker-home-assistant)을 설치하세요.
   - [설치 방법](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. Moonraker 통합을 추가하고 Snapmaker U1에 연결하세요.

설정을 마치면 Home Assistant에서 지표를 보거나 [DataDog](https://github.com/kamaradclimber/datadog-integration-ha) 같은 다른 시스템에 전달할 수 있습니다.

## AllMyPrinters로 모니터링하기 {#monitoring-with-allmyprinters}

[AllMyPrinters](https://allmyprinters.com)는 Android, iOS, 브라우저용 앱입니다. 자체 호스팅 에이전트도 선택적으로 사용할 수 있습니다(Docker, Home Assistant 애드온, Windows, macOS). Moonraker API를 통해 U1에 접속해 출력 진행률, 온도, 카메라 영상, 툴헤드별 스풀을 표시합니다.

ForgeU1에서는 다음 기능도 사용합니다.
- [카메라 구성](camera_support.md)과 USB 카메라 전환
- `card_uids`에 저장된 태그를 포함한 [Spoolman](spoolman.md) 스풀
- U1 화면을 보고 터치할 수 있는 [원격 화면](remote_screen.md)(에이전트만 해당)

앱과 에이전트는 무료입니다. 일부 에이전트 기능은 유료 요금제가 필요합니다.

## OpenMetrics/Prometheus로 지표 수집하기 {#collecting-metrics-with-openmetricsprometheus}

### Prometheus 및 Grafana {#prometheus-and-grafana}

prometheus-klipper-exporter를 켜면 프린터에서 실행됩니다. 설정 방법은 <https://github.com/scross01/prometheus-klipper-exporter/tree/main/example>을 참고하세요.

Prometheus에 프린터의 IP 주소와 포트를 지정하세요. 프린터에 Docker를 설정할 필요는 없습니다.

이 지표를 사용하려면 Base `1.1.0`이 필요합니다. 신뢰할 수 있는 네트워크에서만 익스포터에 접근하도록 제한하세요. `<printer>`를 프린터 호스트 이름으로 바꾸세요. 공급기를 제외하려면 `&modules=snapmaker_filament_feed`를 삭제하세요.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature`는 계속 T0의 온도를 표시합니다. `klipper_extruders_temperature`는 T0부터 T3까지의 온도를, `klipper_toolhead_active_extruder_info`는 활성 도구를 표시합니다. `filament_info`에 마지막 스풀 정보가 남아 있어도 `filament_detected` 값이 `0`이면 채널이 비어 있습니다.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### DataDog Agent {#datadog-agent}

DataDog의 [OpenMetrics 통합](https://docs.datadoghq.com/integrations/openmetrics/)으로 Prometheus 지표를 수집하세요.

**설정**
1. DataDog Agent를 실행하는 컴퓨터에 `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml`을 만드세요.
   - [예시 설정 파일](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. 설정을 편집해 프린터의 IP 주소를 지정하세요.
3. DataDog Agent를 다시 시작하세요.

**대시보드 예시:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
