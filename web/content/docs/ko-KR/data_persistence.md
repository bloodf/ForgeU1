---
title: "데이터 영구 저장"
---

# 데이터 영구 저장 {#data-persistence}

Snapmaker 펌웨어는 안정성을 위해 기본적으로 재부팅할 때 모든 시스템 변경을 초기화합니다.

## USB 장치 규칙 {#usb-device-rules}

USB 허브나 직렬 어댑터를 사용할 때는 시스템 변경 사항 유지와 터치스크린 디버그 모드를 끈 상태로 두세요. `/oem/printer_data/config/extended/udev.d/`을 만들고 확장자가 `.rules`인 일반 텍스트 파일을 저장하세요. 아래 두 줄 중 하나 또는 둘 다 사용하세요. `2148`와 `7022`에는 허브의 공급업체 ID와 제품 ID를 소문자 16진수 네 자리로 입력하세요.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

첫 번째 줄은 일치하는 USB 장치의 자동 절전을 끕니다. 두 번째 줄은 `lava` 그룹에 USB 직렬 포트 읽기 및 쓰기 권한을 부여합니다. 공백, 필드 순서, 따옴표를 그대로 유지하세요. 빈 줄과 `#`로 시작하는 주석은 허용됩니다. 일반 파일은 각 4096바이트 이내로 최대 16개, 서로 다른 규칙은 전체에서 최대 16개를 사용할 수 있습니다. 링크나 실행 명령, 그 밖의 규칙이 있으면 전체 규칙을 건너뜁니다.

프린터가 대기 중일 때 펌웨어 설정에서 **설정 > 세부 설정 > USB 장치 규칙**을 켠 뒤 재부팅하세요. 이 설정은 기본적으로 꺼져 있습니다. 켜면 파일을 검사하고 `/oem/.persist_udev`을 설정합니다. 부팅할 때마다 Klipper가 시작되기 전에 파일을 다시 검사하고 `/run/udev/rules.d/`에 규칙을 기록합니다. 규칙을 바꾸거나 이 기능을 끄면 재부팅 후 반영됩니다. USB 복구 및 문제 해결 메뉴의 초기화 작업은 이 플래그를 삭제합니다.

## 시스템 변경 영구 저장 활성화 {#enable-system-persistence}

`/etc`의 시스템 수준 변경 사항(SSH 비밀번호, 인증된 키 등)을 유지하려면 다음과 같이 하세요.

```bash
touch /oem/.debug
```

시스템을 초기 상태로 복원하려면 다음과 같이 하세요.

```bash
rm /oem/.debug
reboot
```

## 프린터 데이터 {#printer-data}

`/home/lava/printer_data` 디렉터리는 `/oem/.debug`에 관계없이 항상 유지됩니다.

## SSH 키 {#ssh-keys}

SSH 키는 `/oem/.debug`에 관계없이 재부팅하거나 펌웨어를 업그레이드해도 유지됩니다.

- `/oem/dropbear/`에는 `root`의 인증 키와 ed25519 호스트 키가 있습니다. `root`만 열 수 있습니다
- `/oem/printer_data/dropbear/authorized_keys_lava`에는 `lava`의 인증 키가 있습니다

이전 버전은 이 모두를 `/oem/printer_data/dropbear/`에 저장했습니다. `root` 키와 호스트 키는 업데이트 후 SSH가 처음 시작될 때 한 번만 `/oem/dropbear/`로 이동합니다. [SSH 접속](ssh_access.md#authorized-keys)을 참조하세요.

## 펌웨어 업그레이드 {#firmware-upgrades}

**펌웨어를 업그레이드하면 시스템 오버레이가 초기화되어 `/oem/.debug`이 삭제됩니다.**

업그레이드 후 필요하면 영구 저장을 다시 활성화할 수 있습니다.

```bash
touch /oem/.debug
```
