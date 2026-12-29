---
title: "SSH 접속"
---

# SSH 접속 {#ssh-access}

v1.2.0부터 프린터 GUI에서 SSH 접속을 기본 지원합니다.

`Settings` > `Maintenance` > `Root Access` > 동의(아래로 스크롤하여 수락) > `Open`로 이동하세요.

프린터의 웹 인터페이스에서 SSH를 켜거나 끄세요.

1. 브라우저에서 `http://<printer-ip>/firmware-config/`을 여세요.
2. SSH 접속 섹션까지 아래로 스크롤해 다음 중 하나를 선택하세요.
   - `Enabled` - 비밀번호 및 공개 키 로그인
   - `Enabled (Public key only)` - 공개 키 로그인만 허용, 비밀번호 로그인 비활성화
   - `Disabled`

## USB로 SSH 활성화 {#enabling-ssh-via-usb}

초기 설정을 완료할 수 없거나 터치스크린 또는 웹 인터페이스에 접근할 수 없으면, FAT32 USB 드라이브로 부팅 시 SSH를 활성화할 수 있습니다. 예를 들어 `extended-recover.txt` 또는 `full-recover.txt`를 사용한 경우이며, 둘 다 `[remote_access]` `ssh`를 `false`으로 초기화합니다.

1. FAT32 USB 드라이브에 `enable-ssh.txt`이라는 빈 파일을 만드세요
   (Windows에서 파일 확장명이 숨겨져 있으면 `enable-ssh.txt.txt`도 인식됩니다.)
2. USB 드라이브를 프린터에 꽂고 다시 시작하세요.
3. 부팅 중에 `S49extended-config`은 `[remote_access]` `ssh` 값을 `true`으로 설정합니다. 해당 설정은
   `extended2.cfg`은 `[remote_access]` `ssh`을 다시 읽었을 때 `true`이면 트리거 파일을 삭제합니다. USB 드라이브의 `enable-ssh-log.txt`에 진단 로그(UTC 타임스탬프, SSH 활성화 결과, `eth0` 및 `wlan0`의 IPv4 주소)를 기록하고 드라이브를 동기화합니다. `extended2.cfg`을 해석할 수 없거나 `ssh`를 다시 읽었을 때 `true`이 아니면 `enable-ssh.txt`은 USB 드라이브에 남고 `enable-ssh-log.txt`에 오류와 `extended-recover.txt`을 사용하라는 안내를 기록합니다.
4. 프린터는 백그라운드에서 Dropbear의 응답과 IPv4 주소 할당을 최대 90초 동안 기다립니다. 로그에서 `dropbear`는 서비스 응답 여부를, `ssh_enable`은 설정 적용 여부를 나타냅니다. USB 드라이브를 제거하기 전에 2분이 지날 때까지 기다리세요.
5. USB 드라이브를 제거하고 필요한 경우 `enable-ssh-log.txt`에서
   실행 결과나 프린터 IP 주소를 확인하세요.

`enable-ssh.txt`은 항상 `ssh`를 `true`으로 설정합니다. `ssh`가 `pubkey_only`였다면 트리거에서 덮어쓰므로 웹 인터페이스에서 `Enabled (Public key only)`을 다시 설정할 때까지 비밀번호 로그인을 사용할 수 있습니다.

