---
title: "ファームウェア更新チャンネル"
---

# ファームウェア更新チャンネル {#firmware-upgrade-channels}

ForgeU1 は Firmware Config を通じて [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) の GitHub Releases から直接更新し、上流の Snapmaker と `paxx12` の OTA 更新チェックをブロックします。

## ForgeU1 の GitHub Releases からの更新 {#forgeu1-github-releases-updates}

`bloodf/ForgeU1` の全ビルド（ローカル、プルリクエスト、継続更新、リリース）は、`https://github.com/bloodf/ForgeU1` を `/etc/FIRMWARE_SOURCE_URL` に埋め込み、`/etc/FIRMWARE_UPGRADE_URL` を除外します。上流の `paxx12` のミラー URL はビルド時（`01_store_version.sh`）と起動時（`10-firmware-imposter.sh`）に拒否します。従来の `bloodf/SnapmakerU1-Extended-Firmware` を取得元 URL として書き込んだプリンターでも、`bloodf/ForgeU1` から検証済みリリースアセットをダウンロードできます。

Firmware Config の **連携 → ファームウェア更新チャンネル** で設定します。値は `extended/extended2.cfg` に保存されます。

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto**（初期値）— `/etc/FULLVERSION` に `-develop-` が含まれる場合は `rolling`、リリースビルドでは `stable` を確認します。
- **stable** — `https://api.github.com/repos/<owner>/<repo>/releases/latest` に問い合わせ、プレリリースを除く最新ビルドを取得します。
- **testing** — `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` に問い合わせ、下書きと `rolling` を除く最新のリリースを選びます。
- **rolling** — `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` に問い合わせ、継続更新の `develop` ビルドを取得します。
- **none** — ForgeU1 の更新チェックを無効にし、**ファームウェアの更新を確認** を非表示にします。

更新ツールは Firmware Config（`fork-firmware-upgrade.py`）から、インストールされていれば `/usr/local/bin/curl` を `--proto =https --proto-redir =https` とともに使って実行します。Snapmaker Cloud は不要で、チャンネルの変更時に再起動する必要もありません。

1. **ファームウェアの更新を確認** は `/etc/FIRMWARE_SOURCE_URL`、`/etc/BUILD_PROFILE`（`extended`、`extended-afc`、`extended-multiace` のいずれか）、`/etc/FULLVERSION` を読み、現在のプロファイルに合う `U1_<profile>_*_upgrade.bin` アセットを探します。ダウンロード URL が許可された `bloodf/ForgeU1` プレフィックス（または機器で設定した GitHub リポジトリのプレフィックス）と一致することを検証し、リリースノートの `## Checksums` テーブルからバイト単位のサイズと SHA256 ダイジェストを読み取ります。リリースバージョンを `/etc/FULLVERSION` と比較し、更新があればモード `0700` のディレクトリに `/run/fork-upgrade/pending.json` を書き込みます。
2. **ファームウェアの更新をインストール** は `/run/fork-upgrade/pending.json` がある場合に表示されます。`pending.json` が `/etc/BUILD_PROFILE` と一致し、`github.com` の許可済みリポジトリの `releases/download/` プレフィックスに沿っていることを検証します。該当する `.bin` アセットを HTTPS でのみダウンロードし、正確なバイト数と SHA256 ダイジェストを確認済みリリースのメタデータと照合します。一致しない項目があれば一時ファイルを削除して中止します。検証後に `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin` を実行します。

Firmware Config とタッチスクリーンの更新 API は、リリースの変更点の前に `## Notice` の段落と箇条書きを表示します。ベースイメージやモジュール層をインストールする前に、これらの警告を確認してください。

従来の **ファームウェアの更新をインストール** があるビルドでは、プリンターは `curl` を実行する前に保存済みのダウンロード URL を確認します。`/etc/FIRMWARE_SOURCE_URL` で指定した GitHub リポジトリのリリースファイルのみを HTTPS 経由で受け付けます。設定ファイルがない場合は `bloodf/ForgeU1` を使用します。

`firmware-upgrade-install` と `fork-firmware-upgrade-install` はどちらも `block_while_printing: true` を設定するため、造形中は Firmware Config が更新の開始を拒否します。

実装は [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) を参照してください。

完全な `.bin` イメージを書き直さずに約 8～15 MB の小容量の更新を適用する方法は、[分割型モジュール式ファームウェア更新](modular_updates.md) を参照してください。

## MCU ファームウェア {#mcu-firmware}

純正ファームウェアは更新のたびにメイン MCU とすべてのプリントヘッド MCU に書き込みます。**連携 → 最新の MCU への書き込みを省略**（`extended/extended2.cfg` 内の `[components] skip_current_mcu_flash: true`）を有効にすると、`systemUpgrade.sh` は各 MCU の動作中のバージョンを先に読み取り、更新ファイルと同じバージョンの MCU を省略します。同じ純正ベースを使うビルド間の更新が速くなり、バージョンが異なるか読み取れない MCU には引き続き書き込みます。

初期設定（`skip_current_mcu_flash: false`）では、`systemUpgrade.sh` は純正ファームウェアと同様にすべての MCU に書き込みます。

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

更新は更新前のファームウェアが実行します。このオプションを有効にすると、次回のファームウェア更新から適用されます。

実装は [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) を参照してください。

## タッチスクリーン GUI の OTA エンドポイント {#touchscreen-gui-ota-endpoint}

純正ファームウェアは Snapmaker Cloud へのログイン中、新しいビルドがあるか `https://id.snapmaker.com/api/device/firmware/latest` に定期的に問い合わせます。

ForgeU1 は `[components] fork_upgrade` が `none` の場合を除き、`unisrv` の更新確認を `libfirmware-imposter.so`（`10-firmware-imposter.sh`）経由で `https://forgeu1.vercel.app/api/device/firmware/latest` にリダイレクトします。送信するのは個人情報を含まないビルドパラメーターのみです。`channel`、`version`、`fullversion`（ベース `/etc/FULLVERSION`）、`build_version`、`build_profile` が含まれます。`libfirmware-imposter.so` は書き換え後の `/latest` リクエストと、同じオリジンへの後続リクエスト（`/api/device/firmware/upgrade_desc` や `/api/device/firmware/current` など）の両方から `Authorization` ヘッダーを削除します。

ForgeU1 は `/etc/FIRMWARE_UPGRADE_URL` を除外し、Firmware Config で従来の `components.upgrade` を非表示にします。`paxx12`／`snapmakeru1-extended-firmware.pages.dev` のミラー URL はビルド時と起動時の両方で拒否します。
