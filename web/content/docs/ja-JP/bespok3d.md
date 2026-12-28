---
title: "Bespok3d プラグイン"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d プラグイン {#bespok3d-plugins}

ForgeU1 は、クリーンルーム方式で実装した GPL-3.0 のパッケージマネージャー `bespok3d-pkg` を同梱しています。Firmware Config で [Bespok3d](https://github.com/Bespok3d) のカタログを閲覧し、互換性のあるコミュニティ製 `.b3` プラグインをそのままインストールできます。

`.b3` の形式とインデックスは、Bespok3d の貢献者が `AGPL-3.0-or-later` の下で管理しています。ForgeU1 に Bespok3d のソースコードや `.b3` アーカイブは含まれていません。必要なときにプリンターが HTTPS でパッケージをダウンロードします。

## ForgeU1 での使い方 {#how-it-works-on-forgeu1}

[Firmware Config](firmware_config.md) で **更新とプラグイン** を開き、**Bespok3d** セクションを選びます。

1. **カタログを更新** をクリックして `Bespok3d/main-index` から `index.json` を取得します。
2. `panda-pwr`、`u1-audio`、`layer-intervalometer` など、**互換性あり** と表示された項目を確認します。
3. Web UI から直接インストール、更新、サービスの操作（`start`、`stop`、`restart`）、アンインストールを行えます。

ForgeU1 は純正の `S90lmd` を変更せず、プラグインのバックグラウンドサービスを `S99bespok3d-plugins` で動かします。`96M` の cgroup メモリ上限を設け、必要に応じて `fake-service` で監視します。

## 競合防止と検証 {#conflict-guards-and-verification}

`bespok3d-pkg` は `.b3` アーカイブをインストールする前に、次の確認を行います。

- ForgeU1 に組み込み済みのプラグインを拒否します（`fluidd`、`mainsail`、`camera-hw-accel`、`remote-screen`、`spoolman`、`tailscale`、`octoeverywhere`、`pushraker`、`moonraker-auth`、`afc-lite`、`panda-breath`、`timelapse`、`u1-base-*`、`rfid-*` を含む）。
- `install.instrument` の差分、`kernel-module` への配置、所有していないパスとのファイルの衝突を拒否します。
- HTTPS 以外の URL、上限（`> 48 MB`）を超えるアーカイブ、絶対パス、`..` によるパストラバーサル、ZIP 内のシンボリックリンク、`manifest.json["files"]` に記載されていないファイル（`manifest.json` と `manifest.json.sig` を除く）を拒否します。
- カタログの変更検出用ダイジェスト `fingerprint` があれば確認し、`manifest.json["files"]` にあるすべての `sha256` エントリを検証します。分離された GPG 署名（`manifest.json.sig`）は現在検証していません。

インストールした各ファイルとサービス記述子を `/oem/bespok3d/installed/<name>.json` に記録します。アンインストール時には配置済みのシンボリックリンクと記述子をすべて削除します。

## モジュール式レイヤーの要件と nginx の検証 {#active-modular-layer-requirement-and-nginx-checks}

- **書き込み可能な rootfs オーバーレイ**：`/etc/nginx/fluidd.d`（`web-location`）、`/home/lava/klipper/klippy/extras`（`klipper-extra`）、`/home/lava/moonraker/moonraker/components`（`moonraker-component`）への配置には、[モジュール式拡張レイヤー](modular_updates.md) の有効化が必要です。`extended-module boot-activate` がこれらのディレクトリを、tmpfs を使った書き込み可能な `overlayfs` でマウントします。モジュール式レイヤーを有効にせずにベースの SquashFS から起動した場合、これらのディレクトリは読み取り専用のままで、`bespok3d-pkg` は書き込み可否の事前確認でインストールを拒否します。
- **nginx の検証**：`bespok3d-pkg` は、インストールと更新の際に `nginx -t` で nginx 設定を検証し、エラー時はロールバックします。起動時の `S49zbespok3d-relink` でも検証し、`/var/log/nginx` や `/var/cache/nginx` がなければ作成します。検証に失敗した場合は、`S50nginx` を起動できるよう `bespok3d-*` スニペットのリンクを解除します。インストールやアンインストール後に、動作中の `nginx` は自動で再読み込みされません。ルートの追加や削除を反映するには、`S50nginx` を再読み込みするか、プリンターを再起動してください。

## 設定 {#configuration}

Bespok3d プラグイン対応は、**設定 → 連携 → Bespok3d プラグイン（.b3）** または `extended2.cfg` で切り替えます。

```ini
[components]
bespok3d_plugins: true
```

プリンター上で使える CLI コマンド

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
