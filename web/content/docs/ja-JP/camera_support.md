---
title: "カメラ対応"
---

# カメラ対応 {#camera-support}


ForgeU1 はハードウェアアクセラレーションによるカメラ処理と WebRTC 配信に対応します。

## 機能 {#features}

- WebRTC 配信に対応した、ハードウェアアクセラレーション（Rockchip MPP/VPU）によるカメラ処理
- MIPI CSI 内蔵カメラと USB カメラへの対応
- 低遅延の WebRTC 配信（画質と性能が最良）
- USB カメラのホットプラグ検出
- 解像度とフレームレートのプリセット（`v4l2-mpp` サービスのみ）
- 再起動後も設定が残る Web ベースのカメラ操作
- 任意で有効にできる RTSP 配信
- AI 検出と Snapmaker Cloud の機能に対応

## カメラへのアクセス {#accessing-cameras}

### 内蔵カメラ {#internal-camera}

アクセス先: `http://<printer-ip>/webcam/`

内蔵カメラは自動で設定され、有効になります。

### USB カメラ {#usb-camera}

アクセス先: `http://<printer-ip>/webcam2/`

USB カメラは先に有効化する必要があります。設定手順は下記の [USB カメラの設定](#usb-camera-configuration)を参照してください。

## カメラ操作 {#camera-controls}

**注意: カメラ操作と RTSP 配信は、ハードウェアアクセラレーション（`v4l2-mpp`）のカメラサービスでのみ使えます。**

`v4l2-mpp` のカメラサービスには、カメラ設定をリアルタイムで調整できる Web 画面があります。使える操作項目は、カメラ本体が対応する機能によって異なります。

### カメラ操作画面を開く {#accessing-camera-controls}

以下のアドレスからカメラ操作画面を開けます。
- 内蔵カメラ: `http://<printer-ip>/webcam/control`
- USB カメラ: `http://<printer-ip>/webcam2/control`

該当するカメラが **ハードウェアアクセラレーション（`v4l2-mpp`）**（`extended2.cfg` では `paxx12`）に設定されていると、ファームウェア設定に映像へのリンクとともに **内蔵カメラの操作** と **USB カメラの操作** のクイックリンクが表示されます。

プリンターを再起動せずに、有効な `v4l2-mpp` のカメラ配信サービス（`S99v4l2-mpp-mipi` と `S99v4l2-mpp-usb`）を再起動するには、ファームウェア設定の **操作 → サービス** で **カメラ配信を再起動** を実行します。

### 設定の保存 {#settings-persistence}

カメラ設定は自動で保存され、再起動後も残ります。
- 内蔵カメラ: `/oem/printer_data/config/extended/camera/case.json`
- USB カメラ: `/oem/printer_data/config/extended/camera/usb.json`

カメラ設定を既定値に戻すには、該当する JSON ファイルを削除してプリンターを再起動します。

## 設定 {#configuration}

### 内蔵カメラの選択 {#internal-camera-selection}

ForgeU1 は既定で独自のハードウェアアクセラレーション対応カメラサービス（`paxx12` / `v4l2-mpp`）を使用します。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred}

[ファームウェア設定](firmware_config.md)の Web 画面でカメラのセクションを開き、使う内蔵カメラサービスを選ぶか、無効にします。造形中はカメラのドライバーや配信モードを変更できません。
- **ハードウェアアクセラレーション（`v4l2-mpp`）**（互換性のため INI の値は `paxx12`）は、`S90lmd` を停止して `S99v4l2-mpp-mipi` を再起動します。続いて `S90lmd` を起動し直し、`20-camera-selection.sh` が `libv4l2-imposter.so` を事前に読み込んでタッチスクリーンが使える状態を保ったまま、Moonraker を再起動します。
- **Snapmaker**（`snapmaker`）は `S99v4l2-mpp-mipi` を停止し、純正のカメラ経路で `S90lmd` を再起動します。さらに Moonraker を再起動すると、`/etc/hooks/moonraker.d/14-internal-camera.sh` が `02_internal_camera.cfg` から `[webcam case]` を削除し、接続できないカメラの項目が残らないようにします。
- **無効**（`none`）は確認を求め、`extended2.cfg` に `[camera] internal: none` を書き込み、`02_internal_camera.cfg` から `[webcam case]` を削除し、`S99v4l2-mpp-mipi` と `S90lmd` を停止します。`lmd` を停止すると、内蔵カメラを再び有効にするまで、再起動後もタッチスクリーン（HelixScreen を含む）と AI 不良検出が無効になります。

`camera-internal` を `paxx12` または `paxx12-ai` に設定すると、カメラのセクションに **内蔵カメラの配信モード**（`camera-internal-stream-mode`）も表示され、`WebRTC`（既定）、`H.264`、`MJPEG` から選べます。変更すると `extended2.cfg` に `[camera] internal_stream_mode` を保存して Moonraker を再起動します。`/etc/hooks/moonraker.d/14-internal-camera.sh` は `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` にある 1 件の `[webcam case]` をその場で更新し、カメラの重複を防ぎます。

