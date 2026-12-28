---
title: "터치스크린 번역"
---

# 터치스크린 번역 {#touchscreen-translations}

포함된 번역을 선택하거나 직접 번역한 터치스크린 문구와 오류 메시지를 업로드하세요. 프린터는 기본적으로 순정 언어를 사용합니다.

| 옵션 | 언어 |
|---|---|
| `stock` | 순정 펌웨어 언어(기본값) |
| `pl-PL` | Polski(폴란드어) |
| `it-IT` | Italiano(이탈리아어) |
| `pt-PT` | Português(포르투갈 포르투갈어) |

## 언어 선택 {#selecting-a-language}

1. [U1 Studio](firmware_config.md)를 여세요.
2. Snapmaker 구성 요소의 **터치스크린 언어**에서 언어를 선택하세요.
   터치스크린 UI가 다시 시작됩니다.
3. 터치스크린에서 영어를 선택하면 지정한 언어가 표시됩니다.

또는 [SSH](ssh_access.md)로 접속해 `extended/extended2.cfg`에서 직접 설정한 뒤 재부팅하세요.

```ini
[components]
gui_language: pl-PL
```

## 언어 업로드 {#uploading-a-language}

1. `/home/lava/resource/locales/en-GB.json` 및
   `/home/lava/resource/text/exception_en-GB.json`의 순정 영어 파일을 바탕으로 번역하세요. 원래 영어 문구를 가져오려면 파일을 복사하기 전에 **순정 언어 사용**을 선택하세요.
2. 파일 이름을 `<code>.json`와 `exception_<code>.json`로 지정하고 두 파일에
   같은 언어 태그를 사용하세요. 예를 들어 `cs-CZ`와 `sr-Latn-RS`가 있습니다. 영어(`en-GB`)와 함께 제공되는 번역은 덮어쓸 수 없습니다. 터치스크린 파일의 `language_name`에 U1 Studio에 표시할 이름을 입력하세요.
3. U1 Studio 설정에서 **터치스크린 언어 파일**을 여세요. 두 파일을 모두
   선택하고 **언어 파일 업로드**를 누른 뒤 저장한 언어를 **활성화**하세요. 터치스크린이 다시 시작됩니다. 터치스크린에서 영어를 선택하세요.

UTF-8 JSON을 사용하세요. 키는 중복되지 않아야 하고, 값의 유형과 문자열별 `#` 및 `%` 자리 표시자 개수는 순정 파일과 같아야 합니다. 파일당 최대 256 KiB까지 허용합니다. 각 파일에 순정 문구 항목을 절반 이상 포함해야 합니다. 빠진 항목은 현재 순정 영어 문구로 표시합니다. 업로드한 언어는 최대 32개까지 저장할 수 있습니다.

사용 중인 업로드를 교체하려면 먼저 다른 언어나 **순정 언어 사용**을 선택하세요. 사용 중인 업로드를 삭제하면 먼저 순정 언어로 전환됩니다. **진행 중인 출력 보호**를 켜면 출력 중이나 일시 중지 중에 언어를 바꾸거나 삭제할 수 없습니다.

U1 Studio를 열 수 없으면 [설치 안내서](install.md)의 USB `extended-recover.txt` 또는 `full-recover.txt` 절차를 사용하세요. 복구하면 순정 언어로 돌아갑니다. 업로드한 파일은 디스크에 남으므로 나중에 다시 선택할 수 있습니다.

## 제한 사항 {#limits}

- 선택한 언어는 영어만 대체합니다. 다른 순정 언어는
  그대로이므로 번역을 보려면 터치스크린에서 영어를 선택하세요.
- 번역은 순정 Snapmaker UI에만 적용됩니다.
  [HelixScreen](helixscreen.md), 웹 화면, 다른 앱에는 적용되지 않습니다. HelixScreen을 GUI로 선택한 동안은 아무것도 바뀌지 않습니다.
- [푸시 알림](notifications.md)도 같은 영어 파일에서 오류 메시지를 가져오므로
  선택한 언어로 전송됩니다.
- 업로드한 언어 대부분은 순정 Roboto 글꼴을 사용합니다. `ar-SA` 및 `ro-RO` 태그에는
  함께 제공되는 아랍어 및 루마니아어 글꼴을 사용합니다. 지원하지 않는 다른 문자는 제대로 표시되지 않을 수 있습니다.

## 언어 추가 {#adding-a-language}

풀 리퀘스트로 번역에 기여할 수 있습니다. 기능의 작동 방식과 언어를 추가하거나 갱신하는 방법은 [오버레이 README](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md)에 나와 있습니다.

## 기여자 {#credits}

기능 구현과 폴란드어 번역은 xtronets의 작업입니다([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). 이탈리아어와 포르투갈어 번역은 u1lab의 작업입니다([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). 업로드 기능과 추가 글꼴은 업스트림 [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032)를 바탕으로 합니다.
