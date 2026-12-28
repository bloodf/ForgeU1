---
title: "VPN 원격 접속(실험 기능)"
---

# VPN 원격 접속(실험 기능) {#vpn-remote-access-experimental}

VPN 서비스를 사용해 프린터를 원격으로 제어합니다.

> **참고:** 사용자가 VPN 서비스를 켜면 해당 패키지를 다운로드합니다. 외부 구성 요소를 관리하는 방식은 [타사 통합 설계](design/third_party.md)를 참고하세요.

> **경고:** 이 기능은 실험적입니다. VPN 서비스는 CPU와 메모리를 추가로 사용하므로 출력 중에 품질이나 안정성에 영향을 줄 수 있습니다. 출력 중에는 VPN을 끄거나 시스템 성능을 주의 깊게 확인하세요.

## 지원 서비스 {#supported-providers}

- **none** — VPN 비활성화(기본값)
- **tailscale** — [Tailnet](https://tailscale.com)에서 프린터에 접속

## Tailscale {#tailscale}

- 어디서나 프린터의 모든 기능에 접속
- 포트 포워딩 불필요

### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면의 원격 접속 섹션에서 VPN 제공업체로 Tailscale을 선택하세요. Tailscale을 자동으로 다운로드해 설치합니다.

### 수동 설정(고급) {#manual-setup-advanced}

Tailscale을 설정하려면 프린터에 [SSH로 접속](ssh_access.md)할 수 있어야 합니다.

**1단계:** Tailscale을 다운로드하세요(인터넷 연결 필요).
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**2단계:** `extended/extended2.cfg`을 편집해 `vpn`를 설정하세요.
```ini
[remote_access]
vpn: tailscale
```

**3단계:** VPN 서비스를 시작하세요.
```bash
/etc/init.d/S99vpn restart
```

**4단계:** [tailscale up 명령](https://tailscale.com/kb/1241/tailscale-up)으로 Tailnet에 로그인하세요.
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

참고: `tailscale up --ssh`을 사용해 [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh)를 켜면 별도의 SSH 암호나 키 없이 접속할 수 있습니다.

### 선택 사항: SSL 인증서 사용 {#optional-enable-ssl-certificates}

Tailscale은 [Tailscale Serve](https://tailscale.com/kb/1312/serve)로 프린터의 Let's Encrypt SSL 인증서를 발급받을 수 있습니다.

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

보안 연결 주소는 `https://lava.${YOUR_TAILNET}.ts.net/`입니다.

참고: 처음 접속할 때는 인증서를 발급하는 데 1분 정도 걸립니다.

참고: 고급 사용자는 [Funnel](https://tailscale.com/kb/1223/funnel)을 켜 Fluidd와 Mainsail을 인터넷에 공개할 수 있습니다. 보안 설정과 공개 범위를 정확히 이해한 경우에만 사용하세요.
