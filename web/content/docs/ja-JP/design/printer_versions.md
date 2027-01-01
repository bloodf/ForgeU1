---
title: "プリンターのバージョン"
---

# プリンターのバージョン {#printer-versions}

U1 には 2 種類のメインボードがあります。`S60klipper` はメイン MCU のチップ型番を読み取り、使用する Klipper の設定を選びます。`S99firmware-config` は同じ型番を読み取り、各機能がメインボードを識別できるようにフラグファイルを作ります。

| フラグ | メイン MCU | Klipper 設定 | X、Y、Z ドライバー |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240（X、Y）、TMC2209（Z） |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

チップの型番は `/home/lava/bin/systemUpgrade.sh show-model mcu0` の出力で確認できます。ファームウェアのファイル名と異なる場合があります。たとえば `printer-v1` の純正ファイル名は `at32f403a.bin` ですが、`stm32f103xe` と報告されます。

## その他の型番 {#other-models}

ほかの型番ではフラグは作られず、型番を含む警告が記録されます。この場合も `S60klipper` は `printer.cfg` を使って Klipper を起動します。新しいメインボードに対応するには、型番を `S99firmware-config` の `detect_printer_version` と上の表に追加してください。

## フラグが作られるタイミング {#when-the-flags-exist}

- `S99firmware-config` は起動するたびに、ウェブ画面より先にいずれかのフラグを作ります。再起動するとフラグは消えます。
- Klipper が止まって MCU の電源が切れている場合など、型番を読み取れないときは約 5 秒間再試行します。
  型番は読み取れても識別できない場合、再試行しません。
- メインボードを判定できない場合は警告を記録し、以前の起動時に作ったフラグがあれば保持します。
- フラグがない場合、特定のバージョン専用の機能は非表示になります。
- Klipper はフラグが作られる前に起動するため、`klipper.d` フックではフラグを使わないでください。

## 機能を特定のバージョンに限定する {#marking-a-feature}

特定のバージョンでだけ表示するには、`firmware-config` 関数で `if` を設定します。

```yaml
if: test -e /var/run/printer-v1
```

`gd32h757` メインボードの機能には `printer-v2` を使います。必ず必要なフラグがあることを確認してください。もう一方のフラグがないことを条件にしないでください。ほかの条件と組み合わせるには、リストまたは `any`/`all` を使います（[Firmware Config の関数](../development.md#firmware-config-functions)を参照）。

`if` は設定を非表示にします。設定によってすでに作られたファイルは削除しません。

## Klipper の設定を変更する {#changing-the-klipper-config}

`printer.cfg` 向けのパッチは `printer_v2.cfg` に適用されません。両ファイルにパッチを適用し、ピンはそれぞれの純正ファイルにある値を使ってください。`extended/klipper/` 内のファイルはどちらのバージョンでも読み込まれます。ファイルを作成する設定が片方のバージョンに限定されている場合を除き、両バージョンに共通するセクションだけを参照してください。
