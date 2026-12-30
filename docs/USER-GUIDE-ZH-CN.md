# Electron Cash Docker — 用户指南

<!-- English source SHA-256: 9faa91323017038bd8712bc40e9675d1696ac26b34bd29fe4b75bed325284155 -->

## 什么是 Electron Cash Docker？

Electron Cash Docker（ECD）让你在自己控制的计算机上运行 Electron Cash 4.4.7 Bitcoin Cash（BCH）钱包。你可以创建或恢复钱包、接收 BCH、查看和发送付款。Docker 将应用及其依赖项打包；Docker Compose 负责一起构建和启动服务。

ECD 适合能够安装 Docker、编辑设置文件和运行终端命令，并希望获得一致钱包安装环境的用户。常规方式是 **在同一台计算机上使用浏览器**。浏览器通过 noVNC 显示真实的 Electron Cash 桌面；钱包运行在容器内，而非浏览器中。原生桌面窗口和自动化是可选方式。

> [!IMPORTANT]
> 钱包数据持久保存在 Docker 卷中，但该卷 **不是备份**。请离线保存恢复助记词，并另做加密备份。网页登录密码、钱包加密密码和备份密码保护不同的内容。Docker 无法保护钱包免受已被入侵的主机或 Docker 管理员的威胁。可以使用 Tor 和手动 CashFusion，但不保证匿名。

本指南介绍 v1.0.1。版本历史见 [更新日志](../CHANGELOG.md)。

### 目录

