---
title: "NFC タグと Spoolman の設定ガイド"
---

# NFC タグと Spoolman の設定ガイド {#nfc-tags--spoolman-setup-guide}

<sub>執筆: [ni4223](https://github.com/ni4223)</sub>

スプールに NFC タグを貼っておくと、装着した時点でプリンターが認識し、ブランド、素材、色を入力します。[Spoolman](https://github.com/Donkie/Spoolman) は、使用に応じてフィラメントの残量を減らします。

**プリンターでスプールを認識するだけなら**、Spoolman は不要です。第 1 節を済ませたら、第 3 節でフィラメント検出を OpenRFID に設定し、Spoolman 連携は無効のままにします。そのまま[第 5 節](#5-writing-tags-without-spoolman)へ進んでください。

## 目次 {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Spoolman とフィラメント検出を有効にする](#3-enable-spoolman-and-filament-detection)
- [4. アプリでタグに書き込む](#4-writing-tags-with-the-app)
- [5. Spoolman を使わずにタグに書き込む](#5-writing-tags-without-spoolman)
- [6. フィラメントマネージャー](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

[ForgeU1 のリリースページ](https://github.com/bloodf/ForgeU1/releases)からファームウェアを入手します。**Assets** を開き、約 260 MB の、名前が `_upgrade.bin` で終わるファイルをダウンロードします。ソースコードのファイルは不要です。

OrcaSlicer と RFID プロファイルや Spoolman を連携する方法は、[連携プラグインとツール](plugins.md)（`u1control`、`spooler`、`spoolancer`）を参照してください。

***このガイドには ForgeU1（または上流版 v1.6.0 以降）が必要です。***

![GitHub リリースの配布ファイル](screenshots/github-releases.png)

### ファームウェアのインストール {#installing-the-firmware}

[インストールガイド](install.md)に手順があります。

プリンターを操作する際に、詳細モードも有効にします。既定では無効ですが、後で設定ページを使うために必要です。タッチスクリーンで **設定** を開き、**メンテナンス** を選びます。

![メンテナンスが強調表示された設定画面](screenshots/advanced-mode-1-maintenance.png)

次に **詳細モード** を選んで有効にし、プリンターを再起動します。

![詳細モードが強調表示されたメンテナンス画面](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

プリンターでスプールを認識するだけなら、この節は読み飛ばしてください。冒頭の注意を参照してください。

Spoolman はフィラメントのデータベースです。ファームウェアには含まれないため、自分で稼働させます。私は Raspberry Pi で動かしていますが、NAS、古いノートパソコン、ミニ PC、デスクトップ PC などでも構いません。造形中はその機器の電源を入れておく必要があります。電源が入っていないと、プリンターがデータを参照できません。

先に [Spoolman のインストールガイド](https://github.com/Donkie/Spoolman/wiki/Installation)に従って設定してください。`http://<server-ip>:7912` で Web ページを開けるようになったら、この手順に戻ります。

プリンターはネットワーク経由で Spoolman と通信するため、ノートパソコンからだけでなくプリンターからも接続できる必要があります。Spoolman を動かす機器には固定 IP アドレスを設定するか、ルーターで IP アドレスを予約してください。アドレスが変わると、プリンターは通知せずにスプールを見つけられなくなります。

## 3. Spoolman とフィラメント検出を有効にする {#3-enable-spoolman-and-filament-detection}

ブラウザーで `http://<printer-ip>/firmware-config/` を開きます。プリンターの IP アドレスはタッチスクリーンのネットワーク設定に表示され、`192.168.1.50` のような形式です。ページが開かない場合は詳細モードがまだ有効になっていません。第 1 節に戻ってください。

![プリンターの IP アドレスを確認する](screenshots/printer-ip.png)

ファームウェア設定で **設定** > **連携** を開きます。

![Firmware Config の設定画面](screenshots/snapmaker-components.png)

**フィラメント検出。** **OpenRFID** に設定します。純正リーダーよりも多くのタグ形式に対応し、Bambu、Elegoo、Creality などの出荷時のタグも読み取れます。詳しくは [RFID の形式とリーダーの設計](design/rfid.md)を参照してください。

**Fluidd/Mainsail の AFC Lite。** **有効** に設定します。Fluidd または Mainsail に 4 つのレーンが表示され、各レーンに装着されているスプールを確認できます。[AFC-Lite](afc-lite.md)を参照してください。

**Spoolman 連携。** **有効** に設定し、第 2 節の Spoolman アドレスを `http://` とポート番号も含めて入力します。

```
http://192.168.1.100:7912
```

プリンターは保存前に Spoolman に接続できるかを確認します。エラーが出る場合は、アドレスが間違っているか Spoolman が稼働していません。確認を通過すると Klipper と Moonraker が自動で再起動し、数秒で復帰します。プリンターの再起動は不要です。

## 4. アプリでタグに書き込む {#4-writing-tags-with-the-app}

**NTAG215** または **NTAG216** のタグを用意します。

***U1 付属の SnapSpeed スプールには Snapmaker のタグが付いているため、購入したタグが届く前に読み取りと割り当ての流れを確認できます。***

以下の手順では、私が開発した [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app) を使います。

同様の機能を持つほかのアプリは[コミュニティアプリのページ](spoolman.md#apps)に掲載されています。

### アプリに Spoolman の接続先を設定する {#point-the-app-at-spoolman}

**Settings** を開き、Spoolman のアドレスを貼り付けて **Save** を押します。

### 新しいスプールのタグを作る {#tag-a-new-spool}

1. **ブランド**、**素材**、**色** を入力します。
2. 空のタグをスマートフォンにかざします。

Spoolman へのスプール登録とタグへの書き込みが一度に行われます。

### Spoolman に登録済みのスプールのタグを作る {#tag-a-spool-thats-already-in-spoolman}

1. スプール選択画面を開き、検索欄に素材、ブランド、色の
   いずれかを入力します。
2. スプールを選び、タグをスマートフォンにかざします。

| 設定 | 新しいスプール | 検索 |
|---|---|---|
| ![SpoolPainter の設定と Spoolman URL](screenshots/spoolpainter-settings.png) | ![SpoolPainter のメイン画面](screenshots/spoolpainter-main.png) | ![スプール選択画面での検索](screenshots/spoolpainter-search.png) |

### スプールの両側にタグを貼る {#put-a-tag-on-each-side}

リーダーはプリンターの筐体内部にあるため、リーダーに面したタグだけが読み取られます。1 枚目の書き込み後、アプリからもう 1 枚を紐付けられます。

*タグは再利用できます。先に紐付けを解除する必要はありません。タグが別のスプールに紐付いている場合は、書き込み時にアプリが確認し、紐付け先を変更します。*

### メーカーのタグ {#vendor-tags}

Bambu、Snapmaker、QIDI、Anycubic、Elegoo、Creality のタグを読み取り、フォームに入力します。これらのタグは UID で紐付けるため、チップには何も書き込みません。

Bambu と Creality は、先に **Settings** でブランドごとに一度だけ設定する必要があります。

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="メーカー製タグの読み取り結果を表示したフォーム">

## 5. Spoolman を使わずにタグに書き込む {#5-writing-tags-without-spoolman}

スプールの認識に Spoolman は必要ありません。**Settings** で Spoolman のアドレスを空欄にすると、スプールとフィラメントの選択欄が消え、フィラメントの入力欄だけが残ります。

各欄を入力して **Write to NFC** を押し、タグをスマートフォンにかざします。プリンターがタグからフィラメント情報を直接読み取ります。Spoolman の在庫管理と残量の重量追跡は利用できません。

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="Spoolman が未設定の SpoolPainter">

## 6. フィラメントマネージャー {#6-filament-manager}

`http://<printer-ip>/filament/` を開くと、プリンターが認識しているフィラメントを確認できます。エクストルーダーごとにカードが表示され、読み取ったブランド、素材、色が載っています。タグ自体、Spoolman、手動入力のどれが情報源かはバッジで分かります。

![フィラメントマネージャー](screenshots/filament-manager.png)

**スプールのタグを読み取る** を押すと、4 つのチャンネルをすべて再読み取りします。スプール交換後にタグを認識したか確認するのに使えます。Spoolman に接続している場合は、各カードに手動選択用の **⊕ スプール** ボタンも表示されます。
