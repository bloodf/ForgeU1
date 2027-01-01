---
title: "소스에서 빌드하기"
---

# 소스에서 빌드하기 {#building-from-source}

## 오버레이 개요 {#understanding-overlays}

ForgeU1은 오버레이를 통해 Snapmaker 순정 펌웨어를 수정합니다. 각 오버레이는 다음 작업 중 하나 이상을 수행할 수 있습니다.

- 기존 펌웨어 파일을 수정하는 패치 추가
- 펌웨어 루트 파일 시스템에 추가 파일 복사
- 구성 요소를 설치하는 빌드 스크립트 실행
- 기본 펌웨어 소스를 바꾸지 않고 기능 활성화

각 오버레이는 독립적이며 적용 순서를 정하는 번호가 있습니다. 이 구조를 활용해 다음 작업을 쉽게 수행할 수 있습니다.
- 오버레이를 포함하거나 제외해 기능 켜기 또는 끄기
- 충돌 없이 사용자 지정 변경 사항 추가

외부 타사 구성 요소는 [타사 통합](design/third_party.md)을 참고하세요.

외부 RFID API 및 매핑은 [외부 RFID 지원](design/filament_detect.md)을 참고하세요.

메인보드에 따라 달라지는 기능은 [프린터 버전](design/printer_versions.md)을 참고하세요.

## 필요한 준비 {#prerequisites}

- 서브모듈을 지원하는 Git
- 데몬이 실행 중인 Docker

`./dev.sh` 스크립트는 펌웨어 빌드에 필요한 네이티브 빌드 도구와 ARM64 크로스 컴파일러가 있는 Debian Trixie 컨테이너를 빌드하고 실행합니다. ARM64 Debian 시스템을 실행하지는 않습니다.

Windows에서는 Docker Desktop 통합과 WSL2를 사용하고, 체크아웃을 `~/src` 같은 WSL Linux 파일 시스템에 두세요. `./dev.sh` 실행기는 체크아웃의 파일 시스템 유형을 확인합니다. WSL에서 Windows가 마운트한 파일 시스템(`drvfs` 또는 `9p`)을 사용하면 Docker를 시작하기 전에 중단합니다. 저장소를 WSL Linux 파일 시스템으로 옮기고 명령을 다시 실행하세요. Git은 확장자가 없는 스크립트를 포함한 텍스트 파일을 LF 줄바꿈으로 체크아웃합니다. 스테이징된 스크립트의 셔뱅에 CRLF가 있거나 파일 시스템 검사를 완료할 수 없으면 빌더가 squashfs 이미지를 만들기 전에 중단합니다.

## 소스 저장소 {#source-repository}

