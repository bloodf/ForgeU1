---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing은 G-code 같은 파일을 신뢰하는 기기 간에 공유합니다. 기본적으로 꺼져 있는 실험 기능이며 ForgeU1 v1.1.0 Base 펌웨어가 필요합니다. 활성화하면 ForgeU1이 고정된 Linux arm64 안정 버전을 다운로드합니다.

## Syncthing 설정 {#set-up-syncthing}

1. [펌웨어 설정](firmware_config.md)에서 웹 인증을 켜고 Fluidd 또는 Mainsail에 로그인하세요. 신뢰할 수 있는 네트워크를 사용하세요.
2. 프린터가 대기 중일 때 펌웨어 설정의 **통합**을 열고 **Syncthing**을 켜세요. 다운로드에는 인터넷 연결이 필요합니다.
3. **Syncthing** 링크를 열거나 같은 프린터 주소의 `/syncthing/`에 접속하세요. **Actions → Settings → GUI**에서 GUI 사용자 이름과 암호를 즉시 설정하세요. Syncthing은 자체 GUI 자격 증명 없이 시작합니다. 웹 인증이 꺼져 있으면 암호를 설정하기 전에 Moonraker가 신뢰하는 클라이언트가 GUI에 접속할 수 있습니다.
4. 기기 ID로 각 기기를 추가하고 공유 전용 폴더를 선택하세요. 프린터 설정, 자격 증명, 진행 중인 출력에 필요한 파일은 공유 폴더 밖에 두세요. 신뢰하는 기기만 페어링하세요.

GUI는 `127.0.0.1:8384`에서 연결을 받습니다. Fluidd 및 Mainsail은 `/syncthing/`를 프록시하고 Moonraker 권한을 확인합니다. 웹 인증을 켜면 브라우저에는 유효한 Moonraker 로그인과 사용자가 설정한 Syncthing GUI 로그인이 모두 필요합니다. 펌웨어 설정에서 서비스를 변경할 때는 **진행 중인 출력 보호**가 적용됩니다.

## 리소스 사용 및 복구 {#resource-use-and-recovery}

Syncthing은 프린터에서 `lava` 계정으로 실행되며 CPU 하나에 고정됩니다. `nice 10`와 `192 MiB`의 cgroup 메모리 제한도 적용됩니다. 업그레이드는 ForgeU1이 관리합니다. 대량 스캔과 전송에는 여전히 CPU, 저장 장치 및 네트워크 대역폭을 사용합니다.

장치 키, 설정, 데이터베이스, 로그 등 상태는 `/oem/printer_data/syncthing/`에 보관됩니다. Syncthing을 끄면 다운로드한 프로그램은 제거되지만 상태와 공유 파일은 남습니다. Syncthing이 켜져 있는데 부팅 시 프로그램이 없으면 ForgeU1이 백그라운드에서 복원을 시도합니다. 다운로드 오류는 `/run/syncthing-download.log`에서 확인하세요.

두 USB 복구 방식 모두 Syncthing을 기본 비활성 상태로 되돌립니다. `extended-recover.txt`은 Syncthing 상태 및 공유 파일도 유지합니다. `full-recover.txt`를 사용하기 전에 데이터를 백업하세요.

## 릴리스 보안 {#release-security}

ForgeU1은 현재 `2.2.0`을 사용합니다. [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021)에서 추적하는 파일 시스템 샌드박스 수정 사항은 이 릴리스에 적용되지 않았습니다. ForgeU1은 안정 버전을 사용합니다. 수정 사항이 안정 버전에 포함될 때까지 전용 폴더와 신뢰하는 기기로 동기화를 제한하세요.
