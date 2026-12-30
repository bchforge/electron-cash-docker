<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <strong>日本語</strong> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker は、Bitcoin Cash の SPV ウォレット [Electron Cash](https://github.com/Electron-Cash/Electron-Cash) を Docker で利用できるようにしたものです。標準の noVNC ブラウザー画面、Linux/X11 または macOS/XQuartz のネイティブデスクトップウィンドウ、あるいは任意の JSON-RPC を組み合わせたヘッドレスモードで使用できます。ウォレットデータは Docker 管理のボリュームに永続化され、ウォレット通信には Tor を使用します。CashFusion は手動で利用できます。

## 機能

- Electron Cash 4.4.7 と、ウォレットおよび設定データの永続化。
- noVNC によるブラウザー GUI、および Linux X11 と macOS XQuartz のデスクトップモード。
- `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet`、`regtest` に対応。
- Tor を明示的に使うよう設定された Electron Cash と CashFusion の通信を処理する Tor サイドカー。
- CashFusion は既定で有効。自動フュージョンは既定で無効。
- ヘッドレスモードと、任意のパスワード保護付き JSON-RPC。
- 管理スクリプトによる暗号化ウォレットバックアップと復元。
- 非 root のウォレットコンテナーと、検証済み Flipstarter Helper プラグインの同梱。
- Electron Cash GUI の全公式言語と、多言語対応 ECD ウェブログイン。
- `DARK_MODE=false|true` による Electron Cash 標準の起動テーマ指定。
- 読み取り専用コンテナールート、限定されたケーパビリティ、no-new-privileges、リソースとログの上限、およびループバック限定の生 RFB。

## デモ

このデモでは、空の使い捨てウォレットを使い、ブラウザーでのログイン、ネットワーク接続、Tor と CashFusion の設定を紹介します。実際の資金は使用せず、取引も行いません。

![Electron Cash Docker デモ](docs/assets/electron-cash-docker-demo.gif)

使い捨ての `chipnet` ウォレットで、実資金なしにブラウザー画面を試せます。分離したローカル環境の作成と、使い捨てリソースだけを削除する方法は [ユーザーガイド](docs/USER-GUIDE-JA.md#資金なしで試す) を参照してください。

## クイックスタート

> [!NOTE]
> 実資金なしに画面を試すには、使い捨ての `chipnet` ウォレットを使用してください。

### 必要条件

- Docker Engine 20.10 以降。
- ビルド設定には Docker Compose 2.27 以降が必要です。Compose 2.27.0 での検証には Caddy のビルドとビルド済みイメージによる起動が含まれます。Compose 5.3.1 でも設定を解決できました。
- メモリーとディスクの要件はプラットフォームと処理内容で変わります。新規ビルドにはイメージの実行に必要な量に加えてリソースが必要です。

### 準備

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> アップグレード時は既存の `.env` を保持し、`.env.example` と比較してください。
> コンテナー作成前に `BASIC_AUTH_PASSWORD` を実際のパスワードに設定してください。
> パスワード内のリテラルの `$` は、それぞれ `$$` と記述してください。

### ビルド

```bash
docker compose build --pull --no-cache
```

### 起動

```bash
docker compose up -d
```

<http://127.0.0.1/> を開き、パスワードを入力します。初回起動では Electron Cash のウォレット設定ウィザードが開きます。Docker Compose は `bchforge-electron-cash-data` ボリュームを作成し、`/home/electroncash/.electron-cash` にマウントします。再起動や通常の `docker compose down` 操作でも保持されます。ウォレットコンテナーは UID/GID `10001:10001` で実行されます。

### 停止

```bash
docker compose down
```

## アクセスモードとプラットフォーム

| モード | 利用方法と制限 |
|---|---|
| ブラウザー | noVNC は Windows 上の Docker で動作します。ネイティブ Windows デスクトップモードには対応していません。 |
| Linux デスクトップ | 認証済みディスプレイを使用する X11 または XWayland |
| macOS デスクトップ | XQuartz と Docker Desktop。プラットフォーム別手順を参照 |
| ヘッドレス | デーモン。JSON-RPC は別機能で、明示的な有効化が必要 |
| Ledger | ネイティブ Linux Docker Engine、X11、対応 Ledger デバイス。macOS、Windows Docker Desktop、その他のハードウェアウォレットには非対応 |

設定とプラットフォーム上の制限は [ユーザーガイド](docs/USER-GUIDE-JA.md) を参照してください。

- **ヘッドレス：** GUI なしでデーモンを起動します。

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC：** 任意の機能で、既定では無効です。有効化時はパスワード保護されます。`.env` に空でない JSON-RPC 認証情報を設定し、ヘッドレスと RPC のオーバーレイを使います。ホストポートは `127.0.0.1` にバインドされます。

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  ヘッドレスモードでも、基本 Compose 設定の変数展開には `BASIC_AUTH_PASSWORD` が必要です。JSON-RPC には別の認証情報を使用します。

- **Ledger：** 文書化されたネイティブ Linux Docker Engine のハードウェア経路のみ対応しており、X11 と対応 Ledger デバイスが必要です。macOS や Windows Docker Desktop、その他のハードウェアウォレットには対応していません。通常の Compose コマンド、USB グループ設定、検証済みハードウェアの範囲は [プラットフォーム検証](docs/platform-validation.md) を参照してください。

### Linux X11 デスクトップ

認証済み X11/XWayland ディスプレイがあるローカル Linux グラフィカルセッションから実行します。ホストの Xauthority ファイルは通常の場所に置いてください。Compose は有効な Cookie を検証し、ウォレットコンテナー専用の読み取り専用ランタイムボリュームへコピーします。手動での Cookie 変換、所有者変更、`xhost` コマンドは不要です。

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

ホスト Cookie と X11 ソケットは読み取り専用でマウントされます。ホスト Cookie の書き換えや所有者変更は行いません。ブラウザーモードへ戻す前に GUI デプロイを停止します。

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

SSH 転送ディスプレイの場合は [プラットフォーム検証](docs/platform-validation.md) に記載の保守担当者用プラットフォームランナーを使用してください。転送された `localhost` ディスプレイを直接コンテナーにマウントすることはありません。

### macOS XQuartz デスクトップ

Docker Desktop、XQuartz、ランチャーの前提条件、Apple Silicon のプラットフォーム選択は [macOS 設定手順](docs/USER-GUIDE-JA.md#ネイティブ-gui-と-ledger) を参照してください。Intel Mac ではウォレットイメージをビルドしてからデスクトップランチャーを実行します。Docker Desktop に必要な一時的な XQuartz アクセスを管理し、終了時に以前の設定へ戻します。

```bash
bash scripts/mac-gui.sh
```

## ネットワーク

対応ネットワークは `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet`、`regtest` です。既定は `mainnet` です。`NETWORK` でチェーンを選びます。例：

```bash
NETWORK=chipnet docker compose up -d
```

ウォレットと設定の状態は、永続ボリューム内でネットワークごとに分離されます。バックアップはネットワークごとに分けて保存し、復元時は同じネットワークを選択してください。Compose オーバーレイが選ぶのは実行モードであり、ネットワークではありません。ネットワーク専用の Compose オーバーレイはありません。

テストネットワークのサーバーや CashFusion ラウンドが利用できる保証はありません。`regtest` ネットワークには到達可能な互換サーバーが必要です。

## ウォレットのバックアップと復元

> [!IMPORTANT]
> 復元用シードは Docker と独立した場所にオフラインで保管してください。暗号化バックアップを作成し、依存する前に復元できることを確認してください。

Linux では管理用バックアップ・復元スクリプトを使用します。

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

Windows では PowerShell を使用します。

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

バックアップ時は暗号化パスフレーズの入力を求められます。復元時はアーカイブとネットワークを検証し、使用中のウォレットを置き換える前に警告します。復元失敗時のロールバック用に一時 Docker ボリュームを保持します。バックアップは同じ `NETWORK` を選択して復元してください。ボリューム内の他ネットワークのデータは保持されます。POSIX ランチャーの文書は Linux 向けです。Windows では PowerShell ランチャーを使用してください。

## Tor と CashFusion

Electron Cash と CashFusion は既定で内部 SOCKS エンドポイント `tor-proxy:9050` を使用します。透過ゲートウェイではないため、ブラウザー、ホスト、他アプリケーションの通信を Tor に通すことはありません。

CashFusion は手動利用向けに既定で有効ですが、自動フュージョンは既定で無効です（`CASHFUSION_AUTO_FUSE=false`）。プラグインを完全に無効にするには `.env` で `CASHFUSION_ENABLED=false` を設定します。初期設定は未設定のウォレット設定だけを補い、Electron Cash 内での変更は保持します。暗号化ウォレットでは CashFusion を開始する前に通常のウォレットパスワードが必要です。

CashFusion は他の参加者とコインを組み合わせ、取引のプライバシーを改善しますが、匿名性は保証しません。デプロイオプションは `.env`、ウォレット設定は Electron Cash 内で指定します。全設定と制限は [CashFusion の制御](docs/USER-GUIDE-JA.md#cashfusion-の制御) を参照してください。

同梱 Flipstarter Helper は Qt プラグインです。プラグインはイメージビルド時に検証され、実行時にダウンロードされません。

## 設定とアップグレード

### 言語

Electron Cash は英語で起動します（`EC_LANGUAGE=en_US`）。新規設定では Electron Cash 4.4.7 の全 38 公式ロケールコードを指定でき、`EC_LANGUAGE=` はシステム設定を選びます。既存設定では、設定画面に保存された選択を再起動後も保持します。ECD ログインはページ再読み込み後に有効なロケールへ追従します。README とユーザーガイドは 8 言語で提供しています。フォールバック動作とブラウザー入力は [言語ガイド](docs/USER-GUIDE-JA.md#言語と外観の設定) を参照してください。

### テーマ

`DARK_MODE=true` は Electron Cash 標準のダークテーマを選びます。未指定、空、`false` は標準のライトテーマを選び、保存済みのダーク設定もリセットします。他の値は起動時にエラーとなります。毎回の起動で Qt 起動前に一度適用され、GUI 上の変更はそのセッション中保持できます。`.env` の変更後はコンテナーを再作成してください。パスワードフォーム、noVNC の見た目、システム全体のロケールは変わりません。

### ウェブセッションとリモートアクセス

一時ウェブセッションは操作がない状態が 30 分続くと期限切れになり、絶対上限は 24 時間です。**このセッションを記憶する** を選択すると 30 日で期限切れになります。[セッションの詳細](docs/USER-GUIDE-JA.md#ウェブセッションの詳細) を参照してください。

> [!WARNING]
> 公開アクセスはゲートウェイをインターネットに公開します。強力なパスワードを使い、HTTPS を設定し、[リモートアクセスガイド](docs/USER-GUIDE-JA.md#ローカルアクセスと保護されたリモートアクセス) を確認してください。

既定のゲートウェイは localhost で待ち受けます。公開デプロイでは `CADDY_SITE_ADDRESS` にドメインを指定し、`CADDY_EDGE_BIND=0.0.0.0` と DNS を設定し、受信 TCP ポート 80 と 443 を許可します。Caddy は ACME 経由で公開 TLS 証明書を取得します。ローカルでは既定の `localhost` 設定で HTTP を利用でき、ローカル HTTPS は Caddy 内部認証局を使用します。

### 設定項目

| 変数 | 既定値 | 用途 |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | 空。必須 | ウェブゲートウェイのパスワード |
| `NETWORK` | `mainnet` | BCH ネットワークの選択 |
| `EC_LANGUAGE` | `en_US` | 新規設定の初期言語 |
| `DARK_MODE` | `false` | 標準ダークテーマの選択 |
| `CASHFUSION_ENABLED` | `true` | CashFusion プラグインの有効化 |
| `CASHFUSION_AUTO_FUSE` | `false` | 自動フュージョンの有効化 |
| `CADDY_SITE_ADDRESS` | `localhost` | ゲートウェイのサイトアドレス |
| `CADDY_EDGE_BIND` | `127.0.0.1` | ゲートウェイのホストバインド |

追加設定、既定値、制約は [設定ガイド](docs/USER-GUIDE-JA.md#技術オプションと制限) を参照してください。

### アップグレード

アップグレード時は `.env` と新しい `.env.example` を比較します。Git は `.env` を更新しないため、バージョンと整合性固定値を更新する際も自分の設定を保持してください。起動前に解決後のイメージを確認します。

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## セキュリティ上の注意

- 大切な資金を扱う前に Electron Cash でウォレットパスワードを設定してください。復元用シードはオフラインで保管し、`.env` に入れないでください。
- 侵害された Docker ホストからは Docker 管理のウォレットボリュームを読み取れます。
- ゲートウェイには `BASIC_AUTH_PASSWORD` が必要です。noVNC を直接ホストに公開しません。意図的に公開デプロイを設定する場合以外は、既定のホストバインドを localhost のままにしてください。
- Tor が対象とするのは内部 SOCKS エンドポイントを使うよう設定された Electron Cash と CashFusion の通信のみです。ブラウザー、ホスト、ウォレットボリュームは保護しません。
- 永続化はバックアップではありません。独立した復元手段と暗号化バックアップのコピーを保持してください。
- JSON-RPC は既定で無効です。有効化する場合は空でない認証情報を使い、localhost 限定のホストバインドを維持してください。

## 検証

保守担当者向け検証には、静的チェックと Compose の高速経路、およびサービス提供元に依存しない完全なリリースゲートがあります。

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

ゲートには Compose のコールド初回起動、複数ネットワークのライフサイクルとバックアップ/復元検証、Xvfb 上の認証済み Linux GUI/Xauthority、macOS ランチャーの契約、および模擬 Ledger バックエンドが含まれます。これらは自動チェックであり、実機ホストの認証ではありません。利用者が実行する Compose 経路と任意の実機チェックは [プラットフォーム検証](docs/platform-validation.md) を参照してください。リリースゲートはリポジトリー内のスクリプトでローカル実行でき、ホスト型 CI ランナーは不要です。

## 完了したプロジェクトのマイルストーン

以下は v1.0 までに完了した開発段階の概要です。その後の保守更新は [変更履歴](CHANGELOG.md) に記載されています。

- [x] `v0.1`：ブラウザーアクセス、永続ウォレットデータ、Tor、明示的な有効化が必要な自動フュージョン付き CashFusion、および当時の `testnet4` 上書き設定。
- [x] `v0.2`：安全なプラグイン配布、Flipstarter Helper、ヘッドレスモード、既定では無効の任意のパスワード認証付き JSON-RPC。
- [x] `v0.3`：HTTPS、フォーム/セッション認証、fail2ban、永続化を保持する固定 CashFusion 初回利用プロファイル、暗号化バックアップと検証済み復元。
- [x] `v0.4`：ネイティブ Linux X11 と macOS XQuartz デスクトップアクセス、固定 Electron Cash バージョンが対応する全ネットワークの状態分離、ネイティブ Linux Docker Engine での任意の Ledger 対応。運用詳細は [アクセスモードとプラットフォーム](#アクセスモードとプラットフォーム) を参照してください。
- [x] `v1.0`：実行時と内部 RFB の強化、公式 EC GUI ロケール、多言語 ECD ログインと英語/スペイン語ユーザーガイド、標準ライト/ダークテーマ、CashFusion の手数料予算と最小 UTXO 制御、永続ウェブセッション、ブラウザー復帰に対応した複数ウォレット GUI の正常終了。詳細と対応範囲は [v1.0 リリースノート](CHANGELOG.md#v10) と [プラットフォーム検証](docs/platform-validation.md) を参照してください。

## プロジェクトリンク

- [プロジェクトリポジトリー](https://github.com/bchforge/electron-cash-docker)
- [ユーザーガイド](docs/USER-GUIDE-JA.md)
  — 設定、セッション、復元、ブラウザーキーボード、CashFusion の全設定。
- [資金なしで試す](docs/USER-GUIDE-JA.md#資金なしで試す)
- [変更履歴](CHANGELOG.md)
- [プラットフォーム検証](docs/platform-validation.md)
- [セキュリティポリシー](SECURITY.md)
- [Tor サプライチェーン](docs/tor-supply-chain.md)

## ライセンス

MIT。[ライセンス](LICENSE) を参照してください。Tor は Tor Project の 3 条項 BSD ライセンスで配布され、関連する告知を同梱しています。
