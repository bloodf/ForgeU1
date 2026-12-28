---
title: "Spoolman 連携の設計"
---

# Spoolman 連携の設計 {#spoolman-integration-design}

# Spoolman のカスタムフィールド {#spoolman-custom-fields}

| エンティティ | キー | 用途 |
|--------|-----|---------|
| `spool` | `card_uids` | スプールに関連付けた大文字 16 進数の NFC UID をカンマで区切った一覧 |
| `filament` | `variant` | フィラメントのサブタイプやバリエーション（例："Silk"、"Matte"） |

両フィールドは、文字列を二重にシリアライズする Spoolman の規則に従います。保存前に内側の値を JSON としてエンコードするため、UID が 1 つなら `"AABBCCDD"` は `"\"AABBCCDD\""` として保存されます。`spoollink` は読み取り時にデコードし、書き込み時に再エンコードします。

## `card_uids` カスタムフィールド {#card_uids-custom-field}

NFC タグの UID は、Spoolman のスプールエンティティの `card_uids` カスタムフィールドに保存します。

### フィールド定義（最初の接続テストで作成） {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### 通信時の形式 {#wire-format}

`extra.card_uids` の値は、**JSON としてエンコードした文字列**です。クライアントが送信前に文字列の値自体を JSON の引用符で囲むため、受信側には別の JSON 文字列を内包した JSON 文字列として届きます。

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

デコード後の内側の文字列は、大文字 16 進数の UID をカンマで区切った一覧です。

```
AABBCCDD,11223344
```

### エンコード規則 {#encoding-rule}

書き込む前に、カンマ区切りの UID 文字列を JSON としてエンコードする必要があります。

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### デコード規則 {#decoding-rule}

読み取り時は外側の JSON の引用符があれば取り除き、エンコード済みの形式と未加工の形式の両方を扱えるようにします。

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### `card_uids` の PATCH リクエスト本文 {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID の形式 {#uid-format}

NFC タグの UID は**区切り文字なしの大文字 16 進数**で表します。

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## 同期の仕組み（「現在のスプールに追加し、ほかのスプールから削除」） {#sync-logic-add-to-current-remove-from-others}

NFC タグをスキャンするか、スプールに割り当てると、次の処理を行います。

1. `GET api/v1/spool/{id}` 経由で対象のスプールを**取得**します。
2. タグの UID が `extra.card_uids` にまだなければ**追加**します。
3. `PATCH api/v1/spool/{id}` 経由で更新済みの UID 一覧を**書き込み**ます。
4. 同じ UID を含む、ほかの有効なスプールを**検索**します。スプールを
   `limit` と `offset` を使って 1,000 件ずつ取得し、`card_uids` で絞り込みます。1 ページが 1,000 件未満なら検索を終了します。スプール ID が重複した場合、結果を無効とします。
5. ほかのスプールの `card_uids` から UID を**削除**し、`PATCH` 経由で書き戻します。

キャッシュの照合にも同じページ分割されたスナップショットを使い、いずれかのページの取得に失敗した場合はキャッシュを保持します。フィラメント管理も有効なスプールをページ単位で取得し、各スプール ID を 1 回だけ表示します。移行ツールではアーカイブ済みのスプールも対象です。

---

## `variant` カスタムフィールド（フィラメント） {#variant-custom-field-filament}

フィラメントのバリエーション（例："Silk"、"Matte"）は、Spoolman のフィラメントエンティティの `variant` カスタムフィールドに保存します。

### フィールド定義（最初の接続テストで作成） {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

値は `card_uids` と同じ、JSON としてエンコードした文字列の規則に従います。

```
extra.variant = "\"Silk\""
```

### バリエーションを指定したフィラメント作成リクエストの本文 {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Spoolman 標準のタグ {#spoolman-native-tags}

Spoolman v0.27.0 は、ハードウェア UID をキーとする NFC/RFID タグに対応しました（[Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)）。タグは 1 つのスプールまたはフィラメントだけに属します。UID は `card_uids` と同じ、区切り文字なしの大文字 16 進数に正規化されます。

