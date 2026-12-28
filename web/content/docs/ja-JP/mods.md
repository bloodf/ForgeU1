---
title: "Mod"
---

# Mod {#mods}

`overlays/mods/<name>/` は、メンテナンス対象の `firmware-extended` ビルドに含まれない個人用、試験用のオーバーレイを置く場所です。独自のフォークや機能を保守する際に、フォーク全体を別途維持せず、組み合わせ可能なオーバーレイディレクトリ 1 つに変更をまとめられます。

## 命名 {#naming}

個人用 Mod のディレクトリには、機能名ではなく GitHub のユーザー名を付けます。

```text
overlays/mods/<username>/
```

この規則で個人用 Mod の名前の衝突を防ぎ、管理者を明確にします。プロジェクトが専用のプロファイルを公開して保守する Mod には、機能名を付けられます。現在は `devel`、`qemu`、`afc`、`multiace` が該当します。

## Mod を追加する {#adding-a-mod}

1. `overlays/mods/<username>/` を作成し、他のオーバーレイと同じ構成で番号を付けた
   オーバーレイ（`patches/`、`root/`、`scripts/`、`pre-scripts/`）を置きます。[オーバーレイの構成](development.md#overlay-structure)を参照してください。
2. 追加した Mod を使って独自のファームウェアをビルドします。
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Mod は指定順に適用されます。複数の個人用 Mod や、プロジェクトが保守する Mod を
   `extended-<username>-devel` のように組み合わせられます。

### ディレクトリ構成 {#directory-layout}

Mod はほかのオーバーレイ分類と同様、ユーザー名を付けたディレクトリ内に番号付きオーバーレイを置いたものです。たとえば、独自の MOTD を追加して純正サービスを無効にする `alice` Mod は、次のように構成できます。

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

各番号付きディレクトリ（`01-custom-motd/`）では、最初に `pre-scripts/`、次に `patches/` を適用し、`root/` をコピーして、最後に `scripts/` を実行します。同じ Mod に複数の番号付きディレクトリがある場合は、この処理を番号順に繰り返します。

### パッチ {#patches}

`patches/` 内のファイルは統一差分（`diff -u` / `git diff` 形式）です。ファームウェアのルートから `patch -p1` で適用します。`patches/` 内のパスはファームウェア内のパスと対応するため、`patches/etc/init.d/S50motd.patch` は `$ROOTFS_DIR/etc/init.d/S50motd` にパッチを適用します。

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

純正ファイル（例：`./dev.sh make extract` 内のファイル。[ファームウェアを展開する](development.md#extract-firmware)を参照）をもとに差分を生成し、必要な部分だけを残します。

### ルートファイル {#root-files}

`root/` 内のファイルはパスとパーミッションを維持したまま、ファームウェアのルートファイルシステムにコピーされます。たとえば `root/etc/motd` は `$ROOTFS_DIR/etc/motd` になります。新しいファイルにはこの方法を使い、純正ファームウェアにあるファイルの変更には `patches/` を使ってください。初期化スクリプトやバイナリは、コピーされる前から Mod の `root/` ツリー内で `chmod 755` に設定し、その状態でコミットしてください。コピー処理はパーミッションを修正しません。

### スクリプト {#scripts}

`scripts/` 内のファイルは、`$ROOTFS_DIR` をエクスポートする `create_firmware.sh` 環境で実行する、実行権限付きのシェルスクリプトです。`pre-scripts/` 内のファイルも同様ですが、`patches/` と `root/` の適用前に実行されます。

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

`scripts/` は、ビルド時にしか分からない値を使う処理、依存関係をダウンロードしてルートファイルシステムにコンパイルする処理、パッケージのインストールなど、単純なコピーやパッチでは表せない処理に使います。静的ファイルは `root/` に置いてください。

## ルール {#rules}

- 個人用 Mod は、このプロジェクトのメンテナンス対象外です。
  最新のファームウェアで動くように保つ責任は、Mod の作者にあります。
- Mod を組み合わせたときの動作は保証されません。複数の Mod を組み合わせて問題が起きた場合は、
  このリポジトリではなく、該当する Mod 側で対応します。
- Mod は既定で安定版リリースに含まれません。プロジェクトがメンテナンスする
  `afc` と `multiace` は、安定版リリースとローリングビルドで個別の試験的ファームウェアイメージとして配布します。
- 十分に成熟した Mod は、通常のプルリクエストを通じて
  `overlays/firmware-extended/` に移せます。
