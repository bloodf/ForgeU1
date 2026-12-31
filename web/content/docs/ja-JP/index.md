---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![最新リリース](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![プレリリース](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) は、4 つのツールヘッドを備えた Snapmaker U1 3D プリンター向けの、純正 `2.2.0.262` をベースにしたオープンソースのモジュール式カスタムファームウェアです。ドキュメントは [forgeu1.vercel.app](https://forgeu1.vercel.app) で公開しています。

ForgeU1 は `GPL-3.0-or-later` でライセンスされた [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) のフォークです。ForgeU1 は独立したプロジェクトで、Snapmaker とは提携していません。

![ForgeU1 のファームウェア設定画面](screenshots/firmware-config.png)

> **警告**：カスタムファームウェアをインストールしただけで製品保証が無効になることはありません。ただし、カスタムファームウェアのインストールや使用に起因する損傷は保証の対象外です。自己責任で使用してください。詳しくは [Snapmaker の利用規約](https://www.snapmaker.com/terms-of-use) を参照してください。
>
> カスタムファームウェアは、必要な技術知識を持つユーザーを対象としています。使用による影響を理解したうえで作業を進めてください。

## はじめに {#getting-started}

### インストール {#installation}

[ForgeU1 のリリース](https://github.com/bloodf/ForgeU1/releases) からファームウェアをダウンロードします。[リリースノート](https://github.com/bloodf/ForgeU1/releases/latest) を読み、[インストールガイド](install.md) に従ってください。

英語のガイドをオフラインで読むには、[ファームウェア設定](firmware_config.md)で **ヘルプとドキュメント** を開きます。Web サイト、ファームウェア設定、フィラメントマネージャーは 15 言語に対応しています。

### 連携プラグイン {#companion-plugins}

ForgeU1 を [U1 Control（`u1control`）](https://github.com/bloodf/u1control)、[Spooler](https://github.com/bloodf/spooler)、[Orca Print Calculator](https://github.com/bloodf/orca_print_calculator)、[Embedder](https://github.com/bloodf/embedder)、[Orca Organizer](https://github.com/bloodf/orca_organizer)、[Spoolancer](https://github.com/bloodf/spoolancer)、[PeekForge](https://github.com/bloodf/peekforge) と組み合わせて使用できます。[連携プラグインとツール](plugins.md) を参照してください。

### ソースからのビルド {#building-from-source}

Docker を使った手順は [ビルドガイド](development.md) を参照してください。Vercel 用の Next.js ドキュメントサイトは `web/` を使います。

## コミュニティ {#community}

[Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) に参加し、**#u1-printer** チャンネルで ForgeU1 を使う他のユーザーと交流できます。経験の共有や質問に利用してください。

## 機能 {#features}

**Web、API、設定**

- [ファームウェア設定](firmware_config.md) — U1 Studio の Web インターフェース、オフラインのドキュメント、または `extended2.cfg` を使って ForgeU1 を設定します
- [ForgeU1 の API と契約](u1_apis.md) — 機能のハンドシェイク、RFID・カメラ・稼働状態・AI の API、造形スケジューラー、温度の均熱待ち、事前チェック
- [分割型モジュール式更新](modular_updates.md) — ベースの `.bin` を書き直さずに、拡張レイヤー（約 8～15 MB）と単体アプリを更新します
- [Fluidd または Mainsail](firmware_config.md#web)（選択可） — 好みの Web インターフェースを選び、Snapmaker U1 Studio のテーマを使えます
- [ファームウェア更新チャンネル](firmware_upgrade.md) — ForgeU1 の GitHub Releases から直接取得し、SHA-256 で検証して更新します
- [プリンターのホスト名](hostname.md) — プリンター名または任意の値を DHCP とローカル DNS のホスト名に設定します
- [連携プラグインとツール](plugins.md) — ForgeU1 と組み合わせて使える OrcaSlicer プラグイン、機器、デスクトップツールです

**カメラとメディア**

- [カメラ対応](camera_support.md) — 内蔵カメラと USB カメラをハードウェアアクセラレーションで処理し、WebRTC で配信します
- [リモート画面](remote_screen.md) — プリンターの画面をリモートで表示・操作できます。表示のみにも設定できます
- [HelixScreen タッチスクリーン GUI](helixscreen.md) — 純正タッチスクリーンをサードパーティー製の Klipper UI、HelixScreen に置き換えます
- [タッチスクリーンの翻訳](touchscreen_translations.md) - ポーランド語、イタリア語、ポルトガル語を選ぶか、独自の翻訳をアップロード
- [HTTPS](https.md) - サーバー証明書と任意のクライアント認証を設定
- [Syncthing](syncthing.md) - 選択したフォルダーを信頼できる機器と同期
- [AI に質問](assistant.md) - プリンターの状態を確認し、任意でブラウザー上のモデルを使ってローカルのガイドを検索
- タイムラプス — 造形のタイムラプスを録画し、不要なファイルを自動で整理します
- [タイムラプス復旧ツール](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) — 再生できないタイムラプス動画を復旧します

**Klipper のカスタマイズ**

- [Klipper と Moonraker のカスタム設定の読み込み](klipper_includes.md) — Fluidd／Mainsail からカスタム設定ファイルを追加します
- [Klipper の造形フック](klipper_hooks.md) — 純正マクロを変更せず、`PRINT_START`、`PRINT_END`、`CANCEL_PRINT` に合わせて処理を実行します
- [直角度補正](skew_correction.md) — Klipper の `skew_correction` と造形フックを使い、XY フレームの直角度のずれを補正します
- [Klipper の調整](tweaks.md) — 実験的な [TMC ドライバーの最適化](tweaks.md#tmc-autotune)、[電流低減](tweaks.md#tmc-reduced-current)、[加熱ベッドの選択](tweaks.md#heated-bed-type)、[適応メッシュ用のオブジェクト処理](tweaks.md#object-processing-for-adaptive-mesh) を提供します
- [AFC-Lite スタブ](afc-lite.md) — Fluidd／Mainsail 向けの実験的な AFC UI 互換レイヤーです
- [multiACE 経由の Anycubic ACE](multiace.md) — `extended-multiace` リリースプロファイルで実験的に Anycubic ACE に対応します
- [Panda Breath チャンバーヒーター](panda_breath.md) — Klipper の `heater_generic` で BIQU Panda Breath の 300 W チャンバーヒーターとエアフィルターを連携します
- [フィラメントフィーダー](filament_feeders.md) — フィーダーの構成を選べます。`filament_feed.py` や `printer.cfg` を手動で編集せず、[BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) 用にフィラメントの予備送り量を増やせます
- [故障したツールヘッドを回避](faulty_toolhead.md) — 1 台のツールヘッドの故障したサーミスターを一時的にバイパスして、他のツールヘッドを引き続き使えるようにします
- [印刷中のツールヘッド切り替え](switch_print_extruder.md) — `SWITCH_PRINT_EXTRUDER` で実行中の印刷を手動で別のツールヘッドに移します
- [予備ツールヘッド](backup_toolhead.md) — スプールが絡まったりなくなったりしたときに、別のツールヘッドで印刷を続けます
- [RFID フィラメントタグ対応](design/rfid.md) — [OpenSpool 形式](design/openspool.md) で NTAG213／215／216 を使用できます
- [代替のフィラメント検知](design/rfid.md#enabling-openrfid) — Bambu、Creality、Anycubic などのスプールとタグに対応する代替の検知方式です
- [Spoolman 連携](spoolman.md) — Spoolman でフィラメントのメタデータを自動同期し、スプールを追跡します。ID または RFID カードの UID でスプールを特定します。[コミュニティ製の連携アプリ](spoolman.md#apps) でスプールにタグを付けて紐付けられます
- [NFC タグと Spoolman の設定ガイド](nfc_spoolman_setup.md) — スプールにタグを付け、Spoolman で追跡する手順を説明します

**監視と通知**

- [監視](monitoring.md) — Prometheus、Home Assistant、DataDog などの監視システムと連携します
- [プッシュ通知](notifications.md) — 造形、進捗、エラーの通知にカメラ画像やエラーコードを添え、[ntfy](https://ntfy.sh)、Gotify、[Pushover](https://pushover.net)、Telegram、Discord、メール、Webhook で送信します。Firmware Config で設定します
- Moonraker の Apprise 通知 — 造形通知を Discord、Telegram、Slack など 90 以上のサービスに送信します（[カスタム通知設定](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file)）

**リモートアクセス**

- [VPN リモートアクセス](vpn.md) — Tailscale を使って安全にリモートアクセスします
- [クラウドリモートアクセス](cloud.md) — 3D プリンターにリモートアクセスするためのクラウドサービスです

## サポート {#support}

[ForgeU1 の問題](https://github.com/bloodf/ForgeU1/issues) は GitHub で報告してください。リリースへの貢献者は [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) を参照してください。