| 操作 | リクエスト |
|-----------|---------|
| 検索 | `GET api/v1/spool?tag={uid}` |
| 関連付け | `POST api/v1/spool/{id}/tag` に `{"uid": "{uid}"}` を渡します。ほかのスプールに関連付け済みの場合は `409` に `spool_id` を渡します。 |
| 関連付けを解除 | `DELETE api/v1/spool/{id}/tag/{uid}` |

スプールのレスポンスには、関連付けたタグが `tags: [{"uid": ...}]` として含まれます。

## 保存方式を選ぶ {#choosing-the-store}

SpoolLink とフィラメント管理が使う保存方式は 1 つだけです。`extended2.cfg` の `[spoolman]` セクションにある `tag_store` で指定し、Moonraker の `[spoollink]` セクションに反映します。

- `card_uids`（既定）：すべての Spoolman バージョンで `card_uids` カスタムフィールドを使用します。
- `native`（試験的）：Spoolman 標準のタグを使います。SpoolLink は起動時とカードの解決前に `GET api/v1/info` を確認し、
  `0.27.0` 以降と報告されるまで確認を続けます。古いサーバーでは代替方式に切り替えず、カードの解決に失敗してエラーを返します。

## 切り替えと移行 {#switching-and-migration}

ファームウェア設定の **Spoolman タグの保存先** で保存先を切り替えます。Moonraker を停止し、`spoollink_migrate.py --host {url} {store}` を実行します。移行に成功した場合にのみ `tag_store` を設定し、Moonraker を再起動します。スクリプトは `limit=1000&offset=...&allow_archived=true` で全ページを取得してスプールを列挙し、各関連付けを選択した保存先へ移します。

`native` に移行する場合、`card_uids` のエントリごとに次の処理を行います。

- 標準のタグとして関連付けてから `card_uids` から削除します。
- 別のスプールにそのタグが関連付けられている場合は、関連付けずに `card_uids` から削除します
  （`409`）。タグ側の関連付けのほうが新しいためです。
- 同じ UID が複数のスプールにある場合は、`card_uids` に残して報告します。
  関連付けに失敗した場合も同様です。

`card_uids` に移行する場合は、スプールのタグごとに `card_uids` に追加し（フィールドがなければ作成）、ほかのスプールの `card_uids` から UID を削除して、最後にタグの関連付けを解除します。`0.27.0` より古い Spoolman にはタグがないため、移行するデータはありません。

ファームウェア設定のトラブルシューティングにある **Spoolman タグの移行を再試行**を実行すると、現在の保存方式でスクリプトを再実行し、残っているデータの移行を再試行します。

# `spoollink` コンポーネントの処理の流れ {#spoollink-component-flow}

`spoollink` は Moonraker のコンポーネント（`moonraker/components/spoollink.py`）です。Moonraker の設定に `[spoollink]` セクションがあると読み込まれます。Moonraker のイベントループで動き、組み込みの `http_client`、`klippy_apis`、`spoolman` を直接利用するため、独自の WebSocket 接続は維持しません。

1. 生成時に `spoollink` は `server.register_remote_method("spoollink_resolve_spool", ...)` を呼び出します。
   Moonraker は Klippy の `ready` のたびに Klipper に再登録するため、Klipper が再起動しても連携を維持できます。
