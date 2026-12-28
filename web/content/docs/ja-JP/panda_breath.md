---
title: "DragonBreath と Panda Breath のチャンバーヒーター"
---

# チャンバーヒーター {#chamber-heater}

Snapmaker U1 は、[BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) ボードに次のいずれかのファームウェアを使うことで、Klipper から外部チャンバーヒーターを制御できます。

- **[DragonBreath](#dragonbreath) を推奨します。** コミュニティが開発するオープンなファームウェアで、
  Panda Breath ボードに書き込んで使います。継続して保守され、デバイス側で安全制御を行います。ForgeU1 ではこの構成を標準としています。
- **[Panda Breath](#panda-breath)。** BIQU の純正ファームウェアです。
  WebSocket API で制御します。

どちらも HEPA フィルターと活性炭フィルターを備えた 300 W の PTC チャンバーヒーターです。Klipper からは標準の `heater_generic` として見えるため、スライサーのチャンバー温度コマンド（`M141`/`M191`）をそのまま使用できます。**同時に有効にできるのは片方だけです。**

既存の Panda Breath は、USB を使わず Wi-Fi 経由で DragonBreath に[移行](#migrating-from-panda-breath-no-usb)できます。

## リスクと保証 {#risks-and-warranty}

> 以下の注意事項は **どちらの** チャンバーヒーターにも当てはまります。U1 のチャンバーを高温で使うこと自体に
> 伴うリスクであり、特定の機器に限ったものではありません。

### 保証 {#warranty}

チャンバーヒーターを取り付けて使用すると、筐体内部が長時間にわたり大幅に高温になります。電子機器やモーターなどの部品が定格条件を外れて動作し、摩耗が進みます。熱負荷の増加に起因する損傷は保証の対象外となる可能性が高くなります。**自己責任で使用してください。**

### メインボードの過熱 {#motherboard-overheating}

U1 のメインボードには、チャンバーが長時間高温になる場合に十分な冷却余裕がありません。メインボードの過熱によって造形中に異常が発生した事例が報告されています。メインプロセッサーの RK3562 は 85 °C で熱による性能制限を開始し、Klipper のリアルタイム処理性能が低下して、動作や通信のエラーが発生します。

**チャンバーヒーターを使用する前に、メインボードに追加の強制冷却を取り付ける必要があります。**

MakerWorld で入手できる造形用の冷却部品は次のとおりです。

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — RK3562 メインプロセッサーを含むメインボード全体を冷却します（**推奨**）。
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — ステッピングモータードライバーだけを冷却します。RK3562 メインプロセッサーは冷却**しない**ため、これだけでは不十分です。

関連: [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — ほかのファン改造案を扱うコミュニティのスレッドです（要評価）。

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) は、Panda Breath ボード向けにコミュニティが開発するオープンなファームウェアです。同じ PTC ヒーターとろ過ファンを制御し、デバイス側の安全制御（センサー確認、目標温度の制限、発熱体の出力抑制、過熱時の停止、冷却時の送風、通信ウォッチドッグ）を追加します。Klipper には `heater_generic` として統合されます。

> ⚠️ **安全上の注意。** DragonBreath は **商用電源で動作する** ヒーターを制御します。**保証は
> ありません**。故障すると過熱、火災、破損のおそれがあります。自己責任で使用し、
> **無人で運転しないでください。** メインボードには追加の冷却が必要です。
> [リスクと保証](#risks-and-warranty)を参照してください。

## 用意するもの {#prerequisites}

1. **メインボードに冷却機構を取り付けます。** [リスクと保証](#risks-and-warranty)を参照してください。
2. Panda Breath ボードに **DragonBreath ファームウェアを書き込み、使用するネットワークに
   接続できるよう設定します**。[デバイスの設定](#device-setup)を参照するか、既存の Panda Breath を[移行](#migrating-from-panda-breath-no-usb)してください。
3. DragonBreath デバイスに **固定 DHCP リース** を割り当てます。Klipper は造形ごとに
   IP アドレスで接続するため、IP アドレスを変えないでください。

## 有効化 {#enabling}

`http://<printer-ip>/firmware-config/` のファームウェア設定の Web 画面で **連携 → PandaBreath / DragonBreath チャンバーヒーター** を開き、**DragonBreath（推奨）** を選びます。

次の操作を求められます。

- 警告を読み、**`I UNDERSTAND`** と入力して同意する
- DragonBreath デバイスの **IP アドレス** を入力する

有効にすると、Klipper の設定を書き込んで Klipper を再起動します。デバイスには変更を**加えません**。DragonBreath はプリンターとの接続を自身で維持するため（[使用方法](#usage)を参照）、事前にファームウェアを書き込み、ネットワークに接続できるよう設定しておく必要があります。

> Panda Breath がすでに有効な場合、両方を同時に有効にできないため、先に設定を
> **無効** にするか、
> [DragonBreath に移行](#migrating-from-panda-breath-no-usb)してください。

![DragonBreath チャンバーヒーターの設定](screenshots/dragonbreath-setting.png)

## Panda Breath からの移行（USB 不要） {#migrating-from-panda-breath-no-usb}

Panda Breath が設定済みなら、ファームウェア設定の **DragonBreath に移行** から Wi-Fi 経由で移行できます。USB 接続や手動での書き込みは不要です。

1. 同梱の DragonBreath ファームウェアをボードの **非アクティブな** OTA スロットに書き込み、
   そのスロットから起動します。純正ファームウェアは別のスロットに残るため、**元に戻せます**。
2. 初回起動時に純正設定から Wi-Fi と Moonraker の設定を **引き継ぐ** ため、
   再設定せずにデバイスがネットワークに再接続します。
3. Panda Breath とプリンターの紐付けを解除し、代わりに DragonBreath 用の Klipper 設定を
   書き込みます。

![DragonBreath に移行](screenshots/dragonbreath-migrate.png)

元に戻すには、デバイスの **Settings → Maintenance → Boot inactive slot** から純正スロットで起動します。次回の DragonBreath の更新でそのスロットが上書きされるまでは、この方法を使えます。

## デバイスの設定 {#device-setup}

移行を使用しない場合は、デバイスを直接設定します。

1. **DragonBreath を書き込む。** **純正** Panda Breath の Web 画面で **Firmware
   Update** を開き、[DragonBreath のリリース](https://github.com/plastikman/DragonBreath/releases)から入手した `dragonbreath-<version>.bin` をアップロードします。純正ファームウェアが非アクティブなスロットに書き込み、そのスロットから起動します。
2. **Wi-Fi。** DragonBreath は初回起動時に、純正設定から Wi-Fi の接続情報を
   引き継ぎます。ネットワークの変更などで接続できない場合は、アクセスポイント **`DragonBreath_XXXX`**（パスワードは **`987654321`**）を起動します。接続すると設定ページが自動で開きます。開かない場合は `http://192.168.4.1` にアクセスしてください。
3. **制御元。** デバイスの **`/setup`** ページ（アクセスポイントのポータルにもあります）で、
   **Control source** を **Klipper / Moonraker**（既定）に設定し、プリンターの Moonraker ホストを入力します。制御元は 1 つだけ選択でき、Bambu、Home Assistant、Klipper-MQTT とは併用できません。
4. **固定 DHCP。** デバイスの IP アドレスを予約してください。Klipper は造形のたびに
   IP アドレスを使って接続します。

デバイスの詳しい説明は [DragonBreath リポジトリ](https://github.com/plastikman/DragonBreath)を参照してください。

## 設定ファイル {#configuration-file}

有効にすると、編集可能な接続設定が書き込まれます。

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

IP アドレスやポートを変更するには、Fluidd、Mainsail、または SSH で編集し、Klipper を再起動します。

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` が必要なのは、デバイスに **制御トークン** を設定した場合だけです（デバイスの
  NVS に保存）。Klipper はこれを `X-DragonBreath-Auth` ヘッダーに入れて送信します。設定していない場合はコメントアウトしたままにしてください。
- ヒーター自体の定義は、**ファームウェアが管理する** ファイル
  （`dragonbreath_heater.cfg`）から自動で読み込まれます。更新時に上書きされるため、**編集しないでください**。チャンバーの目標温度は **70 °C** まで設定できます。この上限は DragonBreath ファームウェアでも強制されます。

## 使い方 {#usage}

Fluidd または Mainsail には、DragonBreath がチャンバーヒーター（`heater_generic dragonbreath`）とろ過機能の切り替えとして表示されます。標準の G-code で操作します。

| コマンド | 動作 |
|---------|--------|
| `M141 S45` | チャンバーの目標温度を 45 °C に設定する |
| `M191 S45` | チャンバーの目標温度を 45 °C に設定し、到達するまで待機する |
| `M141 S0` | チャンバーの加熱を停止する |

スライサーでは、通常どおりフィラメントプロファイルのチャンバー温度を設定します。開始 G-code の `M141`/`M191` コマンドは自動で処理されます。開始マクロの例、ベッドとチャンバーの加熱順序、OrcaSlicer のコマンド順序に関する注意点は、[チャンバーヒーターの使用](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md)を参照してください。

**ろ過ファン。** ファンにはオンとオフだけの出力（`output_pin dragonbreath_filter`）があり、`SET_PIN PIN=dragonbreath_filter VALUE=1`（オン）と `VALUE=0`（オフ）で操作します。安全のため、加熱中や冷却中は **オン** にできません。**オフ** にはいつでも切り替えられます。

**制御の仕組み。** 自動モードと手動モードの区別はありません。Klipper が目標温度を送信し、デバイスとの定期通信で制御の有効期限を更新します。DragonBreath は自身のコントローラーで目標温度を保ち、通信ウォッチドッグによって **Klipper が停止または異常終了した場合にヒーターを停止状態に固定します**。チャンバーはスライサーやマクロからの指示に従い、異常時はデバイス側で安全を確保します。

### デバイス固有のコマンド {#native-command}

| コマンド | 説明 |
|---------|-------------|
| `DRAGONBREATH_RESET` | DragonBreath デバイスに保持された異常状態を解除する |

## 無効化 {#disabling}

**連携 → PandaBreath / DragonBreath チャンバーヒーター → 無効** を選びます。Klipper の設定が削除され、Klipper が再起動します。デバイスのファームウェアは元に戻りません。純正スロットで起動し直す方法は [Panda Breath からの移行](#migrating-from-panda-breath-no-usb)を参照してください。

## トラブルシューティング {#troubleshooting}

**Klipper がヒーターエラーや `verify_heater` の失敗を表示する。** DragonBreath は加熱が遅く、温度報告の刻みは 1 °C です。管理対象の設定では、`verify_heater` の判定条件をあらかじめ緩めています。それでも異常が起きる場合は、プリンターとデバイス間の Wi-Fi を確認してください。

**デバイスに接続できない。** 固定 DHCP リースを設定し、`dragonbreath.cfg` に IP アドレスを指定してください。mDNS は安定しない場合があります。

**造形中にヒーターが停止状態に固定された。** Klipper との通信が途絶えると、デバイスの通信ウォッチドッグがヒーターを停止します。Wi-Fi の安定性を確認したうえで、`DRAGONBREATH_RESET` で保持された異常状態を解除してください。

**操作できない、またはネットワークに接続できない。** デバイスの **Power と Auto を 5 秒間** 押し続け、ネットワークと設定を消去して設定用アクセスポイントに戻します。ファームウェアは維持され、ヒーターは停止します。

**長時間の高温造形中に造形が失敗する、またはプリンターが再起動する。** メインボードが過熱したときの症状です。[メインボードの過熱](#motherboard-overheating)を参照してください。

---

# Panda Breath {#panda-breath}

**純正** ファームウェアが動作する [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) と連携します。ForgeU1 は解析した Panda Breath の WebSocket API を使い、デバイスを Klipper の標準 `heater_generic` として公開します。スライサーのチャンバー温度コマンド（`M141`/`M191`）をそのまま使用できます。

> 新しいデバイスを設定する場合、または継続して保守されている構成を使いたい場合は、
> [DragonBreath](#dragonbreath)を使用してください。

## 用意するもの {#prerequisites-1}

1. **メインボードに冷却機構を取り付けます。** [リスクと保証](#risks-and-warranty)を参照してください。
2. ファームウェア **v1.0.3 または v1.0.4** が動作する Panda Breath デバイス。（v1.0.4 で追加されたのは、
   オプションの Home Assistant MQTT インターフェースだけです。この連携が使用する WebSocket 制御は変わらないため、どちらのバージョンも同様に動作します。）
3. ルーターで、プリンターと Panda Breath デバイスの両方に **固定 DHCP リース** を
   割り当てます。設定時にプリンターの IP アドレスが Panda Breath に書き込まれるため、再起動しても変わらないようにしてください。Klipper は造形のたびに Panda Breath の IP アドレスを使って接続します。
4. 有効にする前に Panda Breath の電源を入れ直し、5 秒以上待ちます。

## 有効化 {#enabling-1}

ファームウェア設定の Web 画面で **連携 → PandaBreath / DragonBreath チャンバーヒーター → Panda Breath** を選んで有効にします。

設定時に Web 画面で Panda Breath の IP アドレスを入力すると、自動でプリンターに紐付けられます。

Panda の自動モードでは、Klipper がチャンバーを目標温度まで加熱し、その後の保温と冷却を Panda 固有の自動モードに引き継ぎます（デバイスのファームウェア v1.0.3 または v1.0.4 が必要です）。`heater_generic` だけを使う旧式の **手動モード** もありますが、画面には表示されません。造形中にデバイスやネットワークとの接続が途絶えた場合の安全性が低いため、推奨しません。

## 設定ファイル {#configuration-file-1}

有効にすると、次の場所に設定ファイルが作成されます。

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

IP アドレスやポートを変更するには、Fluidd、Mainsail、または SSH でそのファイルを直接編集します。

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

保存後に Klipper を再起動します。

## 使い方 {#usage-1}

有効にすると、Fluidd または Mainsail に Panda Breath がチャンバーヒーターとして表示されます。標準の G-code コマンドで操作します。

| コマンド | 動作 |
|---------|--------|
| `M141 S45` | チャンバーの目標温度を 45 °C に設定する |
| `M191 S45` | チャンバーの目標温度を 45 °C に設定し、到達するまで待機する |
| `M141 S0` | チャンバーの加熱を停止する |

スライサーでは、通常どおりフィラメントプロファイルのチャンバー温度を設定します。開始 G-code の `M141`/`M191` コマンドは自動で処理されます。

### ベッドとチャンバーを並行して加熱する {#heating-the-bed-and-chamber-together}

チャンバーを加熱しながらベッドも使うには、プリンターの開始 G-code で先にベッドの加熱を始め、続けて待機しない `M141` でチャンバーの目標温度を指定します。

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` はチャンバー温度を表す OrcaSlicer のプレースホルダーです。`M191` は待機するため、チャンバーが目標温度に達するまで後続処理は実行されません。これらの行より前に `M191` があれば、スライサーが挿入したものです。フィラメントプロファイルのチャンバー温度制御を無効にしてください。有効のままではチャンバーが目標温度に達するまでベッドが加熱されません。

### 冷却を待つ {#waiting-for-cool-down}

造形開始時にチャンバーが目標温度より高い場合、`M191` は冷えるまで待機します。すぐに始めるには、ファームウェア設定で **連携 → Panda Breath の冷却待機** を **無効** にします。この設定は Panda Breath が有効なときに表示されます。チャンバーの加熱待機は変わりません。

PLA などの材料は高温のチャンバー内で軟化し、詰まることがあります。チャンバーを加熱した造形の後にこうした材料を使う場合は、待機を有効にしておいてください。

### デバイス固有のコマンド {#native-commands}

デバイスを直接制御するには、次の追加コマンドを使用できます。

| コマンド | パラメーター | 説明 |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Panda 固有の自動モードを有効または無効にする |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | デバイスのフィラメント乾燥サイクルを開始する |
| `PANDA_BREATH_DRY_STOP` | — | 実行中の乾燥サイクルを停止する |

## 無効化 {#disabling-1}

**連携 → PandaBreath / DragonBreath チャンバーヒーター → 無効** を選びます。プリンターとデバイスの紐付けが自動で解除され、設定ファイルが削除されます。

## トラブルシューティング {#troubleshooting-1}

**Klipper がヒーターエラーや verify_heater の失敗を表示する**

Panda Breath は加熱が遅い外部ヒーターで、温度報告の刻みは 1 °C です。既定の `verify_heater` 設定では、誤検出を防ぐために温度上昇の確認時間とエラー判定時間を長めにしています。それでもエラーが出る場合は、プリンターと Panda Breath デバイス間の Wi-Fi 接続を確認してください。

**`PandaBreath.local` でデバイスに接続できない**

mDNS の名前解決は安定しない場合があります。固定 DHCP リースを設定し、`panda_breath.cfg` に直接 IP アドレスを指定してください。

**長時間の高温造形中に造形が失敗する、またはプリンターが再起動する**

メインボードが過熱したときの症状です。冷却方法は[メインボードの過熱](#motherboard-overheating)を参照してください。

---

## 関連ドキュメント {#related-documentation}

- [ファームウェア設定](firmware_config.md) — Web 画面の連携設定からチャンバーヒーターを有効にする
- [Klipper と Moonraker のカスタム設定の読み込み](klipper_includes.md) — 生成された `dragonbreath.cfg` / `panda_breath.cfg` をさらに調整する
- [DragonBreath](https://github.com/plastikman/DragonBreath) — デバイスのファームウェア、安全制御、設定
- [チャンバーヒーターの使用](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — 制御手順とスライサーの開始 G-code の設定
