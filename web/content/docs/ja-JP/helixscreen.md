---
title: "HelixScreen タッチスクリーン GUI（実験的）"
---

# HelixScreen タッチスクリーン GUI（実験的） {#helixscreen-touchscreen-gui-experimental}

Snapmaker 純正のタッチスクリーン画面を、サードパーティー製の Klipper 用画面 [HelixScreen](https://github.com/prestonbrown/helixscreen) に置き換えます。

> **注意**: HelixScreen はユーザーが選んだときにダウンロードされます。
> [サードパーティー連携の設計](design/third_party.md)には、
> 外部コンポーネントの管理方法が記載されています。

> **警告**: この機能は実験段階にあり、純正 UI 全体を置き換えます。
> HelixScreen を選択している間は、HelixScreen に含まれない Snapmaker の
> 画面機能を使えません。設定を 1 か所変更すれば純正 UI に戻せます。

## 選択肢 {#options}

- **snapmaker** - Snapmaker 純正のタッチスクリーン UI（既定）
- **helixscreen** - HelixScreen

## ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)の Web 画面で Snapmaker コンポーネントのセクションを開き、タッチスクリーン GUI で HelixScreen を選びます。HelixScreen を `/oem/apps/helixscreen` にダウンロードしてインストールし（約 46 MB）、プリンターを再起動して適用します。GUI が切り替わるのは `lmd` の起動中だけです。

Snapmaker を選び直すと `/oem/apps/helixscreen` を削除して再起動します。そのため、HelixScreen に切り替え直すと再度ダウンロードされます。

## 手動設定（上級者向け） {#manual-setup-advanced}

プリンターへの [SSH アクセス](ssh_access.md)が必要です。

**手順 1:** HelixScreen をダウンロードします（インターネット接続が必要です）。

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**手順 2:** `extended/extended2.cfg` を編集し、`gui` を設定します。

```ini
[components]
gui: helixscreen
```

**手順 3:** 再起動します。

## 動作の仕組み {#how-it-works}

純正 UI は `/usr/bin/gui` です。`/usr/bin/lmd` がバイナリーに組み込まれたパスから子プロセスとして起動し、その動作を監視します。切り替えに使える起動スクリプトやランチャーはありません。そのため `/etc/hooks/lmd.d/30-helixscreen.sh` フックは、`lmd` の起動前に `helix-screen` バイナリーを `/usr/bin/gui` にバインドマウントします。これにより `lmd` は純正 UI と同じ方法で HelixScreen を実行し、監視します。純正バイナリーは起動しないため DRM マスターを取得せず、画面の制御が切り替わります。

バインドマウントは `lmd` の起動ごとに適用され、メモリーにだけ存在します。`snapmaker` を選ぶか、設定を外して再起動すれば純正の動作に戻り、ディスク上で元に戻す作業は不要です。

[リモート画面](remote_screen.md)は引き続き動作します。HelixScreen は DRM で描画し、`fb-http` が画像を取得するフレームバッファーには書き込まないため、描画したフレームを毎回 `/dev/fb0` にミラーするよう設定します。

## 設定 {#settings}

HelixScreen は設定、テーマ、スプールの割り当てを `printer_data/config/extended/helixscreen/` に書き込むため、再起動やファームウェア更新の後も保持できます。既定ではインストール先のディレクトリ内に保存しますが、そのディレクトリは新しいバージョンをダウンロードするたびに置き換わります。

他の拡張設定とともに、このディレクトリは `extended-recover` によって退避され、`full-recover` によって削除されます。[データの保持](data_persistence.md)を参照してください。

## AI による造形不良検出 {#ai-defect-detection}

`gui: helixscreen` を選んでも、本体の AI による造形不良検知（`defect_detection.py` と `lmd` のカメラバックエンド）は引き続き動作します。HelixScreen には純正の AI 設定メニューがないため、全体設定、スパゲッティ状の造形不良、造形プレートの異物、ノズルの樹脂の塊の検知は、ファームウェア設定の **AI による造形不良検知** または `/server/ai_detection/status` と `/server/ai_detection/config` で切り替えます（[U1 拡張 API と仕様](u1_apis.md) を参照）。

## 既知の制限 {#known-limitations}

- **カメラを無効にしないでください。** 無効にすると GUI を起動する `lmd` が
  一切起動しません。純正 UI にも同じ制約があります。