2. 起動時（`component_init`）に `spoollink` は `GET api/v1/field/spool` と
   `GET api/v1/field/filament` を呼び出して `card_uids` と `variant` のカスタムフィールドが存在するかを確認し、存在しなければ `POST api/v1/field/{entity}/{key}` 経由で作成します（`card_uids` は[カード UID の保存先](#choosing-the-store)である場合のみ）。`tag_store: native` の場合は、最初に `GET api/v1/info` で標準のタグに対応しているかを確認します。
3. Klipper または AFC が `channel`、`spool_id`、`card_uid` のうち必要な項目を渡して `spoollink_resolve_spool` を呼び出します。
   `POST /server/spoollink/assign` は G-code を使わずに同じ処理を直接実行します。`spool_id: 0` の場合は代わりに `status: "clear"` を渡して `spoollink/set` を呼び出し、カードの関連付けを解除します。
4. `spoollink` は Spoolman からスプールを特定します。
   - ID で特定：`GET api/v1/spool/{id}`
   - カードの UID で特定：標準のタグを使う場合は `GET api/v1/spool?tag={uid}`、それ以外は
     `GET api/v1/spool?limit=1000` で取得した結果をクライアント側で `extra.card_uids` によって絞り込みます
     （大文字 16 進数の UID をカンマで区切り、JSON としてエンコードした文字列）。
5. `spool_id` と `card_uid` が両方指定されている場合、同じ UID が他のスプールにあると、
   先にそこから削除します。UID が属せるスプールは同時に 1 つだけです。カードが対象のスプールに未登録なら、`spoollink` が関連付けます。標準のタグを使う場合は `POST api/v1/spool/{id}/tag`、それ以外は `{"extra": {"card_uids": "\"UID1,UID2\""}}`（Spoolman のカスタムフィールド API が要求する、JSON としてエンコードした文字列）を渡して `PATCH api/v1/spool/{id}` を使用します。
6. 成功すると、`spoollink` は取得したフィラメント情報を Klipper の次のエンドポイントに渡します。
   `spoollink/set` エンドポイント（Klipper の `[spoollink]` ルーターから登録）は情報を `filament_protocol.FILAMENT_INFO_STRUCT` に統合し、`print_task_config` に適用します。
7. SpoolLink の `force_generic_vendor` が有効な場合、Snapmaker 以外のフィラメントについて
   Klipper に送信するメタデータはメーカー名を `Generic` に設定し、バリエーションを空にします。取得した Spoolman オブジェクト、スプール ID、カードの UID、キャッシュデータ、使用中スプールの追跡、使用量の報告はそのままです。
8. Klipper はメタデータを `print_task_config` に保存し、購読先に通知します。
   `AFC_lane.get_status()` は `spool_id` を Fluidd や Mainsail に公開します。
9. `clear_missing_card` が有効（既定）な場合、`filament_detect` の
   更新で `CARD_EVENT_TIME` が新しく、`CARD_UID` と `CARD_TYPE` がなく、`OFFICIAL` が偽なら、カードが見つからなかった読み取りと見なします。カードを読み取った `spoollink` がチャンネルにスプールを適用し、`print_task_config` にそのスプール ID が残っている場合、`spoollink` は `spoollink/set` に空の情報を渡してチャンネルをクリアします。チャンネルのロックで処理を直列化し、フィラメントを外したときの純正 Klipper と同様に動作します。Spoolman のスプールには変更を加えず、カードの関連付けは維持されるため、次回読み取ると再度読み込まれます。カードなしで適用したスプール（空のチャンネルに `SET_SPOOL_ID`）、応答はあるが読み取れなかったタグ（`CARD_TYPE` が設定済み）、別の場所からチャンネルのスプールを変更した後、`/server/spoollink/assign` で直接クリアした後は、何もクリアしません。また、スプールを設定したカードは Moonraker のメモリにしか記録されないため、Klipper 再起動後の初回読み取りでも何もクリアしません。


# テスト {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` はバージョンごとに新しい `ghcr.io/donkie/spoolman` コンテナを用意し、`spoolman_test.py` を実行します。既定のバージョンは `0.27.0` と `0.26.1` で、別のバージョンも指定できます。テストでは本物の `spoollink` コンポーネントを読み込み、Moonraker の連携部分をスタブ化します。一時的な `extended2.cfg` に対して `spoollink_migrate.py` とファームウェア設定のコマンドを実行します。両方のカード UID 保存方式、双方向の移行、古い Spoolman で標準のタグが拒否されることを検証します。Docker と Python 3 が必要で、ファームウェア設定の検証には PyYAML も必要です。

同じディレクトリの `spoollink_assign_test.py` は、Docker を使わずに、メモリ上の Spoolman に対して `/server/spoollink/assign` と `spoollink/set` のクリア処理をテストします。