- [选择部署方式](#选择部署方式)
- [安装、登录并创建首个钱包](#安装与首次启动)
- [日常使用与关闭](#日常使用与关闭)
- [偏好、隐私与插件](#偏好隐私与插件)
- [备份、还原与恢复](#备份还原与恢复)
- [其他访问模式](#其他访问模式)
- [故障排除与升级](#故障排除与升级)
- [无资金试用](#无资金试用)
- [技术选项与限制](#技术选项与限制)

## 选择部署方式

个人钱包建议从 **本地浏览器访问** 开始。“本地”意味着 Docker 与浏览器运行在同一台计算机上：默认回环地址不接受其他计算机的连接。只有需要其他方式的功能时才选择它。远程浏览器访问需要明确配置 HTTPS。

| 环境或任务 | 方式 |
|---|---|
| 可使用 Docker 的 Linux、macOS 或 Windows | 本地浏览器。请按 [快速开始](#安装与首次启动) 操作。 |
| 使用 X11/XWayland 的 Linux 桌面 | 配合 GUI Compose 文件使用 [原生窗口](#原生图形界面与-ledger) |
| macOS 桌面 | 配合 Docker Desktop 和 XQuartz 使用 [原生窗口](#原生图形界面与-ledger) |
| Windows 桌面 | 浏览器方式；不支持原生 Windows 窗口模式 |
| Ledger 硬件钱包 | [仅限原生 Linux Docker Engine](#原生图形界面与-ledger)，配合 GUI 和硬件文件 |
| 无窗口自动化 | [无界面守护进程](#无界面与-rpc)；JSON-RPC 需单独主动启用 |
| 其他计算机上的浏览器 | [受保护的远程访问](#本地与受保护的远程访问) |

要求 Docker Engine 20.10 或更新版本。构建配置要求 Docker Compose 2.27 或更新版本。

Compose 2.27.0 的验证涵盖 Caddy 构建和使用预构建镜像启动。Compose 5.3.1 成功解析了当前配置（附加 Compose 文件使用 `!reset`）。内存和磁盘需求取决于平台及工作负载；请为全新构建预留额外资源。下载和构建所需时间会有所不同。Docker Desktop 为文档中的 macOS 方式和 Windows 浏览器方式提供使用 Linux 容器的 Docker 环境。XQuartz 用于 macOS 原生窗口，浏览器方式无需它。

从仓库根目录运行命令。[快速开始](#安装与首次启动) 在 Linux/macOS 上使用 POSIX 终端；Windows 上使用 PowerShell 及下文的复制命令，或使用能够访问 Docker 的 WSL/Git Bash 终端。不含 shell 赋值的 Docker 命令可在上述任一终端中执行。Linux 脚本仍需要文档指定的 Linux 环境；Windows 上有 Bash 并不意味着支持所有 Linux 模式。

启动、停止、备份和升级时，使用相同的 Compose 项目和附加文件（也称叠加文件）。如想先体验再创建真实钱包，请使用 [隔离的 `chipnet` 试用](#无资金试用)。

## 安装与首次启动

> [!NOTE]
> 以下步骤在真实 BCH 所在的 **`mainnet`** 网络上启动本地浏览器界面。若要试用，请按隔离的 `chipnet` 说明操作，不要将此安装改成演示环境。

1. 获取你打算运行的版本的源代码。安装 Git 后，以下命令会下载公开仓库并进入其根目录：

   ```bash
   git clone https://github.com/bchforge/electron-cash-docker
   cd electron-cash-docker
   ```

2. 创建本地设置文件 `.env`。**如果文件已存在，请跳过此步**，避免覆盖设置。在 Linux/macOS POSIX 终端中运行：

   ```bash
   cp .env.example .env
   ```

   Windows PowerShell 请用以下命令代替 `cp`：

   ```powershell
   Copy-Item .env.example .env
   ```

3. 用本地文本编辑器打开 `.env`，设置高强度且独一无二的 `BASIC_AUTH_PASSWORD`。这是 **网页登录密码**，并非钱包加密密码。模板留空，必须在启动前设置。在不带引号的 Compose dotenv 值中，用 `$$` 表示字面字符 `$`。常规本地方式请保留以下设置：

   | 设置 | 本地使用时保留的值 |
   |---|---|
   | `NETWORK` | `mainnet` |
   | `CADDY_EDGE_BIND` | `127.0.0.1` |
   | `CADDY_SITE_ADDRESS` | `localhost` |
   | `WALLET_AUTO_CREATE` | `false` — 在 Electron Cash 中创建钱包 |
   | `JSONRPC_ENABLED` | `false` |

   切勿将恢复助记词或真实钱包密码放进 `.env`、命令或日志。Git 会忽略 `.env`，但它仍是敏感本地文件。请保护它；解析后的 Compose 输出也可能包含其中的秘密。

4. 构建并启动（这些 Docker 命令也适用于 PowerShell）：

   ```bash
   docker compose build --pull --no-cache
   docker compose up -d
   docker compose ps
   ```

   等待服务就绪。首次构建会下载经过验证的依赖项，所需时间可能比后续启动长。

5. 在该计算机上打开 **`http://127.0.0.1/`**。输入网页密码，选择 **连接（Connect）**；无需用户名。短期会话不要勾选 **记住此会话（Remember this session）**，仅在可信设备上勾选。随后应看到 Electron Cash；对于全新卷，还会看到钱包向导。

   如果端口 80 已被占用，设置 `CADDY_HTTP_HOST_PORT=18080`（或其他未使用的端口），再次运行 `docker compose up -d`，然后打开 `http://127.0.0.1:18080/`。保留 `CADDY_EDGE_BIND=127.0.0.1`。若页面尚未就绪，请参考 [症状表](#按症状诊断)。

### 创建或恢复首个钱包

使用 **Electron Cash** 内部向导，而非网页登录表单。给钱包起个容易辨认的名称，再选择合适的方式：

- **新钱包：** 普通个人钱包请选择标准钱包类型，并生成新助记词。按顺序将这些词写在纸上或其他离线介质上。将副本保存在私密、不会轻易丢失或损坏的位置，并与这台计算机分开放置。**接收资金前** 完成向导中的助记词核验。任何取得助记词的人都可能控制钱包；钱包密码无法使已泄露的助记词失效。
- **现有钱包：** 选择恢复/导入方式，在可信计算机的钱包指定字段中直接输入助记词或密钥。按照对应钱包类型的向导操作。若使用过助记词扩展/派生口令，也要保存并输入它；它不是钱包加密密码。`.ecd.gpg` 归档属于另一种恢复方式：请遵循 [归档还原说明](#还原归档)。

使用较大金额前，请设置钱包加密密码并完成向导。使用钱包前检查网络和连接状态。不要在支持请求、截图、浏览器剪贴板或共享测试工具中暴露助记词、私钥和钱包密码。界面标签可能随所选语言和钱包类型而变化。

这些秘密各有用途，不可混用：

| 秘密 | 保护或恢复的内容 |
|---|---|
| `BASIC_AUTH_PASSWORD` | 浏览器桌面的访问权限 |
| 钱包密码 | 钱包的加密私密数据和需钱包授权的操作 |
| 恢复助记词 | 恢复钱包密钥；任何拥有它的人都可能控制资金 |
| 备份归档密码 | 解密 `.ecd.gpg` 备份 |

助记词恢复对应钱包的密钥；不一定恢复标签、其他元数据或插件设置。导入私钥的钱包和仅观察钱包可能没有恢复助记词：请保留适用于钱包类型的原始恢复材料。除了独立离线恢复材料，还要保存加密归档。

## 日常使用与关闭

### 接收与发送 BCH

**接收：** 在 Electron Cash 中打开目标钱包，通过“接收”页面获取收款地址。确认使用目标网络后，将地址或二维码发给付款人。查看交易历史，确认到账和确认数。测试网络地址不是 `mainnet` 付款目标。

**发送：** 在 Electron Cash 的“发送”页面输入收款人的 BCH 地址和金额，批准前核对目标、网络、金额和手续费。按提示解锁加密钱包。例如，支付 `0.001 BCH` 的账单时，确认金额单位是 BCH，而非其他显示单位。广播后查看交易历史和确认状态。关闭标签页不能取消已经广播的付款。仅观察钱包无法签署付款：你需要对应私钥或签名设备，仅有地址或公钥是不够的。

### 数据保存在哪里

默认 Docker 卷是 `bchforge-electron-cash-data`：由 Docker 管理的存储，挂载在 `/home/electroncash/.electron-cash`。钱包文件和配置在容器重启、重新创建以及执行 `docker compose down` 后仍会保留。

> [!WARNING]
> 持久卷不是备份。切勿对真实数据使用 `down --volumes`。

再次使用钱包时，保持相同的卷和项目。

### 结束并重启浏览器图形会话

关闭浏览器标签页只会断开该浏览器，不会关闭钱包。在 Electron Cash 4.4.7 中，**文件 → 退出（File → Quit）** 或 **Ctrl+Q** 关闭当前钱包窗口。关闭窗口会保留钱包文件。**文件 → 删除…（File → Delete…）** 会在 Electron Cash 完成确认/密码检查及完成对话框后，删除所选钱包文件；它不是关闭窗口的方式。取消或删除失败本身不会结束会话。

其他已打开的钱包（包括最小化或隐藏的窗口），以及正在进行的打开/创建/恢复对话框，都会使应用继续运行。当关闭最后一个钱包，并完成或取消最后一个向导后，**默认浏览器项目会停止**：包括 Electron Cash、网页服务（auth-session、Caddy 和 fail2ban）以及 Tor。noVNC 页面会报告会话已结束，并停止重新连接。独立的无界面/RPC 项目继续运行；原生模式另有停止说明。

再次使用时，运行：

```bash
docker compose up -d
```

保留同一个标签页：只要网页 cookie 和服务器会话仍有效，它就能自动恢复桌面，否则返回登录页。服务就绪后，故障恢复大约需要 35 秒，另加页面加载时间。结束图形界面 **不等于网页退出登录**。关闭的钱包会保留数据；已删除的钱包不会重新创建。如果没有剩余钱包，启动时会显示正常的打开/创建向导。

从终端停止项目而不删除容器：

```bash
docker compose stop
```

`docker compose start` 启动现有容器。在应用已结束会话或设置更改后，优先使用 `up -d`。删除项目容器但保留持久卷：

```bash
docker compose down
```

临时连接故障会自动重新连接。钱包意外崩溃时，按 `on-failure:5` 进行有限重试；仅出现 unhealthy 状态不会触发自动重启。

### 网页登录与会话时长

浏览器保存 HTTP 会话 cookie；服务器将会话记录与钱包分开保存。不勾选 **记住此会话** 时，访问权限在 **30 分钟无桌面交互后** 过期，最长为登录后 **24 小时**。勾选后，访问权限最长持续到登录后 **30 天**。

桌面上的鼠标和键盘活动会重置闲置计时器。后台检查不会。活动最多每 10 秒报告一次，因此可能比最后一次交互后满 30 分钟提前最多 10 秒过期。关闭标签页、关闭 Electron Cash 或停止容器，本身不会撤销网页会话。

对于临时会话，返回站点根地址 `/` 会清除该会话并显示登录表单。有效的记住会话则会返回桌面。退出登录端点及其他过期/撤销规则见 [会话参考](#网页会话参考)。更改网页密码并重新创建容器会使以前的会话失效。钱包备份不包含网页会话。不要依赖关闭浏览器来删除 cookie：部分浏览器重新打开时会恢复会话 cookie。

### 在钱包中输入

输入前，先点击目标 Electron Cash 字段。浏览器/系统快捷键可能拦截按键；noVNC 工具栏提供额外按键，并可在支持的设备上请求屏幕键盘。切换窗口后检查焦点。有关键盘布局、修饰键卡住和虚拟输入，请参阅 [浏览器键盘](#浏览器键盘)。切勿将助记词粘贴到浏览器剪贴板；虚拟输入无法防护被入侵的计算机。

## 偏好、隐私与插件

### 配置语言与外观

Electron Cash 默认以英语启动（`EC_LANGUAGE=en_US`）。对于 **新配置**，可在 `.env` 中将 `EC_LANGUAGE` 设为固定 Electron Cash 版本支持的任何区域语言。支持 EC 4.4.7 的全部 38 个官方区域语言代码；空值（`EC_LANGUAGE=`）选择“系统”。只有无效代码才会在钱包初始化前中止启动。现有配置保留已保存的设置选项，包括“系统”或历史上未设置的键。在 Electron Cash 设置中选择其他语言；更改会在重启后保留，ECD 登录界面重新加载后也会跟随变化，无需重启容器。支持区域变体和从右向左书写的语言；README 和用户指南提供八种语言版本。`DARK_MODE=true` 选择原生深色主题；缺省、空值或 `false` 选择浅色，并清除已保存的深色偏好。解析器忽略首尾空白和字母大小写；除 true/false 外的值都会被拒绝。

编辑 `.env` 后，通过 `docker compose up -d` 重新创建容器，如有附加 Compose 文件，继续使用相同文件。仅执行 `restart` 会保留旧容器环境。语言仅初始化新配置，包括原生窗口和无界面模式；主题则每次启动都应用，并覆盖已保存的主题。图形界面主题更改可以保留到当前会话结束。这些选项不会更改 `LANG`、`LC_ALL`、`LANGUAGE` 或 noVNC 控件；无界面模式没有图形界面。登录页跟随所配置的语言；见 [语言设置](../README-ZH-CN.md#语言)。

### Tor 与 CashFusion

Tor 可以减少向钱包服务器暴露连接 IP 地址的情况。它不会隐藏钱包文件，也不能保护已被入侵的计算机。`USE_TOR=true` 将已配置的 Electron Cash SPV 流量（钱包服务器连接）通过 `socks5:tor-proxy:9050` 传输。CashFusion 使用内部 Tor 端点。这 **不会** 将浏览器、主机或全部插件的流量导向 Tor。`USE_TOR=false` 禁用 SPV 代理。本地 SOCKS 端点健康不保证外部服务器可连接。

CashFusion 通过将符合条件的币与其他参与者组合，使交易关联更难分析。它已安装，`CASHFUSION_ENABLED=true` 时可用，而 `CASHFUSION_AUTO_FUSE=false` 默认关闭自动参与。先从图形界面的手动控制开始；加密钱包仍需正常解锁。设置 `CASHFUSION_ENABLED=false` 可禁用插件。不保证有服务器、符合条件的币、已完成的轮次或匿名性。测试网络可能没有融合服务；下文的 `chipnet` 试用不得启动任何轮次。

初始钱包偏好仅补充缺失值：与语言选择类似、与主题选择不同，你在图形界面的更改会在重启后保留。初始配置深度为 3，按数量选择并以 10 枚币为目标；这些设置不保证完成轮次或最终币数量。自动参与仍然关闭。修改选择器、排队轮次或独立的手续费/输入限制时，请参阅 [CashFusion 参考](#cashfusion-控制项)。无效设置会在更改配置前中止启动。

### 选择正确网络

真实 BCH 请保留 `NETWORK=mainnet`。其他网络在卷内保存独立的钱包和配置数据，因此切换网络可能显示不同钱包或空钱包。在 `.env` 中设置 `NETWORK`，然后使用相同模式文件重新创建容器。备份和还原时使用匹配的网络。[网络参考](#网络与生命周期) 列出支持的网络和限制；无资金练习请使用 [隔离的 `chipnet` 试用](#无资金试用)。

### 插件

内置 **Flipstarter Helper** 以 Qt 桌面插件形式提供；它不是无界面 Flipstarter 接口。插件在构建和启动时验证，使用期间不会下载。修改内置插件需要审查源代码并重新构建；见 [插件来源](#插件来源)。

## 备份、还原与恢复

使用助记词或原始密钥恢复钱包密钥；使用加密归档恢复所选网络保存的钱包文件和元数据。两者不能互相替代。归档应保存在独立的安全存储中，远离 Docker 主机；归档密码应分开保存。**依赖备份之前，先在隔离部署中测试恢复。**

归档涵盖所选网络的钱包状态，而非整个安装。请在其他安全位置保管 `.env` 和部署设置；归档配置会移除 RPC 凭据，也不包含网页认证存储。

Linux 包装脚本是 `scripts/backup.sh`；Windows 使用 `scripts/backup.ps1`。POSIX 包装脚本已在 Linux 验证。它使用 GNU `stat -c` 检查权限，因此 macOS 主机恢复不是已验证的包装脚本方式；支持 macOS 桌面不意味着支持备份/还原包装脚本。

两个包装脚本都需要 Docker/Compose、已构建的钱包镜像，以及现有的所选钱包卷。匹配部署的 `COMPOSE_FILE`、`COMPOSE_PROJECT_NAME`、`ECD_WALLET_VOLUME` 和 `NETWORK`，包括所有附加模式文件。辅助镜像依次由主机的 `IMAGE`、`ELECTRON_CASH_IMAGE`、`electron-cash:<EC_VERSION>` 选择；不会自动选择 `ECD_HW_IMAGE`。备份 Ledger 时，除了保留 GUI/硬件文件，还要将主机 `IMAGE` 设置为已构建的硬件镜像。`BACKUP_DIR` 和 `IMAGE` 是包装脚本环境变量：应在终端设置，而非仅写入 `.env`。不要让另一个部署写入同一钱包卷。

### 创建备份

1. 完成当前钱包操作。在仓库根目录选择新的归档名称（字母、数字、`.`、`_`、`-`；不含路径或 `..`）：

   ```bash
   ./scripts/backup.sh backup wallet-copy
   ```

   Windows PowerShell 替代方式：

   ```powershell
   .\scripts\backup.ps1 backup wallet-copy
   ```

2. 根据提示输入并确认强归档密码。不要通过参数或环境变量传递它。如果 Electron Cash 正在运行，脚本会暂时停止它，以创建一致的副本；成功后将服务恢复到先前状态。如果原本已停止，则保持停止。检查任何重启失败报告：归档完成不代表服务已重新启动。
3. 检查成功消息并保留 **`backups/wallet-copy.ecd.gpg`**。`BACKUP_DIR` 可更改目标位置；使用主机目录的绝对路径。不会覆盖已有归档。将加密文件复制到主机之外；它使用 AES-256 GPG 加密，包含所选网络、清单及文件哈希。

例如，对于 Linux 无界面部署，选择相同模式文件：

```bash
COMPOSE_FILE=docker-compose.yml:docker-compose.headless.yml ./scripts/backup.sh backup wallet-copy
```

Windows 上，使用 Windows 的 `;` 文件列表分隔符在环境中设置 `COMPOSE_FILE`，并将 `COMPOSE_PROJECT_NAME` 设为匹配部署的值，再使用 PowerShell 包装脚本。其他模式也应保留完整文件列表。

例如，在 Windows PowerShell 中，名为 `my-wallet` 的无界面项目：

```powershell
$env:COMPOSE_FILE = 'docker-compose.yml;docker-compose.headless.yml'
$env:COMPOSE_PROJECT_NAME = 'my-wallet'
.\scripts\backup.ps1 backup wallet-copy
```

使用实际项目名称，而非示例名称；还原时保留这些选择。它们会持续存在于该终端；操作另一个安装前，请打开新终端或清除它们。

### 还原归档

**还原会替换所选网络当前的钱包状态。** 不是每次备份后都要执行还原。先在隔离的一次性部署中演练，使用干净、已初始化且没有真实钱包的卷；确保其卷、项目、镜像和端口不与实际使用环境重叠。使用与归档相同的网络，并使用 **与归档记录相同 Electron Cash 版本** 的镜像。脚本会验证归档格式、网络和哈希；它不是任意钱包格式转换工具。

1. 替换现有数据前，保留当前备份。将归档放入 `backups/`（或所选 `BACKUP_DIR`），确认部署、卷、网络及模式设置。其他网络数据会保留。
2. 仅运行适合主机的还原命令：

   ```bash
   ./scripts/backup.sh restore wallet-copy
   ```

   Windows PowerShell 替代方式：

   ```powershell
   .\scripts\backup.ps1 restore wallet-copy
   ```

3. 阅读覆盖警告，仅在目标正确时确认，并输入归档密码。取消、密码错误、归档无效或网络不匹配，都必须不改动现有钱包数据。脚本先验证再替换，并保存当前卷用于回滚。
4. 检查结果。如果 Electron Cash 原本在运行，包装脚本会重启并检查启动/健康状态。**如果原本已停止，则保持停止**；这种情况不会强制启动/健康测试。准备好后，使用相同项目和模式文件，通过 `docker compose up -d` 自行启动目标模式，并在 Electron Cash 中检查恢复的钱包和元数据。解密归档后，仍可能需要钱包加密密码。

> [!WARNING]
> 如果替换或后续启动失败，包装脚本会尝试恢复已保存的状态。如果无法完成回滚，会保留恢复卷及待处理记录并报告失败。请保留两者及脱敏日志；不要删除卷、丢弃待处理记录或盲目重复替换。下次调用时，包装脚本会检查中断的还原，并在继续前尝试恢复。成功创建归档本身不能证明你能恢复它。

## 其他访问模式

需要远程访问、原生窗口、硬件或自动化时，使用这些方式。先完成 `.env` 设置并构建所需镜像。切换模式前，使用当前模式正常的 `down`（不带 `--volumes`）删除其容器，再启动新模式。启动、停止、备份和升级均保留完整 Compose 文件列表。切勿让两个钱包进程同时使用同一卷，也不要在原生/无界面部署中启用网页服务配置档。

### 本地与受保护的远程访问

默认值为 `CADDY_EDGE_BIND=127.0.0.1`、HTTP 端口 80、HTTPS 端口 443 和 `CADDY_SITE_ADDRESS=localhost`。本地 HTTP 不重定向；本地 HTTPS 使用 Caddy 内部证书颁发机构，需要相应的浏览器/操作系统信任。主机端口冲突时使用 `CADDY_HTTP_HOST_PORT` / `CADDY_HTTPS_HOST_PORT`。不支持直接映射 `NOVNC_BIND`/`NOVNC_HOST_PORT`。

> [!WARNING]
> 远程访问要求你管理域名、防火墙和证书。

1. 使用强且独一无二的 `BASIC_AUTH_PASSWORD`；保留会话保护和 fail2ban。
2. 设置 `CADDY_SITE_ADDRESS=wallet.example.com`（仅域名）、`CADDY_TLS_MODE=auto`、`CADDY_EDGE_BIND=0.0.0.0`，主机端口为 80/443。
3. 自行配置域名 DNS A/AAAA 记录及入站 TCP 80/443。公共证书签发取决于 DNS、可达性及证书颁发机构。配置更改后重新创建项目。
4. 从独立客户端验证 HTTPS 有效、HTTP 重定向到 HTTPS、拒绝未认证的资源/WebSocket 连接，以及 fail2ban 临时封禁且不封禁另一客户端。
5. 切勿发布内部 VNC 5900/noVNC 6080 或未经认证的 RPC。RPC 仅绑定回环地址。不要禁用证书验证，也不要随意修改可信代理范围；任意转发请求头不能确立客户端身份。

Caddy 在转发受保护的桌面流量前检查网页会话。历史上的 Basic Auth 术语不意味着需要用户名或浏览器原生 Basic Auth 对话框。Fail2ban 默认在 600 秒内失败五次后封禁 3600 秒；忽略回环地址。被动 GUI 状态检查的 401 不属于密码猜测。经支持的代理访问时，封禁可能是在 Caddy 中逻辑阻断，而非对最终客户端 IP 执行数据包级 DROP。

### 原生图形界面与 Ledger

**Linux 原生窗口。** 使用本地已认证的 X11/XWayland 桌面。`DISPLAY` 标识显示服务；Xauthority 是允许访问的私密 cookie。将主机 cookie 保留在正常位置（若设置了 `XAUTHORITY`，则使用该位置）。辅助程序将其复制到专用只读运行时卷。不要使用 `xhost +` 或更改主机 cookie 所有者。构建基础镜像后：

```bash
test -n "$DISPLAY" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

应出现原生 Electron Cash 窗口，没有 noVNC/网页服务。返回浏览器模式前，用相同文件停止：

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
```

**macOS 原生窗口。** 安装/启动 Docker Desktop 和 XQuartz。启动器生成的 `!override` 文件要求 Compose **2.24.4+**。还需要主机 Python 3，shell PATH 中可用的 XQuartz `xauth`（通常位于 `/opt/X11/bin`），以及标准 macOS 工具。使用当前模式正常的 `down` 删除其容器/网络，不删除卷：如果项目已拥有这些资源，启动器会拒绝运行。在 **Intel** 上，构建基础钱包镜像后运行：

```bash
bash scripts/mac-gui.sh
```

在 **Apple Silicon** 上，明确选择支持的镜像平台：钱包通过模拟运行 `linux/amd64`，Tor 使用 `linux/arm64`。启动器接受已验证的 `ECD_PLATFORM_OVERRIDE` 文件，不会自动选择这些平台。以下 POSIX 示例创建临时文件，构建匹配的钱包镜像，运行启动器，并在退出时删除临时文件：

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

启动器管理临时显示 cookie/监听设置，并在退出时恢复原先设置。完成或取消向导，并关闭最后一个钱包窗口，即可结束前台启动器；它会删除自己的容器，但保留钱包卷。这是本地桌面访问，不是公开 X11。Tor 原生 arm64 镜像避免其 amd64 模拟下的 seccomp 限制；不要通过禁用沙箱来规避限制。已观察配置、原生架构范围和维护者 SSH 显示说明见 [平台验证](platform-validation.md)。

**Ledger。** 仅使用原生 Linux Docker Engine、GUI 文件和 `docker-compose.hw.yml`。将 `HW_USB_GID` 设为主机 Ledger USB 节点所属组，并配置所需主机设备权限；见 [平台验证](platform-validation.md#ledger--native-linux)。

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml build --pull --no-cache electron-cash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml up -d
```

解锁设备，并 **在设备上** 打开 BCH 应用。切勿在浏览器、终端或日志中输入其 PIN 或助记词。只有硬件钱包镜像获得 USB 访问权限；无需特权容器。后端会筛选 Ledger 标识符，但附加文件暴露的是主机 Linux USB 总线，而非仅一台设备。不要让无关的敏感 USB 设备接入该路径。不保证所有型号兼容，不支持其他硬件钱包后端或 Docker Desktop Ledger，也不构成交易签名认证。

### 无界面与 RPC

无界面方式不启动桌面，只运行守护进程，适合熟悉钱包命令行的操作人员。构建后启动并等待健康/就绪状态：

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
docker compose -f docker-compose.yml -f docker-compose.headless.yml exec --user 10001:10001 electron-cash /opt/electroncash-venv/bin/electron-cash daemon status
```

使用 `mainnet` 以外的网络时，在 `daemon status` 前添加其命令行选项，例如 `--chipnet`。不会启动 Xvfb/Openbox/RFB/websockify。即使网页服务不启动，基础配置仍要求 `BASIC_AUTH_PASSWORD` 用于 Compose 插值。真实加密钱包需由操作人员加载/解锁；`WALLET_AUTO_CREATE` 仅用于 `chipnet` 一次性钱包测试，不是生产设置方法。命令行操作前先等待就绪：过早运行命令可能在初始化期间写入上游配置。启动和健康检查本身使用只读的本地守护进程 ping。

JSON-RPC 让自动化程序控制钱包。默认禁用（`JSONRPC_ENABLED=false`），需要在 `.env` 中设置 **独立**、非空的 `JSONRPC_USER` 和 `JSONRPC_PASSWORD`。只有明确使用 RPC 文件才会启用并发布它：

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml -f docker-compose.rpc.yml up -d
```

主机绑定为 `127.0.0.1:50001`；`JSONRPC_HOST_PORT` 更改主机端口，`JSONRPC_PORT` 更改内部端口。内部守护进程也要求密码认证。不要在 URL、shell 历史或共享日志中暴露凭据。原生 GUI 和 RPC 文件不能组合使用。切勿公开签名/自动化权限；完成后，用相同完整文件列表停止。

## 故障排除与升级

构建使用 Ubuntu 24.04 和签名的 Ubuntu 软件仓库。全新构建会拉取当前 24.04 基础镜像。操作系统包修订版可能随安全更新而变化，因此不同构建不一定逐字节相同。关键应用源码及直接 Python 依赖仍被固定和验证；使用前审查每次构建的软件包清单及安全发现。

更新监控及其限制见 [安全政策](../SECURITY.md)；修改固定源码或镜像摘要前，警报需要人工审查。

如果 GitLab 匿名 API 速率限制阻止安全审查，已通过 `glab` 登录 GitLab 的操作人员，可选择在命令环境中使用其现有令牌运行完整检查。先禁用 shell 跟踪，不要将令牌放入 `.env`、日志或报告：

```bash
GITLAB_TOKEN="$(glab config get token --host gitlab.com)" ./scripts/ci.sh gate
```

认证是可选的，不能替代必需的源码和人工安全审查。

### 升级且保留钱包数据

1. 升级前创建加密备份并验证恢复。
2. 获取目标已审查版本。将新的 `.env.example` 与 `.env` 比较，不覆盖秘密；检查版本/哈希条目及镜像选择。在本地检查解析后的 Compose，共享前遮蔽秘密。
3. 完成待处理钱包操作，使用完整模式文件列表执行 `docker compose stop`，停止当前部署。保留 `.env`、钱包数据及持久卷。使用完全 **相同的 Compose 项目和模式文件** 重新构建并创建容器。默认模式：

   ```bash
   docker compose --env-file .env config --images
   docker compose build --pull --no-cache
   docker compose up -d
   ```

4. 打开钱包，检查网络和数据，必要时重新登录。

从 v1.0 更新到 v1.0.1 时，保留 `.env`、Compose 项目及持久卷。将 `EC_VERSION`、`EC_COMMIT`、`EC_ARCHIVE_SHA256`，`NOVNC_VERSION`、`NOVNC_COMMIT`、`NOVNC_ARCHIVE_SHA256`，以及每组 `CADDY_VERSION`/`CADDY_ARCHIVE_SHA256` 和 `TOR_VERSION`/`TOR_SOURCE_SHA256` 与已审查的 `.env.example` 比较；重新构建前，一并更新匹配的固定值。另存加密备份，以及先前已审查的源码和设置，以便恢复或回滚到早期版本。不要删除卷。更新或回滚后，验证启动、网络和钱包数据。

受支持的 v0.4 → v1.0 升级方式 **无需钱包文件转换**。保留现有插件/Fusion 偏好及所有权标记；不存在中间发布版本。环境设置更改在重新创建时生效。从仅内存网页认证升级，需要加载新客户端并重新登录一次：已丢失的仅内存会话无法恢复。切勿使用 `down --volumes` 升级。

### 按症状诊断

先运行 `docker compose ps` 和 `docker compose logs`，包含与部署相同的模式文件。仅分享脱敏日志，切勿分享 `.env`、助记词、钱包文件、认证数据库或凭据。

| 症状 | 首先检查及非破坏性后续操作 |
|---|---|
| 登录被拒绝或访问被拒绝 | 检查主机名、cookie/会话过期及 `.env` 密码转义（`$$`）。修改设置后，用 `up -d` 重新创建容器并重新登录。403 可能是来源策略错误，不一定是密码错误。 |
| 页面无法连接 | 检查服务是否就绪及所选 HTTP 端口。端口冲突时修改边缘主机端口；不要直接发布 noVNC。 |
| 显示会话已结束或桌面空白 | 如果最后一个窗口/向导已结束，使用 `up -d` 并保持标签页打开。否则检查钱包日志中的崩溃或启动错误；不要删除数据。 |
| Tor 健康但钱包离线 | 检查 Tor 日志和外部网络/服务器可达性。本地 SOCKS 就绪不证明互联网连通。诊断时切勿分享助记词。 |
| 钱包为空或网络错误 | 验证 `NETWORK` 和继承的 shell 变量；选择目标网络并重新创建容器，再考虑还原。其他网络具有独立状态。 |
| 备份或还原失败 | 检查所选卷/网络/模式、归档路径及密码提示。保留任何待处理恢复记录/快照；按报告的回滚结果处理，而非删除卷。 |
| 原生窗口未打开 | Linux 上检查 `DISPLAY`、Xauthority 和本地 X11/XWayland。macOS 上检查 Docker Desktop、XQuartz 及启动器输出；遵循 [平台验证指南](platform-validation.md)，不要使用 `xhost +` 或禁用 seccomp。 |
| 键盘布局或快捷键失效 | 让字段获得焦点，使用 noVNC 额外按键/虚拟输入，或选择原生模式；见 [浏览器键盘](#浏览器键盘)。 |
| 语言/主题/Fusion/网络设置无效 | 修正 `.env` 并重新创建容器。启动会拒绝无效值，而非悄悄选择另一设置。 |

### 仅重置网页认证

只有确认网页会话存储存在问题后，才使用此高级恢复步骤。如果存储损坏、不可读、不可写或不受支持，认证会拒绝访问，而非替换存储或回退至内存。钱包数据是分开的。见 [网页访问与恢复控制](../SECURITY.md#web-access-and-recovery-controls)。

在主机具有 Python 3 的 POSIX shell 中，解析并检查此部署 **准确的** 认证卷，停止/删除其容器而不删除卷：

```bash
AUTH_VOLUME="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["volumes"]["auth-session-data"]["name"])')"
docker compose down
docker volume inspect "$AUTH_VOLUME"
```

确认所检查名称仅属于此部署的认证存储。之后才删除该确切卷，并重新创建容器：

```bash
docker volume rm "$AUTH_VOLUME"
docker compose up -d
```

用户必须重新登录。不要删除钱包/Tor 卷，也不要使用 `down --volumes`。不要将认证数据库放入日志或共享包。

## 无资金试用

用单独的一次性源码副本，以及全新、未注资的 `chipnet` 钱包体验浏览器桌面。切勿导入真实钱包、助记词或私钥；不要发送资金或发布收款地址。

1. 满足 [前提条件](#选择部署方式)。**构建或启动前**，仅在一次性副本没有 `.env` 时创建它，设置独一无二的 `BASIC_AUTH_PASSWORD`（字面 `$` 写成 `$$`）、`NETWORK=chipnet`、`ECD_WALLET_VOLUME=ecd-v1-demo-wallet` 和 `ECD_TOR_VOLUME=ecd-v1-demo-tor`。保留 `MODE=novnc`、`USE_TOR=true`、`CASHFUSION_AUTO_FUSE=false`、`WALLET_AUTO_CREATE=false` 和 `JSONRPC_ENABLED=false`。仅使用基础 Compose 文件，不使用原生/RPC 文件。
2. 保留 `CADDY_EDGE_BIND=127.0.0.1` 和 `CADDY_SITE_ADDRESS=localhost`。选择未使用主机端口，例如 `CADDY_HTTP_HOST_PORT=18080` 和 `CADDY_HTTPS_HOST_PORT=18443`。通过 `ELECTRON_CASH_IMAGE`、`TOR_IMAGE`、`AUTH_SESSION_IMAGE`、`CADDY_IMAGE` 和 `FAIL2BAN_IMAGE`，为全部五个镜像输出指定未使用、仅供演示的本地标签。
3. 确认项目 `ecd-v1-demo`、两个明确指定的卷名、全部项目名前缀卷、镜像标签及端口均未被使用；若已占用，选择其他名称/端口。使用未继承 Compose/运行时设置的 shell：shell 变量会覆盖 `.env`。在本地检查解析后的模型（其中包含密码；不要分享）。确认仅使用 `chipnet`、回环端口及一次性资源：

```bash
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo config
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo build --pull --no-cache
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo up -d
```

打开 `http://127.0.0.1:18080/`（按所选端口调整），登录并以交互方式创建新的 `chipnet` 钱包。试用键盘、语言/主题，以及关闭/重新打开应用。重启或重新创建时，重复相同的限定范围 `up -d` 命令。保护助记词和密码。外部测试服务可能不可用；查看 CashFusion 设置不证明 `chipnet` 上发生过融合，而且 **此次试用不得启动轮次**。

使用 `docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo down` 停止。只有确认 **每个解析后的卷都专属于此次一次性试用**，才可在该命令上添加 `--volumes` 重复执行，删除其数据。保持相同 `.env`、Compose 文件和项目。切勿对真实钱包资源执行此清理，也不要使用全局 Docker prune。

## 技术选项与限制

需要精确配置或会话行为时，请使用本节。日常使用仅需 [快速开始](#安装与首次启动) 中的设置。

### 浏览器键盘

noVNC 转发普通文本和编辑键，但浏览器或操作系统可能拦截切换应用或聚焦地址栏等快捷键。使用额外按键按钮发送 Ctrl/Alt 和 Ctrl-Alt-Delete。切换窗口后检查焦点，丢失焦点后释放卡住的修饰键。

键盘按钮通过隐藏文本字段请求设备/浏览器屏幕键盘。它不是可点击的键盘网格；桌面浏览器可能不显示屏幕键盘。文本发送到远程字段；特殊按键使用工具栏。布局、死键及输入法（IME）各不相同。如果布局效果不佳，尝试虚拟文本输入或受支持的原生窗口。切勿将助记词粘贴到浏览器剪贴板。虚拟键盘不能防止截屏或所有键盘记录程序。支持范围涵盖经过测试的浏览器/设备组合，而非普遍的 IME 兼容性；这些控制不适用于原生或无界面模式。

### 网络与生命周期

`NETWORK=mainnet` 是真实 BCH 的默认值。Electron Cash 4.4.7 支持且仅支持 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`；空值/未知值会中止启动。在 `.env` 中设置 `NETWORK` 并重新创建容器。仅在 Bash 中临时选择：

```bash
NETWORK=chipnet docker compose up -d
```

后续操作重复该选择，或将其保存至 `.env`，避免意外返回 `mainnet`。`mainnet` 使用卷根目录；其他网络为钱包、配置及外部插件状态使用独立子目录。附加 Compose 文件选择功能，而非网络。移除过时的 `CHIPNET=true` 和 `TESTNET4=true`；不要通过 `ELECTRONCASH_ARGS` 覆盖网络、钱包路径或图形界面语言（新配置使用 `EC_LANGUAGE`，现有配置使用 Electron Cash 设置）。测试服务器可能不可用。`regtest` 需要可连接的兼容 Electrum 服务器；此部署不包含 BCH 全节点。

### 网页会话参考

- `BASIC_AUTH_PASSWORD` 必须非空，最多 256 个字符，不含换行、回车或 NUL，且不能以占位符 `CHANGE_ME` 开头。这是接受值的限制，不是密码强度检查。
- 临时 cookie 既无 `Max-Age` 也无 `Expires`；服务器会话在闲置 30 分钟后过期，绝对期限为登录后 24 小时。桌面交互会刷新闲置期限；被动探测不会。记住会话的 cookie 带有 `Max-Age`，服务器固定期限为 30 天。
- 应用不会将登录密码保存在 `localStorage`、`sessionStorage` 或 URL 中。认证使用 `HttpOnly`、`SameSite=Strict` HTTP cookie，HTTPS 下带有 `Secure`。允许浏览器密码管理器自动填充；这不承诺浏览器不保存凭据或痕迹。
- 只有浏览器 cookie、专用认证卷及原始期限仍存在时，有效会话才能在重启、重新创建及 down/up 后保留。使用同一密码重新创建会保留会话。更改密码并重新创建会撤销会话；改回旧密码也不能恢复旧会话。
- 访问 `/` 会撤销临时会话；有效的记住会话会重定向到桌面。同源 POST 到 `/auth/logout` 可撤销任一种会话。其他标签页的状态/恢复检查不会使你退出登录。网络错误、5xx 和 403 不证明过期；明确的 401 才会返回登录页。
- 钱包删除、备份和还原不会复制或重置网页会话。服务器存储保存每个不透明会话令牌的哈希，而非可重复使用的令牌；详细 SQLite、凭据生成及被入侵后的限制见 [网页访问与恢复控制](../SECURITY.md#web-access-and-recovery-controls)。

### 插件来源

`plugins.json` 记录内置插件来源、版本、源码/ZIP SHA-256 哈希和启用状态。构建拒绝哈希不匹配，启动会重新检查内置文件。没有开放插件注册表或运行时插件下载。更改插件时，审查源码，明确更新版本/哈希条目并重新构建。哈希匹配确认声明文件的身份，但不证明任意插件代码安全。

### CashFusion 控制项

以下初始默认值仅适用于缺失的钱包偏好：

| 变量 | 默认值 / 含义 |
|---|---|
| `CASHFUSION_FUSION_MODE` | `custom` |
| `CASHFUSION_FUSE_DEPTH` | `3` 轮；`0` 在 Electron Cash 中表示无限 |
| `CASHFUSION_SELF_FUSE_PLAYERS` | `1`，不自我融合 |
| `CASHFUSION_SELECTOR_MODE` | `count`；其他选项为 `size`、`fraction` |
| `CASHFUSION_SELECTOR_COUNT` | 目标 `10` 枚币 |
| `CASHFUSION_SELECTOR_SIZE_BCH` | 按大小选择时为 `0.0001` BCH |
| `CASHFUSION_SELECTOR_FRACTION` | `1.0`，范围 0.0–1.0，用于按比例选择 |
| `CASHFUSION_QUEUED_AUTOFUSE` | `4` |
| `CASHFUSION_AUTOFUSE_CONFIRMED_ONLY` | `true` |

初始配置使用 `custom` 模式，每轮钱包只有一个参与者（不自我融合），且只有钱包全部币都已确认后才自动参与。`CASHFUSION_AUTO_FUSE=false` 时，队列和选择设置不会启用自动融合。支持的模式为 `normal`、`consolidate`、`fan-out` 和 `custom`；深度为 0–10，参与者 1–2，数量 10–9999，队列 1–10。按大小选择至少为 0.0001 BCH，最多八位小数；比例须为 0.0–1.0。无论图形界面语言为何，`.env` 中都使用小数点。

以下独立部署控制同时适用于手动和自动融合：

- `CASHFUSION_FEE_BUDGET=0` 不增加手续费上限。正整数限制来源钱包每轮可归属的矿工手续费贡献，以聪计，在签名前对最终交易检查。它不是累计支出预算。
- `CASHFUSION_MIN_UTXO=1000` 排除低于 1,000 聪的输入；在正常资格限制下，等于阈值也允许。零不增加阈值。如果某个输入过小，会排除它所属的整个原生地址分组，从而保留关联性及原生冻结币/代币/确认排除规则。
- 当无法安全限定某钱包的贡献时，正上限会拒绝原始/混合来源或同一钱包的多个参与者。限制绑定到每个融合对象；重试会重新检查最终交易，不使用共享支出数据库。已保存的钱包偏好无法禁用这些限制。
- 两个值都必须是 0 到 2,100,000,000,000,000 的整数。空值、负数、小数、格式错误或过大值都会阻止启动。编辑 `.env` 后重新创建容器。这些部署控制通过哈希绑定到 Electron Cash 4.4.7，不是上游偏好。不支持 `CASHFUSION_TARGET`；请使用原生数量/大小/比例选择器。

### 镜像、存储与安全限制

[`.env.example`](../.env.example) 是配置参考。它通过源码身份/哈希固定 Electron Cash、noVNC、Tor 和 Caddy。`ELECTRON_CASH_IMAGE`、`TOR_IMAGE`、`AUTH_SESSION_IMAGE`、`CADDY_IMAGE` 和 `FAIL2BAN_IMAGE` 可选地命名本地构建输出；网关默认使用本地 v1.0 标签。请重新构建，而非替换为未经验证的远程镜像。

钱包进程使用 UID/GID 10001:10001 运行。启动会拒绝不安全的所有权或符号链接，而非默默修复未知内容；可写持久钱包状态保留在 `/home/electroncash/.electron-cash`。网页会话使用项目独立拥有的 `auth-session-data` 卷，仅挂载到 auth-session 的 `/auth-data/`（数据库为 `/auth-data/sessions.sqlite`）。GUI 生命周期通知无需 Docker 套接字、主机 PID 访问或额外权限能力。被动恢复观察器使用 3 秒请求超时、5 秒结束状态检查间隔，故障退避最多 30 秒；网页服务停止前最多有六秒时间通知已加载页面。

只读根文件系统、受限临时存储/资源、限定权限能力、非 root 钱包进程、网页会话/TLS/fail2ban 及加密备份是多层保护，**不是审计或绝对安全保证**。被入侵的主机或 Docker 管理员可读取钱包数据。未修补的 `ecdsa` 公告 **CVE-2024-23342** 仍然存在；私钥操作要求经过验证的原生 BCH secp256k1 后端，并不声称上游已修复。

详细限制和已观察平台范围见 [安全政策](../SECURITY.md) 及 [平台验证](platform-validation.md)。维护者验证命令和证据见 [README 验证章节](../README-ZH-CN.md#验证)；模拟检查不认证所有 macOS 系统、硬件型号、架构或公开部署。
