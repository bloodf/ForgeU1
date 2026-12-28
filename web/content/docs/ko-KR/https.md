<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS는 기본적으로 꺼져 있습니다. **펌웨어 설정 → 설정 → 원격 접속 → HTTPS 인증서**에서 켜세요. HTTPS는 Fluidd, Mainsail, 펌웨어 설정과 카메라, Syncthing, AI 도우미를 포함한 nginx 프록시에 적용됩니다. 기존 웹 인증 설정도 계속 적용됩니다.

HTTPS를 켜면 `https://`와 서버 인증서에서 다루는 이름을 사용해 443번 포트로 프린터에 접속하세요. 80번 포트로 들어오는 외부 요청은 ACME 챌린지 요청을 제외하고 HTTPS로 리디렉션됩니다. 프린터의 로컬 서비스는 루프백에서 계속 HTTP를 사용할 수 있습니다.

HTTPS 설정을 바꾸면 nginx가 다시 시작되므로 변경 사항을 제출한 페이지의 연결이 끊길 수 있습니다. 연결이 끊기면 새 URL로 프린터를 여세요. **비활성화**를 선택하면 HTTP로 돌아가고 클라이언트 인증서 요구 사항이 해제됩니다. 출력 중에는 설정 변경과 인증서 갱신 작업이 차단됩니다. ACME 자동 갱신에서는 nginx를 다시 시작하지 않고 인증서를 다시 불러옵니다.

이 보호는 nginx가 처리하는 트래픽에만 적용됩니다. 7125번 포트의 Moonraker와 RTSP 카메라 스트림처럼 서비스에 직접 연결하는 포트에는 기존 프로토콜 및 접속 규칙이 적용됩니다. 모든 Moonraker 클라이언트가 nginx를 통해 접속할 수 있으면 Moonraker를 **프린터에서만 접속**으로 설정하세요. 슬라이서와 다른 클라이언트에서도 HTTPS URL을 사용하고 해당 인증서를 신뢰하도록 설정하세요.

## 인증서 파일 {#certificate-files}

권한이 있는 root SSH 세션에서 디렉터리를 만들고 선택한 모드에 필요한 파일을 설치하세요. 원본 키와 자격 증명 파일을 공유 또는 동기화 저장소에 두지 마세요.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

`/oem/forgeu1-https`의 입력 파일은 모두 소유자가 root이고 권한이 `0600`인 일반 파일이어야 합니다. 이 디렉터리에 JSON 파일을 직접 만들려면 먼저 `umask 077`을 설정하세요. 디렉터리에는 활성 인증서와 ACME 계정 키도 들어 있습니다. 공유 저장소나 다른 사람이 읽을 수 있는 백업에 이 디렉터리를 넣지 마세요.

### 자체 서명 {#self-signed}

**자체 서명**을 선택하면 1년 동안 유효한 인증서를 만듭니다. 인증서에는 프린터 호스트 이름, `.local` 이름, 루프백이 포함됩니다. 다른 DNS 이름이나 고정 IP 주소도 사용한다면 켜기 전에 `settings.json`에 추가하세요.

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

신뢰할 수 있는 SSH 연결을 통해 `/oem/forgeu1-https/active/fullchain.pem`에서 공개 인증서를 복사하세요. 지원하는 경우 브라우저나 기기의 신뢰 저장소에 가져오세요. 다음 명령으로 SHA-256 지문을 확인한 뒤 브라우저가 표시한 인증서의 지문과 비교할 수 있습니다.

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

이름을 추가했거나 인증서가 만료되기 전에 다시 발급하려면 **작업 → 서비스 → HTTPS 인증서 갱신**을 실행하세요. 각 클라이언트에서 새 인증서를 신뢰하도록 설정하세요.

### 수동 {#manual}

최종 서버 인증서와 그 뒤에 중간 인증서를 담은 `fullchain.pem`, 그리고 대응하는 암호화되지 않은 PEM 키를 담은 `key.pem`를 설치하세요. 인증서의 주체 대체 이름 확장에 클라이언트가 사용하는 이름이나 IP 주소를 넣으세요. 펌웨어 설정에서 사용자 지정 호스트 이름을 허용하도록 `settings.json`의 `names`에 나열하세요. **수동 인증서**를 선택하세요. 파일을 교체한 뒤 **HTTPS 인증서 갱신**을 실행해 새 인증서와 키를 불러오세요.

### ACME {#acme}