#### 手動設定（上級者向け） {#manual-setup-advanced}

**手順 1:** `/home/lava/printer_data/config/extended/extended2.cfg` を編集します。

Snapmaker の純正カメラサービスに切り替えるには:
```ini
[camera]
internal: snapmaker
```

内蔵カメラを完全に無効にするには（タイムラプスも無効になります）:
```ini
[camera]
internal: none
```

**手順 2:** 必要に応じて `/home/lava/printer_data/config/extended/extended2.cfg` の `[camera]` に `internal_stream_mode` を設定します。
```ini
[camera]
internal_stream_mode: webrtc
```

Moonraker のフック `/etc/hooks/moonraker.d/14-internal-camera.sh` は、Moonraker の起動時に 1 つの `[webcam case]` セクションを含む `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` を再生成します。既存のファイルに `# Managed by ` がなければ、`02_internal_camera.cfg.bak` に一度だけバックアップします。

**利用可能な配信モード:**
- `webrtc` - WebRTC 配信（`webrtc-camerastreamer`、`/webcam/webrtc`、既定）
- `h264` - H264/MJPEG iframe 配信（`iframe`、`/webcam/player`）
- `mjpeg` - MJPEG 配信（`mjpegstreamer-adaptive`、`/webcam/stream.mjpg`）

**手順 3:** プリンターを再起動して変更を反映します。

注意: 内蔵カメラで同時に稼働できるのは、1 つのカメラサービスと 1 つの配信モードのみです。

### USB カメラの設定 {#usb-camera-configuration}

USB カメラは既定で無効です（`v4l2-mpp` サービスのみ）。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred-1}

[ファームウェア設定](firmware_config.md)の Web 画面でカメラのセクションを開き、USB カメラを有効にします。カメラサービスと Moonraker の配信設定が自動で設定されます。

#### 手動設定（上級者向け） {#manual-setup-advanced-1}

**手順 1:** `/home/lava/printer_data/config/extended/extended2.cfg` を編集して USB カメラを有効にします。
```ini
[camera]
usb: paxx12
```

**手順 2:** 必要に応じて `/home/lava/printer_data/config/extended/extended2.cfg` の `[camera]` に `usb_stream_mode` を設定します。
```ini
[camera]
usb_stream_mode: webrtc
```

Moonraker のフック `/etc/hooks/moonraker.d/15-usb-camera.sh` は、Moonraker の起動時に 1 つの `[webcam usb]` セクションを含む `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` を再生成します。既存のファイルに `# Managed by ` がなければ、`03_usb_camera.cfg.bak` に一度だけバックアップします。

**利用可能な配信モード:**
- `webrtc` - WebRTC 配信（`webrtc-camerastreamer`、`/webcam2/webrtc`、既定）
- `h264` - H264/MJPEG iframe 配信（`iframe`、`/webcam2/player`）
- `mjpeg` - MJPEG 配信（`mjpegstreamer-adaptive`、`/webcam2/stream.mjpg`）

<img src="images/usb_cam.png" alt="Fluidd の USB カメラ設定" width="300"/>

**手順 3:** プリンターを再起動して変更を反映します。

USB カメラを無効にするには、extended2.cfg で `usb: none` を設定します。

有効にすると USB カメラに `http://<printer-ip>/webcam2/` でアクセスできます。`/etc/hooks/moonraker.d/15-usb-camera.sh` が `[camera] usb` と `[camera] usb_stream_mode`（`webrtc`、`h264`、`mjpeg`）に基づいて Moonraker の `03_usb_camera.cfg` を自動同期し、常に 1 つの `[webcam usb]` セクションを再利用します。`[camera] usb_stream_mode` が未設定の場合、フックは `03_usb_camera.cfg` にある旧形式の `h264` または `mjpeg` の項目を移行し、`extended2.cfg` に保存します。

JSON のカメラ制御 API は `/webcam/api/controls`（内蔵）と `/webcam2/api/controls`（USB）で利用できます。処理は `/server/camera_controls/*` が行います（[U1 拡張 API と仕様](u1_apis.md)を参照）。

注意: カメラ 1 台につき、有効にできる配信モードは 1 つだけです。

### 解像度とフレームレート {#resolution--framerate}

ハードウェアアクセラレーション（`v4l2-mpp`）のカメラサービスでのみ使えます。

内蔵カメラは AI 検出に必要なため 1080p に固定され、フレームレートだけを下げられます。USB カメラでは、解像度とフレームレートの両方を下げて、帯域幅と CPU の使用量を減らせます。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred-2}

[ファームウェア設定](firmware_config.md)の Web 画面でカメラのセクションを開き、**内蔵カメラの解像度**、**USB カメラの解像度**、または両方を選びます。内蔵カメラが `paxx12` または `paxx12-ai` の場合に **内蔵カメラの解像度** が、USB カメラが `paxx12` の場合に **USB カメラの解像度** が表示されます。

