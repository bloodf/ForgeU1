---
title: "multiACE による Anycubic ACE 連携"
---

# multiACE による Anycubic ACE 連携 {#anycubic-ace-via-multiace}

この実験的な連携は ForgeU1 の `extended-multiace` プロファイルで提供します（ForgeU1 のリリースと `rolling` ビルドの両方に含まれます）。multiACE のプロバイダーパッケージはファームウェア設定で選んだ場合にのみダウンロードされます。ファームウェアイメージには同梱されません。

この連携では、[Decay (@decay71)](https://github.com/decay71) が作成し、コントリビューターと開発する Anycubic ACE の上流実装 [multiACE](https://github.com/decay71/multiACE) をパッケージ化しています。U1 向けの最初のパッケージは `@paxx12` が作成しました。上流の ACE 実装は multiACE の作者によるものです。

この連携では、`extended-multiace` イメージでの実機検証に公開済みの特定の multiACE リリースを使用します。初期の実機テストでは、シリアルデバイスの権限を修正後、ACE 2 Pro が準備完了状態になることを確認しました。フィラメント操作と再接続の動作は引き続き検証中です。プロバイダーのバージョンが通常リリースでも、連携は実験段階です。

multiACE は、ForgeU1 のほかの任意のサードパーティー製アプリと同様に、プロバイダーのリリースをファームウェアのソースで固定し、必要時にダウンロードして SHA256 チェックサムで検証します。

## 有効化 {#enable-it}

1. [ForgeU1 のリリース](https://github.com/bloodf/ForgeU1/releases)から `extended-multiace` イメージをインストールします。
2. **ファームウェア設定** を開き、**連携** を選びます。
3. **multiACE 連携** を **有効** にします。
4. 操作を確認し、プリンターが再起動するまで待ちます。

ForgeU1 の `stable` と `rolling` の両チャンネルに、対応する `extended-multiace` イメージが含まれます。

この機能を有効にする前に、別途インストールまたは手動起動した multiACE を取り除きます。2 つを同時に動かさないでください。両方が同じ Klipper モジュールや Web ポートを使おうとする可能性があります。

ACE 2 Pro でテストしたアダプター（USB ID `1a86:7523`）を使うには、`/home/lava/printer_data/config/extended/ace.cfg` の既存の `[ace]` セクションに `v2_extra_usb_ids: 1a86:7523` を追加します。任意の汎用シリアルアダプターを ACE として受け入れないよう、既定の設定を制限しています。ForgeU1 はこの USB ID に対する永続的な udev ルールをインストールし、起動後や USB の再接続後に `lava` アカウントがシリアルデバイスを開けるようにします。同じルールは、デイジーチェーンに使用する 4 ポートの CH9104 アダプター（USB ID `1a86:55d5`）にも適用されます。この変更を書き込んだ後に動作を確認してください。以前の実機テストでは、ACE が準備完了になる前に一度だけ手動で権限を修正する必要がありました。

multiACE を有効にすると、ForgeU1 はインストール済みのパッケージがファームウェアに記録したレビュー済みのバージョンと一致するか確認し、必要なら更新します。すでに有効な場合は、クイック操作 **指定バージョンの multiACE パッケージに更新** が同じ更新を行うとともに、その後に再起動します。

初回のインストールでは、バージョンごとの MultiACE パッケージにプロバイダーが指定した Web 依存関係もインストールします。そのため、2 回目以降の起動より時間がかかる場合があります。プリンターがパッケージと依存関係をダウンロードできる必要があります。依存関係はファームウェアのデバッグ永続化モードを使わなくても、再起動後に保持されます。

## ForgeU1 が管理する範囲 {#what-forgeu1-manages}

ファームウェアが連携部分を管理し、ACE の動作はプロバイダーが管理します。

- プロバイダーの正確なリリース URL と SHA256 チェックサムを
  ファームウェアのパッケージ定義で固定します。
- リリースは `/oem/apps/multiace/` にインストールし、`latest` リンクを設けます。
- プロバイダーの Klipper モジュールは純正のパスに読み取り専用でマウントします。
  マウントするのは `components ace: multiace` を選択した場合に限ります。
- 純正ファイルは上書きしません。コンポーネントを無効にするとマウントを解除し、
  次回の Klipper 起動時に純正のパスに戻します。
- 永続設定の保存先は次のとおりです。
  `/home/lava/printer_data/config/extended/multiace/`.
- プロバイダーの設定は、管理対象の連携が有効な場合にのみ、通常の拡張 Klipper の
  設定読み込み用ディレクトリにリンクします。
- Web UI は認証済みの Fluidd または Mainsail と同じオリジンの
  `/multiace/` で提供します。バックエンドは localhost のみで待ち受けます。
- 管理対象のプロバイダーパッケージでは、単独のインストールとアンインストール、
  自己更新、ファイルコピーによるモード切り替えを無効にします。multiACE からツールヘッドへの実行時のモード変更は引き続き利用できます。ForgeU1 はレビュー済みのバージョンとチェックサムに基づき、パッケージの更新を管理します。
- ForgeU1 は、古いテスト用アーカイブが永続設定に残した更新ラッパーマクロを、繰り返し実行しても安全な処理で
  削除します。更新を無効にする旧式の環境フラグは渡しません。管理対象のプロバイダーパッケージにはそのラッパーが含まれず、パッケージ自体が管理モードを強制します。

連携では、永続状態のディレクトリにプラットフォームに依存しない `.multiace-managed` マーカーを使います。Decay の管理パッケージの PR で、プロバイダー向けの次の仕様を定義しています。

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR`（`printer.cfg` を含むディレクトリ。
  U1 では `/home/lava/printer_data/config`）
- `MULTIACE_PRINTER_DATA`

マーカーとパスにより、multiACE は、プロバイダーのコードをファームウェア固有のパスや名前に依存させずに、プラットフォームが管理するインストールと単独インストールを区別できます。ForgeU1 は 5 つの変数を管理対象の Web サービスに渡し、Klipper にはプロバイダーの既定の U1 用パスを保持します。

## 無効化または削除 {#disable-or-remove-it}

ファームウェア設定で **multiACE 連携** を **無効** にし、再起動を確認します。ForgeU1 のサービスは Web UI を止め、プロバイダーのマウントを解除し、ダウンロードしたパッケージを削除します。永続的な ACE の設定は、後から確認したり、連携を再度有効にしたときに再利用したりできるよう保持します。

パッケージが存在しても有効化できない場合は、安全のため有効化を中止します。有効化フックは途中まで行ったプロバイダーのマウントを解除し、純正の Klipper のパスを使用できる状態に戻します。ファイルが競合したり、プロバイダーの Web ポートが使用中だったりする場合はエラーを返し、別のインストールを自動で置き換えません。

## 現在の固定バージョンと範囲 {#current-pin-and-scope}

ForgeU1 は [`v2.01.1` プレリリース](https://github.com/decay71/multiACE/releases/tag/v2.01.1)の multiACE バージョン `2.01.1`（`release1.99` の修正版）を固定して使います。これはソースコミット [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5) からビルドされています。管理対象アーカイブの正確な URL と SHA256 をパッケージ定義で固定します。インストーラーは更新され続ける `latest` リリースや、未検証のブランチを参照しません。このリリースには Gen 1 トンネル、Web の事前チェック用ヘルパー、分割された Klipper モジュール（`ace_drivers.py`、`ace_unit.py`、`ace_swap.py` など）が管理対象の必須ファイルとして含まれます。ForgeU1 はそれぞれを Klipper の `extras` ツリーにバインドマウントします。

multiACE が有効な間は `filament_feed_ace.py` と `extruder_ace.py` が `filament_feed.py` と `extruder.py` に置き換わるため、次の ForgeU1 のパッチは無効です。

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync`（`extruder.py` のハンクのみ）
- `18_filament_feed_phase3_duty_ramp`
- `39-feature-filament-feeders` による `preload_length` の上限引き上げ

`v2.01.1` の管理対象アーカイブには `tools/merge_ace_cfg.py` が含まれます。ForgeU1 はパッケージの更新時にプロバイダーのヘルパーを実行し、テンプレートに追加された項目を既存のユーザー設定 `ace.cfg` に取り込みます。

これは実機テスト用の暫定的な連携です。パッケージ構成、チェックサム検証、シェル構文、プロバイダー側の管理モードとの境界を確認するテストは実施済みです。ACE のロード、アンロード、ツール交換、復旧、長時間の造形時の動作は、接続したプリンターで追加の検証が必要です。

ACE のプロトコル、デバイス検出、multiACE UI の動作については、multiACE の課題管理 https://github.com/decay71/multiACE/issues. に報告してください。ファームウェアのパッケージ化、コンポーネントの選択、デバイスの権限、有効化の問題は、ForgeU1 の課題管理 https://github.com/bloodf/ForgeU1/issues. に報告してください。

`extended-multiace` イメージと AFC プロファイルは別々です。両方を含むイメージはありません。
