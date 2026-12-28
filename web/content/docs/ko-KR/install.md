---
title: "설치 안내서"
---

# 설치 안내서 {#installation-guide}

USB 드라이브를 사용해 Snapmaker U1에 ForgeU1을 설치합니다.

> **경고**: 사용자 지정 펌웨어를 설치한다고 제품 보증이 자동으로 무효화되지는 않습니다. 다만 사용자 지정 펌웨어의 설치 또는 사용으로 인해 발생하거나 그에 기인한 손상은 보증 대상이 아닙니다. 사용에 따른 책임은 사용자에게 있습니다. 자세한 내용은 [Snapmaker 이용 약관](https://www.snapmaker.com/terms-of-use)을 참조하세요.
>
> 사용자 지정 펌웨어는 적절한 기술 지식을 갖춘 사용자를 대상으로 합니다. 진행 전에 어떤 영향이 있는지 이해했는지 확인하세요.

## 필요한 준비 {#prerequisites}

- FAT32로 포맷한 USB 드라이브
- [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases)에서 다운로드한 펌웨어 `.bin` 파일

## 설치 단계 {#installation-steps}

1. **펌웨어 다운로드**
   - [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases)에서 프로필에 맞는 최신 `.bin` 파일을 받으세요.
     - 표준 설치: `U1_extended_<version>_upgrade.bin`
     - CAN을 통해 전체 AFC 하드웨어 사용(실험적): `U1_extended-afc_<version>_upgrade.bin`
     - multiACE를 통해 Anycubic ACE 사용(실험적): `U1_extended-multiace_<version>_upgrade.bin`

2. **USB 드라이브 준비**
   - USB 드라이브를 FAT32로 포맷하세요
   - 다운로드한 `.bin` 파일을 USB 드라이브의 루트에 복사하세요

3. **프린터에 설치**
   - USB 드라이브를 프린터에 꽂으세요
   - 프린터 터치스크린에서 `Settings` > `About` > `Firmware Version` > `Local Update`로 이동하세요
   - USB 드라이브에서 `.bin` 파일을 선택하세요
   - 설치를 확인하세요
   - 업데이트가 완료될 때까지 기다리세요(프린터가 재부팅됩니다)

## 설치 후 설정 {#post-installation}

설치 후 프린터가 자동으로 재부팅됩니다.

**다음 단계:**
- [SSH 접속](ssh_access.md) - SSH로 프린터에 접속합니다
- [펌웨어 설정](firmware_config.md) - U1 Studio 또는 `extended2.cfg`에서 ForgeU1을 설정합니다
- [분리형 모듈 업데이트](modular_updates.md) - 기본 `.bin`을 처음 플래시한 뒤 더 작은 레이어 업데이트를 적용합니다
- [카메라 지원](camera_support.md) - WebRTC 카메라 스트리밍을 설정합니다
- [원격 화면](remote_screen.md) - 원격 화면 접속 및 보기 전용 모드를 활성화합니다
- [NFC 태그 및 Spoolman 설정 안내서](nfc_spoolman_setup.md) - 스풀에 태그를 붙이고 Spoolman에서 추적합니다
- [연동 플러그인 및 도구](plugins.md) - `u1control`, `spooler` 및 기타 연동 도구를 설정합니다

## 기존 설치 업데이트 {#updating-existing-installations}

ForgeU1 빌드는 `/etc/FIRMWARE_SOURCE_URL`에 `https://github.com/bloodf/ForgeU1`을 포함하며 업스트림 Snapmaker 및 `paxx12`의 OTA 업데이트 확인을 차단합니다. 기존 `bloodf/SnapmakerU1-Extended-Firmware` URL로 플래시한 프린터도 `bloodf/ForgeU1` 릴리스 파일을 다운로드할 수 있습니다. 펌웨어 설정에서 업데이트하는 방법은 다음과 같습니다.

1. `http://<printer-ip>/firmware-config/`을 열고 **개요** 또는 **업데이트 및 백업**으로 이동하세요.
2. 같은 기본 OS에서 약 8–15 MB의 레이어 업데이트를 받으려면 **모듈 업데이트 확인**을 클릭하세요. 전체 `.bin` 이미지가 필요하면 **펌웨어 업그레이드 확인**을 클릭하세요. 기본값은 `auto`이며 릴리스 빌드에서는 `stable`, 롤링 빌드에서는 `rolling`를 사용합니다.
3. 빌드 프로필에 맞는 업데이트가 표시되면 **모듈형 확장 레이어 설치** 또는 **펌웨어 업그레이드 설치**를 클릭하세요. 업데이트 도구는 플래시하기 전에 저장소 접두사, 파일 크기 및 SHA256을 검증합니다.

[ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases)에서 해당 `.bin`을 받아 USB 로컬 업데이트로 설치할 수도 있습니다.

## 순정 펌웨어로 되돌리기 {#reverting-to-stock-firmware}

원래 Snapmaker 펌웨어로 돌아가려면 다음 단계를 따르세요.

1. [Snapmaker U1 위키](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)에서 공식 `.bin` 파일을 다운로드하세요
2. 위와 동일한 설치 절차를 따르세요

## 플래시 복구 {#flash-recovery}

위의 복구 방법이 모두 실패하고 버그 때문에 프린터가 작동하지 않는 상태에 머물러 있으면([이슈 #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)처럼 프린터 설정 화면에서 멈추는 경우 등), [U1 플래시 복구](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery) 절차에 따라 프린터 메인보드에 직접 펌웨어를 플래시할 수 있습니다. Snapmaker 고객 지원의 도움을 받는 등 가능한 다른 해결 방법을 모두 시도한 뒤에만 진행하세요.

**참고**: 플래시 복구는 메인보드의 물리적 손상이나 작업 중 잘못된 취급으로 프린터가 손상될 위험이 더 큽니다. 메인보드에 `.bin`을 직접 플래시하는 것은 Snapmaker가 문서화한 절차와 문제 해결 안내 범위를 벗어납니다. 사용에 따른 책임은 사용자에게 있습니다.

## 문제 해결 {#troubleshooting}

- **업데이트 실패**: USB 드라이브가 FAT32로 포맷되었는지 확인하세요
- **파일을 찾을 수 없음**: `.bin` 파일이 USB 드라이브의 루트 디렉터리에 있는지 확인하세요
- **프린터가 부팅되지 않음**: 순정 펌웨어로 되돌려 보세요
- **Klipper 시작 실패**: `http://IP/firmware-config`에서 펌웨어 설정을 열고 **작업** / **복구**로 이동한 뒤 **확장 설정 기본값으로 초기화**를 선택하세요. 확장 설정을 초기화한 뒤 프린터가 재부팅됩니다.
- **웹 UI에 접속할 수 없거나 설정 화면에서 멈춤**: FAT32 USB 드라이브에 빈 트리거 파일을 넣고 프린터를 다시 시작하세요. [펌웨어 설정](firmware_config.md)의 [복구 및 초기화](firmware_config.md#recovery--reset)를 참조하세요.
  - `extended-recover.txt` — 확장 설정을 기본값으로 초기화합니다
  - `full-recover.txt` — `extended-recover.txt`만으로 해결되지 않으면 `/oem/.printer_data`와 `/oem/.debug`도 지우고 재부팅합니다
  - `enable-ssh.txt` — 부팅 시 `[remote_access]` `ssh`을 다시 활성화합니다(`extended-recover.txt` 또는 `full-recover.txt`와 함께 사용 가능)
- **웹 인터페이스 또는 Wi-Fi 연결 문제**: 터치스크린에서 순정 프린터의 Wi-Fi 설정을 열고 **최대 호환성 활성화**를 켠 뒤 다시 연결하세요
- 추가 도움이 필요하면 [ForgeU1 GitHub 저장소](https://github.com/bloodf/ForgeU1/issues)에 이슈를 등록하세요
