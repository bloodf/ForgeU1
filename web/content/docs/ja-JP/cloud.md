---
title: "クラウド経由のリモートアクセス（試験的）"
---

# クラウド経由のリモートアクセス（試験的） {#cloud-remote-access-experimental}


クラウドのリモートアクセスサービスを使って、プリンターを遠隔操作できます。

> **注記**：クラウドサービスは、ユーザーが有効にした時点でダウンロードされます。外部コンポーネントの管理方法については、[サードパーティー連携の設計](design/third_party.md)を参照してください。

> **警告**：この機能は試験的です。クラウドサービスは CPU とメモリを追加で消費するため、造形中の品質や動作の安定性に影響することがあります。システムの負荷をよく確認してください。

## 対応サービス {#supported-providers}

- **none**：クラウドアクセスを無効にします（既定）。
- **octoeverywhere**：[OctoEverywhere.com](https://octoeverywhere.com) 経由でリモートアクセスを有効にします。

## OctoEverywhere {#octoeverywhere}

- 外出先からプリンターにアクセス
- AI による造形失敗の検出と通知
- ウェブカメラの配信とタイムラプス
- ポート転送や VPN の設定は不要

### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)のウェブ画面を開き、「リモートアクセス」の「クラウドプロバイダー」で「OctoEverywhere」を選びます。OctoEverywhere プラグインが自動でダウンロードおよびインストールされ、アカウントの連携手順が表示されます。

### 手動設定（上級者向け） {#manual-setup-advanced}

**手順 1**：OctoEverywhere をダウンロードします（インターネット接続が必要）。
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**手順 2:** `extended/extended2.cfg` を編集し、`cloud` を設定します。
```ini
[remote_access]
cloud: octoeverywhere
```

**手順 3**：クラウドサービスを起動します。
```bash
/etc/init.d/S99cloud restart
```

**手順 4**：アカウントを連携します。Mainsail または Fluidd から `octoeverywhere.log` をダウンロードして、連携用 URL を探します。その URL をブラウザーで開き、プリンターを OctoEverywhere.com アカウントに連携します。

**サポートが必要な場合**は、[Snapmaker U1 向け OctoEverywhere サポート](https://octoeverywhere.com/s/snapmaker-u1)を参照してください。
