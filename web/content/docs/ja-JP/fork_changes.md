---
title: "フォークでの変更"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# フォークでの変更 {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) は [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) の `GPL-3.0-or-later` フォークです。純正の Snapmaker U1 ファームウェア `2.2.0.262` に、コミュニティのパッチと `Snapmaker/u1-klipper` および `Snapmaker/u1-moonraker` からのバックポートを組み合わせています。ForgeU1 は Snapmaker と提携していません。

## フォークの識別情報とビルド設定 {#fork-identity-and-build-configuration}

- **リポジトリ**：`bloodf/ForgeU1`（旧名 `bloodf/SnapmakerU1-Extended-Firmware`。[README.md](../README.md)、[RELEASE.md](../RELEASE.md)、[RELEASE.dev.md](../RELEASE.dev.md) に記載）。
- **ベースの純正ファームウェア**：`2.2.0.262`（`U1_2.2.0.262_20261207151246_upgrade.bin`。[vars.mk](../vars.mk) で設定）。
- **バージョン規則**：リリースは [`scripts/next_version.sh`](../scripts/next_version.sh) と [`scripts/generate_changelog.py`](../scripts/generate_changelog.py) を使い、セマンティックバージョニング（`vMAJOR.MINOR.PATCH`、`v1.0.0` から開始、既定値は [vars.mk](../vars.mk) の `FORGEU1_VERSION`）に従います。上流の旧 `*-paxx12-*` タグは無視します。手動のローリングプレビューには `v<next>-develop-<sha>`、プルリクエストには `v<next>-pr<num>` を使います。`GET /firmware-config/api/capabilities` は `u1control` との互換性のために `"fork": "bloodf"` と `"codename": "bloodf"` を維持します。
- **OTA 更新**：すべてのビルドは `https://github.com/bloodf/ForgeU1`（[vars.mk](../vars.mk) の `FORK_SOURCE_URL`）を `/etc/FIRMWARE_SOURCE_URL` に埋め込み、ビルド時と起動時に上流の `paxx12` 更新ミラーを拒否します。`bloodf/SnapmakerU1-Extended-Firmware` を書き込み済みのプリンターでは引き続き `bloodf/ForgeU1` のリリースファイルをダウンロードできます。ファームウェア設定の**ファームウェア更新チャンネル**は既定で `auto`（リリースビルドでは `stable`、ローリングビルドでは `rolling`）を使い、`testing` と `none` に対応します。書き込み前にリポジトリの接頭辞、ビルドプロファイル、サイズ、SHA-256 チェックサムを検証します。`/usr/local/bin/curl` のリダイレクト先は HTTPS に限定されます。[インストールガイド](install.md)にある USB でのローカル更新も利用できます。
- **Cloudflare Pages の実行制限**：[`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) は `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` に限定されるため、フォークへのプッシュで上流のドキュメントがデプロイされることはありません。
- **上流との同期方式**：`git merge upstream/develop` で上流の変更を取り込みます。フォークの識別情報を持つファイルと取り込み済みの PR ブランチは、上流のコミットの上に重ねます。

## ForgeU1 develop {#forgeu1-develop}

- `64-app-openrfid` では、OpenRFID が Creality の材料コード `01004` を Hyper Stardust PLA として認識します。プロファイルに乾燥データの指定がないため、乾燥温度と乾燥時間はどちらも `0` として報告されます。
- HelixScreen を `1.1.6` から `1.1.7` に更新しました。新しいバージョンには U1 の入力シェーパー画面とベッドネジ画面に関する上流の修正が含まれ、印刷中は移動画面からヘッドを動かせなくなります。HelixScreen をインストール済みの場合は、ファームウェアの更新後に Firmware Config で **HelixScreen を更新** を実行してください。U1 実機では未検証です。
- Pushraker `0.4.10` は `0.4.9` を置き換え、通知テンプレートのメモリ使用量を制限し、印刷時間、重量、ファイル名が異常な G-code ファイルでも通知を送信します。

## ForgeU1 1.3.0 {#forgeu1-130}

`extended-module` のマニフェスト読み取り処理を更新するには、プロファイルに合った完全な Base `.bin` をインストールしてください。このバージョンは U1 実機では未検証です。

- 実験用の `extended-multiace` プロファイルでは multiACE `2.02` を使用します。Firmware Config とインストーラーは、`2.01.1` など古いバージョンを指定するローカル設定を無視します。プリンターがアイドル状態のときにパッケージを別途更新してください。プリンターが再起動します。
- `64-app-openrfid` では、OpenRFID が認識する TigerTag のブランド ID が 72 件増え（合計 210 件）、`vendor` テンプレートに対応する名前が表示されます。これまで不明だったこの 72 ブランドでは `unique_id` が変わるため、独自のエクスポーターを使う場合は注意してください。
- TigerTag の材料 ID 10222（MABS）も認識され、`ABS` として報告されます。その他の材料の対応付けは変わりません。温度は引き続きタグの値を使います。MABS と ABS の `unique_id` は異なる値になります。
- `64-app-openrfid` では、`openrfid_user.cfg` の `[webhook_exporter]` にある `headers` で、`headers = {"X-Source": "OpenRFID"}` のように、名前と値が文字列の JSON オブジェクトを指定できるようになりました。ヘッダーが不要な場合は、このオプションを省略するか `{}` を指定します。空のオプション、`null`、その他の無効な値の場合は、その webhook だけが送信されず、サービスは動作を続けます。送信エラーのログに URL は含まれません。
- `64-app-openrfid` では、OpenRFID が Snapmaker M1 タグのカラーモード（`MULTI_MODE`）を保持するようになり、グラデーションが分割された色として表示されなくなりました。
- `64-app-openrfid` では、OpenRFID がサブタイプコード 0 の Snapmaker M1 タグについて、`Reserved` ではなく、純正ファームウェアと同じく空のサブタイプを報告するようになりました。`unique_id` は変わりません。
- Firmware Config では、保存した設定は設定の再読み込みが終わった時点で確認表示され、時間のかかるステータスや更新の確認を待たなくなりました。

## ForgeU1 1.2.0 {#forgeu1-120}

SSH、起動スクリプト、カメラのバイナリ、Prometheus エクスポーター、HTTPS ツール、`rsync` を更新するには、プロファイルに合った完全な Base イメージ（`.bin`）をインストールしてください。このバージョンは U1 実機でのテストをまだ行っていません。

- `64-app-openrfid` は `OpenRFID#40`（OpenTag3D 2.004 のレイアウトに対応し、2.004 のタグで新しいバージョンの警告が記録されなくなります）と `OpenRFID#31`（17 種類の材料と 20 のブランドを追加する TigerTag データベースの更新）を取り込んでいます。
- root で実行されるサービスフック（`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`）と Wi-Fi の永続化（`49-feature-wifi-persistence`）は、`lava` が所有するディレクトリの外にある root 専用の `/oem/.hook-tmp` (`0700`) で一時ファイルを準備します。カメラのフックは、`.bak` バックアップをコピーする前に、既存の設定をハードリンクで固定します。
- `S49extended-config` と `S49modular-layer` は `sync-extended-config` でデフォルトファイルを同期し、`printer_data`, `config`, `extended` またはサブフォルダーがシンボリックリンクになっているパスはスキップします。リカバリーは、シンボリックリンクを含め、既存の `extended.backup.N` エントリをすべてスキップします。`firmware-config.py` の設定の復元は、root 専用の `/oem/.firmware-config-restore` (`0700`) でファイルを準備し、`lchown` を使い、準備先や入れ替え先のシンボリックリンクを拒否します。root で実行した場合、`extended-config.py` はシンボリックリンクの設定ファイルを拒否し、`fchown` は自身が排他的に作成したロックファイルにのみ実行します。また、読み取りやロックの際には、FIFO などの通常ファイルではないものを拒否します。プルリクエストの CI は `test_extended_config_sync.py` を実行します。
- `67-app-monitoring` は `prometheus-klipper-exporter` を `v0.19.0` に更新しました。このバージョンには U1 のコレクターがアップストリームで含まれています。ForgeU1 のフィラメント色の 16 進数検証は維持します。`temperature` が欠落または `null` でもエクストルーダーのその他の値を出力し、欠落したフィールドは省略して、報告されたゼロは保持します。
- `60-app-camera` はエンコード前に余分な V4L2 フレームを破棄するため、内蔵カメラのストリームは要求したフレームレートを保ちます。
- リモート画面、OpenRFID、クラウド、VPN、Prometheus エクスポーターの init スクリプトは、デーモンを起動できない場合に `FAIL` を報告します。`extended-pkg` はパッケージを削除できない場合に失敗を報告します。
- `30-feature-ssh` は `authorized_keys_root` と `dropbear_ed25519_host_key` を、`lava` が所有する `/oem/printer_data/` の外にある root 専用の `/oem/dropbear/`（`0700`）に保存します。既存のファイルは一度だけ移行し、古い `/root/.ssh/authorized_keys` のシンボリックリンクは張り替えます。`authorized_keys_lava` は `/oem/printer_data/dropbear/` に残ります。起動時に `S50dropbear` が停止しないように、FIFO やディレクトリなど通常ファイルではない鍵ストアは拒否します。移行したホスト鍵の再生成方法は [SSH アクセス](ssh_access.md)で説明しています。
- root で実行されるサービスフック（`60-app-camera`、`38-feature-spoollink`、`46-feature-u1-apis`、`69-app-helixscreen`）は、`printer_data` 配下のパスにシンボリックリンクがないか確認し、設定ファイルを一時ファイル経由でアトミックに書き込みます。これにより、シンボリックリンク経由の上書きと、再帰的な `chown` が範囲外に及ぶことを防ぎます。
- 従来の `18_firmware_upgrade.yaml` は、保留中のアップグレード状態を `/tmp` ではなく root 専用の `/run/firmware-upgrade`（`0700`）に保存します。`export-extended-config` は Python の `tarfile` でバックアップを作成し、所有者をまたぐハードリンクと、`extended/` と `/usr/local/share/` の外を指すシンボリックリンクを除外します。
- PR の CI は `test_init_launch.py`、`test_dropbear_keys.py`（純正の `S50dropbear` に対しても実行）、`test_camera_hooks.py`、`test_fps_pacer.py`、`test_moonraker_hook.py`、`test_config_backup.py`、およびサブディレクトリの Moonraker サムネイルを検証する `#941` のテストスイート（`test_metadata_thumbnails_941.py` と `test_metadata_thumbnails_941_slic3rpe.py`）を実行します。
- `64-app-openrfid` に `OpenRFID#28`、`OpenRFID#32` のベッド温度の修正、`OpenRFID#37` の複数色の処理の修正を取り込みました。OpenTag3D は `bed_temp` が未設定の場合、`min_bed_temp` または `max_bed_temp` を使います。TigerTag は `0` ではなくタグに記録されたベッド温度を返します。OpenSpool はリスト以外の `additional_color_hexes` の値を無視し、デコードされたすべての色を `unique_id` のハッシュ計算に含めます。
- PR の CI は `spool_history_test.py`、`test_openrfid_wrapper.py`、`test_helixscreen_wifi_hook.py`、`test_multiace_config_sanitizer.sh` を実行します。インストール済みの OpenRFID パッケージを検証するループでは、ラッパー単体のテストをスキップします。
- `48-feature-https` で `acme.sh` を `3.1.8` に、`dnspython` を `2.9.2` に更新しました。`forgeu1-https` は `ec-384` 鍵を要求し、`--issue` 時に `acme.sh` の段階的な鍵更新を使うため、定期更新で既存の `ec-256` 証明書を `--force` なしで移行できます。
- `01-system-utils` で OpenSSL 3 に対して `rsync` `3.2.9`（3.2 LTS）をソースからビルドし、プロトコル 31 を維持したまま `3.2.8` と `3.2.9` のセキュリティおよびデータ保全の修正を取り込みました。

- `octoeverywhered` はデーモンのプロセス内で Moonraker の API キーを読み取ります。キーは起動時の JSON 引数、環境変数、起動ログ、`syslog` に残りません。`octoeverywhere.conf` がなければモード `0600` で作成し、シンボリックリンクは拒否します。連携サービスの設定を書き込めない場合は起動を中止します。Moonraker の認証を有効にして OctoEverywhere を使っていた場合は、更新後に Moonraker の API キーを再発行してください。
- `15_settings_security.yaml` は Moonraker の `admin` の新しいパスワードを、コマンドラインではなく標準入力（`--data-binary @-`）で `curl` に渡します。`extended-config.py` は `O_NOFOLLOW` でロックファイルを開き、エラー時にファイル記述子を閉じます。`S49extended-config` は既定のファイルをコピーする前にリンク切れのシンボリックリンクを削除し、USB 経由の SSH 復旧が始まる前に `extended2.cfg` を復元します。
- `30-helixscreen.sh` はアクセス前に `/oem/printer_data/gui/wpa_supplicant.conf` とその親ディレクトリがシンボリックリンクでないことを確認します。保存した Wi-Fi 設定のモードを `0600` に設定し、`chmod` または `chown` が失敗した場合は `wpa_supplicant` を再起動しません。
- `S99openrfid` は `/var/run/openrfid.cfg` を `openrfid.py` に渡します。このスクリプトは `O_NOFOLLOW` を指定して統合した設定を書き込み、ファイルのモードを `0600` に設定します。ログディレクトリを `O_DIRECTORY | O_NOFOLLOW` で開き、`openrfid.log` を `fstat` で検査します。午前 0 時のログ切り替えや古いバックアップの削除ではシンボリックリンクをたどりません。ファイルへの記録が拒否されても `syslog` と `stderr` への出力は続きます。
- `OpenRFID#47` OpenRFID は UID が空の場合、従来の上限まで読み取りを再試行します。スキャン中に届いた要求には、規定の試行回数がすべて残ります。
- `#725` SpoolLink はスプールごとの使用量をミリメートル単位で Moonraker のジョブ履歴（`spool_usage`）に記録します。Moonraker はこの履歴フィールドの追跡に `basic` 戦略を使用します。
- `#1031` USB 経由の SSH 診断は、Dropbear の識別メッセージと `eth0` または `wlan0` に設定されるグローバルスコープの IPv4 アドレス（DHCP または静的設定）をバックグラウンドで最大 90 秒待ちます。
- `#1023` `#981` Firmware Config は同一プロセス内で `if_config` を評価し、読み取り用のスレッドを最大 2 本に制限します。
- `stream-webrtc` はオファーに `"iceServers": []` を含め、Fluidd `v1.39.0` が後から届く ICE 候補を転送できるようにします。
- `#553` `#1029` ガイドでは Syncthing `v2.2.0` を含む全 5 種類の単体パッケージを扱います。U1 の内蔵カメラによるタイムラプス撮影と、`fix_timelapse` で残っているフレームを復旧する方法も説明します。
- すべての更新クライアントが各 `## Notice` セクションを保持します。旧 OTA クライアントはダウンロード前にファームウェアの取得元 URL を確認します。
- OctoEverywhere の単体パッケージを `5.4.1` から `5.5.2` に更新しました。
- `OpenRFID#36` OpenRFID は TigerTag のタグから 2 色目と 3 色目を読み取ります。
- `OpenRFID#42` OpenRFID は `PEBA` と `TPE` を含む Snapmaker 標準の全 18 種類の材料を認識します。
- `#1034` SpoolLink のテストではコンポーネントを厳密に検索し、Moonraker の `spoolman` がなくてもカードの再スキャンでスプールを再読み込みできることを確認します。

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 は `upstream/develop` の `cf0fc0d8` までの変更を取り込みました。HelixScreen は `1.1.6` を維持し、`#1026` の代わりに独自のアシスタントを使用します。
- Base `1.1.0` では RTSP 配信をクライアントごとに再開できます。4 つのホットエンド、使用中のツール、フィーダーの各チャンネルに対応する Prometheus メトリクスを追加しました。
- ファームウェア設定とフィラメント管理は、ブラウザーの言語設定を共有します。ウェブパネルとウェブサイトは、ヘブライ語を含む 15 言語に対応します。[オフラインガイド](firmware_config.md)は英語のままです。[タッチスクリーンのカスタム翻訳](touchscreen_translations.md)は上流の `#1032` に準拠します。
- SpoolLink とフィラメント管理は、Spoolman の結果が 1,000 スプールを超える場合もページを順に取得します。OpenRFID は Bambu の 2 色タグの 2 色目を正しいバイト順で読み取ります（`OpenRFID#50`）。
- ツール交換に失敗するとタイマーを消去します。[ツール交換時のスマートプライミング](u1_apis.md#smart-toolchange-prime)（`u1-klipper#21`）、ドライバーファンのブースト（`#932`）、ノズルの急速冷却（`#903`）は、個別に有効化する機能です。使用前に基板の対応と造形時の挙動を確認してください。
- [USB デバイスルール](data_persistence.md#usb-device-rules)は個別に有効化する必要があり、制限付きのルール形式を使います（`#1046`、`#1047`）。保存した Wi-Fi ネットワークは再起動しても残ります（`#592`）。診断情報では `psk` の値を伏せます。内蔵カメラの露出は既定で自動です（`#862`）。
- [HTTPS](https.md)（`#848`）、[Syncthing](syncthing.md)（`#1042`）、Pushraker `0.4.9`（`#1048`）を使うには、新しい Base イメージをインストールしてください。HTTPS と Syncthing は既定で無効です。Pushraker は大きな造形ファイルを読み込む際のメモリ使用量を制限します。
- カメラの手動露出、Wi-Fi ネットワークの永続保存、Ask AI にも `1.1.0` のベースイメージが必要です。古いベースイメージでは、Firmware Config から診断情報を収集してください。コマンドラインでは引き続き古いフィルターが使われます。
- [AI に質問](assistant.md)は読み取り専用の独立した実装です。ローカルのガイドと任意のブラウザーモデルを使用します。プリンター上でモデルは実行せず、`paxx12/ai-assistant` のコードも含みません。
- ホスト用のリソースパッカーは、最上位ビットが立った整数と短いファイル名を処理できます。プルリクエストのチェックでは `extended-paxx12` もビルドします。

## 取り込んだ上流のプルリクエスト {#integrated-upstream-pull-requests}

以下の上流プルリクエストは、フォークの `develop` に取り込まれています。Klipper、`fluidd.cfg`、Moonraker の全パッチについて、純正 `2.2.0` のソースに対するドライランで適用を確認しました。日常的に使う前に、プリンター実機でのテストが必要です。

| PR | タイトル | 備考 |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | [`scripts/create_firmware.sh`](../scripts/create_firmware.sh) に含まれます。 |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID が起動時に Moonraker の購読を再試行します。 |
| `#827` | `Remote screen: proxy /screen/stream` | [リモート画面アクセス](remote_screen.md)を参照してください。 |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | `topbar.js` でポートを除いてホスト名を比較します。 |
| `#993` | `Run Firmware Config read commands in a small thread pool` | 単体テスト付き。 |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | 更新中も操作確認を保持し、応答しない読み取りをタイムアウトします。 |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | `printer_v2.cfg`（`gd32h757`）に拡張しました。単体テスト付き。 |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | [Spoolman 連携](spoolman.md)を参照してください。 |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | HTTP エラー処理を改善し、Spoolman の再接続時にチャンネルを復旧します。 |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | 装着時に保管場所を置き換え、取り外し時は `<printer> T<n>` だけを消去します。 |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | チェリーピックのみ。OpenRFID のサブタイプコード 9〜18、不明なサブタイプの代替処理、`2.2.0` `Gradient`（`19`）。 |
| `#999`（`6d5ae7e5`） | `openrfid: derive SKU from card UID` | 安定した非ゼロの `SKU` により、`print_task_config` が OpenSpool の交換を無視しなくなります。 |
| `#942` | `Add configurable RFID holder mapping` | ホルダーの割り当て、交換プレビューのロック、再起動失敗の報告。 |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`。ツール交換をまたいで倍率適用前の速度を保持します。 |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | `11-patch-klipper` に `11_purifier_startup_detection.patch` として移動。純正の `2.2.0` にはまだ不具合があります。 |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Moonraker のパッチのみ。Klipper の `toolchange_guard.cfg` の変更は含みません。 |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | `extended-afc` のサムネイルパッチも更新します。 |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` の鍵とホスト鍵は `/oem/dropbear/` に保存されます（`/oem/printer_data/dropbear/` から移行）。`lava` の鍵は `/oem/printer_data/dropbear/` に残ります。[SSH アクセス](ssh_access.md)を参照してください。 |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | `libv4l2-imposter.so` に合わせてリベースしました。 |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen`（`libgui-screen-fix.so`）。DRM コネクターのポーリングも無効にします。 |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | [カメラのサポート](camera_support.md)を参照してください。 |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | [ソースからビルドする](development.md)を参照してください。 |
| `#1010` | `Update multiACE to v2.01` | [multiACE](multiace.md) を参照してください。 |
| `#763` | `Park safely when pausing a print-by-object job` | 純正の `2.2.0` `fluidd.cfg` に移植し直しました。`INNER_PAUSE` は背の高い造形済みの部品を避け、`INNER_RESUME` は先に `XY` を動かします。 |
| `#1043` | `Add a skew correction guide for extended/klipper/` | [直交度補正](skew_correction.md)を参照してください。 |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`。3 つの設定は造形中は変更できません。[印刷開始時の手順](tweaks.md#print-start-steps)を参照してください。 |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | 新しいオーバーレイ `43-feature-switch-print-extruder`。PR の Pushraker 固定コミットは含めていません（このフォークはすでに `0.4.10` を同梱しています）。参照：[印刷中のツールヘッド切り替え](switch_print_extruder.md)。 |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | 新しいオーバーレイ `44-feature-backup-toolhead`。デフォルトでは無効です。このフォークでは `SWITCH_PRINT_EXTRUDER` による一時停止を無視し、復元ファイルを安全に扱います。参照：[予備ツールヘッド](backup_toolhead.md)。 |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`。グラデーションのパッチ `05` にリベースしました。 |

## 上流向けの修正（`wave-3`） {#upstream-targeted-fixes-wave-3}

以下のブランチは `upstream/develop`（`7a94b56a`）を直接ベースとし、フォークの `develop` に取り込まれています。

| Issue / ブランチ | 概要 | 取り込み時の備考 |
|---|---|---|
| `chore/helixscreen-1.1.4` | 同梱の HelixScreen を `1.1.3` から `1.1.4` に更新 | `69-app-helixscreen` `extended-pkg/helixscreen` でアーカイブの SHA-256 と構成を確認しました（`#1012`/`#1021` に関連）。 |
| `#977`（`fix/octoeverywhere-oom-supervision-977`） | OctoEverywhere の cgroup 上限を `128M` に引き上げ、`fake-service --retry 5` で監視 | ログのローテーションを保護し、`S99cloud` の動作しない `-u lava` マッチフィルターを削除し、`octoeverywhered` の `$DIR`/`$STATE_DIR` の処理を修正します。 |
| `#1028`（`fix/usb-enable-ssh-1028`） | `S49extended-config` で USB トリガー `enable-ssh.txt` と `enable-ssh.txt.txt` に対応 | `S50dropbear` の起動前に `[remote_access] ssh = true` を再度有効にし、復旧時の動作を[ファームウェア設定](firmware_config.md)と [SSH アクセス](ssh_access.md)に記載します。 |
| `#986`（`fix/spoollink-direct-assign-986`） | `POST /server/spoollink/assign`（`server.spoollink.assign`）と Klipper の `status: "clear"` を追加 | フィラメント管理から G-code キューを経由せずに実行します（`-32601` の場合に限り `SET_SPOOL_ID` に切り替えます）。クリア時に `FLOW_RESET_K` は実行しません。 |

`wave-4` で解決済み。SpoolLink は Spoolman の `variant` フィールドの特別値 `-` と `none` を、明示的に空のサブタイプとして扱います。フォームで `variant` が空白または `'""'` の場合は、従来どおり Snapmaker の `Basic` にフォールバックします。

## 第 4 弾の堅牢化、修正、ファームウェア設定の切り替え {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **ファームウェア設定**：`extended-config.py` は許容範囲の広いパーサー、ファイルロック、アトミックな書き込みを使います。ウェブのバックエンドは同一オリジンの CSRF 検査、操作の直列実行（`409`）、造形中の保護、任意入力、`.tar.gz` 形式の設定バックアップと復元に対応します。操作は専用の cgroup で実行し、クライアントが切断しても継続します。読み取り専用 USB ドライブで `S49extended-config` が再起動を繰り返す問題を修正し、`gd32h757` で v1 の調整用ファイルを削除します。
- **実行環境と診断**：`fake-service` は指数バックオフでサービスを再起動し、60 秒間安定すると待機時間をリセットします。VPN、クラウド、リモート画面、Prometheus エクスポーターを監視します。機密情報を伏せた `extended-diag` アーカイブと、メモリおよび cgroup の状態表示を追加します。`extended-pkg` はアトミックに処理し、ダウンロードにはタイムアウトを設けます。SSH 鍵の保存先がシンボリックリンクの場合は拒否します。
- **Moonraker、OTA、カメラ**：`notify_klippy_ready` と `_klippy_started` の競合、サブフォルダー内のサムネイル検索（`extended-afc` も対象）を修正します。`fork-firmware-upgrade.py`（SHA-256 を検証する GitHub Releases）と、内蔵カメラの配信モード、カメラ制御用リンクを追加します。
- **SpoolLink と RFID**：色数を最大 5 色に制限し、タグの `SKU` を渡します。保管場所の同期はチャンネル単位で直列に処理し、再接続時にやり直します。Moonraker の起動を妨げなくなりました。重複 UID の保護（`#694`）、グラデーションとアルファ付きの色（`#818`）、スプール ID の破棄に関する診断（`#1003`）、`variant` の特別値（`#897`）、`CARD_UID` の保持（`#847`）を追加します。OpenRFID の PR `#45` の Unix ソケットエクスポーターを含みます。フィラメント管理は G-code 引数を無害化し、非表示のタブではポーリングを一時停止します。
- **Klipper の安全対策**：オブジェクト単位の造形で安全な一時停止を設定できるようにし、エラーを分離するライフサイクルフック（`print_hooks.py`）を追加します。`TURN_OFF_HEATERS` の後に `_CANCEL_PRINT_` を実行し、未使用の TMC ドライバー設定を `tmc_autotune.cfg` から削除します。
- **CI とビルド**：変更履歴のタグ照合、ローリングリリースのノート、キャッシュキーを修正します。コミット SHA に基づいて PR コメントを解決し、プルリクエストで実行する単体テストを増やします。`AFC-Klipper-Add-On` のバージョンを固定し、`scripts/check_patches.sh` と `upstream_sync_check.yaml` を追加します。

### ファームウェア設定に追加したページと切り替え項目 {#new-firmware-config-pages-and-toggles}

| セクション | キー / ID | 操作項目 | 既定値 |
|---|---|---|---|
| ウェブ | `protect_active_print` | 処理中の造形を保護（`true` / `false`） | `true` |
| ウェブ | `config_restore` | 拡張設定の復元（`true` / `false`） | `true` |
| 復旧（操作） | `export-extended-config` | 拡張設定のバックアップをエクスポート（`tarfile`） | — |
| カメラ | `camera-internal-stream-mode` | 内蔵カメラの配信モード（`webrtc` / `h264` / `mjpeg`） | `webrtc` |
| カメラ（リンク） | `internal-camera-controls`、`usb-camera-controls` | `/webcam/control`、`/webcam2/control` | — |
| サービス（操作） | `restart-cameras` | カメラ配信を再起動 | — |
| 連携 | `fork-firmware-upgrade` | フォークのファームウェア更新（GitHub）（`none` / `stable` / `rolling`） | `none` |
| 更新（操作） | `fork-firmware-upgrade-check`、`fork-firmware-upgrade-install` | GitHub リリースの更新を確認してインストール | — |
| 連携 | `spoolman_mirror_location` | Spoolman の保管場所を同期（設定に表示、任意の `PRINTER_NAME`） | `disabled` |
| 連携 | `spoolman_duplicate_uid_guard` | UID の重複防止（`#694`） | `true` |
| 連携 | `spoolman_extended_colors` | 拡張メタデータ（色）（`#818`） | `true` |
| 連携 | `spoolman_drop_logging` | スプール ID の破棄に関する診断（`#1003`） | `false` |
| Snapmaker コンポーネント | `openrfid_transport` | OpenRFID と Moonraker の通信方式（`socket` / `http`） | `socket` |
| 造形設定 | `pbo_safe_pause` | オブジェクト単位の造形で安全に一時停止（`enabled_2mm` / `enabled_5mm` / `disabled`） | `enabled_2mm` |
| 調整 | `klipper_hooks` | Klipper のライフサイクルフック（`enabled` / `disabled`） | `enabled` |
| 調整 | `wlan_powersave_disable` | Wi-Fi の省電力を無効にする（`true` / `false`） | `true` |
| 監視とデバッグ | `service_supervisor` | サービスの自動再起動を監視（`true` / `false`） | `true` |
| 監視とデバッグ | `memory_status` | 詳細なメモリ状態の表示（`true` / `false`） | `true` |
| 状態 | `memory` | メモリと cgroup のパネル（`ext/*`、`oom_kill`、`memory.peak`） | — |
| トラブルシューティング（操作） | `collect-extended-diag` | 詳細な診断情報を収集（機密情報を伏せた tar アーカイブ） | — |

## 第 7 弾の `u1control` インターフェイス仕様、画面に依存しない AI、モジュール化 API {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

リクエストとレスポンスのスキーマ、および Klipper の状態オブジェクトについては、[ForgeU1 の API とインターフェイス仕様](u1_apis.md)を参照してください。第 7 弾の追加はすべて `04-modular-updates` のパス内に収まります（`U1_layer_*.tar.gz`）。

- **インターフェイス仕様**：nginx の `auth_request` を `X-Api-Key`、JWT、Cookie、ワンショットトークンで利用できます。Klipper の再起動または本体の再起動を行う全設定・操作に `block_while_printing: true` を追加します。空気清浄機の排気状態、SpoolLink の状態、`GET /firmware-config/api/capabilities` も追加します。
- **API**：NTAG213 の読み取り専用参照に対応する RFID、造形スケジューラー、キャリブレーション概要と成果物、稼働状況のテレメトリー、カメラ制御、造形前チェック。
- **Klipper のオブジェクトと調整項目**：`CHAMBER_SOAK`、`u1_pause_at_layer`、`U1_QUIET_MODE`、`u1_toolchange_stats`、および任意で有効にする `phase_stepping_unlocked` と `adaptive_pa_coil`。
- **AI による造形不良検出**：どちらの画面（`25-ai-detection-guard.sh`、`17_defect_detection_webhooks_reply.patch`）でも動作します。

## Snapmaker `u1-klipper` および `u1-moonraker` からバックポートした修正 {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| 上流 PR | パッチ | 概要 |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | `max(1.0, duty + 0.05)` を `min(1.0, duty + 0.05)` に変更します。第 3 段階のロードを再試行するとき、`1.0`〜`1.20` に一度に上げず、`0.85` から `1.0` まで徐々に上げます。 |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | 別の速度フィールドが無効と判定された場合も、G-code ファイルの検証済みのノズル温度を `FLOW_CALIBRATE` に保持します。 |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | `self.kin` で定義されている場合、`toolhead` の状態に `max_z_velocity` と `max_z_accel` を報告します。 |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | スキップしたオブジェクトを離れた後、最初の XY 移動より先に Z 軸を上げます（`#24` に重ねて適用）。 |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | フィラメント切れで一時停止した後に同じフィラメントを再度送ると、測定済みの流量係数を保持します。 |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | `dict(...)` を使って `result.get("print_stats", {})` をコピーし、WebSocket クライアントが接続していないときも一時停止・キャンセルのイベントを発行します。 |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | 不足している `BaseSlicer` の U1 パーサー用スタブを 5 つ追加し、Cura など Orca 以外のスライサーで `AttributeError` が発生しないようにします。 |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Moonraker の CORS レスポンスで `Access-Control-Allow-Headers` に `X-Request-Id` を追加します。 |

Snapmaker 上流から取り込まなかった変更は、`u1-fluidd`（`1.36.2`。ForgeU1 の `v1.39.0` より古い）、`u1-moonraker#12`（`extended-afc` と競合し、`01_fix_unescaped_quotes.patch` ですでに引用符を取り除いている）、`u1-moonraker#11`（純正 `2.2.0` に含まれる）、`u1-klipper#19` と `u1-moonraker#16`（レビュー専用）、`u1-klipper#26`（198 ファイルに及ぶ一括 PR）、`u1-klipper#16`（XY の再原点復帰を伴う未検証の退避再試行）です。

フィラメント管理の静的ページには nginx の `auth_request` を適用しません。ページの読み込み時は Bearer トークンが送られず、`force_logins` では `401` が返るためです。データは引き続き認証済みの Moonraker WebSocket を使用します。

## 第 5 弾のアプリ更新とリリース準備 {#wave-5-application-updates-and-release-readiness}

| コンポーネント | 更新前 | 更新後 | 備考 |
|---|---|---|---|
| Fluidd（`62-app-fluidd`） | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` は新しいルート専用のナビゲーション `allowlist` を受け付けます。 |
| `multiACE`（`mods/multiace`） | `v2.01` | `v2.01.1` | コミット `ce7017c` の修正版プレリリース。 |
| `prometheus-klipper-exporter`（`67-app-monitoring`） | `9eacec28` | `7c0c8206` | `go.mod` に `go 1.25` が必要なため、`GOTOOLCHAIN=auto` を設定します。 |
| `pandabreath-klipper`（`37-feature-chamber-heater`） | `2fc8c03b` | `28541550` | `v1.0.3` と `v1.0.4` に対応。 |
| `AFC-Klipper-Add-On`（`mods/afc`） | `9d18ca2b` | `790e74d4` | ドキュメントのみの PR `#992`。 |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) はセマンティックバージョニングのタグまたは手動起動で実行されます。`extended`、`extended-afc`、`extended-multiace` をビルドし、モジュールレイヤーとアプリのマニフェストを添付します。[CHANGELOG.md](../CHANGELOG.md) からチェックサム付きのリリースノートを作成します。
- `extended-config.py` はロックファイルをドットファイルにし、Fluidd で非表示にします。
- `extended-diag` は `auth` のキーや URL 内の認証情報も伏せます。
- `S99cloud` は OctoEverywhere が 10 秒以内に終了しない場合、その cgroup を強制終了します。
- `01-check-ssh-config.patch` はシンボリックリンクになっている `.ssh` ディレクトリを拒否します。

ほかに、`#981`（ファームウェア設定のメモリ不足。読み取りプール、`64M` の cgroup 上限、`fake-service` で対応）、`#883`（`02-subscription-cache-exclusions.patch`）、`#835`（`#999` のサブタイプコード）、`#792`（**RFID リーダー出力（スロット 3・4）** の切り替え）にも対応しました。

## 第 6 弾の上流からの取り込み、修正、ファームウェア設定の切り替え {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **ビルドとドキュメント**：`rsync 3.2.7` を OpenSSL 3 向けにソースからビルドします（`#970`、`#632`）。シバン、改行、ビルド環境のチェックと、ダウンロードのアトミックなキャッシュ処理（`#801`）を追加します。AllMyPrinters（`#1011`）、復旧用ファイル（`#926`）、Wi-Fi の互換性（`#877`）について記載します。
- **Klipper**：エクストルーダー単位のプレッシャーアドバンスのロック（`#745`）、流量キャリブレーションと造形タスクのパーセント指定の線幅（`#824`）、空気清浄機の起動タイムアウト（`#989`）、排気ファンの手動ロックと最低速度（`#851`、`#895`）、任意の Panda Breath 冷却待ち（`#708`、`#552`）、`#842`、`#766`、`#735`、`#913` の調整を追加しました。`14_resonance_tester_debug_shapers.patch` は `TEST_RESONANCES` `TypeError` を修正します。スマート流量キャリブレーション（`#906`、`#556`）を改修し、`[save_variables]` を `multiACE` と共有します。
- **Moonraker、認証、カメラ**：`#824` のメタデータ、mDNS ホスト名の別名（`#975`）、Desterly の `sudo` 互換機能を介した Fluidd からのホスト再起動とシャットダウン（`#783`）に対応します。造形中は `409` で拒否します。OctoEverywhere はウェブ認証と併用できます（`#752`）。カメラ配信にはログインを必須にできます（`#653`）。`:8554` と `:8555` の RTSP は引き続き認証なしで利用できます。
- **SpoolLink と RFID**：`extended-afc` での `SET_SPOOL_ID` の衝突を修正し、素材名とメーカー名の前後の空白を除去します（`#617`）。Spoolman からカードのキャッシュを更新し（`#902`）、タグのサブタイプを保持します（`#366`）。Fluidd で選択したスプールを割り当てられます（`#617`）。`SPOOLMAN_CORS_ORIGIN` について記載しました（`#703`）。OpenRFID は OpenSpool のグラデーション色（`#818`）、Bambu のサポート材（`#762`）、タグのないスプールの任意の解除（`#999`）に対応します。オプションのライターは OpenSpool の NTAG215 と NTAG216 タグに対応します（`#1030`）。
- **システム**：機器のホスト名（`#979`）、最新の MCU への書き込みのスキップ（`#1024`）、Headscale など独自の Tailscale 制御サーバー（`#517`）、USB に保存する SSH 診断ログ（`#1031`）。
- **タッチスクリーンの言語**：ポーランド語、イタリア語、欧州ポルトガル語（`#1007`、`#917`）。純正の `gui` バイナリはそのまま使用します。

### 第 6 弾で追加したファームウェア設定 {#new-wave-6-firmware-config-settings}

| セクション | キー / ID | 操作項目 | 既定値 |
|---|---|---|---|
| ウェブ | `host_power_actions` | Fluidd からホストの再起動とシャットダウン（`true` / `false`） | `true` |
| リモートアクセス | `protect_cameras` | カメラ配信を保護（`true` / `false`） | `false` |
| リモートアクセス | `vpn_login_server` | Tailscale 制御サーバーの URL（任意）（`LOGIN_SERVER`） | — |
| ネットワーク | `hostname_mode` / `hostname` | ホスト名（`stock` / `auto` / `override`） | `stock` |
| ネットワーク | `mdns_hostname_alias` | mDNS ホスト名の別名（`true` / `false`） | `true` |
| フィラメント検出 | `rfid_tag_writer` | RFID タグの書き込み（`true` / `false`） | `false` |
| フィラメント検出 | `rfid_clear_stale` | タグのないスプールの割り当てを解除（`true` / `false`） | `false` |
| Snapmaker コンポーネント | `gui_language` | タッチスクリーンの言語（`stock` / `pl-PL` / `it-IT` / `pt-PT`） | `stock` |
| 連携 | `skip_current_mcu_flash` | 最新の MCU への書き込みをスキップ（`true` / `false`） | `false` |
| 連携 | `spoolman_cache_reconcile` | Spoolman カードのキャッシュを整理（`true` / `false`） | `true` |
| 連携 | `spoolman_keep_tag_subtype` | タグのサブタイプを保持（`true` / `false`） | `true` |
| 連携 | `spoolman_fluidd_assign` | Fluidd で選択したスプールを割り当てる（`true` / `false`） | `false` |
| 連携 | `panda_wait_cooldown` | Panda Breath の冷却を待つ（`enabled` / `disabled`） | `enabled` |
| 造形設定 | `smart_flow_calibration` | スマート流量キャリブレーション（`disabled` / `enabled`） | `disabled` |
| 造形設定 | `exhaust_manual_lock` | 排気ファンの手動ロック（`disabled` / `enabled`） | `disabled` |
| 造形設定 | `exhaust_min_speed` | 排気ファンの最低速度（`0` / `10` / `20` / `30`） | `0` |
| 調整 | `host_temperature_sensor` | メインボードの温度センサー（`disabled` / `enabled`） | `disabled` |
| 調整 | `z_accel` | Z 軸の加速度（`stock` / `300` / `200` / `100`） | `stock` |
| 調整 | `idle_timeout` | 待機タイムアウト（`stock` / `600` / `1200` / `1800` / `3600`） | `stock` |
| 調整 | `gcode_arcs` | 円弧の分解能（`stock` / `fine`） | `stock` |
| 調整 | `shaper_graphs` | 入力整形グラフ（`disabled` / `enabled`） | `disabled` |

### 第 6.1 弾の調整と純正 `2.2.0.262` に対する検証 {#wave-61-polish-and-stock-220262-verification}

- **電源操作の保護（`08-guard-power-during-print.patch`）**：`systemUpgrade.sh` または `rk_ota` の実行中、`/machine/reboot` と `/machine/shutdown` は `409` を返します。Klipper に接続できないときや `protect_active_print` がオフのときも同様です。
- **mDNS の別名（`07-mdns-hostname-alias.patch`）**：複数のプリンターで衝突しないように、ホスト名モードが `stock` の場合は `U1.local` を登録しません。それ以外のモードでは純正の `U1` がシステムのホスト名に解決されます。カスタムの `mdns_hostname` は常に登録されます。
- **スマート流量キャリブレーション（`15_flow_calibrator_end_result.patch`）**：対象のエクストルーダーに `current_k` がある場合にのみキャリブレーションを省略し、適用した値を記録します。
- **NDEF の解析（`12-add-ntag-raw-tag-access.patch`）**：`[components] rfid_tag_writer` がオンの場合のみ厳密に解析するため、オフなら旧型タグや複製したタグを引き続き読み取れます。
- **純正 `2.2.0.262` のルートファイルシステムで検証済み（Docker、実機なし）**：ホスト名ファイル、`matplotlib 3.8.2`、`systemUpgrade.sh`、全 4 カメラの配信パスを保護した `nginx -t`、純正ローダーでの `rsync 3.2.7` ビルド、`printer.cfg` と `printer_v2.cfg` の両方での `41-feature-generic-purifier` パッチ。

## 上流との同期（`5f58921a`）と同梱アプリの更新 {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop`（`5f58921a`）をマージ**：`Update HelixScreen to v1.1.4 (#1035)` を含みます。
- **HelixScreen `1.1.6`**（`1.1.5` の後）：U1 のフィラメント切れ、ホーム画面のツール切り替え、長時間のベッドメッシュ処理、再接続の再試行に関する修正を追加しました。
- **`prometheus-klipper-exporter` `v0.18.0`**（`61658f12`）：上部カバーの指標向けのオプションモジュール `snapmaker_purifier` を追加しました。
- **Mainsail `v2.20.0`（`#1039`）**：`1f26f66b` をチェリーピックしました。
- **DragonBreath `v1.1.22`**：純正の NTC 温度曲線を復元し（約 2 °C のずれを修正）、単発の PTC ADC の急変を 3 サンプルの中央値で除去します。
- **RFID タグライターの報告（`#1030`）**：`01f49801` をチェリーピックしました。`FILAMENT_TAG_PEEK` はタグの未検出や読み取り失敗をコンソールに表示し、U1 の画面では例外として表示しません。`FILAMENT_TAG_WRITE` はタグの確認を最大 `30 s` 待ちます。
- **NTAG213 の読み取り対応（`#1033`）**：タグが NTAG215 または NTAG216 と報告しない場合、`13-read-ntag213.patch` はページ 45 で読み取りを止めます。[RFID のサポート](design/rfid.md)を参照してください。
- **SpoolLink でタグのないスプールの割り当てを解除（`#1034`）**：**タグがない場合にスプールの割り当てを解除**（`[spoolman] clear_missing_card`、既定値 `true`）。
- **ファームウェア書き込みの復旧手順（`#1037`）**：[インストールガイド](install.md)に `37437566` を取り込みました。
- **SSH ホスト鍵（`30-feature-ssh`）**：シンボリックリンクの Ed25519 ホスト鍵を拒否し、`root:root` と `0600` を強制します。
- **フォーク専用のファームウェア更新**：ビルドと起動フックは上流ミラーを拒否します。`fork_upgrade` の既定値は `auto` です。[ファームウェアの更新](firmware_upgrade.md)を参照してください。
- **モジュール分割ファームウェア更新（`04-modular-updates`）**：完全に一致する `BASE_VERSION` 上でレイヤーを読み取り専用でマウントします。アプリの上書きはデータのみに限定し、未確認の起動が 2 回続くとロールバックします。USB 復旧ではレイヤーをクリーンアップします。[モジュール分割ファームウェア更新](modular_updates.md)を参照してください。

## Snapmaker U1 Studio の画面、オフラインヘルプ、Fluidd と Mainsail のテーマ {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [ファームウェア設定](firmware_config.md)を刷新しました。U1 Studio のダークとライトの配色、画面幅に応じたナビゲーション、コマンドパレット（`/` または `Ctrl+K`/`⌘K`）、テレメトリーカード（システム、ネットワーク、eMMC の摩耗、メモリ）、変更項目とカテゴリのフィルター、`T0–T3` RFID ホルダーの交換図、タイマーとリアルタイムログを備えた操作パネルを追加しました。
- オフラインドキュメントを追加しました。`scripts/build_docs_bundle.py` が `docs-bundle.json`（操作ガイドと全索引）および `docs-reference.json`（必要時に読み込む開発者向けおよび設計の資料）にまとめます。XSS を防ぐ DOM 専用の Markdown レンダラーを使い、**ヘルプとドキュメント**画面と項目別のヘルプパネルに表示します。
- Fluidd と Mainsail に U1 Studio のテーマを追加しました（`[web] theme`：`u1-dark`、`u1-light`、`stock`。既定値 `u1-dark`）。緊急停止ボタンには引き続きコントラストの高い深紅を使用し、ユーザーによる `.theme/` と `.fluidd-theme/` の上書きも適用されます。両アプリに 4 ツールヘッドを表す `u1.svg` ロゴを追加しました。

## `2.2.0` の上流での既知の問題 {#known-220-upstream-issues}

- **HelixScreen の接続切れ（`#1012`、`#1021`）**：上流の未解決 Issue では、HelixScreen の接続切れ（`disconnected`）や `2.2.0` ローリングビルドに接続できず更新できない問題（`v2.2.0-paxx12-develop-f312e3a`、`v2.2.0-paxx12-develop-12cdc9c`）が報告されています。第 4 弾では `12-patch-moonraker` に `03-fix-klippy-ready-state.patch` を追加し、準備完了通知の最中に `startup` が見えていた `notify_klippy_ready` と `_klippy_started` の競合を修正します。`gui: helixscreen` を有効にする前に、プリンター実機で HelixScreen の動作を確認してください。
- **断続的なネットワーク切断（`#973` の報告）**：`2.2.0.262` ビルドで Wi-Fi やネットワークが 2〜3 分ごとに切断され、ping が `3000 ms` を超えるケースが複数報告されています。正常に接続できた報告もあります。長時間の造形の前に、対象のプリンターで接続の安定性を確認してください。
- **TMC の調整とモーターの振動補正（未検証）**：`32-feature-klipper-tweaks`（`tmc_autotune.cfg` と `tmc_current.cfg`）は、TMC 搭載メインボードの TMC2240/TMC2209 ドライバー設定を上書きします。`gd32h757` メインボードでは非表示です（[Klipper の調整](tweaks.md)と[プリンターのバージョン](design/printer_versions.md)を参照）。この上書きと `2.2.0` のモーター振動補正を併用したときの挙動は、実機で未検証です。
- **`[camera] internal: paxx12` での樹脂の塊の検出（未検証）**：`[camera] internal` が `paxx12` のとき、`60-app-camera` は `libv4l2-imposter.so`（`/tmp/capture-mipi-raw.sock` と `/dev/video11` 経由の `1920x1080` NV12）で `lmd` を起動します。`paxx12` のカメラ代替サービスで純正の `2.2.0` による塊の検出は未検証です。

## プリンターの安全確認チェックリスト {#printer-safety-verification-checklist}

フォークのビルドを日常的に使い始める前に、テスト用プリンターで以下の確認を行ってください。

### 1.2.0 の未確認項目 {#pending-120-checks}

- SSH 鍵の移行と再起動後のログインを確認してください。`1.1.0` は以前の場所で鍵を探すため、戻す前に別のログイン方法を用意してください。
- 内蔵カメラのフレームレートを測定してください。Wi-Fi 設定を保存した後、`/oem/.hook-tmp` にアクセスできるのが `root` だけであることと、再起動後に Wi-Fi が再接続されることを確認してください。

### 1.1.0 の未確認項目 {#pending-110-checks}

これらの確認には操作担当者の承認とプリンター実機が必要です。ローカルテストやエミュレーションでは確認できません。

- Moonraker が動作中の場合と停止中の場合の両方で、Fluidd へのログイン、保護されたカメラ、リモート画面、ファームウェア設定を確認します。HTTPS の復旧とクライアント認証も確認します。
- 以前の Base にモジュール更新を適用します。更新の確定、起動失敗後のロールバック、USB 復旧、Wi-Fi 再接続、USB デバイスの権限を確認します。
- ツールの切り替えに失敗した後の交換時間を比較します。プライミング、高精度 Z 原点復帰の温度、ワイプ、パージ、スマート流量キャリブレーション、造形完了後やキャンセル後のファン状態の復元を確認します。
- 対応基板でのドライバー冷却、カメラの手動露出、ノズルの樹脂の塊の検出、タッチスクリーンの言語、HelixScreen の再接続を確認します。
- Syncthing で転送中に、待機時と造形時のメモリ使用量の最大値を記録します。「AI に質問」のオンとオフでプリンターのメモリ使用量を比較します。ブラウザーのメモリ使用量は別途測定します。

### MCU への書き込み {#mcu-flashing}

- 対象のプロファイル（`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` と任意の Mod プロファイル）が、パッチのあいまい適用や拒否なしでビルドできることを確認します。
- 復旧用に、動作確認済みの純正イメージまたは以前の `.bin` イメージを FAT32 の USB ドライブに用意します。
- USB でのローカル更新後は、`mcu0` と接続したすべてのツールヘッド MCU（`head0`〜`head3`）が想定どおりのバージョンを報告すること、起動時の `check-restore` エラーなしで Klipper が `ready` に達することを確認します。

### 動作 {#motion}

- `G28` の原点復帰と、4 つすべてのツールヘッドの装着・格納を確認し、格納検出器の誤検知（`#938`）がないか調べます。
- オブジェクトをスキップしたときの一時停止と再開（`#869`）、および背の高い造形済みオブジェクトがある状態でオブジェクト単位の造形を一時停止し、再開時に干渉しないこと（`#763`）を確認します。
- TMC メインボードで `tmc_autotune.cfg` または `tmc_current.cfg` を有効にする場合は、`2.2.0` の振動補正と併用して短時間の造形を行い、脱調、レイヤーずれ、モーターの異音や異常発熱を確認します。`gd32h757` メインボードで TMC 設定が読み込まれないことも確認します。

### 温度とファン {#thermal-and-fans}

- 室温と設定温度でベッドおよびホットエンドの温度が正確に測定されることを確認し、`Heated Bed Type`（`Stock` または `R3men Graphite Bed`）が取り付けたハードウェアと一致することを確認します。
- ツール交換時の造形物冷却ファンの速度切り替えと、`M106`/`M107` のタイミング（`#787`）を確認します。
- `[fan_generic exhaust_fan]` と `[fan_generic circulation_fan]`（`#963`）、および Klipper の再起動をまたいだ上部カバーの装着検出（`#989`）を確認します。

### 造形開始の条件 {#print-start-gating}

- サブディレクトリに G-code ファイルをアップロードし、サムネイルと造形開始パラメーターが正しく解析されることを確認します（`#750`、`#960`、`#971`）。スライサーのフィラメントメタデータに引用符を含むファイルや、UFP サムネイルを含むファイルも試します。
- 異なるノズルの混用チェック（`#929`）と、`0.2 mm` での PCTG の許可（`#930`）が、想定するツールの割り当てで正しいことを確認します。
- `afc-lite` と完全版の `afc` Mod を同時に有効にできないこと（`#962`）と、`PRINT_START`、`PRINT_END`、`CANCEL_PRINT` で [Klipper の造形フック](klipper_hooks.md)が実行されることを確認します。

### SSH のロックアウト対策 {#ssh-lockout}

- `pubkey_only` モードに切り替える前に、既存の root SSH ログインが機能し、公開鍵が永続ストレージに保存されていることを確認します（`#937`）。
- 使用中の root セッションを閉じる前に、新しいターミナルセッションで鍵によるログインを試します。
- `Reset Extended to Defaults` が必要になった場合に備え、HTTP 経由で[ファームウェア設定](firmware_config.md)に引き続きアクセスできることを確認します。

### 画面 {#display}

- 純正タッチスクリーンを何度かスリープさせて復帰させます。黒画面になる DRM/IOMMU エラーが発生せず、実機の LCD が復帰することを確認します（`#896`）。
- 実機のバックライトがオンでもオフでも、[リモート画面アクセス](remote_screen.md)（`/screen/stream`、`#827`）でフレームを表示・更新できることを確認します。
- HelixScreen を試す場合は、再起動時や待機中に Moonraker と Klipper への接続状態を監視します（`#1012`、`#1021`）。`lmd` を起動できるよう、`[camera] internal` を `paxx12` または `snapmaker` に設定しておきます。

### フィラメントの識別 {#filament-identity}

- 起動後と Klipper の再起動後に、4 つすべてのフィーダースロットで純正 Snapmaker タグと OpenRFID タグを検出することを確認します（`#1025`）。実機のホルダーの並びと交換時の挙動も確認します（`#942`）。
- Snapmaker のサブタイプのデコード（`#999` のコード 9〜18、`Gradient` = 19、不明な場合は `Basic` にフォールバック）を確認します。
- Spoolman を使う場合は、カードのキャッシュが 14 日で失効すること（`#1013`）、Spoolman の再起動後に復旧すること（`#748`）、装着済みスプールの保管場所が同期されること（`#987`）を確認します。
