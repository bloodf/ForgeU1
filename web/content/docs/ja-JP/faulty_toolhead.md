---
title: "故障したツールヘッドを回避"
---

# 故障したツールヘッドを回避 {#faulty-toolhead-bypass}

このファームウェアは、ツールヘッドが故障した Snapmaker U1 向けに、Firmware Config に 2 つの復旧オプションを追加します。

- **サーミスターをバイパス**：エラー `0003-0523-0000-0002` が出ている場合に使用します。対象のツールヘッドの
  MCU は動作して USB で通信できますが、サーミスターが故障しています。Snapmaker の公式ガイド https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead に基づいています。
- **MCU をバイパス（切断時）**：ツールヘッドの MCU 自体が故障しているか、
  USB ケーブルが完全に外れていて、Klipper がまったく通信できない場合に使用します。純正の Klipper ではプリンター全体の致命的なエラーとなり、このバイパスがなければ 1 台のツールヘッド基板の故障で 4 台とも使えなくなります。該当のツールヘッドの `[mcu]` の接続先を実際の基板からソフトウェアシミュレーターに変更し、Klipper を起動できるようにします。[ツールヘッド MCU シミュレーター](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) を参照してください。

## 警告 {#warning}

どちらのバイパスも、故障した部品を交換または再接続するまで、プリンターを起動して残りのツールヘッドを使うためのものです。

- **サーミスターをバイパス**：バイパスが有効な間は、
  故障したツールヘッドで加熱や造形を行わないでください。
- **MCU をバイパス（切断時）**：バイパスが有効な間、ツールヘッドのステッピングモーターとヒーターは
  完全に無効になり、加熱だけでなく、移動や押出も一切できません。**有効にする前に、ツールヘッドをドックに収めるか、プリンターから取り外してください。このバイパス中、Klipper は常にドックに収まっていると認識します。**
- 修理が完了したら、バイパスを再び無効にしてください。

## 設定手順 {#configure}

1. プリンターの画面で詳細モードを有効にします。
2. `http://<printer-ip>/firmware-config/` を開きます。
3. **設定 → トラブルシューティング** に移動します。
4. 影響を受けたツールヘッドの行を使います。
   `Faulty Toolhead 1`、`Faulty Toolhead 2`、`Faulty Toolhead 3`、`Faulty Toolhead 4` のいずれかです。
5. その行を **通常** から **サーミスターをバイパス**（MCU は動作するが
   サーミスターが故障）または **MCU をバイパス（切断時）**（MCU が故障、またはケーブルが外れている）に変更します。
6. Firmware Config はツールヘッドシミュレーター（該当する場合）と
   Klipper を自動で再起動します。

故障した部品を交換して元に戻すには、バイパスを適用したツールヘッドの行をそれぞれ **通常** に戻します。

## サーミスターのバイパスで変わる設定 {#what-bypass-thermistor-changes}

選択したツールヘッドの設定を次のように上書きします。

- エクストルーダー温度の `sensor_pin` を `PC5` に割り当て直します
- エクストルーダーの `max_temp` を `999` に引き上げます
- Klipper が `0` を拒否するため、エクストルーダーの `max_power` を `0.000001` に設定します
- 対応するノズル冷却ファンの `heater_temp` を `999` に設定します
- 対応するノズル冷却ファンの `fan_speed` を `0` に設定します
- 最後の `stepped_temp_table` エントリを `260, 0.9` から `260, 0` に変更します

ツールヘッドの対応

- ツールヘッド 1 → `[extruder]` と `[heater_fan e0_nozzle_fan]`
- ツールヘッド 2 → `[extruder1]` と `[heater_fan e1_nozzle_fan]`
- ツールヘッド 3 → `[extruder2]` と `[heater_fan e2_nozzle_fan]`
- ツールヘッド 4 → `[extruder3]` と `[heater_fan e3_nozzle_fan]`

## MCU のバイパス（切断時）で変わる設定 {#what-bypass-mcu-disconnected-changes}

選択したツールヘッドの設定を次のように上書きします。

- `[mcu eN]` の `serial` の接続先をダミー MCU シミュレーターのプロセスに変更します。
  検出できない実際の USB シリアル機器の代わりに使用します
- `[park_detector extruderN]` のドックセンサー `pin` の接続先をシミュレーターに変更します。
  ツールヘッドをプリンターから物理的に取り外してもドックに収まっていると認識されるため、「Toolhead Swapping Anomaly ... detached」エラーを回避できます
- エクストルーダーの `max_temp` を `999` に引き上げます
- Klipper が `0` を拒否するため、エクストルーダーの `max_power` を `0.000001` に設定します
- 対応するノズル冷却ファンの `heater_temp` を `999` に設定します
- 対応するノズル冷却ファンの `fan_speed` を `0` に設定します
- 最後の `stepped_temp_table` エントリを `260, 0.9` から `260, 0` に変更します

ツールヘッドの対応

- ツールヘッド 1 → `[mcu e0]`、`[extruder]`、`[heater_fan e0_nozzle_fan]`
- ツールヘッド 2 → `[mcu e1]`、`[extruder1]`、`[heater_fan e1_nozzle_fan]`
- ツールヘッド 3 → `[mcu e2]`、`[extruder2]`、`[heater_fan e2_nozzle_fan]`
- ツールヘッド 4 → `[mcu e3]`、`[extruder3]`、`[heater_fan e3_nozzle_fan]`

シミュレーター自体の仕組みは [ツールヘッド MCU シミュレーター](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) を参照してください。

## 実装上の補足 {#implementation-note}

公式ガイドと U1 純正の `printer.cfg` から、次のように判断しています。

- 公式ガイドでは温度センサーピンの接尾辞を `PC5` に変更するよう説明しています。
- U1 の純正設定では、ツールヘッドごとの MCU ピン名（`e0:PA2`、`e1:PA2`、
  `e2:PA2`, `e3:PA2`).
- そのため、このファームウェアでは `e0:PC5`、`e1:PC5`、
  `e2:PC5`、`e3:PC5` のいずれかに、選択したツールヘッドに応じて割り当て直します。

有効な上書き設定を次の場所にインストールします。

```text
/oem/printer_data/config/extended/klipper/
```

ファイル名のパターン

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

各ツールヘッドで同時に使用できる上書き設定は 1 つです。**サーミスターをバイパス** と **MCU をバイパス（切断時）** を切り替えると、切り替え前の設定のマーカーファイルを削除します。ツールヘッドごとに異なるバイパスを同時に有効にできます。