같은 USB 드라이브에 `extended-recover.txt`와 함께 `enable-ssh.txt`을 넣으면 SSH 접속을 유지하면서 설정을 초기화할 수 있습니다. 자세한 내용은 [USB로 SSH 다시 활성화](firmware_config.md#re-enabling-ssh-via-usb)를 참조하세요.

## 로그인 정보 {#credentials}

- 사용자: `root` / 비밀번호: `snapmaker`
- 사용자: `lava` / 비밀번호: `snapmaker`

`Enabled (Public key only)`에서는 이 비밀번호가 허용되지 않습니다. 키로 로그인하세요.

## 공개 키 로그인 설정 {#setting-up-public-key-login}

공개 키를 업로드하려면 비밀번호로 로그인해야 합니다. `Enabled (Public key only)`로 전환하기 전에 다음 단계를 따르세요.

1. 웹 인터페이스에서 SSH를 `Enabled`로 설정하세요.
2. 위의 비밀번호를 사용해 필요한 사용자마다 공개 키를 프린터에 복사하세요.

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id`은 프린터의 `~/.ssh/authorized_keys`에 키를 추가합니다. 이 파일은 영구 저장소의 파일에 연결되어 있습니다([인증된 키](#authorized-keys) 참조).
3. 키로 로그인하여 작동하는지 확인하세요.

   ```bash
   ssh root@<printer-ip>
   ```

4. 웹 인터페이스에서 SSH를 `Enabled (Public key only)`로 설정하세요.

키를 업로드하기 전에 `Enabled (Public key only)`로 전환하면 SSH로 로그인할 수 없습니다. 웹 인터페이스에서 SSH를 `Enabled`로 되돌리고 키를 업로드하세요.

## 접속 {#connecting}

```bash
ssh root@<printer-ip>
```

`<printer-ip>`을 프린터의 IP 주소로 바꾸세요.

## 인증된 키 {#authorized-keys}

공개 키는 사용자마다 별도의 디렉터리에 저장됩니다.

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

`/oem/dropbear/`는 `root`만 열 수 있습니다. 순정 펌웨어는 부팅할 때마다 `/oem/printer_data/`의 모든 항목을 `lava` 소유로 바꾸므로 `root` 키는 그 밖에 보관합니다.

SSH가 처음 시작될 때 각 사용자의 `~/.ssh/authorized_keys`은 위에 나열된 해당 파일을 가리키는 심볼릭 링크로 만들어집니다. 여기에 추가한 키는 재부팅해도 유지됩니다. `~/.ssh/authorized_keys`가 이미 일반 파일로 존재하면 그대로 두며 `/oem`으로 옮기지 않습니다.

이전 버전은 `root` 키를 `/oem/printer_data/dropbear/`의 `authorized_keys_root`에 저장했습니다. 업데이트 후 SSH가 처음 시작될 때 이 파일은 `/oem/dropbear/`로 이동하며, 이전 경로를 가리키는 `/root/.ssh/authorized_keys` 심볼릭 링크는 새 경로를 가리키는 링크로 교체됩니다. 이동은 한 번만 이루어집니다. 이전 파일에는 `lava`가 쓸 수 있었으므로 `/oem/dropbear/authorized_keys_root`에 알고 있는 키만 있는지 확인하세요.

SSH 설정은 심볼릭 링크인 키 파일이나 디렉터리를 건너뛰고 해당 경로를 로그에 남깁니다.

## 호스트 키 {#host-key}

ed25519 호스트 키는 `/oem/dropbear/dropbear_ed25519_host_key`에 저장되며 `root`만 읽을 수 있습니다. 없으면 `dropbearkey`로 생성합니다. 이전에 `/oem/printer_data/dropbear/`에 있던 `dropbear_ed25519_host_key`는 업데이트 후 SSH가 처음 시작될 때 한 번만 새 위치로 이동합니다. 해당 키가 없으면 대신 `/etc/dropbear/dropbear_ed25519_host_key`의 키가 이동합니다. 두 경우 모두 프린터가 같은 호스트 키를 유지하며 SSH 클라이언트에 키 변경 경고가 표시되지 않습니다.

이전 빌드에서 업그레이드한 경우, 이전된 호스트 키는 원래 `/oem/printer_data/dropbear/`에 저장되어 있어 `lava`가 읽을 수 있었습니다. 새 키를 생성하려면 `/oem/dropbear/dropbear_ed25519_host_key`와 `/etc/dropbear/dropbear_ed25519_host_key`(있는 경우)를 삭제한 다음 SSH를 다시 시작하세요. 그러면 SSH 클라이언트에 키 변경 경고가 표시됩니다.

## 비밀번호 변경 {#changing-passwords}

재부팅 후에도 비밀번호 변경을 유지하려면 데이터 영구 저장을 활성화하세요. [데이터 영구 저장](data_persistence.md)을 참조하세요.

## 보안 고려 사항 {#security-considerations}

- SSH를 통해 프린터 시스템 전체에 접근할 수 있습니다
- 신뢰할 수 있는 네트워크에서만 SSH를 활성화하세요
- 사용하지 않을 때는 SSH를 비활성화하는 것을 고려하세요
- 처음 로그인한 뒤 기본 로그인 정보를 바꾸거나 공개 키 인증을 사용하세요
