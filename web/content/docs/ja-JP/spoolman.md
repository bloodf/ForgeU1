---
title: "Spoolman 連携"
---

# Spoolman 連携 {#spoolman-integration}

[Spoolman](https://github.com/Donkie/Spoolman) を使ってフィラメント情報を自動同期し、スプールを追跡します。

> 初めて設定する場合は、
> [NFC タグと Spoolman の設定ガイド](nfc_spoolman_setup.md)を参照してください。

## 主な機能 {#what-it-provides}

- ID または RFID カードの UID から Spoolman のスプールを特定し、
  付随情報（メーカー、素材、種類、色）をエクストルーダーチャンネルに適用します。
- RFID カードの UID をスプールに自動で紐付けるため、
  登録済みのカードを読み取るだけで、そのフィラメントが設定されます。
- カードから読み込んだスプールは、そのチャンネルを再読み取りしたときに
  タグが見つからなければ解除します。取り外したスプールが画面や使用中の設定に残らないようにするためです。カードがない状態で `SET_SPOOL_ID` から割り当てたスプールや、タグが応答したものの読み取れなかったスプールは保持します。**タグがない場合にスプールの割り当てを解除** で制御します（`extended2.cfg` の `[spoolman]` にある `clear_missing_card`、既定で有効）。
- Moonraker で使用中のスプールを追跡し、造形に応じて
  Spoolman がフィラメントの残重量を更新できるようにします。
- Moonraker のジョブ履歴（`auxiliary_data` の `spool_usage`）にスプール ID ごとの使用量をミリメートル単位で記録します。スプール未割り当てのチャンネルは除外します。この記録で Spoolman のフィラメント残量が二重に差し引かれることはありません。

## スクリーンショット {#screenshots}

**フィラメントマネージャー**（`/filament/`）は、チャンネルごとに公式タグのデータ、ユーザー設定のフィラメント、使用中の Spoolman スプール、RFID タグの生データを照合します。

![フィラメントマネージャー](screenshots/filament-manager.png)

## 有効化 {#enabling}

[ファームウェア設定](firmware_config.md)の Web 画面で **設定 > 連携 > Spoolman 連携** を有効にし、スキームとポート番号を含む Spoolman URL（例: `http://192.168.1.100:7912`）を入力します。停止するには、同じ設定で **無効** を選びます。

## スプールの作成 {#creating-a-spool}

**Spoolman** ダイアログの **作成** タブでは、検出したタグに対応する新しいスプールを作成して割り当てます。スプールが未割り当てで、タグが UID を報告するチャンネルで利用できます。割り当て済みのチャンネルでは、代わりにスプールを割り当ててください。タグにメーカー、素材、色などのデータがあれば、フォームの初期値として使います。空のタグやサードパーティー製タグの場合は、パレットの既定値を基に手入力し、UID で新しいスプールに紐付けます。フィラメント名と密度は手動で編集するまで、選択した素材、サブタイプ、色に従います。**ユーザー** と同じパレットを使い、直径、密度、温度は **詳細設定** にあります。

![検出したタグの情報が入力された作成タブ](screenshots/filament-manager-spoolman-create-spool.png)

送信時に UID の紐付け先を再確認します。タグがすでにスプールに紐付いていれば、重複して作成せずに既存のスプールを割り当てます。[ネイティブタグ](#card-uid-storage)の場合は作成直後に新しいスプールにタグを紐付けます。それ以外の場合は `card_uids` に保存します。

## スプールの割り当て {#assigning-a-spool}

カードの **Spoolman** ボタンで開く **割り当て** タブには、スプールごとに登録済みのカード UID が表示されます。そのエクストルーダーに割り当て済みのスプールが最初に表示され、続いて検出したタグとメーカー、素材、種類、色が一致するスプールが **スプールの候補** に並びます。スプールに 2 枚目のタグを登録する場合や、空のタグを既存のスプールに紐付ける場合に使います。カードの Spoolman バッジにカーソルを合わせると、登録されている UID が表示されます。

![候補のスプールが先頭に表示された割り当てタブ](screenshots/filament-manager-spoolman-suggested-spools.png)

## カード UID の保存先 {#card-uid-storage}

SpoolLink は、RFID カードとスプールの紐付けを 2 種類の保存先のいずれかに記録します。ファームウェア設定の **Spoolman タグの保存先** で選択します。この項目は Spoolman 連携を有効にすると表示されます。ネイティブタグは実験的な機能です。

- **カード UID**（既定） - スプールの追加フィールド `card_uids` を使います。
  すべての Spoolman バージョンと[下記](#apps)のすべてのアプリに対応します。
- **Spoolman ネイティブタグ** - Spoolman の NFC/RFID タグを使い、スプールの
  **Tags** 欄に表示されます。Spoolman v0.27.0 以降とネイティブタグに対応するアプリが必要です。[非対応のアプリ](#not-supported-apps)ではスプールを検索できなくなります。

切り替えると、既存の紐付けをすべて新しい保存先へ移し、元の保存先から削除します。この間、Moonraker は停止します。複数のスプールに登録されているカードや、移行できなかったカードは元の場所に残して報告します。Spoolman で修正した後、ファームウェア設定のトラブルシューティングで **Spoolman タグの移行を再試行** を実行してください。ネイティブタグへの移行時に、別のスプールへタグとして登録済みのカードは、タグ側の紐付けが新しいため `card_uids` の項目を削除します。フィラメントマネージャーも同じ保存先を使います。

設定は `extended2.cfg` の `[spoolman]` セクションに `tag_store`（`card_uids` または `native`）として保存されます。手動で編集すると、紐付けを移行せずに保存先だけが切り替わります。

## カードのキャッシュ {#card-cache}

SpoolLink は、読み取ったカードごとに最後に特定したスプールを `/oem/printer_data/config/extended/spoollink/<UID>.json` に保存します。カードを読み取ったときに Spoolman に接続できない場合だけ、このキャッシュを使用します。

使われなくなったカードを永久に残さないよう、キャッシュには有効期限があります。書き込みから 14 日間経過した項目を削除します。

**経過日数は Spoolman の時計を基準にします。** プリンターの時計は、NTP に接続できない場合や電池で保持する時計がない場合に、時刻がずれたり同期されなかったりします。その時計を使うと、項目を早く削除しすぎたり、いつまでも保持したりするおそれがあります。Spoolman は応答ごとに `Date` ヘッダーで時刻を返し、SpoolLink はその時刻を使います。

- 読み取りに成功するたびに、そのカードの項目を上書きし、ファイルの
  更新時刻（`mtime`）を応答に含まれる Spoolman の時刻に設定します。時刻の設定に失敗しても、項目は書き込みます
- 新しい日（Spoolman の UTC 日付）の最初の応答で期限切れの処理を開始し、
  14 日より古い項目を削除します。Klippy の準備が整うと、SpoolLink が Spoolman に時刻（`GET /api/v1/info`）を問い合わせるため、初回の処理はカードの読み取りを待ちません。以後は日付が変わった後、最初に Spoolman に届いた読み取りで次の処理を開始するため、何日も稼働するプリンターでもキャッシュが整理されます
- 期限切れの処理は Spoolman の応答やカードの読み取りを待たず、
  キャッシュ項目の書き込みと同時には実行されません。Spoolman に接続できない間は何も削除しません。Klippy の準備が整った時点で Spoolman が稼働していなければ、Spoolman に届く最初の読み取りで処理が始まります
- 更新後の初回処理では、既存項目の `mtime` を
  Spoolman の時刻に合わせるだけです。14 日間の期限はその時点から数えます。処理済みであることはキャッシュディレクトリのマーカーファイル `.spoolman-time` に記録されます。`mtime` を設定できない項目は警告を出してスキップし、残りの処理を続けます
- 応答の `Date` ヘッダーを使用できない場合（プロキシーが
  削除する場合など）は、期限切れの項目を削除せず、キャッシュをそのまま保持します

**Spoolman のカードキャッシュを整理** が有効な場合（既定）、Klipper の準備が整うたびに SpoolLink がキャッシュを Spoolman と照合します。紐付け先のスプールが変わった項目を書き直します。スプールのアーカイブやタグの移動などでカードを参照する有効なスプールがなくなると、そのカードの項目を削除します。これにより、Spoolman に接続できない間にカードが古いスプールとして認識されることを防ぎます。複数のスプールに登録されたカードはそのまま残します。Spoolman を読み取れない場合や、1,000 件以上のスプールが返る場合は何も変更しません。設定は `extended2.cfg` の `[spoolman]` セクションにある `cache_reconcile` です。

14 日間読み取っていないカードはキャッシュから削除されます。次に読み取ったときに Spoolman に接続できなければ、オフラインでスプールを特定できません。

## フィラメントデータ {#filament-data}

SpoolLink は Spoolman のフィラメントのメーカー、素材、種類、色をエクストルーダーチャンネルに適用します。

### 種類 {#variant}

フィラメントの追加フィールド `variant` でサブタイプを設定します。空欄の場合、Snapmaker のフィラメントには `Basic` を使い、それ以外のメーカーでは空欄のままにします。Snapmaker のフィラメントでもサブタイプを空欄にするには、`-` または `none` を入力します。

**タグのサブタイプを保持** が有効な場合（既定）、`variant` が空欄で、読み取ったタグにサブタイプが保存されていれば、その値を使います。`variant`、`-`、`none` が指定されていれば、引き続きそちらが優先されます。設定は `extended2.cfg` の `[spoolman]` セクションにある `keep_tag_subtype` です。

### 色 {#colors}

プリンターが保持できるのは 5 色までです。Spoolman のフィラメントにそれ以上の色がある場合は省略されます。

**Spoolman の透明度とグラデーション** が有効な場合（既定）、さらに次の 2 つの値を適用します。

- **透明度。** Spoolman は色を `RRGGBB` または `RRGGBBAA` として保存し、
  末尾 2 桁にアルファ値を入れます。これは `ALPHA` として適用されます。6 桁の色は不透明（`0xFF`）です。プリンターはフィラメントごとに 1 つのアルファ値しか持たないため、多色フィラメントでは最初の色のアルファ値を使います。
- **多色の方向。** Spoolman の `multi_color_direction` が次の値を設定します。
  `MULTI_MODE`: `coaxial` の場合は `1`（グラデーション）、`longitudinal` または未設定の場合は `0`（分割）です。

無効にすると、`ALPHA` は `0xFF`、`MULTI_MODE` は `0` になります。設定は `extended2.cfg` の `[spoolman]` セクションにある `extended_colors` です。

## タグの重複防止 {#duplicate-tag-guard}

RFID リーダーが隣のスロットのスプールからタグを読み取ることがあります。**Spoolman タグの重複防止** が有効な場合（既定）、SpoolLink はすでに別のツールヘッドにあるタグを無視して警告を記録し、先に認識したスプールが二重に割り当てられるのを防ぎます。スプールを移した後は、元のツールヘッドの割り当てが解除されるとタグが認識されます。手動での割り当ては制限されません。

この機能は SpoolLink の割り当てに適用されます。タグ自体に保存されたフィラメント情報は Klipper が適用し、除外の対象になりません。

同じタグで 1 つのスプールを複数のツールヘッドに割り当てるには、無効にしてください。設定は `extended2.cfg` の `[spoolman]` セクションにある `duplicate_uid_guard` です。

## Fluidd でスプールを選ぶ {#selecting-a-spool-in-fluidd}

Fluidd または Mainsail の Spoolman パネルでスプールを選ぶと、Moonraker の使用中のスプールが設定されます。既定では、SpoolLink がそれを使用中のツールヘッドのスプールに戻します。

**Fluidd で選んだスプールを割り当てる** を有効にすると（既定は無効）、`SET_SPOOL_ID` と同様に、選んだスプールが使用中のツールヘッドに割り当てられます。フィラメント情報が適用され、そのツールヘッドにあるタグがスプールに紐付きます。

- ツールヘッドに割り当て済みのスプールは、別のツールヘッドに割り当てられません
- 使用中のスプールを解除しても、ツールヘッドの割り当ては解除されません。
  `SET_SPOOL_ID SPOOL_ID=0` またはフィラメントマネージャーを使用してください
- スプールを割り当てられない場合、使用中のスプールは元の
  ツールヘッドのスプールに戻り、エラーが `moonraker.log` に記録されます

設定は `extended2.cfg` の `[spoolman]` セクションにある `fluidd_assign` です。

## 保管場所の同期 {#location-mirroring}

**設定 > 連携** で **Spoolman にスプールの場所を反映** を有効にすると（既定は無効）、SpoolLink はスプールを装着したツールヘッドに合わせて、Spoolman の各スプールの保管場所を更新します。

- エクストルーダー `T<n>` にスプールを装着すると、Spoolman の保管場所が
  `<printer> T<n>` に設定されます。以前の保管場所は手動設定したものも含めて上書きします。OrcaSlicer を閉じた状態でプリンターから直接タグを読み取った場合も、Spoolman や対応アプリの保管場所欄にスプールの実際の場所が表示されます。
- スプールを外すときは、保管場所がまだそのツールヘッド
  （`<printer> T<n>`）を指している場合に限り、保管場所を消去します。「引き出し」や棚、別のプリンターのスロットなど、手動で設定した保管場所は保持します。
- どのスプールがどのツールヘッドにあるかは引き続き `print_task_config.filament_spool_id` から
  取得します。この機能が書き込むのは Spoolman の保管場所欄だけです。Spoolman への書き込みが失敗しても記録するだけで、紐付けを中断しません。
- Spoolman に再接続すると、装着中のスプールの保管場所を
  書き込み直します。切断中に取り外したスプールには以前の保管場所が残ります。

プリンター名の既定値はプリンターのホスト名です。有効化時に別の名前を入力するか、ホスト名に戻す場合は空欄にします。名前は `extended2.cfg` の `[spoolman]` に `printer_name` として保存されます。この機能はプリンターの Moonraker 内で動くため、RFID の読み取り、`SET_SPOOL_ID`、OrcaSlicer からの紐付けのいずれにも適用されます。OrcaSlicer 用の u1control プラグインも同じ機能を選べますが（[bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)）、OrcaSlicer が開いている間だけ動作します。

## アプリ {#apps}

ForgeU1 と Spoolman と連携する OrcaSlicer プラグインや周辺機器（`u1control`、`spooler`、`orca_print_calculator`、`spoolancer`）は、[連携プラグインとツール](plugins.md)を参照してください。

以下は SpoolLink に対応するコミュニティ製アプリです。フィラメントを装着すると、タグの読み取りでスプールが自動で特定されます。Spoolman ネイティブタグに対応しないアプリは[非対応アプリ](#not-supported-apps)に分けてあります。

| アプリ | 作者 | プラットフォーム | 読み取り | SpoolLink 対応 | 旧形式のスプール | Spoolman タグ | ソース | 作者を支援 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android（[リリース](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest)、またはソースからビルド） | OpenSpool、任意のタグの UID（NTAG、Mifare Classic） | リファレンス実装。UID でタグをスプールに紐付け、OpenSpool タグの情報を初期値として入力します | ✅（注記参照） | ✅（注記参照） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps)（GPL-3.0） | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS（[リリース](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest)の IPA を AltStore などでサイドロード。ソースからのビルドには NFC の権限を取得できる有料の Apple Developer アカウントが必要） | OpenSpool、任意のタグの UID（NTAG のみ。iOS では Mifare Classic 非対応） | リファレンス実装。UID でタグをスプールに紐付け、OpenSpool タグの情報を初期値として入力します | ✅（注記参照） | ✅（注記参照） | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps)（GPL-3.0） | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool、Bambu Lab、Snapmaker、QIDI、Anycubic、Elegoo、Creality（メーカー形式を解析して入力。Bambu Lab と Creality はブランドごとのキーが必要）。紐付けには任意のタグの UID を使用可能 | スプールとタグの紐付け、作成と同時の紐付け、複数タグの登録、メーカー製タグの紐付け | ✅（注記参照） | ✅（注記参照） | [GitHub](https://github.com/ni4223/SpoolPainter)（GPL-3.0） | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 紹介コード: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight ベータ版](https://testflight.apple.com/join/Y4BmejQk)、またはソースからビルド） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE、任意のその他のタグの UID（Mifare Classic を含む） | タグの UID でスプールに紐付けます。Mifare Classic など、データを読み取れないタグも UID だけで登録できます | – | ✅（注記参照） | [GitHub](https://github.com/marko-p/SpoolKid)（AGPL-3.0、注記参照） | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android（[リリース](https://github.com/GeorgHo/SpoolStudio/releases/latest)） | OpenSpool、Bambu Lab（ユーザーがキーを提供）、旧形式の Spool Studio タグ（変換用）、任意のタグの UID | NFC カードの UID でタグをスプールに紐付けます。paxx12 互換の OpenSpool タグを書き込み、プリンターが報告するツールヘッドの状態を表示します | ✅（注記参照） | ✅（注記参照） | [GitHub](https://github.com/GeorgHo/SpoolStudio)（MIT） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | 書き込み時と読み取り時に UID でタグをスプールに紐付け、`card_uids` と、Spoolman 0.27.0 以降ではネイティブタグにも保存します。paxx12 互換の OpenSpool タグを書き込めます。スプールごとに複数のタグを登録でき、別のスプールにタグを再利用すると UID の紐付け先が変わります | ✅（注記参照） | 作者によると ✅（注記参照） | 非公開 | — |

### 非対応アプリ {#not-supported-apps}

以下のアプリは Spoolman ネイティブタグに対応せず、紐付けを `card_uids` にのみ保存します。[カード UID の保存先](#card-uid-storage)が **カード UID**（既定）のときだけ動作し、**Spoolman ネイティブタグ** に切り替えるとスプールが見つからなくなります。

| アプリ | 作者 | プラットフォーム | 読み取り | SpoolLink 対応 | 旧形式のスプール | Spoolman タグ | ソース | 作者を支援 |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows、Linux（デスクトップ、ACR122U USB NFC リーダー、[リリース](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)） | OpenSpool（NTAG）、Mifare Classic は UID のみ | タグをスプールに紐付けます（各スプールにつき最大 2 枚） | ✅（注記参照） | **非対応**（`card_uids` のみ） | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger)（MIT） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | セルフホスト（Windows、[リリース](https://github.com/MKloberg/3dmrp/releases/latest)）、スマートフォンは Android の Chrome 経由 | 任意のタグの UID（Web NFC で読み取って選択。データの解析はなし） | プリントファーム管理。タグとスプールの紐付け、NFC 読み取りによる選択、AFC レーン制御、U1 タッチスクリーンのミラー表示 | –（注記参照） | **非対応**（`card_uids` のみ） | [GitHub](https://github.com/MKloberg/3dmrp)（ソースあり、ライセンスなし） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### アプリの注記 {#app-notes}

- **旧形式のスプール** は、アプリが旧形式のタグを SpoolLink の紐付けに変換することを示します。
  SpoolLink より前にタグ付けしたスプールも引き続き認識できます。
  - **SpoolLink アプリ**（Android と iOS）— 読み取ったタグに
    OpenSpool の `spool_id` があれば、そのスプールに自動で紐付けます。
  - **SpoolPainter** — 読み取ったタグに OpenSpool の `spool_id` があれば、
    スプールを特定し、紐付け直すかを確認します。
  - **SpoolTagger** — 起動時に Spoolman ライブラリ全体を
    一括で移行します。
  - **FilaSpool** — OpenSpool、OpenPrintTag、OpenTag3D のタグを読み取ります。
    読み取ったタグに、Spoolman と連携済みのスプールを示す `spool_id` があれば、
    そのスプールに UID を登録します。以前書き込んだタグを
    書き直す必要はありません。`spool_id` がないタグ（OpenTag3D を含む）は
    フィラメント情報の読み取りだけを行い、紐付けは行いません。
  - **3DMRP** — v0.8.1 から現行の形式で書き込みます。それ以前の紐付けは
    次に読み取ったときに更新されます。
  - **Spool Studio** — v3 は、このアプリが SpoolLink 対応前の
    スプール ID 形式で書き込んだタグを確認後に変換します。SpoolLink 導入前の
    ファームウェア向けに、安定版の v2 も引き続き入手できます。
- **Spoolman タグ** は、アプリが Spoolman のネイティブ NFC/RFID タグ
  （Spoolman v0.27.0 以降）を読み書きできることを示します。[カード UID の保存先](#card-uid-storage)が **Spoolman ネイティブタグ** でも動作します。特記がない限り、アプリとプリンターで保存先をそろえてください。プリンターは 1 つの保存先しか読み取りません。
  - **SpoolLink アプリ**（Android と iOS）— v0.2.0 から、**Settings → Tag
    Storage** で **Card UIDs**（既定）または **Spoolman native tags** を選びます。
    選んだ保存先だけを読み書きします。
  - **SpoolPainter** — v2.5.0 から、**Settings → Spoolman tag storage** で
    **カード UID**（既定）または **Spoolman のネイティブタグ（実験的）** を選びます。選んだ
    保存先だけを読み書きします。切り替えると、新しい保存先に紐付けをコピーし、
    元の紐付けも保持します。
  - **SpoolKid** — v0.24 から 2 つの保存先を個別に切り替えられます。読み取り時は
    ネイティブタグが優先され、設定画面で保存先の間で紐付けをコピーできます。
    v0.37 からはプリンターが読み取る保存先を有効にし、そこへ紐付けをコピーします。
  - **Spool Studio** — v3.1.0 から対応します。v3.1.3 からはサーバーごとの設定で
    両方の保存先（既定。読み取り時はネイティブタグが優先）、
    `card_uids` のみ、またはネイティブタグのみを選べます。設定画面で `card_uids` の紐付けを
    ネイティブタグにコピーすることもできます。
  - **FilaSpool** — Spoolman v0.27.0 以降では両方の保存先に書き込むので、
    プリンターのどちらの設定でも動作します。これは作者の説明です。
    ソースが非公開のため、確認できていません。
- **ソース**: FilaSpool を除くすべてのアプリは、最新版の
  ソースを公開しています。
  - **SpoolKid** — v0.9 までは MIT ライセンスで公開し、その後は非公開で開発していました。
    v0.34（2026 年 11 月）から AGPL-3.0 でソースを再公開しています。
  - **3DMRP** — リポジトリは公開されていますが、ライセンスファイルはありません。
- 3DMRP は Android で Chrome ベースのモバイル NFC クライアントを使います（Web NFC
  API）。プリントファームのサーバー自体は Windows でのみ動作します。
- フィラメント情報（素材、色、温度）をタグに書き込むアプリは、
  [RFID の形式とリーダーの設計](design/rfid.md#apps)に掲載されています。

## 外部リーダー {#external-readers}

コミュニティ製のハードウェアリーダーは、検出したタグをプリンター内蔵リーダーと同じ `filament_detect/set` Webhook に送信します。UID から Spoolman のスプールを特定するには、データを読み取れないタグも含め、検出したすべてのタグの UID を報告する必要があります。[OpenRFID](design/rfid.md#enabling-openrfid) もタグを解析できない場合は UID だけを報告します。`info` を含まない呼び出しでは、スロットに登録済みのカードを保持します。スロットを空にするには、空の `info` と `"clear": 1` を送信します。[設定時の動作](design/filament_detect.md#set-semantics)を参照してください。

| プロジェクト | 作者 | SpoolLink 対応 | ソース | 作者を支援 |
|---------|--------|--------------------|--------|---------------------|
| 外部 - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 一部対応。内容が有効な OpenSpool JSON の場合だけタグを報告します。読み取り不能なタグ、空のタグ、メーカー独自形式のタグは報告しないため、UID でスプールを特定できません | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader)（MIT） | — |
| 外部 - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 対応。既定の「UID のみ」モードでは、検出したすべてのタグの UID を報告します。OpenSpool の付随情報も送信する完全読み取りモードに切り替えられますが、その場合は有効な OpenSpool 形式以外のタグは読み飛ばします | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader)（CC BY-NC 4.0） | — |

両リーダーのハードウェアと設定の詳細は [RFID の形式とリーダーの設計](design/rfid.md#readers)にあります。

## G-code コマンド {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

エクストルーダーチャンネルに Spoolman のスプールを割り当てます。チャンネルの RFID カードの UID を読み取り、スプールに紐付け（以後の読み取りで自動認識できるようにし）、チャンネルにフィラメント情報を適用します。

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| パラメーター | 既定値 | 説明 |
|-----------|---------|-------------|
| `LANE` | — | レーン名（例: `E0`）。[AFC-Lite](afc-lite.md) が有効なら AFC-Lite で解決し、無効なら名前自体から判断します |
| `CHANNEL` | — | エクストルーダーチャンネルの番号（`0`～`3`）。`LANE` の代わりに使います |
| `SPOOL_ID` | `0` | Spoolman のスプール ID。`0` は割り当てを解除し、チャンネルのカードと Spoolman の紐付けを削除します。次回読み取っても再割り当てされません |

このマクロは Spoolman 連携が提供します。AFC-Lite の有無にかかわらず、Spoolman が有効なら利用できます。AFC-Klipper-Add-On がインストールされている場合（Klipper の `extras` に `AFC_utils.py` がある場合）は、独自の `SET_SPOOL_ID` があるため、このマクロは追加しません。

G-code のため、フィラメントのロードなど、実行中のコマンドを待ちます。[割り当てエンドポイント](#assign-endpoint)では待機しません。

## 割り当てエンドポイント {#assign-endpoint}

`POST /server/spoollink/assign`（JSON-RPC の `server.spoollink.assign`）は、G-code を使わずに `SET_SPOOL_ID` と同じ処理を行うため、エクストルーダーがロード中でも使えます。フィラメントマネージャーが使用します。

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| パラメーター | 既定値 | 説明 |
|-----------|---------|-------------|
| `channel` | — | エクストルーダーチャンネルの番号（`0`～`3`） |
| `spool_id` | — | Spoolman のスプール ID。`0` は割り当てを解除し、カードとの紐付けを削除します |
| `card_uid` | `""` | 16 進数で表した RFID カードの UID。空の場合はチャンネル上のカードを使用します |

スプールの適用後、`channel`、`spool_id`、使用した `card_uid` を返します。失敗時はエラーを返します。`SET_SPOOL_ID SPOOL_ID=0` と違い、割り当て解除時にエクストルーダーの流量キャリブレーションはリセットされません。

スプールが存在する必要があります。Spoolman が要求したスプールを返さない場合、カードが別のスプールに紐付いていても何も適用しません。

## スプールの割り当て解除ログ {#spool-drop-log}

ツールヘッドのスプールの割り当てが解除される理由を調べるには、**Spoolman スプールの割り当て解除を記録** を有効にします（`extended2.cfg` の `[spoolman]` セクションにある `log_spool_drops`、既定は無効）。ツールヘッドのスプール ID が `0` に変わるたびに、Klipper の再起動を挟んだ場合も、`moonraker.log` に 1 行記録します。

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` はチャンネル（`0`～`3`）、`spool_id` は以前のスプールです。ほかの値は割り当て解除時点のものです。

## トラブルシューティング {#troubleshooting}

### Fluidd で Spoolman のリアルタイム更新が動作しない {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd に「Live updates from Spoolman aren't working」と表示され、Spoolman は `Refused a websocket handshake from an untrusted origin` を記録します。この更新ではブラウザーが Spoolman に直接接続し、Spoolman が別のアドレスから配信されたページを拒否します。

Spoolman の環境変数 `SPOOLMAN_CORS_ORIGIN` に、`http://` を含む Fluidd または Mainsail のアドレスを設定し、Spoolman を再起動します。複数のアドレスはカンマで区切ります。

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` はすべてのアドレスを許可します。アクセスしたどの Web サイトからでも Spoolman のデータを読み取り、変更できるようになります。信頼できるネットワークでのみ使用してください。[#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703)を参照してください。

## 既知の競合 {#known-conflicts}

- **SpoolLink 導入前の Spoolman マクロが残っている。** SpoolLink への切り替え前に
  Spoolman を手動で設定していた場合（`CHANGE_SPOOL` などのマクロを含む、コミュニティ製の `spoolman_multi_tool` 形式の Klipper 設定を使っていた場合など）、その設定ファイルが連携機能と競合します。次のようなエラーが出て、Klipper が起動しないことがあります。

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  ここで Spoolman を有効にする前に、古い設定ファイルの名前を変える（末尾に `.bak` を付けるなど）か、ファイルを削除してください。報告事例と回避策は [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479)を参照してください。

## 制限事項 {#limitations}

- プリンターから HTTP で Spoolman に接続できる必要があります。
- スプールの作成と RFID の割り当てには、Spoolman の現行 v1 API が必要です。
- UID の紐付け先を確認する際は、SpoolLink と同じく候補の上限を 1,000 スプールとします。
- 読み取ったカードがスプールに紐付いていない場合は、
  `moonraker.log` にのみ記録し、Klipper コンソールには表示しません。

通信形式、カスタムフィールド、コンポーネント間のデータの流れは[設計ノート](design/spoolman.md)を参照してください。`spool_id` を表示する AFC レーンの状態については [AFC-Lite](afc-lite.md) を参照してください。
