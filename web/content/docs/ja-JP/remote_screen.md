---
title: "リモート画面アクセス"
---

# リモート画面アクセス {#remote-screen-access}


Web ブラウザーからプリンターのタッチスクリーンを遠隔で表示し、操作できます。

## 機能 {#features}

- 画面全体をミラー表示し、タッチ操作に対応
- パソコン、タブレット、スマートフォンのブラウザーで動作
- Fluidd または Mainsail の認証を使用
- プログレッシブ Web アプリ（PWA）に対応

## アクセス {#access}

有効にした後のアクセス先: `http://<printer-ip>/screen/`

## リモート画面の有効化 {#enabling-remote-screen}

リモート画面は既定で無効です。

### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)の Web 画面で Web のセクションを開き、リモート画面アクセスを有効にします。

### 手動設定（上級者向け） {#manual-setup-advanced}

**手順 1:** `/home/lava/printer_data/config/extended/extended2.cfg` を編集し、remote_screen を true に設定します。
```ini
[web]
remote_screen: true
```

**手順 2:** `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` を編集し、enabled を true に設定します。
```ini
[webcam gui]
enabled: true
```

**手順 3:** プリンターを再起動して変更を反映します。

**Fluidd または Mainsail で編集する場合:**
1. プリンターの設定で **詳細モード** を有効にします
2. Fluidd または Mainsail の設定タブを開きます
3. 設定ファイルを編集します
4. 保存して再起動します

**SSH で編集する場合:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## トラブルシューティング {#troubleshooting}

**リモート画面にアクセスできない:**
- 両方の設定ファイルでリモート画面が有効か確認します
- 有効にした後、プリンターを再起動します
- Fluidd または Mainsail の Web 画面が正常に動作するか確認します

**画面が止まって見える:**
- ブラウザーのページを再読み込みします
- プリンター本体の画面が操作に反応するか確認します
- サービスを再起動します。`ssh lava@<printer-ip>`、`sudo /etc/init.d/S99fb-http restart` の順に実行します

## 表示専用モード {#view-only-mode}

[ファームウェア設定](firmware_config.md)の **Web** にある **リモート画面のモード** で、`Control (Touch Enabled)` と `View Only (Touch Blocked)` を切り替えます。設定は `extended2.cfg` の `[web] remote_screen_view_only` に保存され、`/run/remote-screen-view-only` を制御します。

- `GET /screen/mode` は `{"view_only":true}` または `{"view_only":false}` を返します（要認証）。
- 表示専用モードでは `/screen/touch` が `403` を返し、`/screen/snapshot` と `/screen/stream` は引き続きフレームを配信します。

## 技術情報 {#technical-details}

リモート画面は軽量な Python HTTP サーバー（`fb-http.py`）を使ってフレームバッファーの画像を取得し、タッチ入力を処理します。配信には nginx を使います。実装の詳細は[オーバーレイの README](../overlays/firmware-extended/61-app-remote-screen/README.md)を参照してください。
