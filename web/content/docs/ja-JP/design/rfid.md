---
title: "RFID の形式とリーダーの設計"
---

# RFID の形式とリーダーの設計 {#rfid-format--reader-design}

Snapmaker U1 はスプールの RFID タグを読み取り、フィラメントの属性を自動で検出します。フィーダーへのロード時にタグを読み取り、フィラメントを外すとデータが消去されます。

**ファームウェアの対応状況:**
- **純正:** Snapmaker 独自形式の Mifare Classic 1K
- **拡張:** OpenSpool、OpenRFID、または外部リーダー経由でカスタムタグに対応

OpenSpool のデータ形式と各フィールドは、[OpenSpool 形式の設計](openspool.md)を参照してください。

## リーダー {#readers}

検出方式やハードウェアリーダーごとに認識できるタグを示します。

| リーダー | 作者 | ハードウェア | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | 支援 |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker（内蔵、既定） | [Snapmaker](https://github.com/Snapmaker) | 内蔵 | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | 内蔵 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| 外部 - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | 外部（ESP32-C3 + PN532） | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| 外部 - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | 外部（ESP32-C3 + PN532、ブラウザーから書き込み可能、[造形用ケース](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1)あり） | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**注記:**

- **SpoolLink** 対応とは、タグの内容を解析できない場合でも（不明な形式、暗号化済み、空のタグなど）、
  リーダーがタグの UID をプリンターに報告し、[SpoolLink](../spoolman.md#apps) が UID の紐付けからスプールを特定できることです。
- Bambu と Creality では暗号鍵を指定する必要があります（下記の
  [Bambu / Creality スプールの設定](#enabling-openrfid)を参照）。
- 外部リーダーはドライボックスなどプリンターの外に設置し、
  ネットワーク経由で U1 にタグを通知します。使用するには、RFID 検出方式を **外部** に設定してください。ライセンスは wasikuss が MIT、baze が CC BY-NC 4.0 です。

## アプリ {#apps}

以下は、フィラメントタグを作成して書き込むコミュニティ製アプリです。最も手早い方法は PrintTag-Web です。Android の Chrome で開き、フィラメント情報を入力し、NTAG215 または NTAG216 のタグをスマートフォンにかざします。JSON の NDEF（MIME タイプ `application/json`）を書き込めるアプリなら、ほかのものも使えます。

| アプリ | 作者 | プラットフォーム | 読み取り | 書き込み | メーカーのタグ | ソース | 支援 |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android（[Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)） | OpenSpool | OpenSpool（U1 のすべての拡張フィールドを含む） | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID)（ソース） | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)） | OpenSpool | OpenSpool | Bambu、Snapmaker、QIDI、Anycubic、Elegoo、Creality | [GitHub](https://github.com/ni4223/SpoolPainter)（GPL-3.0） | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker 紹介コード: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS（[TestFlight ベータ版](https://testflight.apple.com/join/Y4BmejQk)、ソースからビルド） | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE。Mifare Classic と未対応のタグは UID のみ | OpenSpool、OpenTag3D、ELEGOO、Anycubic ACE | ELEGOO、OpenTag3D、Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid)（AGPL-3.0） | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool アプリ](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android、iOS | OpenSpool（基本フィールド） | OpenSpool（基本フィールド） | – | [GitHub](https://github.com/spuder/OpenSpoolMobile)（ソース） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android（Chrome、Web NFC） | OpenSpool、OpenPrintTag | OpenSpool、OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web)（ソース） | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android（[Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)）、iOS（[App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)） | OpenPrintTag、OpenTag3D、OpenSpool、任意の NDEF | OpenPrintTag、OpenTag3D、OpenSpool、任意の NDEF | – | 非公開 | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows、macOS、Linux（デスクトップ、ACR122U USB NFC リーダー推奨） | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager)（MIT） | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android（[Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)）、iOS（[App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)） | TigerTag | TigerTag | – | 非公開 | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS（[App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag | - | 非公開 | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS（[App Store](https://spoolflux.dingdongclick.de/)） | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | OpenPrintTag、OpenTag3D、OpenSpool、TigerTag、Anycubic ACE | - | 非公開 | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS（[App Store](https://apps.apple.com/us/app/filaspool/id6762657898)）、Android（[Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)） | OpenSpool、OpenPrintTag、OpenTag3D | OpenSpool（`spool_id` と `subtype` を含む） | – | 非公開 | — |

**注記:**

- U1 でカスタムタグを読み取れるのは、ForgeU1 または上流の拡張ファームウェアを使用している場合だけです。
- PrintTag-Web には Android の Chrome（Web NFC API）が必要です。iOS、デスクトップ版 Chrome、
  その他のブラウザーではタグを読み書きできません。
- 既存のタグの種類と NDEF レコードを確認するには **NFC Tools** を使います。
- タグを Spoolman のスプールにも紐付けられるアプリは、
  [Spoolman 連携](../spoolman.md#apps)に掲載されています。

## OpenRFID を有効にする {#enabling-openrfid}

OpenRFID は Snapmaker 内蔵のフィラメントタグ検出に代わる方式で、[OpenRFID](https://github.com/suchmememanyskill/OpenRFID) プロジェクトを基にしています。複数のメーカーのタグ付きスプールに対応します。

有効にするには、[ファームウェア設定](../firmware_config.md)の Web 画面で **Snapmaker コンポーネント > フィラメント検知** を開き、**OpenRFID** または **OpenRFID（メーカーを汎用に固定）** を選びます。

- **OpenRFID** - ブランドと種類でフィラメントを識別します。Snapmaker Orca が認識しないスプールは、Snapmaker Orca に表示されません。
- **OpenRFID（メーカーを汎用に固定）** - OpenRFID と同じですが、メーカーを Generic として扱うため、スプールが常に Snapmaker Orca に表示されます。
- **外部** - 内蔵リーダーを完全に無効にします。[外部リーダー](#readers)を使う場合に選びます。

| 方式 | 既定で有効 | 備考 |
|--------|-------------------|---------|
| Bambu | いいえ | 追加設定が必要（下記参照） |
| Creality | いいえ | 追加設定が必要（下記参照） |
| Anycubic | はい | - |
| Snapmaker | はい | - |
| Elegoo | いいえ | Elegoo の RFID タグ付きスプールは読み取りが不安定 |
| [OpenSpool](https://openspool.io/) | はい | - |
| [OpenTag3D](https://opentag3d.info/) | はい | - |
| TigerTag | はい | 完全にオフラインで動作 |
| Qidi | はい | - |
| [SpoolEase](https://spoolease.io/) | いいえ | NTAG NDEF タグ。使用するにはプロセッサーを有効化 |

**Bambu / Creality スプールの設定**

Bambu と Creality のタグ付きスプールには認証鍵が必要です。OpenRFID のユーザー設定ファイルに追加します。

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

**Bambu** のスプールの場合:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bambu の「Support」スプールは、タグに記録されたベース素材（`PETG`、`ABS`、`PA`、`PLA` のいずれか）とサブタイプ `Support` でロードされます。素材名がなければ `PLA` を使います。

**Creality** のスプールの場合:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

編集後にプリンターを再起動します。

**既定で無効なタグ方式を有効にする**

一部のタグ形式は、読み取りが不安定などの理由で既定では無効です。有効にするには、`/oem/printer_data/config/extended/openrfid_user.cfg` でタグプロセッサーの行頭にある `#` を削除します。

```
# [elegoo_tag_processor]
```

[SpoolEase](https://spoolease.io/) タグ（NTAG NDEF）にも対応していますが、既定では無効です。使用するには、同じファイルにプロセッサーを追加します。

```ini
[spoolease_tag_processor]
```

## RFID ホルダーの対応付け {#rfid-holder-mapping}

**フィラメント検知** の 4 つのタイルには、正面（タッチスクリーン側）から見た物理スプールホルダーと、各ホルダーに割り当てられたツールヘッドが表示されます。ホルダーを 2 つ選んで交換後の割り当てを確認し、**入れ替えを適用** を選びます。各ツールヘッドにはホルダーが 1 つずつ割り当てられます。ページが割り当てを再取得するまで、操作は無効になります。設定を保存したもののサービスの再起動に失敗したとログに出た場合は、ページを再読み込みし、造形前にプリンターを再起動してください。もう一度入れ替えると元に戻ります。

割り当ては `extended2.cfg` に保存され、選択した検出方式や multiACE モードとは独立しています。

- **Snapmaker:** ツールヘッドへの読み取り要求は、割り当てられた物理ホルダーを読み取り、
  結果をそのツールヘッドに保存します。
- **OpenRFID:** 自動生成したリーダースロットの設定により、選択した物理アンテナを
  割り当て先のツールヘッドに対応させます。この設定は `openrfid_user.cfg` の後に読み込まれるため、ファームウェア設定の割り当ては、同ファイルの独自の `slot_0_reader` ～ `slot_3_reader` セクションより優先されます。タグプロセッサーのキーなど、OpenRFID のほかの設定には影響しません。
- **外部:** **外部リーダーのチャンネル** は、検出方式で「外部」を選んだ場合だけ
  表示されます。外部リーダーは通常、API の `channel` フィールドに対象のツールヘッドを送るため、既定ではその動作を維持します。外部リーダーがホルダー番号を送る場合にのみ **物理ホルダー（対応付けを適用）** を選びます。

割り当てを変更すると設定を保存し、Klipper を再起動します。OpenRFID が有効なら、OpenRFID も再起動します。変更は造形を実行していないときに適用してください。

## RFID リーダーの出力 {#rfid-reader-power}

どの設定を使うかは[ガイド](../firmware_config.md#rfid-reader-power-slots-3-and-4)を参照してください。

スロット 3 と 4 はリーダーチップを共有します。スロット 1 と 2 も同様です。異なるのはコイルの選択だけなので、スロット 3 を選んだ状態でもスロット 4 のコイルが同スロットのタグを起動し、本来のタグと応答が衝突したり、代わりに応答したりすることがあります。[#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) では、スロット 4 のタグ付きスプールがスロット 3 に影響し、NTAG、Mifare Classic（Bambu Lab）、Snapmaker のタグで発生しました。スプールのハブ側にタグがある状態では逆方向の影響は見られませんでしたが、スロット 3 に Snapmaker のスプールがある状態でスロット 3 だけの出力を下げると、スロット 4 で読み取れなくなりました。そのため、両方の出力を同時に下げます。報告されたのはスロット 3 と 4 のみです。

`reduced` はスロット 3 と 4 の純正オプション `rf_power` を `low` に設定します（最大出力の約 4 分の 1。CWGsP 0x10、CWGsN 0x4 は実機で動作が報告された値です）。`stock` では変更しません。Snapmaker と OpenRFID の検出に適用し、`extended2.cfg` に保存します。

```ini
[rfid_power]
slot34: reduced
```

未設定または無効な値は `stock` として扱います（警告を記録します）。Klipper の起動時に、`extended/klipper/rfid_slot34_reduced.cfg` を保存済みの低出力設定へリンクするか（Snapmaker 検出のみ）、削除します。OpenRFID で出力を下げる場合、左右をまたいで入れ替えた後でも、物理ホルダー 3 と 4 に割り当てたツールヘッドに出力設定を適用します。この設定は `openrfid_user.cfg` より先に読み込むため、独自の出力値が引き続き優先されます。

ファームウェア 2.2.0 以降、Klipper の `[fm175xx_reader]` にはチャンネルごとの `rf_power` オプション（`max`、`high`、`medium`、`low`）があります。`reduced` は `soc_ch_2_rf_power`（スロット 3）と `soc_ch_1_rf_power`（スロット 4）を `low` に設定します。純正設定ではすべてのチャンネルを `max` にします。ただし `printer_v2.cfg` ではスロット 3 を `medium` に設定します。そのため、このボードで Snapmaker 検出を使うと、`stock` はスロット 3 に対して `medium` を意味します。OpenRFID のリーダーはこれらのオプションを読み取らず、`stock` では最大出力を使います。

詳細設定: Snapmaker 検出では、`extended/klipper/` に `rfid_slot34_reduced.cfg` より後に並ぶ名前の独自ファイルを置くと、個々の値を上書きできます。例は `[fm175xx_reader]` の `soc_ch_2_rf_power: medium` です。OpenRFID では `openrfid_user.cfg` の `[gpio_enabled_rfid_reader slot_N_reader]` に `cw_gsp` / `cw_gsn` を設定します。

## 手動操作用コマンド {#manual-commands}

- タグを読み取る: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- タグデータを消去する: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- 現在のタグを確認する: `FILAMENT_DT_QUERY CHANNEL=<n>`
- タグを識別または書き込む: [タグへの書き込み](#writing-tags)を参照

## タグがないスプールの割り当てを解除する {#clearing-a-spool-without-a-tag}

フィラメントをロードしてもタグが見つからない場合、スロットは以前のタグや Spoolman から設定されたスプールを保持します。スロットを空にするには、**Snapmaker コンポーネント > フィラメント検知** で **タグのないスプールの割り当てを解除** を **有効** にします。設定は `extended2.cfg` の `[components]` にある `rfid_clear_stale` で、既定は無効です。

- Snapmaker 検出で、フィラメントのロード時と Klipper の起動時に
  適用されます。そのため、Spoolman で割り当てたタグなしのスプールは Klipper の起動ごとに解除されます
- タグから応答があっても読み取れない場合は、スロットを空にしません
- ユーザーが設定したフィラメントは保持します

## タグへの書き込み {#writing-tags}

以下のコマンドは既定で無効です。[ファームウェア設定](../firmware_config.md)の **Snapmaker コンポーネント > フィラメント検知** で **RFID タグの書き込み** を **有効** にすると、Klipper が再起動します。設定は `extended2.cfg` の `[components]` にある `rfid_tag_writer` です。

Snapmaker 検出では、プリンター内蔵のリーダーで NTAG215 と NTAG216 に OpenSpool タグを書き込みます。OpenRFID または外部検出では Klipper のリーダーが無効なので、書き込めません。その場合、コマンドは `built-in RFID reader is disabled` を返します。`CHANNEL` は `0` ～ `3` で、`FILAMENT_DT_UPDATE` と同じチャンネルです。

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` はタグの `UID`、種類、
  内容（`empty`、`OpenSpool <brand> <type> <subtype> #<colour>`、`other data` のいずれか）、書き込み可能かどうかを報告します。リーダーは 60 秒で処理を停止します。チャンネルにタグがなければ `channel <n>: no tag` を返します。コマンドエラーは U1 の画面に機器の例外を発生させるため、タグなし、読み取り失敗、制限時間の超過はコマンドエラーにせず、コンソールに報告します。リーダーが使用中、造形中など、コマンドを拒否した場合だけコマンドエラーになります
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` は
  OpenSpool レコードを 1 件書き込みます。省略可能: `BRAND`（既定は `Generic`）、`SUBTYPE`、`MIN_TEMP`、`MAX_TEMP`、`BED_MIN_TEMP`、`BED_MAX_TEMP`、`ALPHA`（0～255）、`WEIGHT`（g）、`DIAMETER`（mm）、`ADDITIONAL_COLORS`（最大 4 件、カンマ区切りの `RRGGBB`）、`OVERWRITE=1`。`UID` と色には 16 進数の桁のみを指定します。色には `#`、`UID` には区切り文字 `:` を付けられます。タグの確認が通り、ページへの書き込みが始まると、コマンドは `writing tag <UID> (<n> pages)` を返します。拒否された場合はその理由を返します。終了時に結果を 1 件コンソールに表示します。確認に 30 秒を超えると `checking tag <UID>` を返し、結果は同じ方法で後から表示します。120 秒を超えると、リーダーは次の処理段階で書き込みを打ち切り、失敗として扱います。最後のページを書き込み済みなら、書き込み成功として終了します。確認または書き込みが制限時間で打ち切られた場合は `state` `failed` で終了します
- `FILAMENT_TAG_CANCEL` は実行中の書き込みを次のページの前で停止します。確認は
  キャンセルできません。終了するまで G-code キューを占有します

タイムアウトした場合も含め、リーダーが前の処理を終えるまでは、新しいコマンドを拒否します。

進捗はプリンターオブジェクト `filament_tag_writer` の `state`（`idle`、`peek`、`writing`、`done`、`failed`、`cancelled`）、`channel`、`uid`、`progress`、`total`、`message` で確認できます。

書き込んだタグはフィラメントスロットに読み込まれません。通常のタグとして読み取るには `FILAMENT_DT_UPDATE CHANNEL=<n>` を実行します。

動作条件:

- `print_stats` が `standby`、`complete`、
  `cancelled`、`error` のいずれかを報告しない限り、コマンドを拒否します。状態、制限時間、`FILAMENT_TAG_CANCEL` は、コマンド実行時、タグを選ぶたびにその直前、検査で読み取るたびにその直前、各ページへの書き込み直前に確認します。可能な範囲で確認しますが、造形の開始をロックしません。ページへの書き込み中に造形が始まると、次のページへの書き込み前に検出します。このため、最後のページ 4 への書き込みを含め、1 ページ分の書き込みが造形開始と重なることがあります
- `UID` は `FILAMENT_TAG_PEEK` が報告した値と一致する必要があります。ウェイクアップが応答もエラーもないまま
  リーダーチップのタイマーで終了した場合のみ、タグなしと判断します。衝突（タイマーと同時に検出された場合を含む）、ホスト側の制限時間によるウェイクアップの打ち切り、タグがウェイクアップに応答した後のタイムアウト、その他のエラーでは、再試行せずに処理を終了します
- ページへの書き込みや書き込み後の読み戻しは、NAK、応答なし、または読み戻したデータが
  一致しない場合に再試行します。そこで衝突やその他のエラーが発生した場合は再試行せずに終了します。タグの状態は下記のとおりです
- チャンネル `0` と `1` は 1 つのリーダーチップを共有し、`2` と `3` も同様です。
  ペアのもう一方のチャンネルでは、応答がないか、別のタグの `UID` が返る必要があります。同じタグが応答した場合や、衝突またはエラーが発生した場合は拒否します
- 書き込めるのは NTAG215 と NTAG216 だけです。`GET_VERSION` は
  `0004040201001103` または `0004040201001303` で、ケイパビリティコンテナーは `E1 10 3E 00` または `E1 10 6D 00` である必要があります。NTAG213、ほかの NTAG 類似タグ、MIFARE Classic、ロックビットが設定済みのタグ、ケイパビリティコンテナーが示すデータ領域内からパスワードで保護されているタグ（NTAG215 のページ 128 未満、NTAG216 のページ 222 未満）、UID またはカウンターのミラーが有効なタグ、設定ページを読み取れないタグ、`UID` が `E1` で始まるタグは拒否します
- 書き込みを再試行するときはタグを選択し直し、ペアのもう一方のチャンネルを再確認します。
  `GET_VERSION`、ページ 0～3、ロックと設定のページが、最初の検査時と一致する必要があります。データ領域は最初に検査した内容に書き込み済みページを反映したもので、再試行中のページは新旧どちらかのデータでなければなりません。一致しなければ別のタグと判断します
- 書き込むのはページ 4～127 だけなので、どちらのタグでもレコードの上限は
  496 バイトです。ページ 0～3、ロックバイト、設定ページ、パスワードページには書き込みません
- データがあるタグは `OVERWRITE=1` がなければ拒否します。空と判断するのは、
  ターミネーターまでの TLV が NULL TLV、長さ 3 の 1 バイト長フィールドを持つロック制御またはメモリー制御 TLV、空の NDEF メッセージ TLV のみで、OpenSpool として解析できない場合です。書き込みはページ 4～127 に限りますが、検査ではケイパビリティコンテナーが示すデータ領域全体を読み取ります。NTAG215 では 496 バイト、NTAG216 では 872 バイトです
- 最初の書き込み前に、新しいレコードをタグの
  ページ 0～3 とレコードより後のデータを含めて解析します。最初にページ 4 を空にし、続いてページ 5 以降を書き込み、最後にページ 4 を書き込みます。この手順の各ページ書き込みについて、新旧バイトのすべての組み合わせを、通常の読み取り（ページ 0～134）と同じように解析し、元の内容、空、または新しいレコードになることを確認します。ページ 4 を空にするには `03 00 FE 00`、`FE 00 00 00`、`FE FE FE FE`、最後まで変更しない方法の順で、最初に確認を通った方法を使います。新しいレコードを解析できない場合や、いずれの方法も確認を通らない場合は、タグを変更せずに終了します
- 各ページを書き込み直後に読み戻し、最後にレコード全体を
  読み戻して解析します。ページの途中も含めて書き込みが中断された場合、タグを読み取ると、元の内容、空、または新しいレコードが得られます。`filament_protocol_ndef` はタグ全体のイメージのページ 3 にあるケイパビリティコンテナーを読むため、それに似た `UID` バイトは読み飛ばします。予約済みの TLV 型や、長さが 3 以外のロック制御またはメモリー制御 TLV に達すると停止し、ケイパビリティコンテナーが示すデータ領域を超える NDEF メッセージは拒否します。その領域内でも実際に読み取ったデータの範囲（NTAG216 の通常の読み取りでは 520 バイト）を超える NDEF メッセージでは、揃っているレコードだけを返します
- WRITE フレームはタグの応答を 25 ms 待ちます。NTAG の
  EEPROM への書き込みでかかることのある 10 ms より長い時間です
- タグへのアクセスはリーダーのスレッドで、通常の読み取りの合間に行います。
  フィラメントスロットや `CARD_EVENT_TIME` は変更しません

## トラブルシューティング {#troubleshooting}

**タグが検出されない:**
- NTAG213、NTAG215、NTAG216、または Mifare Classic 1K のタグか確認してください。
  ISO15693 のタグ（OpenPrintTag）は U1 のハードウェアに対応していません
- タグをリーダーのアンテナから 1～3 cm の位置に置いてください
- スプールのうち、U1 の筐体に面する側にタグを貼ってください。どちらの面かは、プリンターの左右どちらにスプールを取り付けるかで決まります
- Bambu Lab のフィラメントタグなどメーカーのタグがある場合は、多くの場合、ユーザーが追加したタグの読み取りを妨げます。メーカーのタグは金属箔テープで覆うことができます
- 手動でタグを読み取るには、`FILAMENT_DT_UPDATE CHANNEL=<n>`、`FILAMENT_DT_QUERY CHANNEL=<n>` の順に実行します
- OpenRFID の問題を調べるには、Fluidd の **ログ** を開いて `openrfid.log` を取得します

**NTAG タグを読み取れない:**
- NTAG213、NTAG215、NTAG216 に対応するには ForgeU1 が必要です。純正ファームウェアは
  Snapmaker 独自形式の Mifare Classic 1K にのみ対応します
- NTAG213 のデータ領域は 144 バイトです。プリンターが読み取れるレコードがなくても、
  タグは `CARD_UID` を報告します
