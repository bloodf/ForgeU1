<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS は既定で無効です。**ファームウェア設定 → 設定 → リモートアクセス → HTTPS 証明書**で有効にします。HTTPS は Fluidd、Mainsail、ファームウェア設定と、それらの nginx プロキシ（カメラ、Syncthing、AI アシスタントなど）に適用されます。既存のウェブ認証設定も引き続き適用されます。

HTTPS を有効にしたら、`https://` とサーバー証明書に含まれる名前を使い、ポート 443 でプリンターを開きます。ポート 80 への外部リクエストは、ACME チャレンジを除き HTTPS にリダイレクトされます。プリンター内部のサービスは、引き続きループバックで HTTP を使えます。

HTTPS 設定を変更すると nginx が再起動し、変更を送信したページの接続が切れることがあります。その場合は新しい URL でプリンターを開き直してください。**無効**を選ぶと HTTP に戻り、クライアント証明書の必須化も解除されます。造形中は設定の変更や証明書の更新を実行できません。ACME の自動更新では、nginx を再起動せずに証明書を再読み込みします。

この保護は nginx 経由の通信にのみ適用されます。ポート 7125 の Moonraker やカメラの RTSP 配信など、サービスに直接接続する場合は既存のプロトコルとアクセス規則が適用されます。すべての Moonraker クライアントが nginx 経由で接続できる場合は、Moonraker を**プリンターのみ**に設定してください。スライサーなどのクライアントでは HTTPS の URL を使用し、その証明書を信頼するよう設定してください。

## 証明書ファイル {#certificate-files}

許可された root の SSH セッションでディレクトリを作成し、選択するモードに必要なファイルを配置します。元の鍵と認証情報のファイルは、共有ストレージや同期対象に置かないでください。

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

`/oem/forgeu1-https` 内の入力ファイルはすべて、root が所有するパーミッション `0600` の通常ファイルである必要があります。そのディレクトリで直接 JSON ファイルを作るときは、先に `umask 077` を設定してください。このディレクトリには有効な証明書と ACME アカウント鍵も保存されます。他人が読み取れる共有ストレージやバックアップには含めないでください。

### 自己署名 {#self-signed}

**自己署名**を選ぶと、有効期間が 1 年の証明書が作られます。証明書はプリンターのホスト名、`.local` 名、ループバックに対応します。ほかの DNS 名や固定 IP アドレスを使う場合は、有効にする前に `settings.json` に追加します。

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

信頼できる SSH 接続経由で `/oem/forgeu1-https/active/fullchain.pem` から公開証明書をコピーします。対応している場合は、ブラウザーまたは端末の信頼ストアに取り込んでください。ブラウザーに表示された証明書と SHA-256 フィンガープリントを比較できます。

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

名前を追加した後や有効期限が切れる前に、**操作 → サービス → HTTPS 証明書を更新**で証明書を再生成します。各クライアントで新しい証明書を信頼するよう設定してください。

### 手動 {#manual}

`fullchain.pem` にはサーバー証明書と中間証明書をその順序で、`key.pem` には対応する暗号化されていない PEM 形式の秘密鍵を配置します。クライアントが使う名前や IP アドレスを証明書の Subject Alternative Name（SAN）拡張に含めます。ファームウェア設定が独自のホスト名を受け付けるよう、`settings.json` の `names` に列挙します。**手動設定の証明書** を選択します。ファイルを入れ替えた後は、**HTTPS 証明書を更新** で新しい証明書と鍵を読み込みます。

### ACME {#acme}

`settings.json` に `acme` オブジェクトを追加し、**ACME** を選択します。既定のディレクトリは Let's Encrypt です。プリンターには機能する DNS、正しい時刻、ACME ディレクトリへのアクセスが必要です。プライベート CA では独自の HTTPS ディレクトリ URL を指定できます。プライベートな信頼チェーンを使う場合は、CA バンドルを `/oem/forgeu1-https/acme-ca.pem` として配置し、各クライアントでサーバー証明書を発行した CA を信頼するよう設定してください。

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

HTTP-01 では、ドメインに対して DNS で公開したすべてのアドレスから、CA がプリンターのポート 80 に到達できる必要があります。HTTP で到達できない場合やワイルドカード証明書が必要な場合は、DNS-01 を使用してください。ワイルドカード証明書を使う場合は、ファームウェア設定がホストを受け付けるよう、プリンターの正確なホスト名を最上位の `names` リストに追加します。DNS-01 を使うには、`challenge` を `dns-01` に設定し、RFC 2136 の更新を受け付ける DNS サーバーを設定します。該当する `_acme-challenge` TXT レコードにのみ権限を持つ TSIG 鍵を使ってください。CA はこれらのレコードを照会できる必要があります。外部アカウントバインディング（EAB）を要求するプライベート CA を設定する場合は、両方の EAB フィールドを指定します。必要なフィールドは `acme-secrets.json` に保存します。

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

更新は 1 日 2 回実行されます。ACME のディレクトリ、名前、チャレンジの変更を自動更新より前に反映するには、**HTTPS 証明書を更新**を実行します。更新時には現在の認証情報ファイルが読み込まれます。証明書の発行に失敗した場合は、現在の証明書が使われ続けます。

## クライアント証明書 {#client-certificates}

mTLS は nginx の HTTPS にクライアント証明書の検証を追加します。自身で管理する CA からクライアント証明書とその秘密鍵を取得します。一般にはパスワードで保護した PKCS#12 ファイルで、ブラウザーやクライアントに取り込みます。nginx が信頼すべき公開 CA バンドルだけを `/oem/forgeu1-https/client-ca.pem` として配置します。

1. HTTPS を有効にし、ブラウザーがサーバー証明書を信頼していることを確認します。
2. **クライアント証明書 → 事前確認**を選択します。プリンターの管理に使うブラウザーで `https://<printer-name>/https-check` を開きます。検証専用のポート 4443 にリダイレクトされます。
3. 求められたらクライアント証明書を選びます。確認結果が `Client certificate verification: SUCCESS` の場合のみ続行してください。mTLS を必須にする前に、アクセスが必要なブラウザーやクライアントをすべて確認します。
4. **必須**を選び、通常の HTTPS URL を開き直します。ポート 4443 は閉じます。HTTPS クライアントには、事前確認済みの CA バンドルが信頼する証明書と、既存のウェブ認証で必要な認証情報が必要です。

クライアント CA を入れ替える場合は、まず管理セッションが使えることを確認します。**オフ**を選んで新しいバンドルを配置し、もう一度事前確認してから**必須**を選びます。

## 復旧 {#recovery}

HTTPS や mTLS でアクセスできなくなった場合は、USB ドライブのルートに `https-recover.txt` という空ファイルを作り、プリンターに挿します。nginx が停止している場合は、ドライブを挿したまま再起動します。復旧処理は HTTPS と mTLS を無効にして HTTP に戻します。適用後、プリンターが目印のファイルを削除します。調査や再設定に使えるよう、証明書の入力ファイルは残ります。

root で SSH 接続できる場合は、`/usr/local/sbin/forgeu1-https recover` を実行すると USB ドライブなしで HTTP に戻せます。
