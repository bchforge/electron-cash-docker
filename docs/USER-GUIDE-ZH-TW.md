# Electron Cash Docker — 使用者指南

<!-- English source SHA-256: 9faa91323017038bd8712bc40e9675d1696ac26b34bd29fe4b75bed325284155 -->

## 什麼是 Electron Cash Docker？

Electron Cash Docker（ECD）讓你在自己控制的電腦上執行 Electron Cash 4.4.7 Bitcoin Cash（BCH）錢包。你可以建立或復原錢包、接收 BCH、查看和傳送付款。Docker 將應用及其依賴項打包；Docker Compose 負責一起建置和啟動服務。

ECD 適合能夠安裝 Docker、編輯設定檔案和執行終端機命令，並希望獲得一致錢包安裝環境的使用者。常規方式是 **在同一台電腦上使用瀏覽器**。瀏覽器透過 noVNC 顯示真實的 Electron Cash 桌面；錢包執行在容器內，而非瀏覽器中。原生桌面視窗和自動化是可選方式。

> [!IMPORTANT]
> 錢包資料會持續儲存在 Docker 磁碟區中，但該磁碟區 **不是備份**。請離線儲存復原助記詞，並另做加密備份。網頁登入密碼、錢包加密密碼和備份密碼保護不同的內容。Docker 無法保護錢包免受已被入侵的主機或 Docker 管理員的威脅。可以使用 Tor 和手動 CashFusion，但不保證匿名。

本指南介紹 v1.0.1。版本歷史見 [更新紀錄](../CHANGELOG.md)。

### 目錄

