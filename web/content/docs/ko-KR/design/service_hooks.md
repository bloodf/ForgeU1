---
title: "서비스 훅"
---

# 서비스 훅 {#service-hooks}

펌웨어 오버레이의 확장 규약입니다. 기능을 추가할 때 순정 서비스 초기화 스크립트에 패치를 적용하는 대신 각 기능이 관리하는 별도 훅 파일을 사용합니다.

Klipper, Moonraker, LMD 초기화 스크립트는 서비스 작업을 처리하기 전에 선택적 셸 훅을 로드합니다. 펌웨어 기능과 로컬 오버레이에서 순정 초기화 스크립트에 패치를 더하지 않고 사용할 수 있는 안정적인 확장 지점입니다.

| 서비스 | 훅 디렉터리 |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

읽을 수 있는 모든 `*.sh` 파일을 이름순으로 현재 셸에 불러옵니다. 훅은 서비스 작업 `start`, `stop` 또는 `restart`를 `$1`로 받습니다. 훅이 초기화 스크립트와 셸 환경을 공유하므로 서비스를 시작하기 전에 내보낸 환경 변수나 서비스 변수를 조정할 수 있습니다.

실행 순서가 중요하면 파일 이름에 숫자 접두사를 붙이세요. 예를 들어 `20-camera-selection.sh`은 `10-firmware-imposter.sh` 뒤에 실행됩니다.

## 예제 {#example}

`/etc/hooks/moonraker.d/10-example.sh`을 만드세요.

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

특정 작업을 의도적으로 막아야 하는 훅에서는 `exit 0`을 사용할 수 있습니다. 호출한 초기화 스크립트는 성공 상태로 종료됩니다. 일반 설정에 `exit`을 사용하지 마세요. 후속 훅과 순정 서비스 작업이 실행되지 않습니다.
