---
title: "타사 연동"
---

# 타사 연동 {#third-party-integrations}

이 펌웨어는 필요할 때 다운로드하고 암호학적으로 검증하는 방식으로 타사 연동을 처리합니다.

## 설계 원칙 {#design-principles}

프린터의 핵심 동작에 필수적이지 않고 용량이 큰 외부 구성 요소는 펌웨어 이미지에 묶지 않습니다. 이 구성 요소에는 다음 방식을 적용합니다.

1. 사용자가 활성화할 때 다운로드
2. 특정 버전으로 고정
3. SHA256 체크섬으로 검증

이 방식은 펌웨어 이미지 크기를 줄이고 구성 요소를 별도로 업데이트할 수 있게 하며, 핵심 기능과 선택 기능을 분리합니다.

## 구현 방식 {#implementation-pattern}

모든 연동에서 공유하는 패키지 관리자 `extended-pkg`이 외부 구성 요소를 설치합니다. 아카이브를 가져오고 체크섬을 검증하며 압축을 풀고 `latest`의 대상을 바꾸는 작업은 모두 이 관리자가 처리합니다. 연동은 `extended-pkg`이 `/usr/local/share/extended-pkg/<name>`에서 불러오는 정의 파일에 *가져올 대상*만 선언합니다.

`extended-pkg`은 `01-system-utils` 오버레이에 포함됩니다. 각 정의는 해당 앱을 관리하는 오버레이에 포함됩니다.

### 예제 {#example}

VPN 연동(`extended-pkg tailscale`)이 이 방식을 사용합니다.

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

특징:
- 버전은 `1.92.5`로 고정
- 업스트림 패키지 저장소에서 다운로드
- 검증에 사용할 SHA256 체크섬을 코드에 고정
- 펌웨어 이미지에는 포함하지 않음
- `/oem/apps/tailscale/tailscale-${PKG_VERSION}`에 설치하고 `/oem/apps/tailscale/latest`가 해당 위치를 가리키도록 설정

### 정의 파일 참조 {#definition-reference}

다음 변수 세 개는 필수입니다.

| 변수 | 의미 |
| --- | --- |
| `PKG_VERSION` | 고정 버전입니다. |
| `PKG_URL` | `.zip` 또는 gzip으로 압축한 tarball의 URL입니다. |
| `PKG_SHA256` | 아카이브의 예상 체크섬입니다. |

나머지는 선택 사항이며 `<name>`에서 기본값을 계산합니다.

| 변수 | 기본값 | 의미 |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | 메시지에 표시할 읽기 쉬운 이름입니다. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | 설치 루트입니다. |
| `PKG_PREFIX` | `<name>` | `-$PKG_VERSION`을 제외한 버전별 디렉터리 이름입니다. 아카이브가 `<name>-<version>`에 풀리지 않을 때 설정하세요. |
| `PKG_STRIP_COMPONENTS` | `1` | 압축을 풀 때 제외할 앞부분 디렉터리 수입니다. `1` 또는 `0`를 사용합니다. 아카이브의 최상위에 파일이 바로 들어 있으면 `0`로 설정하세요. |
| `PKG_BINARIES` | *(없음)* | 패키지가 설치되었다고 판단하려면 존재하고 실행 가능해야 하는 설치 디렉터리 기준 상대 경로입니다. 비어 있으면 설치 디렉터리 자체가 있는지만 확인합니다. |
| `PKG_CLEAN_PATHS` | *(없음)* | 설치 루트 밖의 상태 디렉터리처럼 `clean`이 제거할 추가 경로입니다. |
| `PKG_LEGACY_DIR` | *(없음)* | `latest` 도입 전의 설치 디렉터리입니다. 업그레이드가 대체할 때까지 사용하고 대체된 뒤 제거합니다. |

다운로드 외의 작업이 필요한 정의는 다음을 지정할 수 있습니다.

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

압축을 푼 뒤 설치 파일을 최종 위치로 옮기기 전에 준비 디렉터리에서 실행합니다. 0이 아닌 값을 반환하면 설치가 실패합니다. OctoEverywhere는 이 훅으로 virtualenv를 구성합니다.

### 연동 추가 {#adding-an-integration}

1. 정의 파일을 다음 위치에 추가합니다.
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>`에 최소한 `PKG_VERSION`, `PKG_URL`, `PKG_SHA256`를 설정하세요.
2. `check`이 완료된 설치와 부분 설치를 구분할 수 있도록 `PKG_BINARIES`을 설정하세요.
3. 오버레이의 펌웨어 설정 작업에서 `extended-pkg <name> download`을 호출합니다.
   앱을 실행하는 곳에서는 `extended-pkg <name> exec <binary>`을 호출합니다.
4. 아래 요구 사항에 따라 구성 요소를 문서화하세요.

일반적으로 `extended-pkg` 자체를 변경할 필요는 없습니다. 변경이 필요하면 앱 이름에 따른 예외 처리를 넣지 말고 새 `PKG_*` 옵션으로 제어하세요.

## 엄격한 버전 관리 {#strict-versioning}

외부 구성 요소마다 특정 버전을 고정합니다.
- 버전 번호는 패키지 정의에 직접 지정합니다.
- 자동으로 업데이트하지 않음
- 업그레이드하려면 새 버전과 체크섬이 들어 있는 펌웨어 업데이트가 필요함
- 같은 펌웨어 버전은 같은 버전의 외부 구성 요소를 다운로드함

다운로드한 파일은 SHA256 체크섬으로 검증합니다. 검증에 실패하면 설치를 중단합니다.

## 패키지 관리자 인터페이스 {#package-manager-interface}

`extended-pkg <name> <command>`에서 다음 명령을 제공합니다.

- `check` - 구성 요소가 설치되어 있는지 확인
- `needs_upgrade` - 설치된 버전이 고정 버전과 다른지 보고
- `download` - 구성 요소 다운로드, 검증 및 설치
- `upgrade` - 구성 요소를 다시 다운로드해 기존 설치 위에 다시 설치
- `clean` - 설치된 구성 요소 제거
- `exec <binary> [args...]` - 설치된 구성 요소의 바이너리 실행

## 문서 요구 사항 {#documentation-requirements}

타사 구성 요소는 해당 범주의 파일(예: `docs/vpn.md`, `docs/cloud.md`)에 다음 내용을 포함해 문서화해야 합니다.

1. **중립적인 기술 설명** - 홍보 문구 없이 구성 요소가 하는 일을 설명합니다.
2. **설치 방법** - 구성 요소를 활성화하고 다운로드하는 방법을 안내합니다.
3. **구성** - 필요한 설정이나 구성 단계를 안내합니다.
4. **사용법** - 설치한 구성 요소를 사용하는 방법을 설명합니다.
5. **제약 사항** - 알려진 제약이나 문제를 설명합니다.
6. **이 문서 참조** - 기술 세부 정보는 이 설계 문서에 연결합니다.

문서는 사실에 근거해 중립적으로 작성하고 홍보 자료나 주관적 주장을 피해야 합니다.