`settings.json`에 `acme` 객체를 추가한 뒤 **ACME**를 선택하세요. 기본 디렉터리는 Let's Encrypt입니다. 프린터에서 DNS가 작동하고 시각이 정확하며 ACME 디렉터리에 접속할 수 있어야 합니다. 사설 CA는 자체 HTTPS 디렉터리 URL을 사용할 수 있습니다. 사설 신뢰 체인의 경우 CA 번들을 `/oem/forgeu1-https/acme-ca.pem`으로 설치하고 각 클라이언트에서 서버 인증서의 발급 CA를 신뢰하도록 설정하세요.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01을 사용하려면 CA가 도메인에 게시된 모든 DNS 주소를 통해 프린터의 80번 포트에 접속할 수 있어야 합니다. HTTP로 접속할 수 없거나 와일드카드 인증서가 필요하면 DNS-01을 사용하세요. 와일드카드 인증서를 사용할 때는 펌웨어 설정에서 해당 호스트를 허용하도록 최상위 `names` 목록에 프린터의 정확한 호스트 이름을 추가하세요. DNS-01의 경우 `challenge`를 `dns-01`으로 설정하고 RFC 2136 업데이트를 받는 DNS 서버를 구성하세요. 해당 `_acme-challenge` TXT 레코드에만 권한이 있는 TSIG 키를 사용하세요. CA가 이 레코드를 조회할 수 있어야 합니다. 외부 계정 연결(EAB)을 요구하는 사설 CA는 EAB 필드 두 개를 모두 입력하세요. 해당 필드는 `acme-secrets.json`에 저장하세요.

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

갱신 작업은 하루 두 번 실행됩니다. ACME 디렉터리, 이름 또는 챌린지 변경을 자동 갱신 전에 적용하려면 **HTTPS 인증서 갱신**을 실행하세요. 갱신은 현재 자격 증명 파일을 읽습니다. 발급에 실패하면 활성 인증서가 유지됩니다.

## 클라이언트 인증서 {#client-certificates}

mTLS는 nginx HTTPS에 클라이언트 인증서 검증을 추가합니다. 관리 권한이 있는 CA에서 클라이언트 인증서와 개인 키를 발급받으세요. 일반적으로 암호로 보호된 PKCS#12 파일을 사용해 브라우저나 클라이언트로 가져옵니다. nginx가 신뢰해야 하는 공개 CA 번들만 `/oem/forgeu1-https/client-ca.pem`으로 설치하세요.

1. HTTPS를 켜고 브라우저가 서버 인증서를 신뢰하는지 확인하세요.
2. **클라이언트 인증서 → 사전 확인**을 선택하세요. 프린터를 관리할 브라우저에서 `https://<printer-name>/https-check`을 여세요. 검증 확인만 제공하는 4443번 포트로 이동합니다.
3. 메시지가 표시되면 클라이언트 인증서를 선택하세요. 확인 결과가 `Client certificate verification: SUCCESS`인 경우에만 계속 진행하세요. mTLS를 필수로 설정하기 전에 접속이 필요한 브라우저나 클라이언트를 모두 검증하세요.
4. **필수**를 선택한 뒤 일반 HTTPS URL을 다시 여세요. 4443번 포트가 닫힙니다. HTTPS 클라이언트에는 사전 확인에서 검증된 CA 번들이 신뢰하는 인증서와 기존 웹 인증 규칙이 요구하는 자격 증명이 필요합니다.

클라이언트 CA를 교체하려면 먼저 관리 세션이 정상적으로 작동하는지 확인하세요. **끄기**를 선택하고 교체할 번들을 설치한 뒤 사전 확인을 다시 진행하고 **필수**를 선택하세요.

## 복구 {#recovery}

HTTPS나 mTLS 때문에 접속할 수 없으면 USB 드라이브의 최상위에 `https-recover.txt`이라는 빈 파일을 만들고 프린터에 꽂으세요. nginx가 중지된 경우 드라이브를 꽂은 채 재부팅하세요. 복구 시 HTTPS와 mTLS가 꺼지고 HTTP가 복원됩니다. 프린터는 복구 적용 후 표시 파일을 삭제합니다. 인증서 입력 파일은 문제 해결과 재설정을 위해 유지됩니다.

root SSH 접속이 가능하면 `/usr/local/sbin/forgeu1-https recover`을 실행해 USB 드라이브 없이 HTTP를 복원할 수 있습니다.
