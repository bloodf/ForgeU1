---
title: "ソースからビルドする"
---

# ソースからビルドする {#building-from-source}

## オーバーレイの仕組み {#understanding-overlays}

ForgeU1 はオーバーレイを使って純正の Snapmaker ファームウェアを変更します。各オーバーレイでは、次の作業を 1 つ以上行えます。

- パッチを追加して既存のファームウェアファイルを変更する
- ファームウェアのルートファイルシステムにファイルを追加する
- ビルド時にスクリプトを実行してコンポーネントをインストールする
- ベースファームウェアのソースを変更せずに機能を有効にする

各オーバーレイは独立しており、番号で適用順序が決まります。この構成により、次の作業が簡単になります。
- オーバーレイを含めるか外すかで機能を切り替える
- 競合を避けながら独自の変更を追加する

外部コンポーネントの詳細は、[サードパーティー連携](design/third_party.md)を参照してください。

外部 RFID の API とマッピングの詳細は、[外部 RFID のサポート](design/filament_detect.md)を参照してください。

メインボードに依存する機能については、[プリンターのバージョン](design/printer_versions.md)を参照してください。

## 用意するもの {#prerequisites}

- サブモジュール対応の Git
- デーモンが稼働している Docker

`./dev.sh` スクリプトは Debian Trixie コンテナをビルドして起動します。コンテナにはファームウェアビルドで使うホスト向けツールと ARM64 クロスコンパイラーが含まれます。ARM64 版 Debian は起動しません。

Windows では Docker Desktop 連携を有効にした WSL2 を使用し、チェックアウトを `~/src` などの WSL の Linux ファイルシステムに置いてください。`./dev.sh` ランチャーはチェックアウトのファイルシステムの種類を確認します。WSL が Windows からマウントしたファイルシステム（`drvfs` または `9p`）を使用している場合は、Docker を起動する前に停止します。リポジトリを WSL の Linux ファイルシステムに移し、コマンドを再実行してください。Git は拡張子のないスクリプトを含むテキストファイルを LF 改行でチェックアウトします。ビルダーは squashfs イメージを作成する前に、取り込み対象のスクリプトのシバンが CRLF の場合や、ファイルシステムの走査を完了できない場合に停止します。

## ソースリポジトリ {#source-repository}

