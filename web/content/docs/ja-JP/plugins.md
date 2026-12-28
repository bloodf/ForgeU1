---
title: "連携プラグインとツール"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 連携プラグインとツール {#companion-plugins-and-tools}

以下のオープンソースのプラグインとハードウェアツールは、**ForgeU1** と Snapmaker U1 と組み合わせて使うために作られています。

## OrcaSlicer プラグイン {#orcaslicer-plugins}

| プロジェクト | 用途 | ForgeU1 との連携 |
| --- | --- | --- |
| [U1 Control（`u1control`）](https://github.com/bloodf/u1control) | OrcaSlicer 2.5 以降用の造形準備プラグイン。ツールヘッドの割り当て、カメラのライブ映像、RFID フィラメントプロファイル、Spoolman 同期、ファイル管理、ファームウェア設定に対応 | `GET /firmware-config/api/capabilities` を読み取り、[Wave 7 API](u1_apis.md) を使用します（`X-Api-Key`、Bearer、Cookie、`?token=` のいずれかで認証） |
| [Spooler](https://github.com/bloodf/spooler) | フィラメントプロファイルの自動同期とプリンタースロットのリアルタイム表示に対応した、OrcaSlicer 用の Spoolman 在庫管理 | [SpoolLink](spoolman.md) と連携し、スライサーのプリセットをロード済みのスプールに合わせます |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Spoolman のフィラメント代、電気代、作業費、手数料、一括料金、見積もりを使って、ビルドプレートごとの費用を計算 | ForgeU1 と同じ Spoolman インスタンスからフィラメントの費用データを読み取ります |
| [Embedder](https://github.com/bloodf/embedder) | OrcaSlicer 2.5 以降で、磁石や NFC タグを埋め込む穴と自動一時停止を追加 | Klipper の `PAUSE`／`RESUME` と、ForgeU1 のオブジェクト単位造形の安全な一時停止に対応します |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | パーツの実際の形状に基づき、凹形状がかみ合うようビルドプレートに配置 | スライサー上だけで動作する配置ツールで、ForgeU1 の造形ジョブに対応します |

## 連携するハードウェアとデスクトップツール {#companion-hardware-and-desktop-tools}

| プロジェクト | 用途 | ForgeU1 との連携 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | NFC、ローカル Web 在庫管理、任意の Spoolman 連携、造形可能な CAD データを備えたオープンソースの ESP32-S3 フィラメントはかり | ForgeU1 の [OpenRFID](design/rfid.md#enabling-openrfid) と [Spoolman](spoolman.md) と組み合わせて、スプールの残量やタグを記録します |
| [PeekForge](https://github.com/bloodf/peekforge) | 3D プリント／CAD ファイル（STL、多色 3MF、STEP、IGES、GLB、OBJ）や Markdown を表示する macOS のクイックルック拡張 | エクスポートされた U1 のプレートやリポジトリのガイドを macOS 上でプレビューします |

## ForgeU1 で U1 Control を使う {#using-u1-control-with-forgeu1}

1. OrcaSlicer 2.5 以降に [U1 Control](https://github.com/bloodf/u1control) をインストールします。
2. プリンターのアドレス（`http://<printer-ip>`）を指定します。
3. [Firmware Config](firmware_config.md) で **ログインを必須にする**（`force_logins: true`）が有効な場合は、Moonraker API キー（`X-Api-Key`）を入力するかログインし、`/firmware-config/`、`/screen/`、`/webcam*/` の nginx 認証を通過できるようにします。
4. `u1control` は `GET /firmware-config/api/capabilities` を呼び出して、`brand: "ForgeU1"`、使用中のレイヤーのバージョン、カメラ、画面 GUI、表示専用モード、利用できるエンドポイントを検出します。

エンドポイントの全一覧は [ForgeU1 の API と契約](u1_apis.md) を参照してください。