[ForgeU1 저장소](https://github.com/bloodf/ForgeU1)에서 빌드하세요. Vercel용 Next.js 사이트는 `web/`를 사용하며 [forgeu1.vercel.app](https://forgeu1.vercel.app)에 배포합니다. 프린터의 오프라인 **도움말 및 문서** 묶음은 `docs/`에서 `scripts/build_docs_bundle.py`를 통해 생성합니다.

### Codeberg 미러 사용하기 {#using-codeberg-mirror}

[Codeberg](https://codeberg.org/paxx12-snapmaker-u1)에서 타사의 `paxx12` 카메라 및 화면 의존성을 가져오려면 `paxx12` URL 접두사를 다시 쓰도록 Git을 설정하세요.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

이 전역 설정은 지정한 접두사를 쓰는 모든 저장소에 적용됩니다.

## 빠른 시작 {#quick-start}

도구를 빌드하고 펌웨어를 다운로드하세요.

```bash
./dev.sh make tools
./dev.sh make firmware
```

빌드는 고정된 SHA256 값으로 다운로드한 데이터를 검증합니다. 새 다운로드가 검증을 통과한 뒤에만 캐시된 파일을 교체합니다.

ForgeU1 `extended` 프로필을 빌드하세요.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

릴리스 워크플로는 `FIRMWARE_SOURCE_URL`을 실행 중인 저장소의 URL로 설정합니다. 이미지는 그 값을 `/etc/FIRMWARE_SOURCE_URL`에 저장합니다. 그 외의 빌드에는 이 파일이 없습니다.

개발 환경에서 셸을 여세요.

```bash
./dev.sh bash
```

## 테스트 {#tests}

순정 펌웨어를 다운로드하지 않고 다운로드 및 캐시 테스트를 실행하세요.

```bash
./dev.sh make test-downloads
```

전체 테스트 모음을 실행하세요.

```bash
./dev.sh make test
```

전체 대상은 다운로드·캐시 및 빌드 보호 회귀 테스트를 실행하고 펌웨어 도구를 빌드합니다. 지정된 순정 이미지를 풀고 다시 묶었을 때 바이트 단위로 일치하는지도 확인합니다. 순정 이미지가 캐시에 없으면 다운로드합니다. 빌드 보호 테스트는 WSL 파일 시스템 거부 및 스테이징된 셔뱅의 CRLF 감지를 확인합니다.

풀 리퀘스트 CI는 최신 롤링 프로필을 빌드하기 전에 이 테스트 모음을 실행합니다. 같은 풀 리퀘스트에서 새 실행이 시작되면 이전 실행은 취소됩니다. 서로 다른 풀 리퀘스트는 독립적으로 실행됩니다.

## 모드 {#mods}

`PROFILE` 인수는 `<firmware>[-<mod>]*` 형식으로 해석합니다. 필수 펌웨어 이름 하나 뒤에 선택적 모드 이름을 필요한 만큼 붙이며, 각 이름은 `-`로 구분합니다. 펌웨어 이름은 `overlays/firmware-<firmware>/`의 오버레이를 선택하며 각 모드 이름은 `overlays/mods/<mod>/`의 오버레이를 추가합니다. `extended-devel`, `extended-qemu`, `extended-devel-qemu`처럼 모드를 자유롭게 조합할 수 있습니다.

`make mods`을 실행해 현재 사용할 수 있는 펌웨어와 모드 목록을 확인하세요.

이름 규칙과 직접 만든 모드를 기여하는 방법은 [모드](mods.md)를 참고하세요.

## 오버레이 {#overlays}

오버레이는 적용 범위와 빌드 모드에 따라 분류됩니다. 각 오버레이 번호는 같은 분류 안에서의 적용 순서를 나타냅니다.

### 오버레이 분류 {#overlay-categories}

- **common/** — 모든 펌웨어 빌드에 적용하는 핵심 변경 사항
- **firmware-\<name\>/** — 특정 펌웨어용 변경 사항(예: `firmware-extended/`)
- **mods/\<name\>/** — `PROFILE`에 `-<name>`를 추가해 켜는 선택적 조합 오버레이(예: `mods/devel/`)

## 빌드 옵션 {#build-options}

- `extended-devel` — `overlays/mods/devel/`의 `devel` 모드 오버레이 추가
  - 예: `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` — `overlays/mods/qemu/`의 `qemu` 모드 오버레이 추가(QEMU 개발 환경의 eth0 핫플러그 및 virtio-touch hwdb 매핑)
  - 예: `./dev.sh make build PROFILE=extended-qemu`
  - 고정된 버전의 에뮬레이터 커널은 Zstandard 이미지를 마운트할 수 없으므로 QEMU 프로필은 SquashFS에 gzip을 사용합니다. 프린터 프로필은 계속 Zstandard를 사용합니다.
  - 브라우저가 새 로그인 세션을 허용하도록 QEMU는 가상 시계에서 받은 호스트의 시간을 유지합니다.
- `extended-afc` — **실험 기능이며 ForgeU1 릴리스에 포함됩니다.** `overlays/mods/afc/`의 `afc` 모드 오버레이를 추가합니다. CAN 버스로 연결된 실제 AFC 하드웨어(허브, 버퍼, 채널 제어)를 위한 전체 [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)을 통합합니다. 아래의 [실험적 AFC 모드](#experimental-afc-mod)를 참고하세요.
  - 예: `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` — **실험 기능이며 ForgeU1 릴리스에 포함됩니다.** Anycubic ACE를 지원하도록 `overlays/mods/multiace/`의 유지보수 중인 `multiace` 모드를 추가합니다. `extended-afc`와는 별도의 프로필입니다.
  - 예: `./dev.sh make build PROFILE=extended-multiace`

### devel 모드 기능 {#devel-mod-features}

`devel` 모드로 빌드한 펌웨어에서는 추가 개발 도구를 사용할 수 있습니다.

**Entware 패키지 관리자**

> Entware는 신뢰도가 매우 낮은 구성 요소로 간주되며
> 예고 없이 제거될 수 있습니다.

devel 모드는 추가 패키지를 설치할 수 있도록 Entware를 지원합니다. devel 펌웨어로 부팅한 뒤 Entware를 초기화하세요.

```bash
entware-ctrl init
```

`/userdata/extended/entware`에 Entware 환경을 구성하고 초기 설치 패키지를 설치합니다.

기타 entware-ctrl 명령:

- `entware-ctrl start` — Entware 활성화(/opt 마운트)
- `entware-ctrl stop` — Entware 비활성화(/opt 마운트 해제)
- `entware-ctrl nuke` — Entware 설치 완전히 제거

초기화한 뒤 `opkg`로 Entware 저장소의 패키지를 설치하세요.

### 실험적 AFC 모드 {#experimental-afc-mod}

> **실험 기능:** ForgeU1은 `afc` 모드를 유지보수하지 않습니다.
> [모드](mods.md#rules)를 참고하세요. 예고 없이 작동이 중단되거나
> 제거될 수 있습니다. ForgeU1 릴리스에서는 선택적 프로필로 제공하며
> 명시적으로 켜기 전까지 펌웨어 설정에서 비활성 상태로 유지됩니다.

일반 `extended` 빌드의 [AFC-Lite 호환 구현](afc-lite.md)은 상태만 보고합니다. `afc` 모드는 CAN 버스로 연결한 실제 AFC 하드웨어(허브, 버퍼, 채널 제어)를 위해 **전체** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)을 추가하며 다음 작업을 수행합니다.

- 빌드 시 업스트림에서 `AFC-Klipper-Add-On`을 다음 위치로 복제합니다.
  `/home/lava/AFC-Klipper-Add-On`.
- 온보드 CAN 버스 칩을 1 Mbps로 시작하는 udev 규칙을 추가해
  외부 AFC MCU와 통신할 수 있도록 합니다. 배선과 MCU 플래시 절차는 [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md)을 참고하세요.
- AFC 가상 채널 익스트루더와 호환되도록 Moonraker의 G-code 메타데이터 파서와
  Klipper의 익스트루더 처리에 패치를 적용합니다.
- Fluidd 또는 Mainsail 펌웨어 설정의 **통합**에
  **AFC-Klipper-Add-On 플러그인 활성화** 스위치를 추가합니다. 이 스위치는 AFC-Klipper-Add-On 자체 설치 프로그램을 실행해 Klipper와 연결합니다. `extended-afc` 빌드에서도 기본값은 꺼짐입니다. AFC Lite와 전체 애드온은 동시에 사용할 수 없습니다. 전체 애드온을 켜면 AFC Lite 설정을 제거합니다. 전체 애드온이 켜져 있는 동안 AFC Lite를 켤 수 없으므로 전체 애드온을 먼저 끄세요.

### 디렉터리 구조 {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### 오버레이 구조 {#overlay-structure}

각 오버레이 디렉터리에는 다음 항목을 둘 수 있습니다.

- `patches/` — 추출한 펌웨어에 적용할 패치 파일
- `root/` — 펌웨어 루트 파일 시스템에 복사할 파일
- `scripts/` — 펌웨어 빌드 중 실행하는 스크립트
- `pre-scripts/` — 주 빌드 과정 전에 실행하는 스크립트

### 적용 순서 {#application-order}

오버레이는 다음 순서로 적용합니다.

1. `common/`의 모든 오버레이(번호순)
1. `firmware-${firmware}/`의 펌웨어 전용 오버레이(번호순)
1. `PROFILE`에 지정된 각 `-${mod}` 순서대로 `mods/${mod}/`의 모드 전용 오버레이(각 모드 내에서는 번호순)

### Firmware Config 함수 {#firmware-config-functions}

오버레이는 `/usr/local/share/firmware-config/functions/`의 YAML 파일로 Firmware Config 페이지에 항목을 추가합니다. 페이지를 불러올 때마다 모든 항목의 `get_cmd`와 `if`를 평가하며, Firmware Config는 96 MB 메모리 제한 안에서 실행되므로 프로세스를 시작하지 않는 형식을 사용하는 것이 좋습니다.

- `get_cmd`가 정확히 `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]`이면 프로세스 안에서 읽습니다(스크립트와 같은 파서와 기본값 사용).
- `config`를 사용하는 `if`는 명령을 실행하지 않고 `extended2.cfg` 값을 비교합니다.

상태 섹션, 설정, 작업, 빠른 작업, 링크는 선택 사항인 `if`를 통과할 때만 표시됩니다. 조건은 다음 중 하나입니다.

```yaml
# 셸 명령. 종료 코드가 0이면 참
if: test -e /var/run/printer-v1

# 설정값. 키가 설정되지 않았으면 `default`를 적용(생략하면 빈 값),
# `file`은 extended2.cfg가 아닌 다른 설정 파일을 읽으며 절대 경로여야 함
if: {config: [components, upgrade], default: none, is: stable}

# `is`는 목록의 어느 값과도 일치할 수 있고, `not`은 어느 값과도 일치하지 않아야 함
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: 목록의 모든 조건을 통과해야 함. `all:`은 일반 목록과 같음
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: 하나 이상 통과해야 함. `any`와 `all`은 중첩 가능
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any`와 `all`은 결과가 정해지는 첫 번째 조건에서 멈추므로, 설정 검사를 명령보다 앞에 두세요. 일반 목록은 최상위에서만 사용할 수 있습니다. `any`나 `all` 안에서는 `all:`을 사용하세요.

값은 텍스트로 비교합니다. YAML 불리언은 `true`와 `false`가 되므로, 설정 파일에 `yes`, `no`, `on`, `off`라는 단어가 있으면 따옴표로 묶으세요.

조건이 잘못되었거나 평가할 수 없으면 항목을 숨기고 이유를 로그에 남깁니다. 예를 들어 알 수 없는 키, 빈 목록, 5초를 넘게 걸리는 명령, 파싱할 수 없는 설정 파일이 여기에 해당합니다. `if`가 있는 상태 섹션은 값이 있는 항목이 하나도 없는 동안에도 숨깁니다.

설정이나 작업을 실행하기 전에 조건을 다시 확인하므로, 열려 있는 페이지에서 더 이상 사용할 수 없는 항목을 실행할 수 없습니다. `if`는 `if_cmd`, `if_config`, 링크의 `condition`을 대체합니다. 이 키 중 하나가 남아 있는 항목은 숨기고 로그에 남깁니다.

### 업스트림 Klipper 패치 통합 {#integrating-upstream-klipper-patches}

`firmware-extended/`의 `11-patch-klipper` 오버레이는 업스트림 Klipper 커밋을 백포트합니다. 새 패치를 추가하려면 다음을 따르세요.

1. **GitHub에서 커밋을 패치로 다운로드하세요.**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   커밋 URL 끝에 `.patch`를 붙이면 GitHub에서 패치를 제공합니다.

2. **파일 이름에 적용 순서 접두사와 커밋 해시를 넣으세요.**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **오버레이의 대상 경로에 파일을 두세요.**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   `patches/` 디렉터리는 펌웨어 루트에 매핑됩니다. 따라서 `patches/home/lava/klipper/`는 Klipper가 설치된 `/home/lava/klipper/`에 패치를 적용합니다.

4. **패치를 편집해 해당하지 않는 변경 구간을 제거하세요.**
   업스트림 커밋에는 적용되지 않는 `docs/` 및 설정 변경이 들어 있는 경우가 많습니다. 해당 변경 구간은 빼고 `klippy/`의 Python 코드 변경만 남기세요.

5. **오버레이 README에 기록하세요.**
   `11-patch-klipper/README.md`에 업스트림 커밋 링크를 추가하세요.

## 프로젝트 구조 {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## 설정 {#configuration}

`vars.mk`을 편집해 기본 펌웨어와 커널을 구성하세요.

## 펌웨어 추출 {#extract-firmware}

기본 펌웨어를 추출하고 확인하려면 다음을 실행하세요.

```bash
./dev.sh make extract
```

결과: `tmp/extracted-<version>/`(`vars.mk`의 `FIRMWARE_VERSION`)

## 펌웨어 업그레이드 {#upgrade-firmware}

펌웨어를 빌드해 연결된 프린터에 바로 배포하려면 다음을 실행하세요.

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

예시

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

스크립트는 기본적으로 `snapmaker`을 SSH 암호로 사용합니다. 다른 암호를 쓰려면 다음을 실행하세요.

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## 릴리스 절차 {#release-process}

프로젝트는 GitHub Actions와 시맨틱 버전 관리(`vMAJOR.MINOR.PATCH`)를 사용해 릴리스합니다.

1. [CHANGELOG.md](../CHANGELOG.md)에 릴리스 섹션을 추가하거나 `scripts/generate_changelog.py`가 이전 SemVer 태그 이후의 커밋을 분류하도록 둡니다.
2. `main`에 `v1.0.0` 같은 버전 태그를 푸시하거나 `.github/workflows/release.yaml`을 수동 실행합니다.
3. ForgeU1 프로필(`extended`, `extended-afc`, `extended-multiace`), 모듈 레이어, 앱 매니페스트를 빌드합니다.
4. 분류된 릴리스 노트와 체크섬을 생성해 GitHub Releases에 게시합니다.

## 도구 {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` — Android 펌웨어 패키지 도구
- `img_maker` — Rockchip 이미지 만들기
- `img_unpack` — Rockchip 이미지 풀기
- `mkkrnlimg` — 커널 이미지 만들기

### upfile {#upfile}

Snapmaker 업데이트 파일용 펌웨어 추출 도구입니다.
