---
title: "SSH アクセス"
---

# SSH アクセス {#ssh-access}

v1.2.0 以降では、プリンターの GUI が SSH アクセスに標準対応しています。

`Settings` > `Maintenance` > `Root Access` > Agree（下へスクロールして同意）> `Open` の順に進みます。

プリンターの Web インターフェースから SSH を切り替えることもできます。

1. ブラウザーで `http://<printer-ip>/firmware-config/` を開きます。
2. SSH アクセスのセクションまでスクロールし、次のいずれかを選びます。
   - `Enabled` — パスワードと公開鍵でログインできます
   - `Enabled (Public key only)` — 公開鍵でのみログインできます。パスワードログインは無効です
   - `Disabled`

## USB から SSH を有効にする {#enabling-ssh-via-usb}

初期設定を完了できない場合や、タッチスクリーンまたは Web インターフェースにアクセスできない場合は、FAT32 の USB メモリーで起動時に SSH を有効にできます。たとえば `extended-recover.txt` または `full-recover.txt` を使うと、どちらも `[remote_access]` `ssh` が `false` に戻ります。

1. FAT32 の USB メモリーに `enable-ssh.txt` という名前の空ファイルを作成します
   （Windows で拡張子が非表示の場合は `enable-ssh.txt.txt` も認識します）。
2. USB メモリーをプリンターに挿し、再起動します。
3. 起動中に、`S49extended-config` が次のファイルの `[remote_access]` `ssh` を `true` に設定します。
   `extended2.cfg` を処理し、読み戻した `[remote_access]` `ssh` が `true` の場合に限りトリガーファイルを削除します。USB メモリー上の `enable-ssh-log.txt` に、UTC のタイムスタンプ、SSH の有効化結果、`eth0` と `wlan0` の IPv4 アドレスを診断ログとして書き込み、USB メモリーへの書き込みを同期します。`extended2.cfg` を解析できない場合や、`ssh` の読み戻し結果が `true` でない場合、`enable-ssh.txt` は USB メモリーに残ります。`enable-ssh-log.txt` はエラーと対処法 `extended-recover.txt` を記録します。
4. プリンターはバックグラウンドで Dropbear の応答と IPv4 アドレスの割り当てを最大 90 秒間待ちます。ログの `dropbear` はサービスが応答したかどうかを、`ssh_enable` は設定が適用されたかどうかを示します。USB メモリーを取り外す前に、必ず 2 分間待ってください。
5. USB メモリーを取り外し、必要に応じて `enable-ssh-log.txt` を確認して
   結果やプリンターの IP アドレスを調べます。

`enable-ssh.txt` は常に `ssh` を `true` に設定します。`ssh` が `pubkey_only` だった場合でもトリガーが上書きするため、Web インターフェースで `Enabled (Public key only)` に設定し直すまで、再びパスワードでログインできます。

同じ USB メモリーに `enable-ssh.txt` と `extended-recover.txt` を置くと、SSH アクセスを失わずに設定をリセットできます。詳しくは [USB から SSH を再度有効にする](firmware_config.md#re-enabling-ssh-via-usb) を参照してください。

## ログイン情報 {#credentials}

- ユーザー：`root` ／ パスワード：`snapmaker`
- ユーザー：`lava` ／ パスワード：`snapmaker`

`Enabled (Public key only)` ではこれらのパスワードは使えません。鍵でログインしてください。

## 公開鍵ログインの設定 {#setting-up-public-key-login}

公開鍵をアップロードするにはパスワードログインが必要です。`Enabled (Public key only)` に切り替える前に次の手順を実行してください。

1. Web インターフェースで SSH を `Enabled` に設定します。
2. 必要なユーザーごとに、上記のパスワードを使って公開鍵をプリンターにコピーします。

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` は、プリンター上の `~/.ssh/authorized_keys` に鍵を追記します。このファイルは永続ストレージ上のファイルへのリンクです（[許可済み公開鍵](#authorized-keys) を参照）。
3. 鍵でログインして動作を確認します。

   ```bash
   ssh root@<printer-ip>
   ```

4. Web インターフェースで SSH を `Enabled (Public key only)` に設定します。

鍵をアップロードする前に `Enabled (Public key only)` に切り替えると、SSH でログインできなくなります。Web インターフェースで SSH を `Enabled` に戻し、鍵をアップロードしてください。

## 接続 {#connecting}

```bash
ssh root@<printer-ip>
```

`<printer-ip>` をプリンターの IP アドレスに置き換えます。

## 許可済み公開鍵 {#authorized-keys}

公開鍵はユーザーごとに別のディレクトリに保存されます。

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

`/oem/dropbear/` を開けるのは `root` だけです。純正ファームウェアは起動のたびに `/oem/printer_data/` 内のすべてを `lava` の所有にするため、`root` の鍵はその外に置きます。

SSH の初回起動時に、ユーザーごとの `~/.ssh/authorized_keys` が上記の対応ファイルへのシンボリックリンクとして作成されます。そこに追加した鍵は再起動後も保持されます。`~/.ssh/authorized_keys` が通常ファイルとして既に存在する場合は、そのまま保持し、`/oem` には移動しません。

以前のバージョンは `root` の鍵を `/oem/printer_data/dropbear/` 内の `authorized_keys_root` に保存していました。更新後に SSH が初めて起動すると、このファイルは `/oem/dropbear/` に移され、古いパスを指すシンボリックリンク `/root/.ssh/authorized_keys` は新しいパスを指すものに置き換えられます。移動は一度だけです。古いファイルには `lava` が書き込めたため、`/oem/dropbear/authorized_keys_root` に見覚えのある鍵だけが並んでいることを確認してください。

SSH のセットアップは、シンボリックリンクになっている鍵ファイルやディレクトリをスキップし、そのパスをログに記録します。

## ホスト鍵 {#host-key}

ed25519 ホスト鍵は `/oem/dropbear/dropbear_ed25519_host_key` に保存され、`root` だけが読めます。ファイルがなければ `dropbearkey` で生成します。以前 `/oem/printer_data/dropbear/` にあった `dropbear_ed25519_host_key` は、更新後に SSH が初めて起動するときに一度だけこの場所へ移されます。それがない場合は、代わりに `/etc/dropbear/dropbear_ed25519_host_key` の鍵が移されます。どちらの場合もプリンターは同じホスト鍵を使い続けるため、SSH クライアントは鍵が変更されたという警告を表示しません。

以前のビルドから更新した場合、移行されたホスト鍵はそれまで `/oem/printer_data/dropbear/` に保存されていて、`lava` が読める状態でした。新しい鍵を生成するには、`/oem/dropbear/dropbear_ed25519_host_key` と、存在する場合は `/etc/dropbear/dropbear_ed25519_host_key` を削除してから SSH を再起動してください。その後、SSH クライアントは鍵が変更されたという警告を表示します。

## パスワードの変更 {#changing-passwords}

パスワードの変更を再起動後も保持するには、データの永続化を有効にします。[データの永続化](data_persistence.md) を参照してください。

## セキュリティ上の注意 {#security-considerations}

- SSH を有効にすると、プリンターのシステム全体にアクセスできます
- 信頼できるネットワークでのみ SSH を有効にしてください
- SSH を使わないときは無効にすることを検討してください
- 初回ログイン後に既定のログイン情報を変更するか、公開鍵認証を使用してください