[ForgeU1 リポジトリ](https://github.com/bloodf/ForgeU1)からビルドしてください。Vercel 上の Next.js サイトは `web/` を使用し、[forgeu1.vercel.app](https://forgeu1.vercel.app) にデプロイされます。プリンターのオフライン用**ヘルプとドキュメント**は、`scripts/build_docs_bundle.py` が `docs/` をもとにまとめます。

### Codeberg ミラーを使う {#using-codeberg-mirror}

サードパーティーのカメラおよび画面用の依存関係 `paxx12` を [Codeberg](https://codeberg.org/paxx12-snapmaker-u1) から取得する場合は、Git で URL の接頭辞 `paxx12` を書き換えるよう設定します。

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

このグローバル設定は、指定した接頭辞を使うすべてのリポジトリに適用されます。

## クイックスタート {#quick-start}

ツールをビルドしてファームウェアをダウンロードします。

```bash
./dev.sh make tools
./dev.sh make firmware
```

ビルドは、固定した SHA256 値でダウンロードを検証します。キャッシュ済みのファイルは、置き換え候補が検証を通過した場合にのみ置き換えます。

ForgeU1 の `extended` プロファイルをビルドします。

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

リリースワークフローは `FIRMWARE_SOURCE_URL` に実行元のリポジトリ URL を設定し、イメージはその値を `/etc/FIRMWARE_SOURCE_URL` に保存します。ほかのビルドにはこのファイルがありません。

開発環境でシェルを開きます。

```bash
./dev.sh bash
```

## テスト {#tests}

純正ファームウェアをダウンロードせずに、ダウンロードとキャッシュのテストを実行します。

```bash
./dev.sh make test-downloads
```

テスト一式を実行します。

```bash
./dev.sh make test
```

完全なテストターゲットでは、ダウンロードとキャッシュのテスト、ビルド時の保護機能の回帰テスト、ファームウェアツールのビルドを行います。また、固定した純正イメージが展開と再パックを経てもバイト単位で一致することを検証します。純正イメージがキャッシュになければダウンロードします。保護機能のテストは、WSL でのファイルシステム拒否と、取り込み対象のスクリプトの CRLF シバン検出を対象とします。

プルリクエストの CI は、現在のローリングビルド用プロファイルをビルドする前にこのテスト一式を実行します。同じプルリクエストで新しい実行が始まると古い実行は取り消されます。別のプルリクエストの実行は独立しています。

## Mod {#mods}

引数 `PROFILE` は `<firmware>[-<mod>]*` として解析されます。必須のファームウェア名 1 つに、任意の Mod 名を 0 個以上続け、それぞれを `-` でつなぎます。ファームウェア名で `overlays/firmware-<firmware>/` のオーバーレイを選び、Mod 名ごとに `overlays/mods/<mod>/` のオーバーレイを追加します。`extended-devel`、`extended-qemu`、`extended-devel-qemu` のように自由に組み合わせられます。

現在使えるファームウェアと Mod を表示するには `make mods` を実行します。

命名規則と自作 Mod の投稿ルールは、[Mod](mods.md)を参照してください。

## オーバーレイ {#overlays}

オーバーレイは適用範囲とビルド時の Mod に応じて分類されます。各オーバーレイの番号は、同じ分類内での適用順序を示します。

### オーバーレイの分類 {#overlay-categories}

- **common/**：すべてのファームウェアビルドに適用する共通の変更
- **firmware-\<name\>/**：`firmware-extended/` など、特定のファームウェアに適用する変更
- **mods/\<name\>/**：`PROFILE` に `-<name>` を追加すると有効になる、組み合わせ可能なオーバーレイ（例：`mods/devel/`）

## ビルドオプション {#build-options}

- `extended-devel`：`overlays/mods/devel/` にある `devel` の Mod オーバーレイを追加します。
  - 例：`./dev.sh make build PROFILE=extended-devel`
- `extended-qemu`：`overlays/mods/qemu/` にある `qemu` の Mod オーバーレイを追加します。QEMU 開発環境向けに eth0 のホットプラグと virtio-touch の hwdb マッピングを設定します。
  - 例：`./dev.sh make build PROFILE=extended-qemu`
  - QEMU プロファイルでは、固定したエミュレーターカーネルが Zstandard のイメージをマウントできないため、SquashFS に gzip を使います。プリンター向けのプロファイルでは引き続き Zstandard を使います。
  - ブラウザーが新しいログインセッションを受け入れられるように、QEMU は仮想時計から取得したホストの時刻を維持します。
- `extended-afc`：**試験的機能。ForgeU1 のリリースに同梱。** `overlays/mods/afc/` にある `afc` の Mod オーバーレイを追加します。CAN バスでつないだ AFC ハードウェア（ハブ、バッファー、レーン制御）向けに、完全版の [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) を組み込みます。下記の[試験的な AFC Mod](#experimental-afc-mod)を参照してください。
  - 例：`./dev.sh make build PROFILE=extended-afc`
- `extended-multiace`：**試験的機能。ForgeU1 のリリースに同梱。** Anycubic ACE 対応のため、`overlays/mods/multiace/` にあるメンテナンス中の `multiace` Mod を追加します。`extended-afc` とは別のプロファイルです。
  - 例：`./dev.sh make build PROFILE=extended-multiace`

### Devel Mod の機能 {#devel-mod-features}

`devel` Mod を組み込んでビルドしたファームウェアでは、追加の開発ツールを利用できます。

**Entware パッケージマネージャー**

> Entware は信頼性が確認されていないコンポーネントとして扱われ、
> 予告なしに削除される場合があります。

devel Mod は追加パッケージをインストールするための Entware に対応しています。devel ファームウェアで起動した後、Entware を初期化します。

```bash
entware-ctrl init
```

`/userdata/extended/entware` に Entware 環境を作り、初期化に必要なパッケージをインストールします。

entware-ctrl のその他のコマンド

- `entware-ctrl start`：Entware を有効にします（/opt をマウント）。
- `entware-ctrl stop`：Entware を無効にします（/opt をアンマウント）。
- `entware-ctrl nuke`：インストール済みの Entware を完全に削除します。

初期化後は `opkg` で Entware リポジトリからパッケージをインストールできます。

### 試験的な AFC Mod {#experimental-afc-mod}

> **試験的**：`afc` Mod は ForgeU1 のメンテナンス対象外です。
> 詳しくは [Mod](mods.md#rules) を参照してください。予告なく動作しなくなったり、
> 削除されたりすることがあります。ForgeU1 のリリースにはオプションのプロファイルとして同梱され、
> ファームウェア設定で明示的に有効にするまでは無効です。

[AFC-Lite スタブ](afc-lite.md)は通常の `extended` ビルドに含まれ、状態報告だけを行う互換機能です。`afc` Mod は CAN バスで実機の AFC ハードウェア（ハブ、バッファー、レーン制御）をつなぐユーザー向けに、**完全版**の [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) を追加します。次の処理を行います。

- ビルド時に上流から `AFC-Klipper-Add-On` を次の場所にクローンします。
  `/home/lava/AFC-Klipper-Add-On`.
- オンボードの CAN バスチップを 1 Mbps で起動する udev ルールを追加し、外部の
  AFC MCU と通信できるようにします。配線と MCU の書き込み手順は [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) を参照してください。
- Moonraker の G-code メタデータ解析と Klipper のエクストルーダー処理にパッチを当て、
  AFC の仮想レーンエクストルーダーに対応させます。
- Fluidd または Mainsail のファームウェア設定の**連携**に、
  **AFC-Klipper-Add-On プラグインを有効化**を追加します。この項目は AFC-Klipper-Add-On のインストーラーを実行して Klipper に組み込みます。`extended-afc` ビルドでも既定は無効です。AFC Lite と完全版のアドオンは併用できません。完全版を有効にすると AFC Lite の設定が削除されます。完全版が有効な間は AFC Lite を有効にできないため、先に完全版を無効にしてください。

### ディレクトリ構成 {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### オーバーレイの構成 {#overlay-structure}

各オーバーレイのディレクトリには次の項目を含められます。

- `patches/`：展開したファームウェアに適用するパッチファイル
- `root/`：ファームウェアのルートファイルシステムにコピーするファイル
- `scripts/`：ファームウェアのビルド時に実行するスクリプト
- `pre-scripts/`：メインのビルド処理の前に実行するスクリプト

### 適用順序 {#application-order}

オーバーレイは次の順序で適用されます。

1. `common/` のすべてのオーバーレイ（番号順）
1. `firmware-${firmware}/` のファームウェア固有のオーバーレイ（番号順）
1. `PROFILE` に指定した `-${mod}` ごとに、指定順で `mods/${mod}/` の Mod 固有のオーバーレイを適用（各 Mod 内では番号順）

### Firmware Config の関数 {#firmware-config-functions}

オーバーレイは `/usr/local/share/firmware-config/functions/` の YAML ファイルで Firmware Config のページに項目を追加します。ページを読み込むたびに各項目の `get_cmd` と `if` が評価されます。Firmware Config は 96 MB のメモリ制限内で動作するため、プロセスを起動しない書き方を優先してください。

- `get_cmd` が `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` と完全に一致する場合は、プロセス内で読み取ります（スクリプトと同じパーサーと既定値を使います）。
- `config` を使う `if` は、コマンドを実行せずに `extended2.cfg` の値を比較します。

ステータスセクション、設定、アクション、クイックアクション、リンクは、任意の `if` が成立する場合にだけ表示されます。条件は次のいずれかです。

```yaml
# シェルコマンド。終了コードが 0 なら真
if: test -e /var/run/printer-v1

# 設定値。キーが未設定の場合は `default` を使う（省略時は空）。
# `file` は extended2.cfg 以外の設定ファイルを読む。絶対パスで指定する
if: {config: [components, upgrade], default: none, is: stable}

# `is` はリストのいずれかの値に一致し、`not` はどの値にも一致しない場合に真
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND：リストのすべての条件が成立する。`all:` は単純なリストと同じ
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR：少なくとも 1 つが成立する。`any` と `all` は入れ子にできる
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` と `all` は、結果が決まる最初の条件で評価を止めます。そのため、設定の確認はコマンドより前に置いてください。単純なリストは最上位でのみ使えます。`any` や `all` の中では `all:` を使ってください。

値はテキストとして比較します。YAML の真偽値は `true` と `false` になるため、設定ファイルに `yes`、`no`、`on`、`off` という語がある場合は引用符で囲んでください。

条件が無効な場合や評価できない場合、項目は非表示になり、理由がログに記録されます。たとえば、不明なキー、空のリスト、5 秒を超えるコマンド、解析できない設定ファイルがこれに当たります。`if` があるステータスセクションは、どの項目にも値がない間も非表示になります。

設定やアクションを実行する前に条件をもう一度確認するため、開いたままのページから、利用できなくなった項目を実行することはできません。`if` は `if_cmd`、`if_config`、リンクの `condition` を置き換えるものです。これらのキーが残っている項目は非表示になり、ログに記録されます。

### 上流の Klipper パッチを取り込む {#integrating-upstream-klipper-patches}

`firmware-extended/` にある `11-patch-klipper` オーバーレイは、上流の Klipper コミットをバックポートします。新しいパッチは次の手順で追加します。

1. **GitHub からコミットをパッチとしてダウンロードします。**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub ではコミット URL の末尾に `.patch` を付けると、そのコミットをパッチとして取得できます。

2. **適用順序の接頭辞とコミットハッシュを付けて命名します。**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **オーバーレイ内の対象パスに配置します。**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   `patches/` ディレクトリはファームウェアのルートに対応します。そのため `patches/home/lava/klipper/` は、Klipper がインストールされる `/home/lava/klipper/` にパッチを適用します。

4. **パッチを編集し、無関係な差分を取り除きます。**
   上流のコミットには、適用できない `docs/` や設定の変更が含まれることがあります。該当する差分を取り除き、`klippy/` 内の Python コードの変更だけを残します。

5. **オーバーレイの README に記録します。**
   `11-patch-klipper/README.md` に上流コミットへのリンクを追加します。

## プロジェクト構成 {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## 設定 {#configuration}

ベースファームウェアとカーネルの設定は `vars.mk` を編集します。

## ファームウェアを展開する {#extract-firmware}

ベースファームウェアを展開して調べるには、次のコマンドを使います。

```bash
./dev.sh make extract
```

出力：`tmp/extracted-<version>/`（`vars.mk` の `FIRMWARE_VERSION`）

## ファームウェアを更新する {#upgrade-firmware}

ファームウェアをビルドし、接続中のプリンターに直接適用するには、次のコマンドを使います。

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

例

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

スクリプトは既定で `snapmaker` を SSH パスワードに使います。別のパスワードを使う場合は、次のように指定します。

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## リリース手順 {#release-process}

プロジェクトは GitHub Actions とセマンティックバージョニング（`vMAJOR.MINOR.PATCH`）でリリースを管理します。

1. [CHANGELOG.md](../CHANGELOG.md) にリリースの節を追加します。または、`scripts/generate_changelog.py` に前の SemVer タグ以降のコミットを分類させます。
2. `main` の `v1.0.0` などのバージョンタグをプッシュします。または、`.github/workflows/release.yaml` を手動で実行します。
3. ForgeU1 のプロファイル（`extended`、`extended-afc`、`extended-multiace`）、モジュール化されたレイヤー、アプリのマニフェストをビルドします。
4. 分類済みのリリースノートとチェックサムを生成し、GitHub Releases に公開します。

## ツール {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool`：Android ファームウェアのパッケージツール
- `img_maker`：Rockchip イメージの作成
- `img_unpack`：Rockchip イメージの展開
- `mkkrnlimg`：カーネルイメージの作成

### upfile {#upfile}

Snapmaker の更新ファイルからファームウェアを展開するツールです。
