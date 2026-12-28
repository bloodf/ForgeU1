---
title: "NFC 태그 및 Spoolman 설정 안내서"
---

# NFC 태그 및 Spoolman 설정 안내서 {#nfc-tags--spoolman-setup-guide}

<sub>작성자 [ni4223](https://github.com/ni4223)</sub>

스풀에 NFC 태그를 붙이면 프린터가 스풀을 장착하는 즉시 인식해 브랜드, 소재, 색상을 자동으로 채웁니다. [Spoolman](https://github.com/Donkie/Spoolman)은 남은 필라멘트 양을 추적합니다.

**프린터가 스풀만 인식하면 되나요?** Spoolman은 필요 없습니다. 1절을 완료한 뒤 3절에서 필라멘트 감지를 OpenRFID로 설정하고 Spoolman 통합을 끈 상태로 두세요. 그런 다음 바로 [5절](#5-writing-tags-without-spoolman)로 이동하세요.

## 목차 {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Spoolman 및 필라멘트 감지 켜기](#3-enable-spoolman-and-filament-detection)
- [4. 앱으로 태그 쓰기](#4-writing-tags-with-the-app)
- [5. Spoolman 없이 태그 쓰기](#5-writing-tags-without-spoolman)
- [6. 필라멘트 관리자](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

[ForgeU1 릴리스 페이지](https://github.com/bloodf/ForgeU1/releases)의 **Assets**에서 이름이 `_upgrade.bin`로 끝나는 약 260 MB 파일을 내려받으세요. 소스 코드 파일은 필요 없습니다.

OrcaSlicer에서 RFID 프로필과 Spoolman을 연동하려면 [연동 플러그인과 도구](plugins.md)를 참고하세요(`u1control`, `spooler`, `spoolancer`).

***이 안내서의 절차를 따르려면 ForgeU1 또는 업스트림 v1.6.0 이상이 필요합니다.***

![GitHub 릴리스 첨부 파일](screenshots/github-releases.png)

### 펌웨어 설치 {#installing-the-firmware}

[설치 안내서](install.md)를 참고하세요.

프린터에서 고급 모드도 켜세요. 기본값은 꺼짐이며, 뒤에서 설정 페이지를 열 때 필요합니다. 터치스크린에서 **설정**을 열고 **유지보수**로 이동하세요.

![유지보수가 강조 표시된 설정 화면](screenshots/advanced-mode-1-maintenance.png)

**고급 모드**를 켜고 프린터를 다시 시작하세요.

![고급 모드가 강조 표시된 유지보수 화면](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

스풀 인식만 필요하다면 위의 참고 사항에 따라 이 절을 건너뛰세요.

Spoolman은 필라멘트 정보를 관리하는 데이터베이스입니다. 펌웨어에 포함되어 있지 않아 직접 실행해야 합니다. 저는 Raspberry Pi에서 실행하지만 NAS, 구형 노트북, 미니 PC, 데스크톱도 사용할 수 있습니다. 출력 중에 켜져 있어야 프린터가 정보를 조회할 수 있습니다.

다음 단계로 넘어가기 전에 [Spoolman 설치 안내서](https://github.com/Donkie/Spoolman/wiki/Installation)에 따라 설정하세요. `http://<server-ip>:7912`에서 웹 페이지가 열리면 이 안내서로 돌아오세요.

프린터는 네트워크로 Spoolman과 통신하므로 노트북뿐 아니라 프린터에서도 해당 주소에 접속할 수 있어야 합니다. 주소가 바뀌면 프린터가 별다른 알림 없이 스풀을 찾지 못하게 됩니다. Spoolman을 실행하는 기기에 고정 IP를 설정하거나 공유기에서 IP를 예약하세요.

## 3. Spoolman 및 필라멘트 감지 켜기 {#3-enable-spoolman-and-filament-detection}

브라우저에서 `http://<printer-ip>/firmware-config/`을 여세요. 프린터의 IP 주소는 터치스크린의 네트워크 설정에 `192.168.1.50`와 같은 형식으로 표시됩니다. 페이지가 열리지 않으면 1절로 돌아가 고급 모드를 켜세요.

![프린터의 IP 주소 확인](screenshots/printer-ip.png)

펌웨어 설정에서 **설정** > **통합**으로 이동하세요.

![펌웨어 설정 화면](screenshots/snapmaker-components.png)

**필라멘트 감지.** **OpenRFID**로 설정하세요. 순정 리더보다 더 많은 태그 형식을 읽으며 Bambu, Elegoo, Creality 등에서 출고한 태그도 지원합니다. 자세한 내용은 [RFID 형식 및 리더 설계](design/rfid.md)를 참고하세요.

**Fluidd/Mainsail에서 AFC Lite.** **활성화**로 설정하세요. Fluidd 또는 Mainsail에 네 채널이 표시되어 각 채널에 어느 스풀이 장착되었는지 볼 수 있습니다. [AFC-Lite](afc-lite.md)를 참고하세요.

**Spoolman 통합.** **활성화**로 설정하고 2절에서 설정한 Spoolman 주소를 `http://`와 포트까지 포함해 입력하세요.

```
http://192.168.1.100:7912
```

프린터는 저장하기 전에 Spoolman에 연결할 수 있는지 확인합니다. 오류가 나면 주소가 잘못되었거나 Spoolman이 실행 중이 아닙니다. 연결되면 Klipper와 Moonraker가 자동으로 다시 시작되고 몇 초 후에 돌아옵니다. 프린터를 재부팅할 필요는 없습니다.

## 4. 앱으로 태그 쓰기 {#4-writing-tags-with-the-app}

**NTAG215** 또는 **NTAG216** 태그를 구입하세요.

***U1과 함께 제공된 SnapSpeed 스풀에는 Snapmaker 태그가 이미 붙어 있습니다. 구입한 태그가 도착하기 전에 읽기와 연결 절차를 확인해 볼 수 있습니다.***

아래에서는 제가 만든 [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app) 앱을 사용합니다.

비슷한 기능을 제공하는 다른 앱은 [커뮤니티 앱 페이지](spoolman.md#apps)에 나와 있습니다.

### 앱을 Spoolman에 연결하기 {#point-the-app-at-spoolman}

**Settings**를 열고 Spoolman 주소를 붙여 넣은 뒤 **Save**를 누르세요.

### 새 스풀에 태그 붙이기 {#tag-a-new-spool}

1. **브랜드**, **소재**, **색상**을 입력하세요.
2. 빈 태그를 휴대전화에 대세요.

한 번에 Spoolman에 스풀이 생성되고 태그에 정보가 기록됩니다.

### Spoolman에 이미 있는 스풀에 태그 붙이기 {#tag-a-spool-thats-already-in-spoolman}

1. 스풀 선택기를 열고 검색란에 입력하세요. 소재, 브랜드, 색상으로
   모두 검색할 수 있습니다.
2. 스풀을 선택한 뒤 태그를 휴대전화에 대세요.

| 설정 | 새 스풀 | 검색 |
|---|---|---|
| ![SpoolPainter 설정의 Spoolman URL](screenshots/spoolpainter-settings.png) | ![SpoolPainter 기본 화면](screenshots/spoolpainter-main.png) | ![스풀 선택기에서 검색](screenshots/spoolpainter-search.png) |

### 양쪽 면에 태그 붙이기 {#put-a-tag-on-each-side}

리더는 프린터 케이스 안에 있으므로 태그가 리더를 향해야 읽을 수 있습니다. 첫 태그를 쓰고 나면 앱에서 다른 태그를 연결할지 묻습니다.

*태그를 재사용할 수 있으며 기존 연결을 먼저 해제할 필요는 없습니다. 태그가 이미 다른 스풀과 연결된 경우 앱이 쓰기 시점에 확인한 뒤 새 스풀로 연결을 옮깁니다.*

### 제조사 태그 {#vendor-tags}

Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality 태그를 읽어 양식을 자동으로 채웁니다. 이러한 태그는 UID로 연결되며 칩에 정보를 쓰지 않습니다.

Bambu와 Creality는 각각 처음 사용할 때 **Settings**에서 한 번 설정해야 합니다.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="제조사 태그에서 읽은 값이 채워진 양식">

## 5. Spoolman 없이 태그 쓰기 {#5-writing-tags-without-spoolman}

스풀을 인식시키는 데 Spoolman이 꼭 필요하지는 않습니다. **Settings**에서 Spoolman 주소를 비워 두면 스풀과 필라멘트 선택기가 사라지고 필라멘트 정보 입력란만 남습니다.

정보를 입력하고 **Write to NFC**를 누른 뒤 태그를 휴대전화에 대세요. 프린터가 태그에서 직접 필라멘트 정보를 읽습니다. Spoolman의 재고 관리와 남은 무게 추적은 사용할 수 없습니다.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="Spoolman을 설정하지 않은 SpoolPainter">

## 6. 필라멘트 관리자 {#6-filament-manager}

`http://<printer-ip>/filament/`을 열어 프린터가 어떤 스풀이 장착되었다고 인식하는지 확인하세요. 익스트루더별 카드에 인식한 브랜드, 소재, 색상이 표시됩니다. 배지에서 정보 출처가 태그 자체인지, Spoolman인지, 수동 입력인지 확인할 수 있습니다.

![필라멘트 관리자](screenshots/filament-manager.png)

**스풀 태그 읽기**는 네 채널의 태그를 모두 다시 읽습니다. 스풀을 교체한 뒤 태그가 인식되었는지 확인할 때 사용하세요. Spoolman이 연결되어 있으면 각 카드에 **⊕ 스풀** 버튼이 표시되어 수동으로 선택할 수도 있습니다.
