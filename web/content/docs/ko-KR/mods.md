---
title: "모드"
---

# 모드 {#mods}

`overlays/mods/<name>/`은 유지보수되는 `firmware-extended` 빌드에 포함되지 않는 개인용 실험 오버레이를 두는 곳입니다. 자체 포크나 기능을 유지하는 사람이 별도 포크 전체를 유지하는 대신 조합 가능한 오버레이 디렉터리 하나에 작업을 담을 수 있습니다.

## 이름 지정 {#naming}

개인 모드의 디렉터리 이름은 추가하는 기능 이름 대신 GitHub 사용자 이름으로 정하세요.

```text
overlays/mods/<username>/
```

개인 모드 간 이름 충돌을 방지하고 소유자를 분명히 알 수 있습니다. 프로젝트에서 유지보수하고 전용 프로필을 게시하는 모드에는 기능 이름을 쓸 수 있습니다. 현재 `devel`, `qemu`, `afc`, `multiace`가 해당합니다.

## 모드 추가 {#adding-a-mod}

1. 직접 번호를 붙인 오버레이로 `overlays/mods/<username>/`을 만듭니다
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`). 다른 오버레이 범주와 같은 구조를 따릅니다. [오버레이 구조](development.md#overlay-structure)를 참고하세요.
2. 이 모드를 포함해 펌웨어를 빌드합니다.
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. 모드는 지정한 순서대로 적용되므로
   서로 조합하거나 프로젝트에서 관리하는 모드와 함께 사용할 수 있습니다. 예를 들어 `extended-<username>-devel`과 같이 지정합니다.

### 디렉터리 구조 {#directory-layout}

모드는 다른 오버레이 범주와 마찬가지로 사용자 이름 아래에 번호가 붙은 오버레이를 모아 놓은 디렉터리입니다. 예를 들어 사용자 지정 MOTD를 추가하고 순정 서비스를 비활성화하는 `alice` 모드의 구조는 다음과 같습니다.

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

번호가 붙은 각 디렉터리(`01-custom-motd/`)는 `pre-scripts/`, `patches/` 순서로 적용됩니다. 이어서 `root/`를 복사하고 마지막으로 `scripts/`를 실행합니다. 같은 모드에 번호가 붙은 디렉터리가 여러 개 있으면 번호순으로 이 과정을 반복합니다.

### 패치 {#patches}

`patches/` 아래의 파일은 통합 diff(`diff -u` / `git diff` 형식)이며 펌웨어 루트에서 `patch -p1`로 적용합니다. `patches/` 내부의 경로는 펌웨어 내 경로와 일치합니다. 예를 들어 `patches/etc/init.d/S50motd.patch`은 `$ROOTFS_DIR/etc/init.d/S50motd`에 패치를 적용합니다.

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

순정 파일을 기준으로 패치를 만듭니다(예: `./dev.sh make extract`, [펌웨어 추출](development.md#extract-firmware) 참고). 그런 다음 필요한 변경 블록만 남깁니다.

### 루트 파일 {#root-files}

`root/` 아래의 파일은 경로와 파일 모드를 유지한 채 펌웨어 루트 파일 시스템으로 복사됩니다. 예를 들어 `root/etc/motd`는 `$ROOTFS_DIR/etc/motd`이 됩니다. 새 파일에는 이 방식을 사용하고 순정 펌웨어에 이미 있는 파일은 `patches/`로 수정합니다. 초기화 스크립트나 바이너리는 복사하기 전에 모드의 `root/` 트리에서 `chmod 755` 상태인지 확인하고 그 상태로 커밋합니다. 복사 과정에서 권한을 변경하지 않습니다.

### 스크립트 {#scripts}

`scripts/` 및 `pre-scripts/`(`patches/` 및 `root/` 적용 전에 실행) 아래의 파일은 실행 가능한 셸 스크립트입니다. `create_firmware.sh` 환경에서 실행되며 이 환경은 `$ROOTFS_DIR`을 내보냅니다.

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

빌드 시점에만 알 수 있는 값, 의존성을 내려받아 컴파일한 뒤 rootfs에 넣는 작업, 패키지 설치처럼 파일 복사나 패치로 처리할 수 없는 작업은 `scripts/`을 사용합니다. 정적 파일을 추가하려면 `root/`를 사용합니다.

## 규칙 {#rules}

- 이 프로젝트는 개인 모드를 관리하지 않습니다.
  최신 펌웨어에서 계속 작동하도록 유지하는 것은 모드 작성자의 책임입니다.
- 여러 모드의 호환성은 보장되지 않습니다.
  모드를 조합했을 때 문제가 생기면 해당 모드에서 해결해야 합니다.
- 기본적으로 안정 릴리스에는 모드가 포함되지 않습니다.
  프로젝트에서 관리하는 `afc` 및 `multiace` 프로필은 안정 릴리스와 롤링 빌드에서 각각 실험용 펌웨어 이미지로 제공됩니다.
- 충분히 안정화된 모드는 일반 PR을 통해
  `overlays/firmware-extended/`에 편입할 수 있습니다.
