---
title: "VPN 経由のリモートアクセス（試験的）"
---

# VPN 経由のリモートアクセス（試験的） {#vpn-remote-access-experimental}

VPN サービスを使ってプリンターを遠隔操作します。

> **注記**：VPN サービスは、ユーザーが有効にした時点でダウンロードされます。外部コンポーネントの管理方法については、[サードパーティー連携の設計](design/third_party.md)を参照してください。

> **警告**：この機能は試験的です。VPN サービスは CPU とメモリを追加で消費するため、造形中の品質や動作の安定性に影響することがあります。造形中は VPN を無効にするか、システムの負荷をよく確認してください。

## 対応サービス {#supported-providers}

- **none**：VPN を無効にします（既定）。
- **tailscale**：[Tailnet](https://tailscale.com) 上でプリンターにアクセスします。

## Tailscale {#tailscale}

- 外出先からプリンターの全機能にアクセス
- ポート転送は不要

### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)のウェブ画面を開き、「リモートアクセス」の「VPN プロバイダー」で「Tailscale」を選びます。Tailscale が自動でダウンロードおよびインストールされます。

### 手動設定（上級者向け） {#manual-setup-advanced}

Tailscale の設定にはプリンターへの [SSH アクセス](ssh_access.md)が必要です。

**手順 1**：Tailscale をダウンロードします（インターネット接続が必要）。
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**手順 2:** `extended/extended2.cfg` を編集し、`vpn` を設定します。
```ini
[remote_access]
vpn: tailscale
```

**手順 3**：VPN サービスを起動します。
```bash
/etc/init.d/S99vpn restart
```

**手順 4**：[tailscale up コマンド](https://tailscale.com/kb/1241/tailscale-up)で Tailnet にログインします。
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

注記：`tailscale up --ssh` を使うと [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) が有効になり、SSH のパスワードや鍵が不要になります。

### オプション：SSL 証明書を有効にする {#optional-enable-ssl-certificates}

Tailscale は [Tailscale Serve](https://tailscale.com/kb/1312/serve) を使い、プリンター用の Let's Encrypt SSL 証明書を作成できます。

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

次の URL に安全にアクセスできます。`https://lava.${YOUR_TAILNET}.ts.net/`

注記：初回アクセス時は、証明書の生成に 1 分ほどかかります。

注記：上級者は [Funnel](https://tailscale.com/kb/1223/funnel) を有効にして Fluidd や Mainsail をインターネットに公開できます。安全に運用できると確信がある場合に限って行ってください。
