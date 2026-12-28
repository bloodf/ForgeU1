---
title: "プッシュ通知"
---

# プッシュ通知 {#push-notifications}

造形、進捗、エラー、フィラメントの通知を、カメラ画像付きで ntfy、Pushover、Gotify、Telegram、Discord、メール、Webhook に送信できます。通知ごとに文面と画像を編集でき、独自の通知も追加できます。

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="ntfy アプリの造形完了通知。ヘッドが待機位置に移動する前の写真付き">

*造形完了通知*

[pushraker](https://github.com/noon92/pushraker) はファームウェアに同梱されています。設定するまでは通知を送信しません。[ファームウェア設定](firmware_config.md)（`http://<printer>/notifications/`）上部のリンク一覧から **プッシュ通知** を開きます。

<img src="screenshots/pushraker-editor.png" alt="造形開始通知の編集画面。タイトル、本文、使用できる値、画像、プレビューを表示">

*通知テンプレートの編集画面*

<img src="screenshots/pushraker-email.png" width="600" alt="フィラメント不足を知らせるメール。スプールとプリンターでの使用順を表示">

*フィラメント不足を知らせるメール*

## 既知の問題 {#known-issues}

1. 不具合（`pushraker` 0.4.7 まで）：送信先にメールだけを指定すると、設定画面で保存できません。\
   回避策：`Push` でプッシュ通知を有効にし、`https://example.invalid` などの架空の `ntfy` サーバーを追加するか、`Use public server` をクリックします。その後、プッシュ通知を無効にして保存してください。ntfy 経由では送信されません（ログで確認済み）。

## pushraker のドキュメント {#pushraker-documentation}

- [設定](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [サービスの選び方](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [通知の編集](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [独自の通知](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [トラブルシューティング](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [ガイド全文](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

質問や提案は、Snapmaker Discord の [pushraker チャンネル](https://discord.com/channels/1086575708903571536/1561488591228510308)へ。
