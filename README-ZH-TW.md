<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <strong>繁體中文</strong></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker 將 Bitcoin Cash SPV 錢包 [Electron Cash](https://github.com/Electron-Cash/Electron-Cash) 打包為 Docker 部署。你可以透過預設的 noVNC 瀏覽器介面、Linux/X11 或 macOS/XQuartz 原生桌面視窗使用它，也可以使用無介面模式，並按需啟用 JSON-RPC。錢包資料儲存在 Docker 管理的磁碟區中，錢包流量透過 Tor 傳輸，CashFusion 可供手動使用。

## 功能

- Electron Cash 4.4.7，持久儲存錢包和設定資料。
- 透過 noVNC 使用瀏覽器圖形介面，也支援 Linux X11 和 macOS XQuartz 桌面模式。
- 支援 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`。
- Tor 輔助容器處理明確設定為使用它的 Electron Cash 和 CashFusion 流量。
- 預設啟用 CashFusion；預設禁用自動融合。
- 無介面模式，以及可選的密碼保護 JSON-RPC。
- 受管理的加密錢包備份和還原。
- 非 root 錢包容器，內置經過驗證的 Flipstarter Helper 外掛程式。
- Electron Cash 官方圖形介面的全部語言，以及本機化 ECD 網頁登入。
- 透過 `DARK_MODE=false|true` 選擇 Electron Cash 原生啟動主題。
- 容器根檔案系統只讀，權限能力受限，啟用 no-new-privileges，限制資源和紀錄，原始 RFB 僅綁定回送地址。

## 演示

本示範使用空的一次性錢包，展示瀏覽器登入、網路連線以及 Tor 和 CashFusion 設定。不使用真實資金，也不進行交易。

![Electron Cash Docker 示範](docs/assets/electron-cash-docker-demo.gif)

使用一次性的 `chipnet` 錢包體驗瀏覽器介面，無需真實資金。[使用者指南](docs/USER-GUIDE-ZH-TW.md#無資金試用) 介紹如何建立隔離的本機環境，並僅刪除一次性資源。

## 快速開始

> [!NOTE]
> 使用一次性的 `chipnet` 錢包探索介面，無需真實資金。

### 環境要求

- Docker Engine 20.10 或更新版本。
- 建置設定要求 Docker Compose 2.27 或更新版本。Compose 2.27.0 的驗證涵蓋 Caddy 建置和使用預建置映像檔啟動。Compose 5.3.1 也成功解析了設定。
- 記憶體和磁碟需求取決於平台及工作負載；全新建置需要執行映像檔之外的額外資源。

### 準備

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> 升級時保留現有 `.env`，並與 `.env.example` 比較。
> 建立容器前，將 `BASIC_AUTH_PASSWORD` 設為真實密碼。
> 密碼中的每個字面字元 `$` 都要寫成 `$$`。

### 建置

```bash
docker compose build --pull --no-cache
```

### 啟動

```bash
docker compose up -d
```

開啟 <http://127.0.0.1/> 並輸入密碼。首次啟動會開啟 Electron Cash 錢包設定精靈。Docker Compose 建立 `bchforge-electron-cash-data` 磁碟區，掛載到 `/home/electroncash/.electron-cash`。重啟及普通的 `docker compose down` 操作都會保留此磁碟區。錢包容器使用 UID/GID `10001:10001` 執行。

### 停止

```bash
docker compose down
```

## 存取模式與平台

| 模式 | 存取方式與限制 |
|---|---|
| 瀏覽器 | noVNC 支援 Windows 上的 Docker。不支援原生 Windows 桌面模式。 |
| Linux 桌面 | 使用已認證顯示服務的 X11 或 XWayland |
| macOS 桌面 | XQuartz 和 Docker Desktop；請參閱平台說明 |
| 無介面 | 守護進程；JSON-RPC 獨立且需主動啟用 |
| Ledger | 原生 Linux Docker Engine、X11 和受支援的 Ledger 裝置；不支援 macOS、Windows Docker Desktop 或其他硬體錢包 |

設定方法及平台限制見 [使用者指南](docs/USER-GUIDE-ZH-TW.md)。

- **無介面：** 啟動不帶圖形介面的守護進程：

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC：** 可選，預設禁用，啟用後受密碼保護。在 `.env` 中設定非空 JSON-RPC 憑據，並使用無介面和 RPC 疊加檔案；主機連接埠綁定到 `127.0.0.1`：

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  在無介面模式下，基礎 Compose 設定的變數插值仍要求 `BASIC_AUTH_PASSWORD`。JSON-RPC 使用單獨的憑據。

- **Ledger：** 僅支援文件說明的原生 Linux Docker Engine 硬體方式，要求 X11 和受支援的 Ledger 裝置。不支援 macOS 或 Windows Docker Desktop，也不支援其他硬體錢包。常規 Compose 命令、USB 使用者組設定及經過測試的硬體範圍見 [平台驗證](docs/platform-validation.md)。

### Linux X11 桌面

在具有已認證 X11/XWayland 顯示服務的本機 Linux 圖形工作階段中執行。將主機 Xauthority 檔案保留在正常位置；Compose 會驗證目前 cookie，並將其複製到錢包容器專用的只讀執行時磁碟區。無需手動轉換 cookie、更改所有者或執行 `xhost` 命令。

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

主機 cookie 和 X11 套接字以只讀方式掛載；絕不會改寫主機 cookie 或更改其所有者。切回瀏覽器模式前，先停止圖形介面部署：

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

對於透過 SSH 轉發的顯示服務，使用 [平台驗證](docs/platform-validation.md) 中記錄的維護者平台執行工具；不會將轉發的 `localhost` 顯示服務直接掛載到容器內。

### macOS XQuartz 桌面

有關 Docker Desktop、XQuartz、啟動器前提及 Apple Silicon 的平台選擇，請參閱 [macOS 設定說明](docs/USER-GUIDE-ZH-TW.md#原生圖形介面與-ledger)。在 Intel Mac 上，建置錢包映像檔後執行桌面啟動器。它會管理 Docker Desktop 所需的暫時 XQuartz 存取權限，並在退出時復原原先設定：

```bash
bash scripts/mac-gui.sh
```

## 網路

支援 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`。預設是 `mainnet`。透過 `NETWORK` 選擇區塊鏈，例如：

```bash
NETWORK=chipnet docker compose up -d
```

持續性磁碟區內的錢包和設定狀態按網路隔離。各網路的備份應分開儲存，並在還原時選擇同一網路。Compose 疊加檔案選擇的是執行模式，而非網路；沒有網路專用的 Compose 疊加檔案。

不保證測試網路伺服器和 CashFusion 輪次可用。`regtest` 網路需要可連線的兼容伺服器。

## 錢包備份與還原

> [!IMPORTANT]
> 將復原助記詞離線儲存，獨立於 Docker。建立加密備份，並在依賴備份之前驗證復原能力。

在 Linux 上使用受管理的備份和還原指令碼。

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

在 Windows 上使用 PowerShell：

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

備份會提示輸入加密通行片語。還原會驗證封存檔和網路，在替換目前錢包前發出警告，並保留暫時 Docker 磁碟區，以便還原失敗時回滾。還原備份時必須選擇相同的 `NETWORK`；磁碟區中其他網路的資料會保留。POSIX 啟動指令碼的文件適用於 Linux；Windows 請使用 PowerShell 啟動指令碼。

## Tor 與 CashFusion

Electron Cash 和 CashFusion 預設使用內部 `tor-proxy:9050` SOCKS 端點。這不是透明閘道：它不會將瀏覽器、主機或其他應用程式的流量導向 Tor。

CashFusion 預設啟用，供手動使用；自動融合預設禁用（`CASHFUSION_AUTO_FUSE=false`）。若要完全禁用外掛程式，在 `.env` 中設定 `CASHFUSION_ENABLED=false`。初始設定僅填補錢包中缺少的偏好值；在 Electron Cash 中做出的更改會保留。加密錢包仍需輸入正常的錢包密碼才能啟動 CashFusion。

CashFusion 將你的幣與其他參與者的幣組合，以改善交易隱私；它不保證匿名。部署選項在 `.env` 中設定，錢包偏好在 Electron Cash 中設定。全部設定及限制見 [CashFusion 控制項](docs/USER-GUIDE-ZH-TW.md#cashfusion-控制項)。

內置的 Flipstarter Helper 是 Qt 外掛程式。外掛程式在映像檔建置時驗證，執行時不會下載。

## 設定與升級

### 語言

Electron Cash 預設以英語啟動（`EC_LANGUAGE=en_US`）。新設定接受 Electron Cash 4.4.7 的全部 38 個官方區域語言程式碼；`EC_LANGUAGE=` 選擇「系統」。現有設定會在重啟後保留已儲存的設定選項。重新載入頁面後，ECD 登入介面會跟隨實際生效的語言。README 和使用者指南提供八種語言版本。回退行為及瀏覽器輸入見 [語言指南](docs/USER-GUIDE-ZH-TW.md#設定語言與外觀)。

### 主題

`DARK_MODE=true` 選擇 Electron Cash 原生深色主題。未設定、空值或 `false` 選擇原生淺色主題，也會重設已儲存的深色偏好。其他值會使啟動失敗。每次啟動時，它在 Qt 啟動前應用一次；圖形介面中的更改可在該工作階段內保留。修改 `.env` 後請重新建立容器。主題不會改變密碼表單、noVNC 樣式或全局區域語言設定。

### 網頁工作階段與遠端存取

暫時網頁工作階段在閒置 30 分鐘後過期，絕對期限為 24 小時。選擇 **記住此工作階段** 後，工作階段在 30 天後過期。見 [工作階段參考](docs/USER-GUIDE-ZH-TW.md#網頁工作階段參考)。

> [!WARNING]
> 公開存取會將閘道暴露到互聯網。請使用強密碼、設定 HTTPS，並閱讀 [遠端存取指南](docs/USER-GUIDE-ZH-TW.md#本機與受保護的遠端存取)。

預設閘道監聽 localhost。公開部署時，將 `CADDY_SITE_ADDRESS` 設為你的域名，設定 `CADDY_EDGE_BIND=0.0.0.0`，設定 DNS，並允許入站 TCP 連接埠 80 和 443。Caddy 透過 ACME 獲取公共 TLS 證書。本機使用時，預設 `localhost` 設定可透過 HTTP 存取；本機 HTTPS 使用 Caddy 內部證書頒發機構。

### 設定

| 變數 | 預設值 | 用途 |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | 空；必填 | 網頁閘道密碼 |
| `NETWORK` | `mainnet` | 選擇 BCH 網路 |
| `EC_LANGUAGE` | `en_US` | 新設定的初始語言 |
| `DARK_MODE` | `false` | 選擇原生深色主題 |
| `CASHFUSION_ENABLED` | `true` | 啟用 CashFusion 外掛程式 |
| `CASHFUSION_AUTO_FUSE` | `false` | 啟用自動融合 |
| `CADDY_SITE_ADDRESS` | `localhost` | 閘道站點地址 |
| `CADDY_EDGE_BIND` | `127.0.0.1` | 閘道主機綁定地址 |

更多設定、預設值和約束見 [設定指南](docs/USER-GUIDE-ZH-TW.md#技術選項與限制)。

### 升級

升級時，將 `.env` 與新的 `.env.example` 比較。Git 不會更新 `.env`，因此請在更新版本和完整性固定值時保留自己的設定。啟動前檢查解析後的映像檔：

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## 安全說明

- 在使用較大金額前，為 Electron Cash 錢包設定密碼。將復原助記詞離線儲存，切勿放入 `.env`。
- 被入侵的 Docker 主機可以讀取 Docker 管理的錢包磁碟區。
- 閘道要求 `BASIC_AUTH_PASSWORD`；noVNC 不會直接發佈到主機。除非有意設定公開部署，否則請將預設主機綁定地址保留為 localhost。
- Tor 僅適用於設定為使用內部 SOCKS 端點的 Electron Cash 和 CashFusion 流量；它不保護瀏覽器、主機或錢包磁碟區。
- 持續性儲存不等於備份。請保留獨立的復原材料和加密備份副本。
- JSON-RPC 預設禁用。啟用時使用非空憑據，並保留僅限 localhost 的主機綁定。

## 驗證

維護者驗證包含靜態/Compose 快速檢查，以及不依賴特定服務提供商的完整發佈檢查：

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

完整檢查涵蓋 Compose 冷啟動首次執行、多網路生命週期及備份/還原驗證、Xvfb 下已認證的 Linux GUI/Xauthority、macOS 啟動器契約，以及模擬 Ledger 後端。這些是自動化檢查，不是對實際主機的認證。使用者執行的 Compose 方式及需主動選擇的實機檢查見 [平台驗證](docs/platform-validation.md)。發佈檢查透過儲存庫指令碼在本機執行，無需托管 CI 執行器。

## 已完成的專案里程碑

以下里程碑概括了截至 v1.0 已完成的開發階段。後續維護更新記錄於 [更新紀錄](CHANGELOG.md)。

- [x] `v0.1`：瀏覽器存取、持續性錢包資料、Tor、需主動啟用自動融合的 CashFusion 外掛程式，以及歷史上的 `testnet4` 覆蓋設定。
- [x] `v0.2`：安全外掛程式分發、Flipstarter Helper、無介面模式，以及預設禁用、可選且需密碼認證的 JSON-RPC。
- [x] `v0.3`：HTTPS、表單/工作階段認證、fail2ban、固定且保留持續性狀態的 CashFusion 首次使用設定，以及加密備份和經過測試的還原。
- [x] `v0.4`：原生 Linux X11 和 macOS XQuartz 桌面存取、為固定 Electron Cash 版本支援的所有網路隔離狀態，以及在原生 Linux Docker Engine 上按需啟用 Ledger 支援。操作詳情見 [存取模式與平台](#存取模式與平台)。
- [x] `v1.0`：執行時和內部 RFB 加固、官方 EC 圖形介面語言、本機化 ECD 登入和英西雙語使用者指南、原生淺色/深色主題、CashFusion 手續費預算和最小 UTXO 控制、持續性網頁工作階段，以及支援瀏覽器復原的多錢包圖形介面正常關閉。詳情和支援範圍見 [v1.0 發佈說明](CHANGELOG.md#v10) 及 [平台驗證](docs/platform-validation.md)。

## 專案鏈接

- [專案儲存庫](https://github.com/bchforge/electron-cash-docker)
- [使用者指南](docs/USER-GUIDE-ZH-TW.md)
  — 設定、工作階段、復原、瀏覽器鍵盤及完整 CashFusion 設定。
- [無資金試用](docs/USER-GUIDE-ZH-TW.md#無資金試用)
- [更新紀錄](CHANGELOG.md)
- [平台驗證](docs/platform-validation.md)
- [安全政策](SECURITY.md)
- [Tor 供應鏈](docs/tor-supply-chain.md)

## 授權條款

MIT。請參閱 [授權條款](LICENSE)。Tor 依據 Tor Project 的三條款 BSD 授權條款分發，並附帶相關聲明。
