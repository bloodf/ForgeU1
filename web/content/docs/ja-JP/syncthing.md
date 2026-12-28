---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing は、信頼できる機器間で G-code などのファイルを共有します。この試験的な機能は既定で無効で、ForgeU1 v1.1.0 Base ファームウェアが必要です。有効にすると、ForgeU1 がバージョンを固定した Linux arm64 向け安定版をダウンロードします。

## Syncthing を設定する {#set-up-syncthing}

1. [ファームウェア設定](firmware_config.md)でウェブ認証を有効にし、Fluidd または Mainsail にログインします。信頼できるネットワークを使用してください。
2. プリンターが待機中にファームウェア設定の**連携**を開き、**Syncthing** を有効にします。ダウンロードにはインターネット接続が必要です。
3. **Syncthing** リンクを開くか、同じプリンターのアドレスで `/syncthing/` を開きます。すぐに **Actions → Settings → GUI** で GUI のユーザー名とパスワードを設定します。Syncthing は独自の GUI 認証情報がない状態で起動します。ウェブ認証がオフの場合、パスワードを設定するまで Moonraker が信頼するクライアントは GUI にアクセスできます。
4. デバイス ID で各機器を追加し、共有専用のフォルダーを選びます。プリンターの設定、認証情報、造形中に必要なファイルは共有フォルダーの外に置いてください。信頼できる機器だけを登録してください。

GUI は `127.0.0.1:8384` で待ち受けます。Fluidd と Mainsail は `/syncthing/` を中継し、Moonraker のアクセス権を確認します。ウェブ認証がオンの場合、ブラウザーには設定済みの Syncthing GUI ログインに加え、有効な Moonraker ログインが必要です。ファームウェア設定でサービスを変更する際は、**処理中の造形を保護** の設定が適用されます。

## リソースの使用と復旧 {#resource-use-and-recovery}

プリンター上の Syncthing は `lava` として動作します。使用する CPU は 1 つに固定され、`nice 10` と `192 MiB` の cgroup メモリ上限が適用されます。アップグレードは ForgeU1 が管理します。大規模なスキャンや転送では CPU、ストレージ、ネットワーク帯域を引き続き使用します。

デバイス鍵、設定、データベース、ログなどの状態は `/oem/printer_data/syncthing/` に保存されます。Syncthing を無効にするとダウンロード済みのプログラムが削除され、状態と共有ファイルは残ります。有効になっていて起動時にプログラムが見つからない場合、ForgeU1 はバックグラウンドで復元を試みます。ダウンロードエラーは `/run/syncthing-download.log` を確認してください。

どちらの USB 復旧方法でも、Syncthing は既定の無効状態に戻ります。`extended-recover.txt` では Syncthing の状態と共有ファイルも保持されます。`full-recover.txt` を使う前に、データをバックアップしてください。

## リリースのセキュリティ {#release-security}

現在、ForgeU1 は `2.2.0` に固定しています。[Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) で追跡されているファイルシステムのサンドボックス修正は、このリリースに含まれていません。ForgeU1 は安定版を使用します。安定版に修正が入るまでは、同期先を専用フォルダーと信頼できる機器に限定してください。
