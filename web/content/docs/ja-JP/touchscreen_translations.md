---
title: "タッチスクリーンの翻訳"
---

# タッチスクリーンの翻訳 {#touchscreen-translations}

同梱の翻訳を選ぶか、タッチスクリーンの表示文言とエラーメッセージの独自の翻訳をアップロードします。プリンターは既定で純正の言語を使用します。

| 選択肢 | 言語 |
|---|---|
| `stock` | 純正ファームウェアの言語（既定） |
| `pl-PL` | Polski（ポーランド語） |
| `it-IT` | Italiano（イタリア語） |
| `pt-PT` | Português（ポルトガルのポルトガル語） |

## 言語の選択 {#selecting-a-language}

1. [U1 Studio](firmware_config.md) を開きます。
2. Snapmaker コンポーネントの **タッチスクリーンの言語** で言語を選びます。
   タッチスクリーン UI が再起動します。
3. タッチスクリーンで English を選びます。選択した言語で表示されます。

[SSH](ssh_access.md) で `extended/extended2.cfg` を手動設定し、再起動することもできます。

```ini
[components]
gui_language: pl-PL
```

## 言語のアップロード {#uploading-a-language}

1. `/home/lava/resource/locales/en-GB.json` と、
   `/home/lava/resource/text/exception_en-GB.json` にある純正の英語ファイルを使います。純正の英語文言を取得するには、コピーする前に **純正の言語を使用** を選びます。
2. ファイル名を `<code>.json` と `exception_<code>.json` にし、
   両方に同じ言語タグを使います。例は `cs-CZ` と `sr-Latn-RS` です。英語（`en-GB`）と同梱の翻訳は上書きできません。タッチスクリーン用ファイルの `language_name` には、U1 Studio で表示する名前を設定します。
3. U1 Studio の設定で **タッチスクリーンの言語ファイル** を開きます。両方の
   ファイルを選んで **言語ファイルをアップロード** を選び、保存した言語で **有効にする** を選びます。タッチスクリーンが再起動します。タッチスクリーンで English を選んでください。

UTF-8 の JSON を使用してください。キーは重複させず、値の型を純正ファイルと合わせ、各文字列の `#` と `%` プレースホルダーの個数を維持してください。各ファイルの上限は 256 KiB です。各ファイルに純正のテキスト項目の半数以上を含めてください。省略した項目は現在の純正の英語文言で表示します。アップロードした言語は最大 32 件保存できます。

使用中のアップロードを置き換える前に、別の言語か **純正の言語を使用** を選びます。使用中のアップロードを削除した場合は、先に純正の言語に戻ります。**処理中の造形を保護** が有効な場合、造形中や一時停止中は言語の変更と削除ができません。

U1 Studio を開けない場合は、[インストールガイド](install.md)の USB による `extended-recover.txt` または `full-recover.txt` の手順を使ってください。復旧すると言語の選択が純正に戻ります。アップロードしたファイルはディスクに残り、後から選択し直せます。

## 制限事項 {#limits}

- 選択した言語は英語だけを置き換えます。ほかの純正の言語は
  変わりません。翻訳を表示するにはタッチスクリーンで English を選んでください。
- 翻訳の対象は Snapmaker 純正 UI に限られます。
  [HelixScreen](helixscreen.md)、Web 画面、その他のアプリは対象外です。GUI に HelixScreen が選ばれている間は変更が適用されません。
- [プッシュ通知](notifications.md)は、同じ英語ファイルから
  エラーメッセージを取得するため、通知も選択した言語で送信されます。
- ほとんどのアップロードでは純正の Roboto フォントを使います。`ar-SA` と `ro-RO` のタグでは、
  同梱のアラビア語用、ルーマニア語用フォントを使います。ほかの未対応文字は正しく表示されないことがあります。

## 言語を追加する {#adding-a-language}

翻訳のプルリクエストを歓迎します。機能の仕組みと言語の追加・更新方法は、[オーバーレイの README](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md)に記載されています。

## クレジット {#credits}

機能の仕組みとポーランド語訳は xtronets によるものです（[#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)）。イタリア語訳とポルトガル語訳は u1lab によるものです（[#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)）。アップロード機能と追加フォントは上流の [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) をもとにしています。