- [選擇部署方式](#選擇部署方式)
- [安裝、登入並建立首個錢包](#安裝與首次啟動)
- [日常使用與關閉](#日常使用與關閉)
- [偏好、隱私與外掛程式](#偏好隱私與外掛程式)
- [備份、還原與復原](#備份還原與復原)
- [其他存取模式](#其他存取模式)
- [故障排除與升級](#故障排除與升級)
- [無資金試用](#無資金試用)
- [技術選項與限制](#技術選項與限制)

## 選擇部署方式

個人錢包建議從 **本機瀏覽器存取** 開始。「本機」意味著 Docker 與瀏覽器執行在同一台電腦上：預設回送地址不接受其他電腦的連線。只有需要其他方式的功能時才選擇它。遠端瀏覽器存取需要明確設定 HTTPS。

| 環境或任務 | 方式 |
|---|---|
| 可使用 Docker 的 Linux、macOS 或 Windows | 本機瀏覽器。請按 [快速開始](#安裝與首次啟動) 操作。 |
| 使用 X11/XWayland 的 Linux 桌面 | 配合 GUI Compose 檔案使用 [原生視窗](#原生圖形介面與-ledger) |
| macOS 桌面 | 配合 Docker Desktop 和 XQuartz 使用 [原生視窗](#原生圖形介面與-ledger) |
| Windows 桌面 | 瀏覽器方式；不支援原生 Windows 視窗模式 |
| Ledger 硬體錢包 | [僅限原生 Linux Docker Engine](#原生圖形介面與-ledger)，配合 GUI 和硬體檔案 |
| 無視窗自動化 | [無介面守護進程](#無介面與-rpc)；JSON-RPC 需單獨主動啟用 |
| 其他電腦上的瀏覽器 | [受保護的遠端存取](#本機與受保護的遠端存取) |

要求 Docker Engine 20.10 或更新版本。建置設定要求 Docker Compose 2.27 或更新版本。

Compose 2.27.0 的驗證涵蓋 Caddy 建置和使用預建置映像檔啟動。Compose 5.3.1 成功解析了目前設定（附加 Compose 檔案使用 `!reset`）。記憶體和磁碟需求取決於平台及工作負載；請為全新建置預留額外資源。下載和建置所需時間會有所不同。Docker Desktop 為文件中的 macOS 方式和 Windows 瀏覽器方式提供使用 Linux 容器的 Docker 環境。XQuartz 用於 macOS 原生視窗，瀏覽器方式無需它。

從儲存庫根目錄執行命令。[快速開始](#安裝與首次啟動) 在 Linux/macOS 上使用 POSIX 終端機；Windows 上使用 PowerShell 及下文的複製命令，或使用能夠存取 Docker 的 WSL/Git Bash 終端機。不含 shell 賦值的 Docker 命令可在上述任一終端機中執行。Linux 指令碼仍需要文件指定的 Linux 環境；Windows 上有 Bash 並不意味著支援所有 Linux 模式。

啟動、停止、備份和升級時，使用相同的 Compose 專案和附加檔案（也稱疊加檔案）。如想先體驗再建立真實錢包，請使用 [隔離的 `chipnet` 試用](#無資金試用)。

## 安裝與首次啟動

> [!NOTE]
> 以下步驟在真實 BCH 所在的 **`mainnet`** 網路上啟動本機瀏覽器介面。若要試用，請按隔離的 `chipnet` 說明操作，不要將此安裝改成演示環境。

1. 獲取你打算執行的版本的原始碼。安裝 Git 後，以下命令會下載公開儲存庫並進入其根目錄：

   ```bash
   git clone https://github.com/bchforge/electron-cash-docker
   cd electron-cash-docker
   ```

2. 建立本機設定檔案 `.env`。**如果檔案已存在，請跳過此步**，避免覆蓋設定。在 Linux/macOS POSIX 終端機中執行：

   ```bash
   cp .env.example .env
   ```

   Windows PowerShell 請用以下命令代替 `cp`：

   ```powershell
   Copy-Item .env.example .env
   ```

3. 用本機文字編輯器開啟 `.env`，設定高強度且獨一無二的 `BASIC_AUTH_PASSWORD`。這是 **網頁登入密碼**，並非錢包加密密碼。模板留空，必須在啟動前設定。在不帶引號的 Compose dotenv 值中，用 `$$` 表示字面字元 `$`。常規本機方式請保留以下設定：

   | 設定 | 本機使用時保留的值 |
   |---|---|
   | `NETWORK` | `mainnet` |
   | `CADDY_EDGE_BIND` | `127.0.0.1` |
   | `CADDY_SITE_ADDRESS` | `localhost` |
   | `WALLET_AUTO_CREATE` | `false` — 在 Electron Cash 中建立錢包 |
   | `JSONRPC_ENABLED` | `false` |

   切勿將復原助記詞或真實錢包密碼放進 `.env`、命令或紀錄。Git 會忽略 `.env`，但它仍是敏感本機檔案。請保護它；解析後的 Compose 輸出也可能包含其中的秘密。

4. 建置並啟動（這些 Docker 命令也適用於 PowerShell）：

   ```bash
   docker compose build --pull --no-cache
   docker compose up -d
   docker compose ps
   ```

   等待服務就緒。首次建置會下載經過驗證的依賴項，所需時間可能比後續啟動長。

5. 在該電腦上開啟 **`http://127.0.0.1/`**。輸入網頁密碼，選擇 **連線（Connect）**；無需使用者名稱。短期工作階段不要勾選 **記住此工作階段（Remember this session）**，僅在可信裝置上勾選。隨後應看到 Electron Cash；對於全新磁碟區，還會看到錢包精靈。

   如果連接埠 80 已被佔用，設定 `CADDY_HTTP_HOST_PORT=18080`（或其他未使用的連接埠），再次執行 `docker compose up -d`，然後開啟 `http://127.0.0.1:18080/`。保留 `CADDY_EDGE_BIND=127.0.0.1`。若頁面尚未就緒，請參考 [症狀表](#按症狀診斷)。

### 建立或復原首個錢包

使用 **Electron Cash** 內部精靈，而非網頁登入表單。給錢包起個容易辨認的名稱，再選擇合適的方式：

- **新錢包：** 普通個人錢包請選擇標準錢包類型，並產生新助記詞。按順序將這些詞寫在紙上或其他離線介質上。將副本儲存在私密、不會輕易丟失或損壞的位置，並與這台電腦分開放置。**接收資金前** 完成精靈中的助記詞核驗。任何取得助記詞的人都可能控制錢包；錢包密碼無法使已洩露的助記詞失效。
- **現有錢包：** 選擇復原/導入方式，在可信電腦的錢包指定字段中直接輸入助記詞或密鑰。按照對應錢包類型的精靈操作。若使用過助記詞擴展/派生通行片語，也要儲存並輸入它；它不是錢包加密密碼。`.ecd.gpg` 封存檔屬於另一種復原方式：請遵循 [封存檔還原說明](#還原封存檔)。

使用較大金額前，請設定錢包加密密碼並完成精靈。使用錢包前檢查網路和連線狀態。不要在支援請求、截圖、瀏覽器剪貼簿或共享測試工具中暴露助記詞、私鑰和錢包密碼。介面標籤可能隨所選語言和錢包類型而變化。

這些秘密各有用途，不可混用：

| 秘密 | 保護或復原的內容 |
|---|---|
| `BASIC_AUTH_PASSWORD` | 瀏覽器桌面的存取權限 |
| 錢包密碼 | 錢包的加密私密資料和需錢包授權的操作 |
| 復原助記詞 | 復原錢包密鑰；任何擁有它的人都可能控制資金 |
| 備份封存檔密碼 | 解密 `.ecd.gpg` 備份 |

助記詞復原對應錢包的密鑰；不一定復原標籤、其他中繼資料或外掛程式設定。導入私鑰的錢包和僅觀察錢包可能沒有復原助記詞：請保留適用於錢包類型的原始復原材料。除了獨立離線復原材料，還要儲存加密封存檔。

## 日常使用與關閉

### 接收與傳送 BCH

**接收：** 在 Electron Cash 中開啟目標錢包，透過「接收」頁面獲取收款地址。確認使用目標網路後，將地址或二維碼發給付款人。查看交易歷史，確認到賬和確認數。測試網路地址不是 `mainnet` 付款目標。

**傳送：** 在 Electron Cash 的「傳送」頁面輸入收款人的 BCH 地址和金額，批准前核對目標、網路、金額和手續費。按提示解鎖加密錢包。例如，付款 `0.001 BCH` 的賬單時，確認金額單位是 BCH，而非其他顯示單位。廣播後查看交易歷史和確認狀態。關閉分頁不能取消已經廣播的付款。僅觀察錢包無法簽署付款：你需要對應私鑰或簽名裝置，僅有地址或公鑰是不夠的。

### 資料儲存在哪裡

預設 Docker 磁碟區是 `bchforge-electron-cash-data`：由 Docker 管理的儲存，掛載在 `/home/electroncash/.electron-cash`。錢包檔案和設定在容器重啟、重新建立以及執行 `docker compose down` 後仍會保留。

> [!WARNING]
> 持續性磁碟區不是備份。切勿對真實資料使用 `down --volumes`。

再次使用錢包時，保持相同的磁碟區和專案。

### 結束並重啟瀏覽器圖形工作階段

關閉瀏覽器分頁只會斷開該瀏覽器，不會關閉錢包。在 Electron Cash 4.4.7 中，**檔案 → 退出（File → Quit）** 或 **Ctrl+Q** 關閉目前錢包視窗。關閉視窗會保留錢包檔案。**檔案 → Delete…（File → Delete…）** 會在 Electron Cash 完成確認/密碼檢查及完成對話框後，刪除所選錢包檔案；它不是關閉視窗的方式。取消或刪除失敗本身不會結束工作階段。

其他已開啟的錢包（包括最小化或隱藏的視窗），以及正在進行的開啟/建立/復原對話框，都會使應用繼續執行。當關閉最後一個錢包，並完成或取消最後一個精靈後，**預設瀏覽器專案會停止**：包括 Electron Cash、網頁服務（auth-session、Caddy 和 fail2ban）以及 Tor。noVNC 頁面會報告工作階段已結束，並停止重新連線。獨立的無介面/RPC 專案繼續執行；原生模式另有停止說明。

再次使用時，執行：

```bash
docker compose up -d
```

保留同一個分頁：只要網頁 cookie 和伺服器工作階段仍有效，它就能自動復原桌面，否則返回登入頁。服務就緒後，故障復原大約需要 35 秒，另加頁面載入時間。結束圖形介面 **不等於網頁登出**。關閉的錢包會保留資料；已刪除的錢包不會重新建立。如果沒有剩餘錢包，啟動時會顯示正常的開啟/建立精靈。

從終端機停止專案而不刪除容器：

```bash
docker compose stop
```

`docker compose start` 啟動現有容器。在應用已結束工作階段或設定更改後，優先使用 `up -d`。刪除專案容器但保留持續性磁碟區：

```bash
docker compose down
```

暫時連線故障會自動重新連線。錢包意外崩潰時，按 `on-failure:5` 進行有限重試；僅出現 unhealthy 狀態不會觸發自動重啟。

### 網頁登入與工作階段時長

瀏覽器儲存 HTTP 工作階段 cookie；伺服器將工作階段記錄與錢包分開儲存。不勾選 **記住此工作階段** 時，存取權限在 **30 分鐘無桌面互動後** 過期，最長為登入後 **24 小時**。勾選後，存取權限最長持續到登入後 **30 天**。

桌面上的滑鼠和鍵盤活動會重設閒置計時器。後台檢查不會。活動最多每 10 秒報告一次，因此可能比最後一次互動後滿 30 分鐘提前最多 10 秒過期。關閉分頁、關閉 Electron Cash 或停止容器，本身不會撤銷網頁工作階段。

對於暫時工作階段，返回站點根地址 `/` 會清除該工作階段並顯示登入表單。有效的記住工作階段則會返回桌面。登出端點及其他過期/撤銷規則見 [工作階段參考](#網頁工作階段參考)。更改網頁密碼並重新建立容器會使以前的工作階段失效。錢包備份不包含網頁工作階段。不要依賴關閉瀏覽器來刪除 cookie：部分瀏覽器重新開啟時會復原工作階段 cookie。

### 在錢包中輸入

輸入前，先點擊目標 Electron Cash 字段。瀏覽器/系統快速鍵可能攔截按鍵；noVNC 工具欄提供額外按鍵，並可在支援的裝置上請求螢幕鍵盤。切換視窗後檢查焦點。有關鍵盤佈局、修飾鍵卡住和虛擬輸入，請參閱 [瀏覽器鍵盤](#瀏覽器鍵盤)。切勿將助記詞粘貼到瀏覽器剪貼簿；虛擬輸入無法防護被入侵的電腦。

## 偏好、隱私與外掛程式

### 設定語言與外觀

Electron Cash 預設以英語啟動（`EC_LANGUAGE=en_US`）。對於 **新設定**，可在 `.env` 中將 `EC_LANGUAGE` 設為固定 Electron Cash 版本支援的任何區域語言。支援 EC 4.4.7 的全部 38 個官方區域語言程式碼；空值（`EC_LANGUAGE=`）選擇「系統」。只有無效程式碼才會在錢包初始化前中止啟動。現有設定保留已儲存的設定選項，包括「系統」或歷史上未設定的鍵。在 Electron Cash 設定中選擇其他語言；更改會在重啟後保留，ECD 登入介面重新載入後也會跟隨變化，無需重啟容器。支援區域變體和從右向左書寫的語言；README 和使用者指南提供八種語言版本。`DARK_MODE=true` 選擇原生深色主題；未設定、空值或 `false` 選擇淺色，並清除已儲存的深色偏好。解析器忽略首尾空白和字母大小寫；除 true/false 外的值都會被拒絕。

編輯 `.env` 後，透過 `docker compose up -d` 重新建立容器，如有附加 Compose 檔案，繼續使用相同檔案。僅執行 `restart` 會保留舊容器環境。語言僅初始化新設定，包括原生視窗和無介面模式；主題則每次啟動都應用，並覆蓋已儲存的主題。圖形介面主題更改可以保留到目前工作階段結束。這些選項不會更改 `LANG`、`LC_ALL`、`LANGUAGE` 或 noVNC 控件；無介面模式沒有圖形介面。登入頁跟隨所設定的語言；見 [語言設定](../README-ZH-TW.md#語言)。

### Tor 與 CashFusion

Tor 可以減少向錢包伺服器暴露連線 IP 地址的情況。它不會隱藏錢包檔案，也不能保護已被入侵的電腦。`USE_TOR=true` 將已設定的 Electron Cash SPV 流量（錢包伺服器連線）透過 `socks5:tor-proxy:9050` 傳輸。CashFusion 使用內部 Tor 端點。這 **不會** 將瀏覽器、主機或全部外掛程式的流量導向 Tor。`USE_TOR=false` 禁用 SPV 代理。本機 SOCKS 端點健康不保證外部伺服器可連線。

CashFusion 透過將符合條件的幣與其他參與者組合，使交易關聯更難分析。它已安裝，`CASHFUSION_ENABLED=true` 時可用，而 `CASHFUSION_AUTO_FUSE=false` 預設關閉自動參與。先從圖形介面的手動控制開始；加密錢包仍需正常解鎖。設定 `CASHFUSION_ENABLED=false` 可禁用外掛程式。不保證有伺服器、符合條件的幣、已完成的輪次或匿名性。測試網路可能沒有融合服務；下文的 `chipnet` 試用不得啟動任何輪次。

初始錢包偏好僅補充缺失值：與語言選擇類似、與主題選擇不同，你在圖形介面的更改會在重啟後保留。初始設定深度為 3，按數量選擇並以 10 枚幣為目標；這些設定不保證完成輪次或最終幣數量。自動參與仍然關閉。修改選擇器、排隊輪次或獨立的手續費/輸入限制時，請參閱 [CashFusion 參考](#cashfusion-控制項)。無效設定會在更改設定前中止啟動。

### 選擇正確網路

真實 BCH 請保留 `NETWORK=mainnet`。其他網路在磁碟區內儲存獨立的錢包和設定資料，因此切換網路可能顯示不同錢包或空錢包。在 `.env` 中設定 `NETWORK`，然後使用相同模式檔案重新建立容器。備份和還原時使用匹配的網路。[網路參考](#網路與生命週期) 列出支援的網路和限制；無資金練習請使用 [隔離的 `chipnet` 試用](#無資金試用)。

### 外掛程式

內置 **Flipstarter Helper** 以 Qt 桌面外掛程式形式提供；它不是無介面 Flipstarter 接口。外掛程式在建置和啟動時驗證，使用期間不會下載。修改內置外掛程式需要審查原始碼並重新建置；見 [外掛程式來源](#外掛程式來源)。

## 備份、還原與復原

使用助記詞或原始密鑰復原錢包密鑰；使用加密封存檔復原所選網路儲存的錢包檔案和中繼資料。兩者不能互相替代。封存檔應儲存在獨立的安全儲存中，遠離 Docker 主機；封存檔密碼應分開儲存。**依賴備份之前，先在隔離部署中測試復原。**

封存檔涵蓋所選網路的錢包狀態，而非整個安裝。請在其他安全位置保管 `.env` 和部署設定；封存檔設定會移除 RPC 憑據，也不包含網頁認證儲存。

Linux 包裝指令碼是 `scripts/backup.sh`；Windows 使用 `scripts/backup.ps1`。POSIX 包裝指令碼已在 Linux 驗證。它使用 GNU `stat -c` 檢查權限，因此 macOS 主機復原不是已驗證的包裝指令碼方式；支援 macOS 桌面不意味著支援備份/還原包裝指令碼。

兩個包裝指令碼都需要 Docker/Compose、已建置的錢包映像檔，以及現有的所選錢包磁碟區。匹配部署的 `COMPOSE_FILE`、`COMPOSE_PROJECT_NAME`、`ECD_WALLET_VOLUME` 和 `NETWORK`，包括所有附加模式檔案。輔助映像檔依次由主機的 `IMAGE`、`ELECTRON_CASH_IMAGE`、`electron-cash:<EC_VERSION>` 選擇；不會自動選擇 `ECD_HW_IMAGE`。備份 Ledger 時，除了保留 GUI/硬體檔案，還要將主機 `IMAGE` 設定為已建置的硬體映像檔。`BACKUP_DIR` 和 `IMAGE` 是包裝指令碼環境變數：應在終端機設定，而非僅寫入 `.env`。不要讓另一個部署寫入同一錢包磁碟區。

### 建立備份

1. 完成目前錢包操作。在儲存庫根目錄選擇新的封存檔名稱（字母、數字、`.`、`_`、`-`；不含路徑或 `..`）：

   ```bash
   ./scripts/backup.sh backup wallet-copy
   ```

   Windows PowerShell 替代方式：

   ```powershell
   .\scripts\backup.ps1 backup wallet-copy
   ```

2. 根據提示輸入並確認強封存檔密碼。不要透過參數或環境變數傳遞它。如果 Electron Cash 正在執行，指令碼會暫時停止它，以建立一致的副本；成功後將服務復原到先前狀態。如果原本已停止，則保持停止。檢查任何重啟失敗報告：封存檔完成不代表服務已重新啟動。
3. 檢查成功消息並保留 **`backups/wallet-copy.ecd.gpg`**。`BACKUP_DIR` 可更改目標位置；使用主機目錄的絕對路徑。不會覆蓋已有封存檔。將加密檔案複製到主機之外；它使用 AES-256 GPG 加密，包含所選網路、清單及檔案雜湊。

例如，對於 Linux 無介面部署，選擇相同模式檔案：

```bash
COMPOSE_FILE=docker-compose.yml:docker-compose.headless.yml ./scripts/backup.sh backup wallet-copy
```

Windows 上，使用 Windows 的 `;` 檔案列表分隔符在環境中設定 `COMPOSE_FILE`，並將 `COMPOSE_PROJECT_NAME` 設為匹配部署的值，再使用 PowerShell 包裝指令碼。其他模式也應保留完整檔案列表。

例如，在 Windows PowerShell 中，名為 `my-wallet` 的無介面專案：

```powershell
$env:COMPOSE_FILE = 'docker-compose.yml;docker-compose.headless.yml'
$env:COMPOSE_PROJECT_NAME = 'my-wallet'
.\scripts\backup.ps1 backup wallet-copy
```

使用實際專案名稱，而非示例名稱；還原時保留這些選擇。它們會持續存在於該終端機；操作另一個安裝前，請開啟新終端機或清除它們。

### 還原封存檔

**還原會替換所選網路目前的錢包狀態。** 不是每次備份後都要執行還原。先在隔離的一次性部署中演練，使用乾淨、已初始化且沒有真實錢包的磁碟區；確保其磁碟區、專案、映像檔和連接埠不與實際使用環境重疊。使用與封存檔相同的網路，並使用 **與封存檔記錄相同 Electron Cash 版本** 的映像檔。指令碼會驗證封存檔格式、網路和雜湊；它不是任意錢包格式轉換工具。

1. 替換現有資料前，保留目前備份。將封存檔放入 `backups/`（或所選 `BACKUP_DIR`），確認部署、磁碟區、網路及模式設定。其他網路資料會保留。
2. 僅執行適合主機的還原命令：

   ```bash
   ./scripts/backup.sh restore wallet-copy
   ```

   Windows PowerShell 替代方式：

   ```powershell
   .\scripts\backup.ps1 restore wallet-copy
   ```

3. 閱讀覆蓋警告，僅在目標正確時確認，並輸入封存檔密碼。取消、密碼錯誤、封存檔無效或網路不匹配，都必須不改動現有錢包資料。指令碼先驗證再替換，並儲存目前磁碟區用於回滾。
4. 檢查結果。如果 Electron Cash 原本在執行，包裝指令碼會重啟並檢查啟動/健康狀態。**如果原本已停止，則保持停止**；這種情況不會強制啟動/健康測試。準備好後，使用相同專案和模式檔案，透過 `docker compose up -d` 自行啟動目標模式，並在 Electron Cash 中檢查復原的錢包和中繼資料。解密封存檔後，仍可能需要錢包加密密碼。

> [!WARNING]
> 如果替換或後續啟動失敗，包裝指令碼會嘗試復原已儲存的狀態。如果無法完成回滾，會保留復原磁碟區及待處理記錄並報告失敗。請保留兩者及脫敏紀錄；不要刪除磁碟區、丟棄待處理記錄或盲目重復替換。下次調用時，包裝指令碼會檢查中斷的還原，並在繼續前嘗試復原。成功建立封存檔本身不能證明你能復原它。

## 其他存取模式

需要遠端存取、原生視窗、硬體或自動化時，使用這些方式。先完成 `.env` 設定並建置所需映像檔。切換模式前，使用目前模式正常的 `down`（不帶 `--volumes`）刪除其容器，再啟動新模式。啟動、停止、備份和升級均保留完整 Compose 檔案列表。切勿讓兩個錢包進程同時使用同一磁碟區，也不要在原生/無介面部署中啟用網頁服務設定檔。

### 本機與受保護的遠端存取

預設值為 `CADDY_EDGE_BIND=127.0.0.1`、HTTP 連接埠 80、HTTPS 連接埠 443 和 `CADDY_SITE_ADDRESS=localhost`。本機 HTTP 不重新導向；本機 HTTPS 使用 Caddy 內部證書頒發機構，需要相應的瀏覽器/作業系統信任。主機連接埠衝突時使用 `CADDY_HTTP_HOST_PORT` / `CADDY_HTTPS_HOST_PORT`。不支援直接對應 `NOVNC_BIND`/`NOVNC_HOST_PORT`。

> [!WARNING]
> 遠端存取要求你管理域名、防火牆和證書。

1. 使用強且獨一無二的 `BASIC_AUTH_PASSWORD`；保留工作階段保護和 fail2ban。
2. 設定 `CADDY_SITE_ADDRESS=wallet.example.com`（僅域名）、`CADDY_TLS_MODE=auto`、`CADDY_EDGE_BIND=0.0.0.0`，主機連接埠為 80/443。
3. 自行設定域名 DNS A/AAAA 記錄及入站 TCP 80/443。公共證書簽發取決於 DNS、可達性及證書頒發機構。設定更改後重新建立專案。
4. 從獨立客戶端驗證 HTTPS 有效、HTTP 重新導向到 HTTPS、拒絕未認證的資源/WebSocket 連線，以及 fail2ban 暫時封禁且不封禁另一客戶端。
5. 切勿發佈內部 VNC 5900/noVNC 6080 或未經認證的 RPC。RPC 僅綁定回送地址。不要禁用證書驗證，也不要隨意修改可信代理範圍；任意轉發請求頭不能確立客戶端身份。

Caddy 在轉發受保護的桌面流量前檢查網頁工作階段。歷史上的 Basic Auth 術語不意味著需要使用者名稱或瀏覽器原生 Basic Auth 對話框。Fail2ban 預設在 600 秒內失敗五次後封禁 3600 秒；忽略回送地址。被動 GUI 狀態檢查的 401 不屬於密碼猜測。經支援的代理存取時，封禁可能是在 Caddy 中邏輯阻斷，而非對最終客戶端 IP 執行資料包級 DROP。

### 原生圖形介面與 Ledger

**Linux 原生視窗。** 使用本機已認證的 X11/XWayland 桌面。`DISPLAY` 標識顯示服務；Xauthority 是允許存取的私密 cookie。將主機 cookie 保留在正常位置（若設定了 `XAUTHORITY`，則使用該位置）。輔助程式將其複製到專用只讀執行時磁碟區。不要使用 `xhost +` 或更改主機 cookie 所有者。建置基礎映像檔後：

```bash
test -n "$DISPLAY" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

應出現原生 Electron Cash 視窗，沒有 noVNC/網頁服務。返回瀏覽器模式前，用相同檔案停止：

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
```

**macOS 原生視窗。** 安裝/啟動 Docker Desktop 和 XQuartz。啟動器產生的 `!override` 檔案要求 Compose **2.24.4+**。還需要主機 Python 3，shell PATH 中可用的 XQuartz `xauth`（通常位於 `/opt/X11/bin`），以及標準 macOS 工具。使用目前模式正常的 `down` 刪除其容器/網路，不刪除磁碟區：如果專案已擁有這些資源，啟動器會拒絕執行。在 **Intel** 上，建置基礎錢包映像檔後執行：

```bash
bash scripts/mac-gui.sh
```

在 **Apple Silicon** 上，明確選擇支援的映像檔平台：錢包透過模擬執行 `linux/amd64`，Tor 使用 `linux/arm64`。啟動器接受已驗證的 `ECD_PLATFORM_OVERRIDE` 檔案，不會自動選擇這些平台。以下 POSIX 示例建立暫時檔案，建置匹配的錢包映像檔，執行啟動器，並在退出時刪除暫時檔案：

```bash
(
  MAC_PLATFORM_FILE="$(mktemp "${TMPDIR:-/tmp}/ecd-mac-platform.XXXXXXXX")" || exit 1
  trap 'rm -f "$MAC_PLATFORM_FILE"' EXIT
  python3 - "$MAC_PLATFORM_FILE" <<'PY' || exit 1
import json, sys
with open(sys.argv[1], "w") as target:
    json.dump({"services": {
        "electron-cash": {"platform": "linux/amd64"},
        "tor-proxy": {"platform": "linux/arm64"}
    }}, target)
PY
  DISPLAY="${DISPLAY:-:0}" docker compose -f docker-compose.yml -f docker-compose.gui.yml -f "$MAC_PLATFORM_FILE" build --pull --no-cache electron-cash || exit 1
  ECD_PLATFORM_OVERRIDE="$MAC_PLATFORM_FILE" bash scripts/mac-gui.sh
)
```

啟動器管理暫時顯示 cookie/監聽設定，並在退出時復原原先設定。完成或取消精靈，並關閉最後一個錢包視窗，即可結束前台啟動器；它會刪除自己的容器，但保留錢包磁碟區。這是本機桌面存取，不是公開 X11。Tor 原生 arm64 映像檔避免其 amd64 模擬下的 seccomp 限制；不要透過禁用沙箱來規避限制。已觀察設定、原生架構範圍和維護者 SSH 顯示說明見 [平台驗證](platform-validation.md)。

**Ledger。** 僅使用原生 Linux Docker Engine、GUI 檔案和 `docker-compose.hw.yml`。將 `HW_USB_GID` 設為主機 Ledger USB 節點所屬組，並設定所需主機裝置權限；見 [平台驗證](platform-validation.md#ledger--native-linux)。

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml build --pull --no-cache electron-cash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml up -d
```

解鎖裝置，並 **在裝置上** 開啟 BCH 應用。切勿在瀏覽器、終端機或紀錄中輸入其 PIN 或助記詞。只有硬體錢包映像檔獲得 USB 存取權限；無需特權容器。後端會篩選 Ledger 標識符，但附加檔案暴露的是主機 Linux USB 總線，而非僅一台裝置。不要讓無關的敏感 USB 裝置接入該路徑。不保證所有型號兼容，不支援其他硬體錢包後端或 Docker Desktop Ledger，也不構成交易簽名認證。

### 無介面與 RPC

無介面方式不啟動桌面，只執行守護進程，適合熟悉錢包命令行的操作人員。建置後啟動並等待健康/就緒狀態：

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
docker compose -f docker-compose.yml -f docker-compose.headless.yml exec --user 10001:10001 electron-cash /opt/electroncash-venv/bin/electron-cash daemon status
```

使用 `mainnet` 以外的網路時，在 `daemon status` 前添加其命令行選項，例如 `--chipnet`。不會啟動 Xvfb/Openbox/RFB/websockify。即使網頁服務不啟動，基礎設定仍要求 `BASIC_AUTH_PASSWORD` 用於 Compose 插值。真實加密錢包需由操作人員載入/解鎖；`WALLET_AUTO_CREATE` 僅用於 `chipnet` 一次性錢包測試，不是生產設定方法。命令行操作前先等待就緒：過早執行命令可能在初始化期間寫入上游設定。啟動和健康檢查本身使用只讀的本機守護進程 ping。

JSON-RPC 讓自動化程式控制錢包。預設禁用（`JSONRPC_ENABLED=false`），需要在 `.env` 中設定 **獨立**、非空的 `JSONRPC_USER` 和 `JSONRPC_PASSWORD`。只有明確使用 RPC 檔案才會啟用併發布它：

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml -f docker-compose.rpc.yml up -d
```

主機綁定為 `127.0.0.1:50001`；`JSONRPC_HOST_PORT` 更改主機連接埠，`JSONRPC_PORT` 更改內部連接埠。內部守護進程也要求密碼認證。不要在 URL、shell 歷史或共享紀錄中暴露憑據。原生 GUI 和 RPC 檔案不能組合使用。切勿公開簽名/自動化權限；完成後，用相同完整檔案列表停止。

## 故障排除與升級

建置使用 Ubuntu 24.04 和簽名的 Ubuntu 軟體套件庫。全新建置會拉取目前 24.04 基礎映像檔。作業系統包修訂版可能隨安全更新而變化，因此不同建置不一定逐位元組相同。關鍵應用原始碼及直接 Python 依賴仍被固定和驗證；使用前審查每次建置的軟體套件清單及安全發現。

更新監控及其限制見 [安全政策](../SECURITY.md)；修改固定原始碼或映像檔摘要前，警報需要人工審查。

如果 GitLab 匿名 API 速率限制阻止安全審查，已透過 `glab` 登入 GitLab 的操作人員，可選擇在命令環境中使用其現有權杖執行完整檢查。先禁用 shell 跟蹤，不要將權杖放入 `.env`、紀錄或報告：

```bash
GITLAB_TOKEN="$(glab config get token --host gitlab.com)" ./scripts/ci.sh gate
```

認證是可選的，不能替代必需的原始碼和人工安全審查。

### 升級且保留錢包資料

1. 升級前建立加密備份並驗證復原。
2. 獲取目標已審查版本。將新的 `.env.example` 與 `.env` 比較，不覆蓋秘密；檢查版本/雜湊條目及映像檔選擇。在本機檢查解析後的 Compose，共享前遮蔽秘密。
3. 完成待處理錢包操作，使用完整模式檔案列表執行 `docker compose stop`，停止目前部署。保留 `.env`、錢包資料及持續性磁碟區。使用完全 **相同的 Compose 專案和模式檔案** 重新建置並建立容器。預設模式：

   ```bash
   docker compose --env-file .env config --images
   docker compose build --pull --no-cache
   docker compose up -d
   ```

4. 開啟錢包，檢查網路和資料，必要時重新登入。

從 v1.0 更新到 v1.0.1 時，保留 `.env`、Compose 專案及持續性磁碟區。將 `EC_VERSION`、`EC_COMMIT`、`EC_ARCHIVE_SHA256`，`NOVNC_VERSION`、`NOVNC_COMMIT`、`NOVNC_ARCHIVE_SHA256`，以及每組 `CADDY_VERSION`/`CADDY_ARCHIVE_SHA256` 和 `TOR_VERSION`/`TOR_SOURCE_SHA256` 與已審查的 `.env.example` 比較；重新建置前，一並更新匹配的固定值。另存加密備份，以及先前已審查的原始碼和設定，以便復原或回滾到早期版本。不要刪除磁碟區。更新或回滾後，驗證啟動、網路和錢包資料。

受支援的 v0.4 → v1.0 升級方式 **無需錢包檔案轉換**。保留現有外掛程式/Fusion 偏好及所有權標記；不存在中間發佈版本。環境設定更改在重新建立時生效。從僅記憶體網頁認證升級，需要載入新客戶端並重新登入一次：已丟失的僅記憶體工作階段無法復原。切勿使用 `down --volumes` 升級。

### 按症狀診斷

先執行 `docker compose ps` 和 `docker compose logs`，包含與部署相同的模式檔案。僅分享脫敏紀錄，切勿分享 `.env`、助記詞、錢包檔案、認證資料庫或憑據。

| 症狀 | 首先檢查及非破壞性後續操作 |
|---|---|
| 登入被拒絕或存取被拒絕 | 檢查主機名稱、cookie/工作階段過期及 `.env` 密碼轉義（`$$`）。修改設定後，用 `up -d` 重新建立容器並重新登入。403 可能是來源策略錯誤，不一定是密碼錯誤。 |
| 頁面無法連線 | 檢查服務是否就緒及所選 HTTP 連接埠。連接埠衝突時修改邊緣主機連接埠；不要直接發佈 noVNC。 |
| 顯示工作階段已結束或桌面空白 | 如果最後一個視窗/精靈已結束，使用 `up -d` 並保持分頁開啟。否則檢查錢包紀錄中的崩潰或啟動錯誤；不要刪除資料。 |
| Tor 健康但錢包離線 | 檢查 Tor 紀錄和外部網路/伺服器可達性。本機 SOCKS 就緒不證明互聯網連通。診斷時切勿分享助記詞。 |
| 錢包為空或網路錯誤 | 驗證 `NETWORK` 和繼承的 shell 變數；選擇目標網路並重新建立容器，再考慮還原。其他網路具有獨立狀態。 |
| 備份或還原失敗 | 檢查所選磁碟區/網路/模式、封存檔路徑及密碼提示。保留任何待處理復原記錄/快照；按報告的回滾結果處理，而非刪除磁碟區。 |
| 原生視窗未開啟 | Linux 上檢查 `DISPLAY`、Xauthority 和本機 X11/XWayland。macOS 上檢查 Docker Desktop、XQuartz 及啟動器輸出；遵循 [平台驗證指南](platform-validation.md)，不要使用 `xhost +` 或禁用 seccomp。 |
| 鍵盤佈局或快速鍵失效 | 讓字段獲得焦點，使用 noVNC 額外按鍵/虛擬輸入，或選擇原生模式；見 [瀏覽器鍵盤](#瀏覽器鍵盤)。 |
| 語言/主題/Fusion/網路設定無效 | 修正 `.env` 並重新建立容器。啟動會拒絕無效值，而非悄悄選擇另一設定。 |

### 僅重設網頁認證

只有確認網頁工作階段儲存存在問題後，才使用此高級復原步驟。如果儲存損壞、不可讀、不可寫或不受支援，認證會拒絕存取，而非替換儲存或回退至記憶體。錢包資料是分開的。見 [網頁存取與復原控制](../SECURITY.md#web-access-and-recovery-controls)。

在主機具有 Python 3 的 POSIX shell 中，解析並檢查此部署 **準確的** 認證磁碟區，停止/刪除其容器而不刪除磁碟區：

```bash
AUTH_VOLUME="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["volumes"]["auth-session-data"]["name"])')"
docker compose down
docker volume inspect "$AUTH_VOLUME"
```

確認所檢查名稱僅屬於此部署的認證儲存。之後才刪除該確切磁碟區，並重新建立容器：

```bash
docker volume rm "$AUTH_VOLUME"
docker compose up -d
```

使用者必須重新登入。不要刪除錢包/Tor 磁碟區，也不要使用 `down --volumes`。不要將認證資料庫放入紀錄或共享包。

## 無資金試用

用單獨的一次性原始碼副本，以及全新、未注資的 `chipnet` 錢包體驗瀏覽器桌面。切勿導入真實錢包、助記詞或私鑰；不要傳送資金或發佈收款地址。

1. 滿足 [前提條件](#選擇部署方式)。**建置或啟動前**，僅在一次性副本沒有 `.env` 時建立它，設定獨一無二的 `BASIC_AUTH_PASSWORD`（字面 `$` 寫成 `$$`）、`NETWORK=chipnet`、`ECD_WALLET_VOLUME=ecd-v1-demo-wallet` 和 `ECD_TOR_VOLUME=ecd-v1-demo-tor`。保留 `MODE=novnc`、`USE_TOR=true`、`CASHFUSION_AUTO_FUSE=false`、`WALLET_AUTO_CREATE=false` 和 `JSONRPC_ENABLED=false`。僅使用基礎 Compose 檔案，不使用原生/RPC 檔案。
2. 保留 `CADDY_EDGE_BIND=127.0.0.1` 和 `CADDY_SITE_ADDRESS=localhost`。選擇未使用主機連接埠，例如 `CADDY_HTTP_HOST_PORT=18080` 和 `CADDY_HTTPS_HOST_PORT=18443`。透過 `ELECTRON_CASH_IMAGE`、`TOR_IMAGE`、`AUTH_SESSION_IMAGE`、`CADDY_IMAGE` 和 `FAIL2BAN_IMAGE`，為全部五個映像檔輸出指定未使用、僅供演示的本機標籤。
3. 確認專案 `ecd-v1-demo`、兩個明確指定的磁碟區名、全部專案名前綴磁碟區、映像檔標籤及連接埠均未被使用；若已佔用，選擇其他名稱/連接埠。使用未繼承 Compose/執行時設定的 shell：shell 變數會覆蓋 `.env`。在本機檢查解析後的模型（其中包含密碼；不要分享）。確認僅使用 `chipnet`、回送連接埠及一次性資源：

```bash
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo config
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo build --pull --no-cache
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo up -d
```

開啟 `http://127.0.0.1:18080/`（按所選連接埠調整），登入並以互動方式建立新的 `chipnet` 錢包。試用鍵盤、語言/主題，以及關閉/重新開啟應用。重啟或重新建立時，重復相同的限定範圍 `up -d` 命令。保護助記詞和密碼。外部測試服務可能不可用；查看 CashFusion 設定不證明 `chipnet` 上發生過融合，而且 **此次試用不得啟動輪次**。

使用 `docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo down` 停止。只有確認 **每個解析後的磁碟區都專屬於此次一次性試用**，才可在該命令上添加 `--volumes` 重復執行，刪除其資料。保持相同 `.env`、Compose 檔案和專案。切勿對真實錢包資源執行此清理，也不要使用全局 Docker prune。

## 技術選項與限制

需要精確設定或工作階段行為時，請使用本節。日常使用僅需 [快速開始](#安裝與首次啟動) 中的設定。

### 瀏覽器鍵盤

noVNC 轉發普通文字和編輯鍵，但瀏覽器或作業系統可能攔截切換應用或聚焦網址列等快速鍵。使用額外按鍵按鈕傳送 Ctrl/Alt 和 Ctrl-Alt-Delete。切換視窗後檢查焦點，丟失焦點後釋放卡住的修飾鍵。

鍵盤按鈕透過隱藏文字字段請求裝置/瀏覽器螢幕鍵盤。它不是可點擊的鍵盤網格；桌面瀏覽器可能不顯示螢幕鍵盤。文字傳送到遠端字段；特殊按鍵使用工具欄。佈局、死鍵及輸入法（IME）各不相同。如果佈局效果不佳，嘗試虛擬文字輸入或受支援的原生視窗。切勿將助記詞粘貼到瀏覽器剪貼簿。虛擬鍵盤不能防止截屏或所有鍵盤記錄程式。支援範圍涵蓋經過測試的瀏覽器/裝置組合，而非普遍的 IME 兼容性；這些控制不適用於原生或無介面模式。

### 網路與生命週期

`NETWORK=mainnet` 是真實 BCH 的預設值。Electron Cash 4.4.7 支援且僅支援 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`；空值/未知值會中止啟動。在 `.env` 中設定 `NETWORK` 並重新建立容器。僅在 Bash 中暫時選擇：

```bash
NETWORK=chipnet docker compose up -d
```

後續操作重復該選擇，或將其儲存至 `.env`，避免意外返回 `mainnet`。`mainnet` 使用磁碟區根目錄；其他網路為錢包、設定及外部外掛程式狀態使用獨立子目錄。附加 Compose 檔案選擇功能，而非網路。移除過時的 `CHIPNET=true` 和 `TESTNET4=true`；不要透過 `ELECTRONCASH_ARGS` 覆蓋網路、錢包路徑或圖形介面語言（新設定使用 `EC_LANGUAGE`，現有設定使用 Electron Cash 設定）。測試伺服器可能不可用。`regtest` 需要可連線的兼容 Electrum 伺服器；此部署不包含 BCH 全節點。

### 網頁工作階段參考

- `BASIC_AUTH_PASSWORD` 必須非空，最多 256 個字元，不含換行、回車或 NUL，且不能以佔位符 `CHANGE_ME` 開頭。這是接受值的限制，不是密碼強度檢查。
- 暫時 cookie 既無 `Max-Age` 也無 `Expires`；伺服器工作階段在閒置 30 分鐘後過期，絕對期限為登入後 24 小時。桌面互動會刷新閒置期限；被動探測不會。記住工作階段的 cookie 帶有 `Max-Age`，伺服器固定期限為 30 天。
- 應用不會將登入密碼儲存在 `localStorage`、`sessionStorage` 或 URL 中。認證使用 `HttpOnly`、`SameSite=Strict` HTTP cookie，HTTPS 下帶有 `Secure`。允許瀏覽器密碼管理器自動填充；這不承諾瀏覽器不儲存憑據或痕跡。
- 只有瀏覽器 cookie、專用認證磁碟區及原始期限仍存在時，有效工作階段才能在重啟、重新建立及 down/up 後保留。使用同一密碼重新建立會保留工作階段。更改密碼並重新建立會撤銷工作階段；改回舊密碼也不能復原舊工作階段。
- 存取 `/` 會撤銷暫時工作階段；有效的記住工作階段會重新導向到桌面。同源 POST 到 `/auth/logout` 可撤銷任一種工作階段。其他分頁的狀態/復原檢查不會使你登出。網路錯誤、5xx 和 403 不證明過期；明確的 401 才會返回登入頁。
- 錢包刪除、備份和還原不會複製或重設網頁工作階段。伺服器儲存儲存每個不透明工作階段權杖的雜湊，而非可重復使用的權杖；詳細 SQLite、憑據產生及被入侵後的限制見 [網頁存取與復原控制](../SECURITY.md#web-access-and-recovery-controls)。

### 外掛程式來源

`plugins.json` 記錄內置外掛程式來源、版本、原始碼/ZIP SHA-256 雜湊和啟用狀態。建置拒絕雜湊不匹配，啟動會重新檢查內置檔案。沒有開放外掛程式註冊表或執行時外掛程式下載。更改外掛程式時，審查原始碼，明確更新版本/雜湊條目並重新建置。雜湊匹配確認聲明檔案的身份，但不證明任意外掛程式程式碼安全。

### CashFusion 控制項

以下初始預設值僅適用於缺失的錢包偏好：

| 變數 | 預設值 / 含義 |
|---|---|
| `CASHFUSION_FUSION_MODE` | `custom` |
| `CASHFUSION_FUSE_DEPTH` | `3` 輪；`0` 在 Electron Cash 中表示無限 |
| `CASHFUSION_SELF_FUSE_PLAYERS` | `1`，不自我融合 |
| `CASHFUSION_SELECTOR_MODE` | `count`；其他選項為 `size`、`fraction` |
| `CASHFUSION_SELECTOR_COUNT` | 目標 `10` 枚幣 |
| `CASHFUSION_SELECTOR_SIZE_BCH` | 按大小選擇時為 `0.0001` BCH |
| `CASHFUSION_SELECTOR_FRACTION` | `1.0`，範圍 0.0–1.0，用於按比例選擇 |
| `CASHFUSION_QUEUED_AUTOFUSE` | `4` |
| `CASHFUSION_AUTOFUSE_CONFIRMED_ONLY` | `true` |

初始設定使用 `custom` 模式，每輪錢包只有一個參與者（不自我融合），且只有錢包全部幣都已確認後才自動參與。`CASHFUSION_AUTO_FUSE=false` 時，隊列和選擇設定不會啟用自動融合。支援的模式為 `normal`、`consolidate`、`fan-out` 和 `custom`；深度為 0–10，參與者 1–2，數量 10–9999，隊列 1–10。按大小選擇至少為 0.0001 BCH，最多八位小數；比例須為 0.0–1.0。無論圖形介面語言為何，`.env` 中都使用小數點。

以下獨立部署控制同時適用於手動和自動融合：

- `CASHFUSION_FEE_BUDGET=0` 不增加手續費上限。正整數限制來源錢包每輪可歸屬的礦工手續費貢獻，以聰計，在簽名前對最終交易檢查。它不是累計支出預算。
- `CASHFUSION_MIN_UTXO=1000` 排除低於 1,000 聰的輸入；在正常資格限制下，等於閾值也允許。零不增加閾值。如果某個輸入過小，會排除它所屬的整個原生地址分組，從而保留關聯性及原生凍結幣/代幣/確認排除規則。
- 當無法安全限定某錢包的貢獻時，正上限會拒絕原始/混合來源或同一錢包的多個參與者。限制綁定到每個融合對象；重試會重新檢查最終交易，不使用共享支出資料庫。已儲存的錢包偏好無法禁用這些限制。
- 兩個值都必須是 0 到 2,100,000,000,000,000 的整數。空值、負數、小數、格式錯誤或過大值都會阻止啟動。編輯 `.env` 後重新建立容器。這些部署控制透過雜湊綁定到 Electron Cash 4.4.7，不是上游偏好。不支援 `CASHFUSION_TARGET`；請使用原生數量/大小/比例選擇器。

### 映像檔、儲存與安全限制

[`.env.example`](../.env.example) 是設定參考。它透過原始碼身份/雜湊固定 Electron Cash、noVNC、Tor 和 Caddy。`ELECTRON_CASH_IMAGE`、`TOR_IMAGE`、`AUTH_SESSION_IMAGE`、`CADDY_IMAGE` 和 `FAIL2BAN_IMAGE` 可選地命名本機建置輸出；閘道預設使用本機 v1.0 標籤。請重新建置，而非替換為未經驗證的遠端映像檔。

錢包進程使用 UID/GID 10001:10001 執行。啟動會拒絕不安全的所有權或符號鏈接，而非默默修復未知內容；可寫持續性錢包狀態保留在 `/home/electroncash/.electron-cash`。網頁工作階段使用專案獨立擁有的 `auth-session-data` 磁碟區，僅掛載到 auth-session 的 `/auth-data/`（資料庫為 `/auth-data/sessions.sqlite`）。GUI 生命週期通知無需 Docker 套接字、主機 PID 存取或額外權限能力。被動復原觀察器使用 3 秒請求超時、5 秒結束狀態檢查間隔，故障退避最多 30 秒；網頁服務停止前最多有六秒時間通知已載入頁面。

只讀根檔案系統、受限暫時儲存/資源、限定權限能力、非 root 錢包進程、網頁工作階段/TLS/fail2ban 及加密備份是多層保護，**不是審計或絕對安全保證**。被入侵的主機或 Docker 管理員可讀取錢包資料。未修補的 `ecdsa` 公告 **CVE-2024-23342** 仍然存在；私鑰操作要求經過驗證的原生 BCH secp256k1 後端，並不聲稱上游已修復。

詳細限制和已觀察平台範圍見 [安全政策](../SECURITY.md) 及 [平台驗證](platform-validation.md)。維護者驗證命令和證據見 [README 驗證章節](../README-ZH-TW.md#驗證)；模擬檢查不認證所有 macOS 系統、硬體型號、架構或公開部署。
