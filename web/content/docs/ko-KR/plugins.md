---
title: "연동 플러그인 및 도구"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 연동 플러그인 및 도구 {#companion-plugins-and-tools}

이 오픈 소스 플러그인과 하드웨어 도구는 **ForgeU1** 및 Snapmaker U1과 함께 사용하도록 설계되었습니다.

## OrcaSlicer 플러그인 {#orcaslicer-plugins}

| 프로젝트 | 용도 | ForgeU1 연동 방식 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | 툴헤드 매핑, 실시간 카메라, RFID 필라멘트 프로필, Spoolman 동기화, 파일 관리자, 펌웨어 설정을 제공하는 OrcaSlicer 2.5 이상용 출력 준비 플러그인 | `GET /firmware-config/api/capabilities`을 읽고 [Wave 7 API](u1_apis.md)를 사용합니다(`X-Api-Key`, Bearer, 쿠키 또는 `?token=` 인증) |
| [Spooler](https://github.com/bloodf/spooler) | 필라멘트 프로필을 자동 동기화하고 실시간 프린터 슬롯을 표시하는 OrcaSlicer용 Spoolman 재고 관리 | [SpoolLink](spoolman.md)와 함께 작동하여 슬라이서 프리셋을 장착한 스풀과 맞춥니다 |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Spoolman의 필라멘트 가격, 에너지, 인건비, 수수료, 일괄 가격 및 견적을 사용해 빌드 플레이트별 비용을 산정합니다 | ForgeU1이 사용하는 동일한 Spoolman 인스턴스에서 필라멘트 가격 데이터를 읽습니다 |
| [Embedder](https://github.com/bloodf/embedder) | OrcaSlicer 2.5 이상에서 자석과 NFC 태그를 넣을 홈을 만들고 출력을 자동으로 일시 중지합니다 | Klipper의 `PAUSE`/`RESUME` 및 ForgeU1의 개체별 출력 시 안전 일시 중지를 지원합니다 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | 오목한 부품끼리 맞물리도록 실제 부품 형상에 따라 빌드 플레이트에 배치합니다 | 슬라이서에서만 작동하는 배치 도구로 ForgeU1 출력 작업과 호환됩니다 |

## 연동 하드웨어 및 데스크톱 도구 {#companion-hardware-and-desktop-tools}

| 프로젝트 | 용도 | ForgeU1 연동 방식 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | NFC, 로컬 웹 재고 관리, 선택적 Spoolman 연동 및 출력 가능한 CAD를 제공하는 오픈 소스 ESP32-S3 필라멘트 저울 | ForgeU1의 [OpenRFID](design/rfid.md#enabling-openrfid) 및 [Spoolman](spoolman.md)과 함께 스풀 잔량 무게와 태그를 추적합니다 |
| [PeekForge](https://github.com/bloodf/peekforge) | 3D 출력/CAD 파일(STL, 다색 3MF, STEP, IGES, GLB, OBJ) 및 Markdown용 macOS 훑어보기 확장 | 내보낸 U1 플레이트와 저장소 안내서를 macOS에서 로컬로 미리 봅니다 |

## ForgeU1과 U1 Control 함께 사용하기 {#using-u1-control-with-forgeu1}

1. OrcaSlicer 2.5 이상에 [U1 Control](https://github.com/bloodf/u1control)을 설치하세요.
2. 프린터 주소(`http://<printer-ip>`)를 지정하세요.
3. [펌웨어 설정](firmware_config.md)에서 **로그인 요구**(`force_logins: true`)를 활성화했다면 Moonraker API 키(`X-Api-Key`)를 입력하거나 로그인해 `/firmware-config/`, `/screen/` 및 `/webcam*/`에서 nginx 인증 검사를 통과하도록 하세요.
4. `u1control`은 `GET /firmware-config/api/capabilities`를 호출하여 `brand: "ForgeU1"`, 활성 레이어 버전, 카메라, 화면 GUI, 보기 전용 모드 및 사용 가능한 엔드포인트를 감지합니다.

전체 엔드포인트 참조는 [ForgeU1 API 및 계약](u1_apis.md)을 참조하세요.
