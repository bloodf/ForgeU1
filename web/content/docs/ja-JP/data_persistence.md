---
title: "データの永続化"
---

# データの永続化 {#data-persistence}

Snapmaker ファームウェアは安定性を保つため、初期設定では再起動時にシステムへの変更をすべてリセットします。

## USB デバイスルール {#usb-device-rules}

USB ハブやシリアルアダプターを使用する場合は、システムの永続化とタッチスクリーンのデバッグモードを無効のままにしてください。`/oem/printer_data/config/extended/udev.d/` を作成し、`.rules` で終わるプレーンテキストファイルをそこに保存します。下の行は片方だけでも両方でも使えます。`2148` と `7022` を、使用するハブの小文字 4 桁の 16 進数のベンダー ID と製品 ID に置き換えます。

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

1 行目は該当する USB 機器の自動サスペンドを無効にします。2 行目は `lava` グループに USB シリアルポートへの読み書きを許可します。空白、フィールドの順番、引用符をそのままにしてください。空行と `#` で始まるコメントは使用できます。通常ファイルは最大 16 個、各ファイルは 4096 バイトまで、重複しないルールは合計 16 件までです。リンク、実行可能なコマンド、その他のルールがあると、ルール全体を適用しません。

プリンターが待機中に Firmware Config の **設定 > 詳細調整 > USB デバイスルール** を有効にし、再起動します。初期設定では無効です。有効化するとファイルを検証し、`/oem/.persist_udev` を設定します。起動のたびに Klipper の起動前にファイルを再検証し、ルールを `/run/udev/rules.d/` に書き込みます。変更や無効化は再起動時に反映されます。USB 復旧とトラブルシューティングのリセット操作はフラグを削除します。

## システムの永続化を有効にする {#enable-system-persistence}

`/etc` へのシステムレベルの変更（SSH パスワード、許可済み公開鍵など）を永続化するには、次の手順を実行します。

```bash
touch /oem/.debug
```

システムを初期状態に戻すには、次の手順を実行します。

```bash
rm /oem/.debug
reboot
```

## プリンターデータ {#printer-data}

`/home/lava/printer_data` ディレクトリは、`/oem/.debug` にかかわらず常に保持されます。

## SSH 鍵 {#ssh-keys}

SSH の鍵は `/oem/.debug` にかかわらず、再起動やファームウェア更新後も保持されます。

- `/oem/dropbear/` には `root` の許可済み公開鍵と ed25519 ホスト鍵があります。開けるのは `root` だけです
- `/oem/printer_data/dropbear/authorized_keys_lava` には `lava` の許可済み公開鍵があります

以前のバージョンはこれらをすべて `/oem/printer_data/dropbear/` に保存していました。`root` の鍵とホスト鍵は、更新後に SSH が初めて起動するときに一度だけ `/oem/dropbear/` へ移されます。[SSH アクセス](ssh_access.md#authorized-keys) を参照してください。

## ファームウェアの更新 {#firmware-upgrades}

**ファームウェアを更新すると、システムのオーバーレイが消去され、`/oem/.debug` が削除されます。**

更新後、必要に応じて永続化を再度有効にできます。

```bash
touch /oem/.debug
```
