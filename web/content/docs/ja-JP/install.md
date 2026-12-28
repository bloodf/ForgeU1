---
title: "インストールガイド"
---

# インストールガイド {#installation-guide}

USB メモリーから Snapmaker U1 に ForgeU1 をインストールします。

> **警告**：カスタムファームウェアをインストールしただけで製品保証が無効になることはありません。ただし、カスタムファームウェアのインストールや使用に起因する損傷は保証の対象外です。自己責任で使用してください。詳しくは [Snapmaker の利用規約](https://www.snapmaker.com/terms-of-use) を参照してください。
>
> カスタムファームウェアは、必要な技術知識を持つユーザーを対象としています。使用による影響を理解したうえで作業を進めてください。

## 用意するもの {#prerequisites}

- FAT32 でフォーマットした USB メモリー
- [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) からダウンロードしたファームウェアの `.bin` ファイル

## インストール手順 {#installation-steps}

1. **ファームウェアをダウンロードする**
   - [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) から、使用するプロファイルに合った最新の `.bin` ファイルを取得します。
     - 標準構成には `U1_extended_<version>_upgrade.bin`
     - CAN 接続のフル AFC ハードウェアには `U1_extended-afc_<version>_upgrade.bin`（実験的）
     - multiACE 経由の Anycubic ACE には `U1_extended-multiace_<version>_upgrade.bin`（実験的）

2. **USB メモリーを準備する**
   - USB メモリーを FAT32 でフォーマットします
   - ダウンロードした `.bin` ファイルを USB メモリーのルートディレクトリにコピーします

3. **プリンターにインストールする**
   - USB メモリーをプリンターに挿します
   - プリンターのタッチスクリーンで `Settings` > `About` > `Firmware Version` > `Local Update` の順に開きます
   - USB メモリー上の `.bin` ファイルを選びます
   - インストールを確認します
   - 更新が完了するまで待ちます。プリンターは再起動します

## インストール後 {#post-installation}

インストールが完了するとプリンターは自動で再起動します。

**次の手順**
- [SSH アクセス](ssh_access.md) — SSH でプリンターにアクセスします
- [ファームウェア設定](firmware_config.md) — U1 Studio または `extended2.cfg` で ForgeU1 を設定します
- [分割型モジュール式更新](modular_updates.md) — ベースの `.bin` を初回に書き込んだあと、小容量のレイヤー更新を適用します
- [カメラ対応](camera_support.md) — WebRTC でのカメラ配信を設定します
- [リモート画面](remote_screen.md) — 画面へのリモートアクセスや表示専用モードを有効にします
- [NFC タグと Spoolman の設定ガイド](nfc_spoolman_setup.md) — スプールにタグを付け、Spoolman で追跡します
- [連携プラグインとツール](plugins.md) — `u1control`、`spooler`、その他の連携ツールを設定します

## インストール済み環境の更新 {#updating-existing-installations}

ForgeU1 ビルドは `https://github.com/bloodf/ForgeU1` を `/etc/FIRMWARE_SOURCE_URL` に埋め込み、上流の Snapmaker と `paxx12` の OTA 更新チェックをブロックします。従来の `bloodf/SnapmakerU1-Extended-Firmware` URL を使うファームウェアを書き込んだプリンターでも、`bloodf/ForgeU1` のリリースアセットをダウンロードできます。Firmware Config から更新するには、次の手順を実行します。

1. `http://<printer-ip>/firmware-config/` を開き、**概要** または **更新とバックアップ** に移動します。
2. 同じベース OS 上で約 8～15 MB のレイヤーを更新するには **モジュールの更新を確認** をクリックします。完全な `.bin` イメージを確認するには **ファームウェアの更新を確認** をクリックします。初期設定では `auto` が使われます。リリースビルドでは `stable`、継続更新ビルドでは `rolling` です。
3. 使用中のビルドプロファイルに対応する更新が表示されたら、**モジュール式拡張レイヤーをインストール** または **ファームウェアの更新をインストール** をクリックします。更新ツールは書き込み前に、リポジトリのプレフィックス、ファイルサイズ、SHA256 を検証します。

[ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) の対応する `.bin` を使い、引き続き USB からローカル更新することもできます。

## 純正ファームウェアに戻す {#reverting-to-stock-firmware}

Snapmaker の純正ファームウェアに戻すには、次の手順を実行します。

1. [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes) から公式の `.bin` ファイルをダウンロードします
2. 前述のインストール手順をそのまま実行します

## ファームウェア書き込みによる復旧 {#flash-recovery}

上記の復旧方法がすべて失敗し、不具合でプリンターが使用できなくなった場合（[issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028) にあるようにプリンターのセットアップ画面から進めない場合など）は、[U1 Flash Recovery](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery) の手順に従い、プリンターのメイン基板に直接ファームウェアを書き込めます。Snapmaker のサポートへの相談を含め、他の解決策をすべて試してから実施してください。

**注意**：直接書き込みによる復旧では、メイン基板への物理的な損傷や作業中の取り扱いミスにより、プリンターを破損するリスクが高くなります。`.bin` をメイン基板に直接書き込むことは、Snapmaker が文書化した手順やトラブルシューティングガイドの範囲外です。自己責任で作業してください。

## トラブルシューティング {#troubleshooting}

- **更新に失敗する**：USB メモリーが FAT32 でフォーマットされているか確認してください
- **ファイルが見つからない**：`.bin` ファイルが USB メモリーのルートディレクトリにあることを確認してください
- **プリンターが起動しない**：純正ファームウェアに戻してみてください
- **Klipper が起動しない**：`http://IP/firmware-config` で Firmware Config を開き、**操作** → **復旧** → **拡張設定を初期値に戻す** を選びます。拡張設定をリセットしてプリンターを再起動します。
- **Web UI に入れない、またはセットアップから進めない**：FAT32 の USB メモリーに空のトリガーファイルを置き、プリンターを再起動します。[ファームウェア設定](firmware_config.md) の [復旧とリセット](firmware_config.md#recovery--reset) を参照してください。
  - `extended-recover.txt` — 拡張設定を初期値に戻します
  - `extended-recover.txt` だけで復旧できない場合は `full-recover.txt` を使います。`/oem/.printer_data` と `/oem/.debug` も消去して再起動します
  - `enable-ssh.txt` — 起動時に `[remote_access]` `ssh` を再度有効にします（`extended-recover.txt` または `full-recover.txt` と併用できます）
- **Web インターフェースや Wi-Fi 接続の問題**：タッチスクリーンの純正 Wi-Fi 設定で **Enable Maximum Compatibility** を有効にして再接続してください
- さらにサポートが必要な場合は [ForgeU1 の GitHub リポジトリ](https://github.com/bloodf/ForgeU1/issues) で Issue を作成してください