#### 手動設定（上級者向け） {#manual-setup-advanced-2}

**手順 1:** `/home/lava/printer_data/config/extended/extended2.cfg` を編集します。
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

内蔵カメラの選択肢: `1080p30`、`1080p25`（既定）、`1080p15`、`1080p5`。

USB カメラの選択肢: `1080p30`、`1080p25`（既定）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`。

**手順 2:** 該当するカメラサービス（`S99v4l2-mpp-mipi` または `S99v4l2-mpp-usb`）か、プリンターを再起動して変更を反映します。

### 内蔵カメラの露出 {#internal-camera-exposure}

手動露出には ForgeU1 `1.1.0` のベースイメージが必要です。 `paxx12` の内蔵カメラは既定で自動露出を使用します。カメラ操作で指定した `exposure` と `analogue_gain` を保持するには、ファームウェア設定で **内蔵カメラの露出** を選ぶか、`extended2.cfg` の `[camera]` に `internal_exposure: manual` を設定します。設定を適用するには再起動します。手動露出は AI 検出とタイムラプスで使用する映像にも影響します。照明に合わせて露出を設定してください。

この設定は `snapmaker` と `paxx12-ai` には適用されません。`manual` を選んだ状態でファームウェア設定から内蔵カメラのモードを変更すると、適切な調整値を適用するためにプリンターが再起動します。設定ファイルを編集してモードを変更した場合は、その後に再起動してください。

### RTSP 配信 {#rtsp-streaming}

RTSP 配信は既定で無効です（`v4l2-mpp` サービスのみ）。

Base `1.1.0` では、RTSP クライアントごとに専用のキューがあります。キューがいっぱいになると、そのクライアントは SPS と PPS を含む次の H.264 キーフレーム（IDR）から再生を再開します。HTTP 配信に変更はありません。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred-3}

[ファームウェア設定](firmware_config.md)の Web 画面でカメラのセクションを開き、RTSP 配信を有効にします。

#### 手動設定（上級者向け） {#manual-setup-advanced-3}

**手順 1:** RTSP を有効にするには `/home/lava/printer_data/config/extended/extended2.cfg` を編集します。
```ini
[camera]
rtsp: true
```

**手順 2:** プリンターを再起動して変更を反映します。

RTSP 配信は次のアドレスで利用できます。
- 内蔵カメラ: `rtsp://<printer-ip>:8554/stream`
- USB カメラ: `rtsp://<printer-ip>:8555/stream`

### Fluidd のカメラ拡張 {#fluidd-camera-mods}

Fluidd のカメラ表示に次の機能を追加できます。既定では無効です。
- **ズーム** - スクロールで最大 8 倍に拡大し、ドラッグで表示範囲を移動します。ダブルクリックで元に戻ります
- **ズーム＋オーバーレイ** - ズームに加え、カメラ映像に状態パネルを重ねます。造形状態、ファイル、進捗、残り時間、終了予定時刻（スライサーの見積もりと実際の進捗を併用）、ノズル・ベッド・チャンバーの温度、各ツールのフィラメント色と使用中のツールの印、照明スイッチ、FPS、停止ボタンを表示します

これらは Fluidd 専用で、Mainsail の表示は変わりません。

#### ファームウェア設定の Web 画面を使用する（推奨） {#using-firmware-config-web-ui-preferred-4}

[ファームウェア設定](firmware_config.md)の Web 画面で Web のセクションを開き、**Fluidd のカメラ拡張** を選びます。Fluidd を再読み込み（Ctrl+F5）して反映します。

#### 手動設定（上級者向け） {#manual-setup-advanced-4}

`/home/lava/printer_data/config/extended/extended2.cfg` を編集します。
```ini
[web]
camera_mods: overlay
```

選択肢は `off`（既定）、`zoom`、`overlay` です。Fluidd を再読み込みして反映します。

### カメラログ {#camera-logging}

**手順 1:** ログを有効にするには `/home/lava/printer_data/config/extended/extended2.cfg` を編集します。
```ini
[camera]
logs: syslog
```

**手順 2:** プリンターを再起動して変更を反映します。

ログは `/var/log/messages` にあります。

## タイムラプス対応 {#timelapse-support}

Snapmaker の印刷設定でタイムラプスを有効にします。純正ファームウェアは内蔵カメラで録画します。USB カメラのライブ映像では代用できません。Fluidd の画面が黒い場合は、`/webcam/` でライブ映像を別途確認してください。

Moonraker の互換モジュールは、カメラのフォルダーを Fluidd と Mainsail に `timelapse` として公開します。常に `enabled: false` を返し、設定は保存しません。[印刷設定](tweaks.md)を参照して、スライサーの G-code を確認してください。

MP4 を再生できない場合は、SSH で `fix_timelapse broken.mp4 recovered.mp4` を試してください。復元できるのは記録済みのフレームだけです。
