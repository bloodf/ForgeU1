---
title: "클라우드 원격 접속(실험 기능)"
---

# 클라우드 원격 접속(실험 기능) {#cloud-remote-access-experimental}


클라우드 원격 접속 서비스를 사용해 프린터를 원격으로 제어합니다.

> **참고:** 사용자가 클라우드 서비스를 켜면 해당 패키지를 다운로드합니다. 외부 구성 요소를 관리하는 방식은 [타사 통합 설계](design/third_party.md)를 참고하세요.

> **경고:** 이 기능은 실험적입니다. 클라우드 서비스는 CPU와 메모리를 추가로 사용하므로 출력 중에 품질이나 안정성에 영향을 줄 수 있습니다. 시스템 성능을 주의 깊게 확인하세요.

## 지원 서비스 {#supported-providers}

- **none** — 클라우드 접속 비활성화(기본값)
- **octoeverywhere** — [OctoEverywhere.com](https://octoeverywhere.com)을 통한 원격 접속

## OctoEverywhere {#octoeverywhere}

- 어디서나 프린터에 원격 접속
- AI 출력 실패 감지 및 알림
- 웹캠 스트리밍 및 타임랩스
- 포트 포워딩이나 VPN 설정 불필요

### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면의 원격 접속 섹션에서 클라우드 제공업체로 OctoEverywhere를 선택하세요. OctoEverywhere 플러그인을 자동으로 다운로드해 설치하고 계정 연결 방법을 표시합니다.

### 수동 설정(고급) {#manual-setup-advanced}

**1단계:** OctoEverywhere를 다운로드하세요(인터넷 연결 필요).
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**2단계:** `extended/extended2.cfg`을 편집해 `cloud`를 설정하세요.
```ini
[remote_access]
cloud: octoeverywhere
```

**3단계:** 클라우드 서비스를 시작하세요.
```bash
/etc/init.d/S99cloud restart
```

**4단계:** Mainsail 또는 Fluidd에서 `octoeverywhere.log`을 받아 계정 연결 URL을 확인하세요. 브라우저에서 URL을 열어 프린터를 OctoEverywhere.com 계정에 연결하세요.

**도움이 필요하신가요?** [Snapmaker U1용 OctoEverywhere 지원](https://octoeverywhere.com/s/snapmaker-u1)을 이용하세요.
