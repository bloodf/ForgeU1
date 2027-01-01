---
title: "ファームウェア設定"
---

# ファームウェア設定 {#firmware-configuration}


> 引き続き `extended.cfg` を使っている場合は、設定を `extended2.cfg` に移行するか、Firmware Config を使用してください。ForgeU1 1.0.5 から更新する場合、既存の `extended2.cfg` は保持されます。

ForgeU1 の設定方法は 2 つあります。

1. **Firmware Config Web インターフェース** — 設定の管理、ファームウェアの更新、トラブルシューティングに使う Web ツールです
2. **extended2.cfg** — ファームウェアの動作を変更するための設定ファイルです

## Firmware Config Web インターフェース {#firmware-config-web-interface}

`http://<printer-ip>/firmware-config/` にアクセスするか、Fluidd または Mainsail の上部バーにある **Firmware Config** から開きます。このボタンは新しいタブで開きます。Fluidd では、選択中の Moonraker 接続がこのページと同じホスト名を使っている場合、ポートにかかわらずボタンを表示します。別のホスト名を選ぶとボタンは表示されません。

画面幅に応じて配置が変わるナビゲーション（小さい画面では下部バー）に、**概要**、**設定**、**操作**、**更新とバックアップ**、**ヘルプとドキュメント** の 5 画面があります。コマンドパレットの統合検索（`/` または `Ctrl+K`／`⌘K`）、カテゴリーフィルター、初期値と異なる項目を表示する **変更済みのみ**、造形中に操作できない項目に付く `Idle only`、項目に応じたスライド式のヘルプパネル（各行、ダイアログ、ヘッダーの `?`）、`Auto`／`Dark`／`Light` のテーマ選択を備えています。選択肢が 2 つの設定は横並びのラジオボタン、3 つ以上はドロップダウンで選びます。アセットとドキュメントはすべてローカルで読み込むため、外部フォント、CDN、外部スクリプトは不要です。

