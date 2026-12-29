---
title: "rsync와 OpenSSL"
---

# rsync와 OpenSSL {#rsync-and-openssl}

ForgeU1에서 사전 빌드한 바이너리를 배포하는 대신 소스에서 rsync를 빌드하는 이유와 빌드가 지켜야 할 조건을 설명합니다.

## 파일 위치 {#where-it-lives}

- 설치 스크립트: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (업스트림 소스 tarball에서 rsync 3.2.9를 빌드하고 바이너리를 `/usr/local/bin/rsync`에 설치합니다.)
- 오버레이 설명: `overlays/firmware-extended/01-system-utils/README.md`.
- 테스트: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (순정 rootfs를 기준으로 링크를 검사하고 `qemu-aarch64`을 실행합니다. 프린터는 필요하지 않습니다.)

## 버그(#632) {#the-bug-632}

펌웨어에는 OpenSSL 3.2.1이 포함됩니다. 순정 rootfs에는 `libcrypto.so.3`만 있으며 `libcrypto.so.1.1`는 어느 경로에도 없습니다(`scripts/extract_squashfs.sh`로 순정 펌웨어 `U1_2.1.2.159`을 추출해 확인).

오버레이가 이전에 설치하던 rsync 바이너리는 `download.samba.org`의 사전 빌드된 CentOS 8 aarch64 tarball(`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`)에서 가져왔습니다. CentOS 8에는 OpenSSL 1.1이 포함되어 있으므로 해당 바이너리는 OpenSSL 1.1로 컴파일되었습니다.

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

또한 버전 요구 사항 `OPENSSL_1_1_0`이 기록되어 있습니다. 프린터에서는 #632에 보고된 것과 같은 오류가 발생했습니다.

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

`libcrypto.so`에서 `libcrypto.so.1.1`를 가리키는 심볼릭 링크를 만든 뒤에도 오류가 발생했습니다.

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

바이너리에 필요한 버전 지정 심볼이 OpenSSL 3에 없으므로 심볼릭 링크로는 해결할 수 없습니다. `download.samba.org`에는 OpenSSL 3에 맞춰 빌드한 aarch64 rsync가 없습니다. 더 최신인 빌드는 x86_64/macOS/Cygwin용뿐입니다. 다운로드 URL을 바꿔도 해결되지 않으므로 바이너리를 빌드해야 합니다.

## 수정 후 동작 {#behaviour-after-the-fix}

`rsync_install.sh`은 업스트림 **소스** tarball(`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, 업스트림 프로젝트가 `v3.2.9` 릴리스 tarball에 대해 공개한 해시와 일치)을 다운로드합니다. 이전 사전 빌드 캐시 항목 `rsync-3.2.7.tar.gz`과 구분되는 `rsync-src-3.2.9.tar.gz`로 캐시합니다. 빌드 이미지에서 `.github/dev/Dockerfile`이 설치한 arm64 OpenSSL 3 개발 파일(`libssl-dev:arm64`)을 사용해 저장소의 aarch64 툴체인으로 교차 컴파일합니다.

다음 세 조건을 스크립트 또는 테스트에서 모두 검사합니다.

1. **펌웨어에 포함된 OpenSSL에 바이너리를 링크합니다.**
   빌드한 바이너리에는 `NEEDED libcrypto.so.3`(`libc.so.6`만 추가됨)과 버전 요구 사항 `OPENSSL_3.0.0`이 기록됩니다. 순정 `libcrypto.so.3`(OpenSSL 3.2.1)가 이를 제공합니다. 설치 스크립트는 `libcrypto.so.3`에 링크하지 않거나 여전히 `libcrypto.so.1.1`에 링크하는 바이너리를 설치하지 않습니다. 나중에 환경이 바뀌면 실행할 수 없는 바이너리를 배포하기 전에 빌드가 실패합니다.
2. **빌드 호스트의 다른 라이브러리가 링크되지 않도록 합니다.**
   펌웨어에 없는 모든 선택 라이브러리(xxhash, zstd, lz4, ACL, xattr)는 구성 시 명시적으로 비활성화합니다. `--with-included-popt --with-included-zlib`으로 번들 popt와 zlib를 선택해 호스트의 동적 `libpopt` 또는 `libz`에 링크하지 않게 합니다. 이전 사전 빌드 바이너리도 이 라이브러리들을 링크하지 않았으므로 제공 기능은 같습니다. `rsync --version`은 기존과 동일하게 `openssl-crypto` 및 체크섬 목록 `md5 md4 sha1 none`을 보고합니다.
3. **바이너리 크기를 줄이고 대상 아키텍처에 맞춥니다.**
   교차 도구 `strip`로 심볼을 제거합니다(`60-app-camera`의 `01-v4l2-mpp.sh`과 같은 방식). `create_firmware.sh`의 최종 rootfs 검사는 ARM이 아닌 바이너리를 거부합니다.

Debian의 `libcrypto.so.3` 자체가 링크할 때 `libz` 및 `libzstd`을 요구하므로 빌드에서는 `-Wl,-rpath-link,<multiarch-lib-dir>`를 전달합니다. 이 플래그는 링크 단계에서만 적용됩니다. 바이너리는 rpath를 기록하지 않으며 런타임에는 `libc.so.6`만 필요한 펌웨어의 자체 Buildroot `libcrypto.so.3`를 로드합니다.

## 검증 {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]`은 프린터 없이 실행됩니다. `NEEDED` 항목을 검사하고 순정 rootfs 라이브러리를 기준으로 모든 `GLIBC_*` / `OPENSSL_*` 버전 요구 사항을 확인합니다. 순정 rootfs를 sysroot로 사용해 `qemu-aarch64`에서 `rsync --version`을 실행하고 `rsync -a --checksum` 동기화가 작동하는지 검증합니다(내용, 심볼릭 링크, 오류 없는 재실행). 세 번째 인자로 이전 바이너리를 전달하면 음성 대조군도 실행합니다. 이전 바이너리는 같은 검증 환경에서 #632의 `libcrypto.so.1.1` 오류로 실패해야 합니다. 이를 통해 검증 환경이 해당 버그를 감지하는지 확인합니다.
