---
title: "rsync と OpenSSL"
---

# rsync と OpenSSL {#rsync-and-openssl}

ForgeU1 がビルド済みの rsync バイナリを同梱せず、ソースからビルドする理由と、ビルドが守るべき条件を説明します。

## 関連ファイルの場所 {#where-it-lives}

- インストーラー：`overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  （上流のソースアーカイブから rsync 3.2.9 をビルドし、`/usr/local/bin/rsync` にバイナリをインストールします）。
- オーバーレイの説明：`overlays/firmware-extended/01-system-utils/README.md`。
- テスト：`overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  （純正のルートファイルシステムでリンクを検証し、`qemu-aarch64` を実行します。プリンターは不要です）。

## 不具合（#632） {#the-bug-632}

ファームウェアには OpenSSL 3.2.1 が同梱されています。ルートファイルシステムには `libcrypto.so.3` だけがあり、純正のルートファイルシステム内には `libcrypto.so.1.1` は一切ありません。`scripts/extract_squashfs.sh` で純正ファームウェア `U1_2.1.2.159` を展開して確認しました。

以前のオーバーレイは、`download.samba.org` の CentOS 8 aarch64 用ビルド済み tar アーカイブ（`rsync-3.2.7.tar.gz`、SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`）から rsync バイナリをインストールしていました。CentOS 8 には OpenSSL 1.1 が同梱されるため、そのバイナリは OpenSSL 1.1 に対してコンパイルされていました。

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

このバイナリにはバージョン要件 `OPENSSL_1_1_0` が記録されており、プリンター上では #632 の報告どおりに失敗しました。

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

`libcrypto.so` から `libcrypto.so.1.1` へのシンボリックリンクを作っても失敗しました。

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

バイナリが要求するバージョン付きシンボルは OpenSSL 3 に存在しないため、シンボリックリンクでは解決できません。`download.samba.org` には OpenSSL 3 向けにビルド済みの aarch64 版 rsync はありません。より新しいビルドは x86_64、macOS、Cygwin 向けのみです。ダウンロード URL の変更では解決できず、バイナリをビルドする必要があります。

## 修正後の動作 {#behaviour-after-the-fix}

`rsync_install.sh` は上流の**ソース**アーカイブ（`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`、SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`。上流プロジェクトがリリース `v3.2.9` のアーカイブ用に公開したハッシュ値と一致）を取得します。以前のビルド済みアーカイブのキャッシュ `rsync-3.2.7.tar.gz` とは別の `rsync-src-3.2.9.tar.gz` に保存します。リポジトリの aarch64 ツールチェーンで、ビルドイメージの arm64 向け OpenSSL 3 開発ファイル（`libssl-dev:arm64`、`.github/dev/Dockerfile` がインストール済み）に対してクロスコンパイルします。

次の 3 つの条件は、いずれもスクリプトかテストで確認します。

1. **バイナリをファームウェアに同梱された OpenSSL にリンクします。**
   ビルドしたバイナリには `NEEDED libcrypto.so.3`（ほかには `libc.so.6` のみ）と、純正の `libcrypto.so.3`（OpenSSL 3.2.1）が提供するバージョン要件 `OPENSSL_3.0.0` が記録されます。インストーラーは `libcrypto.so.3` にリンクしていないバイナリや、`libcrypto.so.1.1` にまだリンクしているバイナリを拒否します。将来ビルド環境が変わった場合は、起動しないバイナリが配布される前にビルドが失敗します。
2. **ビルドホストから別のライブラリが混入しないようにします。**
   ファームウェアに含まれない任意のライブラリ（xxhash、zstd、lz4、ACL、xattr）は、設定時にすべて明示的に無効にします。`--with-included-popt --with-included-zlib` で同梱の popt と zlib を指定するため、ビルドホストの動的ライブラリ `libpopt` と `libz` にはリンクしません。旧ビルド済みバイナリもこれらにリンクしていなかったため、機能は変わりません。`rsync --version` は従来どおり `openssl-crypto` とチェックサムの一覧 `md5 md4 sha1 none` を報告します。
3. **バイナリのサイズを抑え、対象アーキテクチャ向けに限定します。**
   クロスツールチェーンの `strip` で不要なシンボルを削除します（`60-app-camera` の `01-v4l2-mpp.sh` と同じ規則）。`create_firmware.sh` のルートファイルシステムの最終確認では、ARM 以外のバイナリを拒否します。

Debian の `libcrypto.so.3` 自体がリンク時に `libz` と `libzstd` を必要とするため、ビルド時に `-Wl,-rpath-link,<multiarch-lib-dir>` を指定します。このフラグはリンク時にしか使わず、バイナリには rpath を記録しません。実行時はファームウェアの Buildroot 版 `libcrypto.so.3` を読み込みます。これには `libc.so.6` だけが必要です。

## 検証 {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary>
[old-rsync-binary]` はプリンターなしで実行できます。`NEEDED` のエントリと、純正のルートファイルシステム内のライブラリに対する `GLIBC_*` / `OPENSSL_*` の全バージョン要件を確認します。純正のルートファイルシステムを sysroot にして `qemu-aarch64` 上で `rsync --version` を実行し、機能検証として `rsync -a --checksum` による同期（内容、シンボリックリンク、変更なしでの再実行）を行います。第 3 引数に旧バイナリを渡すと、負の対照試験も実行します。旧バイナリが同じテスト環境で #632 の `libcrypto.so.1.1` エラーにより失敗することで、不具合を検出できることを確認します。
