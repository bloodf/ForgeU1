---
title: "分割型モジュール式ファームウェア更新"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 分割型モジュール式ファームウェア更新 {#split-modular-firmware-updates}

ForgeU1 は更新を 3 つのレイヤーに分けています。ベースの `.bin` を書き込んだあと、拡張機能と同梱アプリを [ForgeU1 のリリース](https://github.com/bloodf/ForgeU1/releases) から個別に更新できます。

## レイヤー {#layers}

| レイヤー | リリース成果物 | 一般的なサイズ | 更新される場合 |
|---|---|---|---|
| ベース `.bin` | `U1_<profile>_<version>_upgrade.bin` | 約 260 MB | Snapmaker 純正 OS のバージョン変更、カーネルやモジュールの更新、MCU の書き込み、初期起動や復旧用スクリプトの変更 |
| 拡張レイヤー | `U1_layer_<profile>_<version>.tar.gz` | 約 8～15 MB | Firmware Config の UI やバックエンド、SpoolLink、フィラメントマネージャー、OpenRFID 設定、Fluidd／Mainsail、nginx スニペット、フック、パッチ適用済みの Klipper／Moonraker の Python ファイル |
| 単体アプリ | `U1_apps_manifest_<version>.json` ＋ `extended-pkg` | 各 2～25 MB | `helixscreen`、`octoeverywhere`、`tailscale`、`multiace`、`syncthing` (`v2.2.0`) |

マニフェストで更新できるのは、インストール済みのベースイメージに定義されたアプリだけです。[Syncthing](syncthing.md) には ForgeU1 Base `v1.1.0` 以降、MultiACE には `extended-multiace` プロファイルが必要です。

起動の中核、SSH（`S50dropbear`）、`S49extended-config`、`S49modular-layer`、`extended-module`、`fake-service`、`limits-helper.sh`、復旧スクリプトは常に読み取り専用の SquashFS ベースイメージに残り、モジュール式レイヤーでは上書きできません。

## 動作の仕組み {#how-it-works}

1. Firmware Config の **概要** または **更新とバックアップ** で **モジュールの更新を確認** をクリックします。`[components] fork_upgrade` を使い、初期値は `auto` です。
   - リリースに `U1_apps_manifest_<version>.json` が含まれる場合、`extended-module` はリポジトリの URL プレフィックス、バイト単位のサイズ、SHA256 ダイジェストを検証します。各エントリの HTTPS ホスト名をベースのパッケージ定義と照合し、データのみの上書き設定を `/oem/modules/extended-pkg/<name>.override` に保存します。
   - リリースに `/etc/BUILD_PROFILE` と一致する新しいバージョンの `U1_layer_<profile>_<version>.tar.gz` が含まれる場合、`extended-module` は `/run/modular-upgrade/pending-layer.json` を書き込みます。
2. **モジュール式拡張レイヤーをインストール** をクリックします。ダウンロードしてサイズと SHA256 を検証したあと、`/oem/modules/extended/layer-<version>` に安全に展開し、`manifest.json`（`profile` と `base_version`）を検証します。`active`／`previous` のシンボリックリンクをアトミックに更新し、再起動します。
3. 起動時、`S49modular-layer` は `S49extended-config` のあと、`S49nginx_conf`、`S50dropbear`、`S60klipper`、`S61moonraker`、`S90lmd` の前に `extended-module boot-activate` を実行します。
   - 読み取り専用のバインドマウントで `bind_dirs` と `bind_files` を置き換えます。ただし `etc/nginx/fluidd.d` は最初に tmpfs を使った書き込み可能な `overlayfs` を試します。これにより `bespok3d-pkg` が `web-location` のシンボリックリンクを配置できます。`overlayfs` を利用できない場合は、読み取り専用のバインドマウントに切り替えます。
   - `overlay_dirs`（`klippy`、`moonraker`、`origin_printer_data/config`）は、まず tmpfs を使った書き込み可能な `overlayfs`、次に読み取り専用の `overlayfs` を試します。`overlayfs` を利用できない場合は、ファイル単位の読み取り専用バインドマウントに切り替えます。
4. `S99modular-confirm` はバックグラウンドで 3 秒ごとに 30 回（合計約 90 秒）確認します。Moonraker が `http://127.0.0.1:7125/server/info` で HTTP `200` または `401` を返し、Firmware Config が `http://127.0.0.1:9091/api/enabled` で HTTP `200` を返し（`[web] firmware_config` が `true` で `/oem/printer_data/.fluidd` が存在する場合）、Klipper（`klippy.py`）が動作していれば、`extended-module confirm-boot` を実行します。Klipper の `ready` は必須ではなく、`S50nginx` や `S90lmd` も確認しません。これらの確認を通過していても別のサービスが失敗する場合は、**モジュール式拡張レイヤーをロールバック** または `extended-module rollback` を手動で実行してください。

## 安全機構と復旧 {#safety-and-recovery}

- **ベースバージョンの固定**：レイヤーを使うには `/etc/BASE_VERSION` の完全一致が必要です。ベースバージョンが異なる新しい完全版の `.bin` を書き込むと、`boot-activate` は古いレイヤーを無効にしてベースから正常に起動します。
- **起動ループの防止**：2 回連続で起動が `confirm-boot` に達しない場合、`S49modular-layer` は `active` を自動で `previous` に戻します。`previous` がない場合はレイヤーを無効にしてベースから起動します。
- **手動ロールバック**：Firmware Config で **モジュール式拡張レイヤーをロールバック** をクリックするか、SSH で `extended-module rollback` を実行します。
- **USB での復旧**：`extended-recover.txt` は `active`、`.boot-pending`、`/oem/modules/extended-pkg/*.override` を消去します。`full-recover.txt` は `/oem/modules` を完全に削除します。
- **上書き設定の安全性**：`extended-pkg` は `.override` ファイルに対して `source` を実行しません。解析するのは `PKG_VERSION`、`PKG_URL`（`https://`）、`PKG_SHA256`（16 進数 64 桁）、`PKG_STRIP_COMPONENTS`（`0` または `1`）のみです。

## モジュール式更新の成果物をローカルでビルドする {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## モジュール式更新を無効にする {#disabling-modular-updates}

**連携 → モジュール式更新（レイヤーとアプリ）** を **無効** にします（`extended2.cfg` 内の `[components] modular_updates: false`）。