ファームウェア設定とフィラメントマネージャーは、既定でブラウザーの言語に従います。変更するには言語選択を使います。同じブラウザーとオリジンでは、両ページで言語設定（`u1-locale`）を共有します。ヘブライ語では右から左のレイアウトを使います。未翻訳の項目とオフラインガイドは英語で表示されます。翻訳版のガイドは [ForgeU1 の Web サイト](https://forgeu1.vercel.app)で読めます。

| Fluidd | Mainsail |
| --- | --- |
| ![Fluidd 上部バーの Firmware Config](screenshots/firmware-config-topbar.png) | ![Mainsail 上部バーの Firmware Config](screenshots/firmware-config-topbar-mainsail.png) |

**注意**：Firmware Config インターフェースを使うには、詳細モードが必要です。プリンターのタッチスクリーンで **Settings > Maintenance > Advanced Mode** を開いて有効にし、プリンターを再起動してください。

![Firmware Config の概要画面](screenshots/firmware-config.png)

### 状態 {#status}

次のシステム情報などを表示します。
- ベースファームウェアのバージョン
- ビルドバージョンとプロファイル
- 使用中のファームウェアスロット（A／B）
- 機器名

### クイックリンク {#quick-links}

現在の設定に応じて次のリンクを表示します。
- **Web インターフェース** — Fluidd／Mainsail を開きます
- **内蔵カメラ** — ハードウェアアクセラレーション対応の `v4l2-mpp` サービスが有効な場合に、カメラ配信を開きます
- **USB カメラ** — 有効な場合に USB カメラの配信を開きます
- **リモート画面** — 有効な場合にリモート画面へのアクセスを開きます
- **プッシュ通知** — 通知設定を開きます（[プッシュ通知](notifications.md)）

### 設定 {#settings}

保存後、ダイアログは更新済みの設定を受け取るまで待機します。保存が成功してもページが設定を再読み込みできない場合は、変更を繰り返さず、ダイアログを閉じて **更新** を選んでください。更新リクエストは 30 秒でタイムアウトします。各一覧と確認メッセージの読み込みが完了すると、その操作を使えるようになります。

Web インターフェースで設定を直接切り替えられます。

| 設定 | 選択肢 | 説明 |
|---------|---------|-------------|
| フロントエンド | Fluidd、Mainsail | Web インターフェースを切り替えます |
| Web テーマ | Snapmaker U1 ダーク、Snapmaker U1 ライト、純正 | Fluidd と Mainsail の Snapmaker U1 Studio テーマを選びます（`[web] theme`、初期値は `u1-dark`）。切り替えたら Fluidd または Mainsail を再読み込みします。**純正** はアプリ独自の設定に戻します |
| ログインを必須にする（Fluidd のみ） | 有効、無効 | Moonraker API へのアクセスにログインを必須にします |
| USB デバイスルール | 無効、有効 | タッチスクリーンのデバッグモードを有効にせず、起動時に [USB シリアルの権限やハブの電源設定](data_persistence.md#usb-device-rules) を適用します |
| HTTPS 証明書 | 無効、自己署名、手動、ACME | [HTTPS と任意のクライアント証明書](https.md) を設定します |
| Syncthing | 無効、有効 | ペアリング済みの機器と [選択したフォルダーを同期](syncthing.md) します |
| AI に質問 | 無効、有効 | [読み取り専用のブラウザーアシスタント](assistant.md) を表示します |
| 内蔵カメラの露出 | 自動、手動 | ハードウェアアクセラレーション対応の内蔵カメラの露出制御を選びます |
| 内蔵カメラ | ハードウェアアクセラレーション（v4l2-mpp）、Snapmaker、無効 | カメラサービスを選びます（互換性のため INI 値 `paxx12` を維持しています） |
| 内蔵カメラの解像度 | 1080p30、1080p25、1080p15、1080p5 | 内蔵カメラのフレームレートです（`v4l2-mpp` サービスのみ。AI 検知のため解像度は 1080p 固定） |
| カメラの RTSP 配信 | 有効、無効 | RTSP 配信を有効にします |
| USB カメラ | 有効、無効 | USB カメラ対応を有効にします |
| USB カメラの解像度 | 1080p30、1080p25、1080p5、720p30、720p25、720p5、360p30、360p25、360p5 | USB カメラの解像度とフレームレートです（`v4l2-mpp` サービスのみ） |
| リモート画面 | 有効、無効 | リモート画面へのアクセスを有効にします |
| 処理中の造形を保護 | 有効、無効 | 処理中の造形を止める Firmware Config の変更や、Fluidd／Mainsail からのホスト再起動・シャットダウン要求を拒否します（[詳細](#protect-active-prints)） |
| 拡張設定の復元 | 有効、無効 | バックアップと復元のセクションを表示します（[詳細](#backup-and-restore)） |
| Fluidd からホストを再起動・シャットダウン | 有効、無効 | 許可リストに基づく `sudo` ヘルパー経由で、Fluidd と Mainsail のホスト再起動・シャットダウンボタンを使えるようにします |
| カメラ配信の保護 | 有効、無効 | `/webcam/` から `/webcam4/` に Moonraker ログインを必須にします（Fluidd のみ。RTSP `:8554`／`:8555` は nginx を経由しません） |
| Klipper メトリクスエクスポーター | 有効、無効 | Prometheus メトリクスを有効にします |
| VPN プロバイダー | なし、Tailscale | VPN でのリモートアクセスを有効にします（実験的）。任意でカスタム制御サーバー URL（Headscale）を設定できます |
| クラウド | なし、OctoEverywhere | クラウド経由のリモートアクセスを有効にします（実験的）。Web 認証と併用できます |
| ネットワーク | ホスト名、mDNS ホスト名の別名 | DHCP とシステムの[ホスト名](hostname.md)、および `<mdns_hostname>.local` の通知を設定します |
| Snapmaker コンポーネント | フィラメント検知、RFID タグの書き込み、タグのないスプールの割り当てを解除、加熱ベッドの種類、フィラメントフィーダー、タッチスクリーン GUI（実験的）、タッチスクリーンの言語 | Snapmaker の内蔵ハードウェアと UI コンポーネントを選択します（[翻訳](touchscreen_translations.md)） |
| 連携 | ファームウェアの更新、最新の MCU への書き込みを省略、Fluidd／Mainsail で AFC Lite を使用、Spoolman 連携、Spoolman タグの保存先、Spoolman のカードキャッシュを整理、タグのサブタイプを保持、Fluidd で選んだスプールを割り当て、PandaBreath／DragonBreath チャンバーヒーター（冷却待ちの切り替えを含む） | 任意のアクセサリやサービスを連携します |
| 造形設定 | ベッドメッシュの校正を強制、適応メッシュ用のオブジェクト処理、タイムラプスを強制、オブジェクト単位造形の安全な一時停止、スマートフロー校正、排気ファンの手動速度を維持、排気ファンの最低速度 | 造形時の動作を設定します（[詳細調整](tweaks.md)） |
| 詳細調整 | 最高速度、TMC AutoTune、TMC の電流を下げる、RFID リーダー出力（スロット 3・4）、メイン基板温度センサー、Z 軸の加速度、アイドルタイムアウト、円弧の分解能、入力シェーパーのグラフ、Klipper ライフサイクルフック、Wi-Fi の省電力を無効化 | 実験的な Klipper の調整項目です（[詳細調整](tweaks.md)） |
| トラブルシューティング | 故障したツールヘッドを回避 | ツールヘッドのサーミスターを一時的にバイパスして、残りのツールヘッドを引き続き使えるようにします（[faulty_toolhead](faulty_toolhead.md)） |

![Firmware Config の設定画面](screenshots/firmware-config-settings.png)

変更はすぐに適用され、関連するサービスが再起動します。

Firmware Config は変更を 1 件ずつ実行します。別の変更を処理中に新しい変更を開始しようとすると、`Another operation is already in progress` を返して拒否します。開始済みの変更は、ページを閉じても最後まで実行されます。

### 処理中の造形を保護 {#protect-active-prints}

造形中または一時停止中は、Firmware Config と Moonraker が次の操作を拒否します。

- URL またはファイルからのファームウェア更新
- 拡張設定のバックアップの復元
- **Klipper を再起動** と **システムを再起動**
- Fluidd と Mainsail からのホスト再起動・シャットダウン要求（Moonraker が HTTP `409` を返します）
- **拡張設定を初期値に戻す**、**拡張設定をリセットしてバックアップファームウェアに戻す**、**バックアップファームウェアに切り替え**
- YAML ファイルに `block_while_printing: true` が指定されているその他の設定と操作

このマークがない設定は、造形中でもサービスを再起動します。Firmware Config は造形状態を Moonraker に問い合わせます。Moonraker が 2 秒以内に応答しない場合は、設定が壊れたプリンターを修復できるように、変更を許可します。

造形中でもこれらの変更を行うには、**処理中の造形を保護** を **無効** にします。

### RFID リーダー出力（スロット 3・4） {#rfid-reader-power-slots-3-and-4}

すべてのタグを正しく読み取れる場合は **純正** のままにしてください。スロット 3 と 4 は 1 台のリーダーを共有します。スロット 4 にタグ付きスプールを置くと、スロット 3 を読み取れないか、スロット 3 にスロット 4 のフィラメントが表示される場合があります。その場合は **低出力** を選びます。スロット 3 と 4 のリーダー出力が約 4 分の 1 になります。スロット 3 だけ出力を下げるとスロット 4 が読み取れなくなった事例があるため、両方の出力を同時に変更します。スロット 1 と 2 は変わりません。

変更後にスロットが自分のタグを読み取れなくなった場合は、**純正** に戻してタグの位置を確認してください。

変更を確認する手順

1. スロット 3 と 4 の両方にタグ付きスプールをセットします。
2. フィラメントページを開き、**スプールのタグを読み取る** を数回押します。設定を変更するとリーダーが再起動するため、タグを読み取り直す必要があります。
3. スロット 3 のスプールだけを置いて同じ操作を繰り返し、次にスロット 4 のスプールだけを置いて繰り返します。

各スロットに、そのスロットのフィラメントが毎回表示されれば正常です。詳しくは [RFID リーダー出力](design/rfid.md#rfid-reader-power) を参照してください。

### トラブルシューティング {#troubleshooting}

利用できる操作
- **MCU のバージョンを表示** — マイクロコントローラーのファームウェアバージョンを表示します
- **システムログを収集** — デバッグ用のシステムログを生成してダウンロードします
- **拡張設定のバックアップをエクスポート** — 拡張設定をダウンロードします（[詳細](#backup-and-restore)）
- **Klipper を再起動** — Klipper サービスを再起動します
- **Moonraker を再起動** — Moonraker サービスを再起動します
- **システムを再起動** — プリンターを再起動します
- **変更を取り消す** — 設定の変更を取り消し、データの永続化を無効にします
- **バックアップファームウェアに復旧** — 以前のファームウェアバージョンに戻します

### キーボードショートカット {#keyboard-shortcuts}

テキスト入力欄や選択欄にフォーカスがなく、IME で入力中でもない場合に使えます。

| ショートカット | 動作 |
| --- | --- |
| `/` または `Ctrl+K`／`⌘K` | 設定、操作、ドキュメントの統合検索を開く |
| `?` | 現在のページに対応するヘルプパネルを開く |
| `ArrowUp`／`ArrowDown` | コマンドパレットの検索結果内を移動 |
| `Home`／`End` | 最初または最後の検索結果へ移動 |
| `Enter` | 選択した検索結果を開く |
| `Escape` | 最前面のパネル、ダイアログ、コマンドパレットを閉じる |

### バックアップと復元 {#backup-and-restore}

**エクスポート** を選ぶと、`extended` フォルダーのコピーである `extended-config-backup.tar.gz` をダウンロードします。`extended2.cfg` と、`klipper/` および `moonraker/` のファイルが入っています。これらのファイルに保存されたパスワードやトークンも含まれるため、公開しないでください。ファームウェア内のファイルへのリンクである調整項目は、リンク先のコピーとして保存されます。復元後はバックアップ時の内容が維持され、ファームウェアを更新しても更新されません。再度リンクするには、その調整項目を無効にしてから有効にしてください。バックアップには、`extended/` または `/usr/local/share/` 内のファイル以外を指すシンボリックリンクと、別のユーザーが所有するファイルへのハードリンクは含まれません。

バックアップを復元する手順

1. `.tar.gz` ファイルを選択し、**復元** を押します
2. 現在の `extended` フォルダーは `extended.backup.N` に改名され、バックアップで置き換わります
3. プリンターを再起動します

アーカイブは最大 10 MB、展開後も最大 10 MB です。項目数は最大 500 件で、ファイル 1 個あたり最大 2 MB です。リンク、デバイスファイル、フォルダーの外を指すパスを含むアーカイブは拒否され、現在の設定が保持されます。

セクションを非表示にして復元用のアップロードを拒否するには、**拡張設定の復元** を **無効** にします。

### ファームウェアの更新 {#firmware-upgrade}

ファームウェアは次のいずれかの方法で更新できます。

**URL からダウンロード**
1. ファームウェアの URL を入力します
2. 「ダウンロードして更新」をクリックします
3. システムがファームウェアをダウンロードしてインストールします

**ファイルをアップロード**
1. ファームウェアファイルを選ぶか、ドラッグしてドロップします
2. 「アップロードして更新」をクリックします
3. ファイルがアップロードされ、インストールされます

更新に成功すると、システムが自動で再起動します。

## 設定ファイル（extended2.cfg） {#configuration-file-extended2cfg}

詳細な設定を行うには、設定ファイルを直接編集します。

### ファイルの場所 {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### 設定ファイルの編集 {#editing-the-configuration-file}

`extended2.cfg` ファイルはファームウェアが自動で作成します。

詳細調整やトラブルシューティング支援など、Firmware Config の一部のオプションでは、`extended2.cfg` に書き込む代わりに `extended/klipper/` または `extended/moonraker/` にファイルをインストールします。

#### Fluidd／Mainsail から編集 {#via-fluiddmainsail}

1. プリンターで **Settings > Maintenance > Advanced Mode** を開き、有効にします
2. Web ブラウザーで Fluidd または Mainsail を開きます（`http://<printer-ip>`）
3. **Configuration** タブを開きます
4. `extended` ディレクトリに移動し、`extended2.cfg` を開きます
5. 設定項目を追加または変更します（下記を参照）
6. ファイルを保存します
7. プリンターを再起動します

#### SSH から編集 {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

保存後にプリンターを再起動します。

### 設定項目 {#configuration-options}

#### [web] {#web}

**frontend** — Web インターフェースを選択します。同時に有効にできるのは 1 つです
- `fluidd`（初期値）— Fluidd Web インターフェース
- `mainsail` — Mainsail Web インターフェース

**firmware_config** — Firmware Config Web インターフェースを有効または無効にします
- `true`（初期値）— 詳細モードが有効な場合に `/firmware-config/` で Firmware Config を利用できます
- `false` — 詳細モードが有効でも Firmware Config は無効です

**remote_screen** — `http://<printer-ip>/screen/` でリモート画面へのアクセスを有効にします
- `true` — Web ブラウザーでリモート画面の表示とタッチ操作を有効にします
- `false`（初期値）— リモート画面へのアクセスを無効にします

注意：リモート画面を使うには Moonraker で追加の設定が必要です。手順は [リモート画面へのアクセス](remote_screen.md) を参照してください。

**protect_active_print** — 処理中の造形を止める Firmware Config の変更を拒否します
- `true`（初期値）— [処理中の造形を保護](#protect-active-prints) を参照してください
- `false` — このような変更を許可します

**config_restore** — Firmware Config で拡張設定のバックアップを復元します
- `true`（初期値）— [バックアップと復元](#backup-and-restore) を参照してください
- `false` — セクションを非表示にし、復元用のアップロードを拒否します

**host_power_actions** — Fluidd と Mainsail のホスト再起動・シャットダウン操作を許可します
- `true`（初期値）— `/run/host-power-actions.enabled` を作成し、`/usr/bin/sudo` が許可リスト内の `reboot`、`poweroff`、`halt` を許可するようにします
- `false` — 許可を示すファイルを削除し、ヘルパーがホストの電源操作を拒否するようにします

**protect_cameras** — `/webcam/` から `/webcam4/` に Moonraker ログインを必須にします
- `true` — 有効な nginx サイトの Web カメラ用 location に `auth_request /webcam_auth_check;` を適用します（Fluidd のみ。`:8554` と `:8555` の RTSP は nginx を経由しません）
- `false`（初期値）— Web カメラの HTTP エンドポイントをログインなしで利用できるようにします

#### [camera] {#camera}

**internal** — 内蔵カメラサービスを選択します。同時に有効にできるのは 1 つです
- `paxx12`（初期値）— WebRTC とタイムラプスに対応する、ハードウェアアクセラレーション付きの v4l2-mpp カメラサービス
- `snapmaker` — Snapmaker 純正のカメラサービス
- `none` — 内蔵カメラを無効にします

**internal_resolution** — 内蔵カメラのフレームレート（`v4l2-mpp` サービスのみ。AI 検知のため解像度は 1080p 固定）
- `1080p30`、`1080p25`（初期値）、`1080p15`、`1080p5`

**usb** — USB カメラのサービスを選択します
- `paxx12` — ハードウェアアクセラレーション対応の `v4l2-mpp` サービスで、`http://<printer-ip>/webcam2/` の USB カメラを有効にします
- `none`（初期値）— USB カメラを無効にします

**usb_resolution** — USB カメラの解像度とフレームレート（`v4l2-mpp` サービスのみ）
- `1080p30`、`1080p25`（初期値）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`

**rtsp** — RTSP 配信を有効にします（`v4l2-mpp` サービスのみ）
- `true` — `rtsp://<printer-ip>:8554/stream`（内蔵）と `rtsp://<printer-ip>:8555/stream`（USB）で RTSP 配信を有効にします
- `false`（初期値）— RTSP 配信を無効にします

**logs** — カメラサービスのログの出力先
- `syslog` — `/var/log/messages` へのログ出力を有効にします

#### [components] {#components}

**rfid** — フィラメントタグの検知方式
- `snapmaker`（初期値）— Snapmaker 内蔵 RFID リーダー
- `external` — 内蔵リーダーを無効にします。外部リーダーを使用する場合に便利です
- `openrfid` — 対応するスプールやタグの種類を拡張する代替の検知方式
- `openrfid-generic` — openrfid と同じですが、すべてのスプールメーカーを汎用として扱います

設定手順は [代替のフィラメント検知](design/rfid.md#enabling-openrfid) を参照してください。

**rfid_tag_writer** — OpenSpool の NTAG215／216 タグ書き込みコマンド（`FILAMENT_TAG_PEEK`、`FILAMENT_TAG_WRITE`、`FILAMENT_TAG_CANCEL`）を有効にします
- `true` — Klipper で `filament_tag_writer` を読み込みます
- `false`（初期値）— タグの書き込みを無効のままにします

**rfid_clear_stale** — ロード時または Klipper 起動時にタグから応答がなければ、保存済みのスプール情報を消去します
- `true` — ロード時や起動時の `FM175XX_CARD_ACTIVATE_ERR` を消去として扱います。手動で編集した情報は保持されます
- `false`（初期値）— 以前に保存したスプール情報を保持します

**skip_current_mcu_flash** — `upgrade_all` 中に、更新先と同じバージョンで既に動作している MCU への書き込みを省略します
- `true` — `get_mcu_version` が `MCU_DESC` と一致する場合は、メイン MCU とツールヘッド MCU への書き込みを省略します（[ファームウェア更新チャンネル](firmware_upgrade.md) を参照）
- `false`（初期値）— 純正ファームウェアと同様に、すべての MCU に書き込みます

**gui_language** — 純正タッチスクリーン UI の言語
- `stock`（初期値）— 純正ファームウェアの言語
- `pl-PL`、`it-IT`、`pt-PT` — 英語の代わりに表示する同梱の翻訳です。[タッチスクリーンの翻訳](touchscreen_translations.md) を参照してください

[タッチスクリーン用の独自の言語をアップロード](touchscreen_translations.md#uploading-a-language)することもできます。タッチスクリーンの言語はブラウザーの言語設定とは別に管理されます。

#### [backup_toolhead] {#backup_toolhead}

**mode** — スプールが絡まったりなくなったりしたときの[予備ツールヘッド](backup_toolhead.md)
- `none` — 純正と同じ動作（初期値）
- `auto` — 一致するフィラメントを持つツールヘッドに切り替えます
- `screen` — さらに、タッチスクリーンで予備を選択できます

#### [rfid_power] {#rfid_power}

**slot34** — スロット 3 と 4 の RFID リーダー出力
- `stock`（初期値）— 純正設定の出力を使います。一部の基板ではスロット 3 が `medium` になり、それ以外は最大出力になります
- `reduced` — スロット 3 と 4 を純正出力の約 25% にします

[RFID リーダー出力](design/rfid.md#rfid-reader-power) を参照してください。

#### [remote_access] {#remote_access}

**ssh** — dropbear による SSH リモートアクセスを有効にします
- `true` — SSH アクセスを有効にします（パスワードと公開鍵でログイン可能）
- `pubkey_only` — SSH アクセスを有効にします（公開鍵でのみログイン可能。パスワードログインは無効）
- `false`（初期値）— SSH を無効にします

許可済み公開鍵とホスト鍵については [SSH アクセス](ssh_access.md) を参照してください。

**vpn** — リモートアクセス用の VPN プロバイダーを選択します。同時に有効にできるのは 1 つです
- `none`（初期値）— VPN を無効にします
- `tailscale` — [Tailscale](https://tailscale.com) 経由で自分の Tailnet に接続します

**vpn_login_server** — 任意のカスタム Tailscale 制御サーバー URL（Headscale など）。`tailscale up` に `--login-server` として渡されます

設定手順は [VPN リモートアクセス](vpn.md) を参照してください。

**cloud**
- `none`（初期値）— クラウドプロバイダーを有効にしません。
- `octoeverywhere` — [OctoEverywhere.com](https://octoeverywhere.com) でリモートアクセスします（Web 認証が有効な場合、Moonraker の API キーを `moonraker.sock` 経由で読み取ります）

設定手順は [3D プリンター向けクラウドサービス](cloud.md) を参照してください。

#### [network] {#network}

**wlan_powersave_disable** — Wi-Fi の省電力を無効にします
- `true`（初期値）— Wi-Fi の省電力を無効にします
- `false` — 純正の Wi-Fi 省電力動作を維持します

**hostname_mode** — DHCP とシステムのホスト名のモード（[プリンターのホスト名](hostname.md) を参照）
- `stock`（初期値）— 純正のホスト名 `U1` を保持し、名前変更の監視を実行しません
- `auto` — プリンター名をホスト名に反映します
- `custom` — `[network] hostname` を使います

**hostname** — `hostname_mode` が `custom` の場合に使用する、RFC 1123 準拠のカスタムホスト名（1～63 文字）

**mdns_hostname_alias** — シリアル番号の mDNS レコードに加えて、`<mdns_hostname>.local` を `_http._tcp` の mDNS サービスとして通知します
- `true`（初期値）— 別名が有効でシリアル番号の名前と異なる場合に通知します
- `false` — 純正のシリアル番号レコードだけを通知します

#### [runtime] {#runtime}

**service_supervisor** — ForgeU1 のサービスが異常終了したときに再起動します
- `true`（初期値）— Firmware Config と他の対応サービスを `fake-service` の管理下で実行します
- `false` — サービスを直接起動します

#### [monitoring] {#monitoring}

**klipper_exporter** — Klipper の Prometheus メトリクスエクスポーターを有効にします
- `:9101` — `http://<printer-ip>:9101/metrics` でメトリクスを有効にします
- カスタム形式：`[host]:port`（例：`127.0.0.1:9101`、`:8080`）
- 未設定（初期値）— Klipper エクスポーターを無効にします

Grafana、Home Assistant、DataDog との連携については [監視](monitoring.md) を参照してください。

#### [spoolman] {#spoolman}

Firmware Config の **設定 → 連携** で管理します。任意のキーには `duplicate_uid_guard`、`extended_colors`、`log_spool_drops`、`cache_reconcile`、`keep_tag_subtype`、`fluidd_assign` などがあります。詳しくは [Spoolman 連携](spoolman.md) を参照してください。

### 設定例 {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### カスタマイズした設定の確認 {#identifying-customized-settings}

設定ファイルを変更すると、元の初期値を含む `.default` ファイルが同じ場所に自動で作成されます。たとえば、`extended2.cfg` をカスタマイズすると、同じディレクトリに `extended2.cfg.default` が作られます。

このファイルを使って、次のことができます。
- カスタマイズしたファイルを確認する
- 変更内容と初期値を比較する
- 必要に応じて初期値に戻す

`.default` ファイルは起動するたびに更新され、現在のファームウェアの初期値が反映されます。

## 注意事項 {#important-notes}

- `extended2.cfg` を変更したら、プリンターを再起動して変更を反映します
- ファイルは INI 形式で、`[camera]` や `[web]` などのセクションに分かれています
- `#` で始まる行はコメントとして無視されます
- `extended2.cfg` に解析できない行がある場合、修正されるまで各サービスは初期設定を使います
- 内蔵カメラで同時に動作できるカメラサービスは 1 つです
- 同時に有効にできる Web インターフェースは 1 つです
- Firmware Config の設定の多くは `extended2.cfg` を更新します。一部のオプションでは、
  `extended/klipper/` または `extended/moonraker/` 内のファイルも管理します

## 復旧とリセット {#recovery--reset}

### 設定を初期値に戻す {#reset-to-default-configuration}

拡張設定を初期値に戻すには、Fluidd／Mainsail の「Configuration」タブで `extended` フォルダーを削除または改名し、再起動します。

### パスワードの復旧 {#password-recovery}

ログインとパスワードを必須にした状態（Fluidd のみ）で、Moonraker の管理者パスワードを忘れた場合は、次の手順を実行します。

1. USB メモリーに `extended-recover.txt` という名前の空ファイルを作成します
2. USB メモリーをプリンターに挿します
3. プリンターを再起動します
4. 拡張設定（認証設定を含む）がバックアップされ、初期値に戻ります
5. USB メモリーを取り外します
6. Firmware Config でログインとパスワードの必須設定（Fluidd のみ）を再度有効にし、新しい管理者パスワードを生成します

**重要**：`extended-recover.txt` を使うと拡張設定がすべてリセットされます。認証設定に加えて、カメラや VPN などの他の設定も初期値に戻ります。

### 設定の問題から復旧 {#recovery-from-configuration-issues}

無効な設定によって Moonraker が動作せず、プリンターが WiFi に接続できない場合は、次の手順を実行します。

1. USB メモリーに `extended-recover.txt` という名前の空ファイルを作成します
2. USB メモリーをプリンターに挿します
3. プリンターを再起動します
4. 拡張設定は `extended.backup.N` にバックアップされ、初期値に戻ります
5. USB メモリーを取り外します。復旧ファイルは自動で削除されます

Windows で「登録されている拡張子は表示しない」が有効な場合、ファイルが `extended-recover.txt.txt` として保存されることがあります。どちらの名前でも認識されます。

プリンターは `extended-recover.txt` と `full-recover.txt` を削除できる必要があります。USB メモリーが書き込み禁止の場合、起動のたびに復旧を繰り返すのを防ぐため、復旧を実行しません。

**重要**：`extended-recover.txt` と `full-recover.txt` は、どちらも `[remote_access]` `ssh` を `false` に戻します。初期設定を完了できないと、USB メモリーに `enable-ssh.txt` も置いていない限り SSH にアクセスできません。[USB から SSH を再度有効にする](#re-enabling-ssh-via-usb) を参照してください。

### 完全復旧 {#full-recovery}

上記の拡張設定のリセットで復旧できない場合は、完全復旧を使用します。たとえば、永続化された変更や `/oem/.debug` フラグによって、再起動しても異常な状態が続く場合です。拡張設定をリセットするほか、`/oem/.printer_data` と `/oem/.debug` を削除して再起動します。次の起動時にオーバーレイ（`S01aoverlayfs`）とプリンターデータ（`S48setup-lava-env`）が初期値から再構築されます。

1. USB メモリーに `full-recover.txt` という名前の空ファイルを作成します
   （`full-recover.txt.txt` も認識します）
2. USB メモリーをプリンターに挿します
3. プリンターを再起動します
4. プリンターは復旧ファイルを削除して、永続化フラグとデバッグフラグを消去します。
   拡張設定をリセット対象としてマークし、再起動します
5. USB メモリーを取り外します

**重要**：完全復旧は拡張設定をすべてリセットし（`[remote_access]` `ssh` を `false` に戻す処理を含む）、永続化された変更とプリンターデータを消去します。通常の `extended-recover.txt` によるリセットで解決しない場合に限り使用してください。

### USB から SSH を再度有効にする {#re-enabling-ssh-via-usb}

`extended-recover.txt` と `full-recover.txt` はどちらも、`extended2.cfg` の `[remote_access]` `ssh` を `false` に戻します。初期設定を完了できないと SSH にアクセスできません。タッチスクリーンや Web インターフェースを使わず、起動時に SSH を有効にするには、次の手順を実行します。

1. FAT32 の USB メモリーに `enable-ssh.txt` という名前の空ファイルを作成します
   （Windows で拡張子が非表示の場合は `enable-ssh.txt.txt` も認識します）
2. USB メモリーをプリンターに挿します
3. プリンターを再起動します
4. 起動中に、`S49extended-config` が次のファイルの `[remote_access]` `ssh` を `true` に設定します。
   対象は `extended2.cfg` です。結果と現在の IPv4 アドレスを `/mnt/udisk/enable-ssh-log.txt` に書き込みます。更新が成功し、読み戻した `[remote_access]` `ssh` が `true` の場合に限り、トリガーファイルを削除します。それ以外の場合は `enable-ssh.txt` が USB メモリーに残り、ログにエラーと対処法 `extended-recover.txt` が記録されます。
5. プリンターはバックグラウンドで Dropbear の応答と IPv4 アドレスの割り当てを最大 90 秒間待ちます。ログの `dropbear` はサービスが応答したかどうかを、`ssh_enable` は設定が適用されたかどうかを示します。USB メモリーを取り外す前に、必ず 2 分間待ってください。

同じ USB メモリーに `enable-ssh.txt` と `extended-recover.txt`（または `full-recover.txt`）を置くと、設定をリセットしつつ、復旧後も SSH を有効にできます。

### SSH でインストールしたカスタム拡張 {#custom-extensions-installed-via-ssh}

上記の復旧手順でリセットされるのは、対応する拡張設定による変更だけです。SSH 経由でサードパーティーの拡張や変更（[helixscreen](https://github.com/prestonbrown/helixscreen) など）をインストールすると、その仕組みの対象外にファイルが書き込まれます。`extended-recover.txt` でも `full-recover.txt` でも元に戻せるとは限りません。こうした変更によってシステムが故障し、復旧が非常に難しくなることがあります。

リスクを理解し、プリンターの復元方法を把握している場合に限り、SSH 経由でカスタム拡張をインストールしてください。異常が起きたら、次の順で復旧を試してください。

1. `extended-recover.txt` — 拡張設定だけをリセットします
2. `full-recover.txt` — 永続化された変更、プリンターデータ、デバッグフラグも
   消去し、再起動します
3. 純正ファームウェアまたは ForgeU1 を書き込み直します（[インストールガイド](install.md) を参照）。
   これを行うのは、どちらの復旧方法でも問題が解消しない場合です

## 関連ドキュメント {#related-documentation}

- [カメラ対応](camera_support.md) — カメラ機能と WebRTC 配信
- [Klipper と Moonraker のカスタム設定の読み込み](klipper_includes.md) — カスタム設定ファイルの追加
- [Klipper の造形フック](klipper_hooks.md) — フックマクロで造形のライフサイクルイベントに応じて処理を実行
- [データの永続化](data_persistence.md) — 永続ストレージの仕組み
- [VPN リモートアクセス](vpn.md) — Tailscale を使って安全にリモートアクセスします
- [Panda Breath チャンバーヒーター](panda_breath.md) — BIQU Panda Breath と Klipper の連携
