---
title: "원격 화면 접속"
---

# 원격 화면 접속 {#remote-screen-access}


웹 브라우저에서 프린터 터치스크린을 보고 원격으로 조작할 수 있습니다.

## 기능 {#features}

- 터치 입력을 지원하는 전체 화면 미러링
- 데스크톱, 태블릿 및 휴대전화 브라우저에서 사용 가능
- Fluidd 또는 Mainsail의 인증 사용
- 프로그레시브 웹 앱(PWA) 지원

## 접속 {#access}

활성화한 뒤 `http://<printer-ip>/screen/`에 접속하세요.

## 원격 화면 활성화 {#enabling-remote-screen}

원격 화면은 기본적으로 꺼져 있습니다.

### 펌웨어 설정 웹 화면에서 변경하기(권장) {#using-firmware-config-web-ui-preferred}

[펌웨어 설정](firmware_config.md) 웹 화면의 웹 섹션에서 원격 화면 접속을 켜세요.

### 수동 설정(고급) {#manual-setup-advanced}

**1단계:** `/home/lava/printer_data/config/extended/extended2.cfg`을 편집해 remote_screen을 true로 설정하세요.
```ini
[web]
remote_screen: true
```

**2단계:** `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg`을 편집해 enabled를 true로 설정하세요.
```ini
[webcam gui]
enabled: true
```

**3단계:** 변경 사항을 적용하려면 프린터를 다시 시작하세요.

**Fluidd 또는 Mainsail에서 편집하기**
1. 프린터 설정에서 **고급 모드**를 켜세요.
2. Fluidd 또는 Mainsail의 설정 파일 탭을 여세요.
3. 설정 파일을 편집하세요.
4. 저장한 뒤 재부팅하세요.

**SSH에서 편집하기**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## 문제 해결 {#troubleshooting}

**원격 화면에 접속할 수 없음**
- 두 설정 파일에서 원격 화면이 활성화되어 있는지 확인하세요.
- 활성화한 뒤 프린터를 다시 시작하세요.
- Fluidd 또는 Mainsail 웹 화면이 정상적으로 작동하는지 확인하세요.

**화면이 멈춘 것처럼 보임**
- 브라우저 페이지를 새로 고치세요.
- 실제 프린터 화면이 반응하는지 확인하세요.
- 서비스를 다시 시작하려면 `ssh lava@<printer-ip>`을 실행한 뒤 `sudo /etc/init.d/S99fb-http restart`을 실행하세요.

## 보기 전용 모드 {#view-only-mode}

[펌웨어 설정](firmware_config.md)의 **웹**에서 **원격 화면 모드**를 바꿔 `Control (Touch Enabled)`와 `View Only (Touch Blocked)` 사이를 전환하세요. 이 설정은 `extended2.cfg`의 `[web] remote_screen_view_only`에 저장되며 `/run/remote-screen-view-only`을 제어합니다.

- `GET /screen/mode`은 인증 후 `{"view_only":true}` 또는 `{"view_only":false}`을 반환합니다.
- 보기 전용 모드에서 `/screen/touch`은 `403`를 반환합니다. `/screen/snapshot`과 `/screen/stream`는 화면 프레임을 계속 제공합니다.

## 기술 세부 정보 {#technical-details}

원격 화면은 가벼운 Python HTTP 서버(`fb-http.py`)로 프레임버퍼를 캡처하고 터치 입력을 처리합니다. nginx를 통해 제공됩니다. 구현 세부 사항은 [오버레이 README](../overlays/firmware-extended/61-app-remote-screen/README.md)를 참고하세요.
