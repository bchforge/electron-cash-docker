<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <strong>简体中文</strong> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker 将 Bitcoin Cash SPV 钱包 [Electron Cash](https://github.com/Electron-Cash/Electron-Cash) 打包为 Docker 部署。你可以通过默认的 noVNC 浏览器界面、Linux/X11 或 macOS/XQuartz 原生桌面窗口使用它，也可以使用无界面模式，并按需启用 JSON-RPC。钱包数据保存在 Docker 管理的卷中，钱包流量通过 Tor 传输，CashFusion 可供手动使用。

## 功能

- Electron Cash 4.4.7，持久保存钱包和配置数据。
- 通过 noVNC 使用浏览器图形界面，也支持 Linux X11 和 macOS XQuartz 桌面模式。
- 支持 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`。
- Tor 辅助容器处理明确配置为使用它的 Electron Cash 和 CashFusion 流量。
- 默认启用 CashFusion；默认禁用自动融合。
- 无界面模式，以及可选的密码保护 JSON-RPC。
- 受管理的加密钱包备份和还原。
- 非 root 钱包容器，内置经过验证的 Flipstarter Helper 插件。
- Electron Cash 官方图形界面的全部语言，以及本地化 ECD 网页登录。
- 通过 `DARK_MODE=false|true` 选择 Electron Cash 原生启动主题。
- 容器根文件系统只读，权限能力受限，启用 no-new-privileges，限制资源和日志，原始 RFB 仅绑定回环地址。

## 演示

本演示使用空的一次性钱包，展示浏览器登录、网络连接以及 Tor 和 CashFusion 设置。不使用真实资金，也不进行交易。

![Electron Cash Docker 演示](docs/assets/electron-cash-docker-demo.gif)

使用一次性的 `chipnet` 钱包体验浏览器界面，无需真实资金。[用户指南](docs/USER-GUIDE-ZH-CN.md#无资金试用) 介绍如何创建隔离的本地环境，并仅删除一次性资源。

## 快速开始

> [!NOTE]
> 使用一次性的 `chipnet` 钱包探索界面，无需真实资金。

### 环境要求

- Docker Engine 20.10 或更新版本。
- 构建配置要求 Docker Compose 2.27 或更新版本。Compose 2.27.0 的验证涵盖 Caddy 构建和使用预构建镜像启动。Compose 5.3.1 也成功解析了配置。
- 内存和磁盘需求取决于平台及工作负载；全新构建需要运行镜像之外的额外资源。

### 准备

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> 升级时保留现有 `.env`，并与 `.env.example` 比较。
> 创建容器前，将 `BASIC_AUTH_PASSWORD` 设为真实密码。
> 密码中的每个字面字符 `$` 都要写成 `$$`。

### 构建

```bash
docker compose build --pull --no-cache
```

### 启动

```bash
docker compose up -d
```

打开 <http://127.0.0.1/> 并输入密码。首次启动会打开 Electron Cash 钱包设置向导。Docker Compose 创建 `bchforge-electron-cash-data` 卷，挂载到 `/home/electroncash/.electron-cash`。重启及普通的 `docker compose down` 操作都会保留此卷。钱包容器使用 UID/GID `10001:10001` 运行。

### 停止

```bash
docker compose down
```

## 访问模式与平台

| 模式 | 访问方式与限制 |
|---|---|
| 浏览器 | noVNC 支持 Windows 上的 Docker。不支持原生 Windows 桌面模式。 |
| Linux 桌面 | 使用已认证显示服务的 X11 或 XWayland |
| macOS 桌面 | XQuartz 和 Docker Desktop；请参阅平台说明 |
| 无界面 | 守护进程；JSON-RPC 独立且需主动启用 |
| Ledger | 原生 Linux Docker Engine、X11 和受支持的 Ledger 设备；不支持 macOS、Windows Docker Desktop 或其他硬件钱包 |

设置方法及平台限制见 [用户指南](docs/USER-GUIDE-ZH-CN.md)。

- **无界面：** 启动不带图形界面的守护进程：

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC：** 可选，默认禁用，启用后受密码保护。在 `.env` 中设置非空 JSON-RPC 凭据，并使用无界面和 RPC 叠加文件；主机端口绑定到 `127.0.0.1`：

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  在无界面模式下，基础 Compose 配置的变量插值仍要求 `BASIC_AUTH_PASSWORD`。JSON-RPC 使用单独的凭据。

- **Ledger：** 仅支持文档说明的原生 Linux Docker Engine 硬件方式，要求 X11 和受支持的 Ledger 设备。不支持 macOS 或 Windows Docker Desktop，也不支持其他硬件钱包。常规 Compose 命令、USB 用户组设置及经过测试的硬件范围见 [平台验证](docs/platform-validation.md)。

### Linux X11 桌面

在具有已认证 X11/XWayland 显示服务的本地 Linux 图形会话中运行。将主机 Xauthority 文件保留在正常位置；Compose 会验证当前 cookie，并将其复制到钱包容器专用的只读运行时卷。无需手动转换 cookie、更改所有者或运行 `xhost` 命令。

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

主机 cookie 和 X11 套接字以只读方式挂载；绝不会改写主机 cookie 或更改其所有者。切回浏览器模式前，先停止图形界面部署：

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

对于通过 SSH 转发的显示服务，使用 [平台验证](docs/platform-validation.md) 中记录的维护者平台运行工具；不会将转发的 `localhost` 显示服务直接挂载到容器内。

### macOS XQuartz 桌面

有关 Docker Desktop、XQuartz、启动器前提及 Apple Silicon 的平台选择，请参阅 [macOS 设置说明](docs/USER-GUIDE-ZH-CN.md#原生图形界面与-ledger)。在 Intel Mac 上，构建钱包镜像后运行桌面启动器。它会管理 Docker Desktop 所需的临时 XQuartz 访问权限，并在退出时恢复原先设置：

```bash
bash scripts/mac-gui.sh
```

## 网络

支持 `mainnet`、`testnet`、`testnet4`、`scalenet`、`chipnet` 和 `regtest`。默认是 `mainnet`。通过 `NETWORK` 选择区块链，例如：

```bash
NETWORK=chipnet docker compose up -d
```

持久卷内的钱包和配置状态按网络隔离。各网络的备份应分开保存，并在还原时选择同一网络。Compose 叠加文件选择的是执行模式，而非网络；没有网络专用的 Compose 叠加文件。

不保证测试网络服务器和 CashFusion 轮次可用。`regtest` 网络需要可连接的兼容服务器。

## 钱包备份与还原

> [!IMPORTANT]
> 将恢复助记词离线保存，独立于 Docker。创建加密备份，并在依赖备份之前验证恢复能力。

在 Linux 上使用受管理的备份和还原脚本。

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

在 Windows 上使用 PowerShell：

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

备份会提示输入加密口令。还原会验证归档和网络，在替换当前钱包前发出警告，并保留临时 Docker 卷，以便还原失败时回滚。还原备份时必须选择相同的 `NETWORK`；卷中其他网络的数据会保留。POSIX 启动脚本的文档适用于 Linux；Windows 请使用 PowerShell 启动脚本。

## Tor 与 CashFusion

Electron Cash 和 CashFusion 默认使用内部 `tor-proxy:9050` SOCKS 端点。这不是透明网关：它不会将浏览器、主机或其他应用程序的流量导向 Tor。

CashFusion 默认启用，供手动使用；自动融合默认禁用（`CASHFUSION_AUTO_FUSE=false`）。若要完全禁用插件，在 `.env` 中设置 `CASHFUSION_ENABLED=false`。初始设置仅填补钱包中缺少的偏好值；在 Electron Cash 中做出的更改会保留。加密钱包仍需输入正常的钱包密码才能启动 CashFusion。

CashFusion 将你的币与其他参与者的币组合，以改善交易隐私；它不保证匿名。部署选项在 `.env` 中配置，钱包偏好在 Electron Cash 中配置。全部设置及限制见 [CashFusion 控制项](docs/USER-GUIDE-ZH-CN.md#cashfusion-控制项)。

内置的 Flipstarter Helper 是 Qt 插件。插件在镜像构建时验证，运行时不会下载。

## 配置与升级

### 语言

Electron Cash 默认以英语启动（`EC_LANGUAGE=en_US`）。新配置接受 Electron Cash 4.4.7 的全部 38 个官方区域语言代码；`EC_LANGUAGE=` 选择“系统”。现有配置会在重启后保留已保存的设置选项。重新加载页面后，ECD 登录界面会跟随实际生效的语言。README 和用户指南提供八种语言版本。回退行为及浏览器输入见 [语言指南](docs/USER-GUIDE-ZH-CN.md#配置语言与外观)。

### 主题

`DARK_MODE=true` 选择 Electron Cash 原生深色主题。缺省、空值或 `false` 选择原生浅色主题，也会重置已保存的深色偏好。其他值会使启动失败。每次启动时，它在 Qt 启动前应用一次；图形界面中的更改可在该会话内保留。修改 `.env` 后请重新创建容器。主题不会改变密码表单、noVNC 样式或全局区域语言设置。

### 网页会话与远程访问

临时网页会话在闲置 30 分钟后过期，绝对期限为 24 小时。选择 **记住此会话** 后，会话在 30 天后过期。见 [会话参考](docs/USER-GUIDE-ZH-CN.md#网页会话参考)。

> [!WARNING]
> 公开访问会将网关暴露到互联网。请使用强密码、配置 HTTPS，并阅读 [远程访问指南](docs/USER-GUIDE-ZH-CN.md#本地与受保护的远程访问)。

默认网关监听 localhost。公开部署时，将 `CADDY_SITE_ADDRESS` 设为你的域名，设置 `CADDY_EDGE_BIND=0.0.0.0`，配置 DNS，并允许入站 TCP 端口 80 和 443。Caddy 通过 ACME 获取公共 TLS 证书。本地使用时，默认 `localhost` 配置可通过 HTTP 访问；本地 HTTPS 使用 Caddy 内部证书颁发机构。

### 配置

| 变量 | 默认值 | 用途 |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | 空；必填 | 网页网关密码 |
| `NETWORK` | `mainnet` | 选择 BCH 网络 |
| `EC_LANGUAGE` | `en_US` | 新配置的初始语言 |
| `DARK_MODE` | `false` | 选择原生深色主题 |
| `CASHFUSION_ENABLED` | `true` | 启用 CashFusion 插件 |
| `CASHFUSION_AUTO_FUSE` | `false` | 启用自动融合 |
| `CADDY_SITE_ADDRESS` | `localhost` | 网关站点地址 |
| `CADDY_EDGE_BIND` | `127.0.0.1` | 网关主机绑定地址 |

更多设置、默认值和约束见 [配置指南](docs/USER-GUIDE-ZH-CN.md#技术选项与限制)。

### 升级

升级时，将 `.env` 与新的 `.env.example` 比较。Git 不会更新 `.env`，因此请在更新版本和完整性固定值时保留自己的设置。启动前检查解析后的镜像：

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## 安全说明

- 在使用较大金额前，为 Electron Cash 钱包设置密码。将恢复助记词离线保存，切勿放入 `.env`。
- 被入侵的 Docker 主机可以读取 Docker 管理的钱包卷。
- 网关要求 `BASIC_AUTH_PASSWORD`；noVNC 不会直接发布到主机。除非有意配置公开部署，否则请将默认主机绑定地址保留为 localhost。
- Tor 仅适用于配置为使用内部 SOCKS 端点的 Electron Cash 和 CashFusion 流量；它不保护浏览器、主机或钱包卷。
- 持久存储不等于备份。请保留独立的恢复材料和加密备份副本。
- JSON-RPC 默认禁用。启用时使用非空凭据，并保留仅限 localhost 的主机绑定。

## 验证

维护者验证包含静态/Compose 快速检查，以及不依赖特定服务提供商的完整发布检查：

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

完整检查涵盖 Compose 冷启动首次运行、多网络生命周期及备份/还原验证、Xvfb 下已认证的 Linux GUI/Xauthority、macOS 启动器契约，以及模拟 Ledger 后端。这些是自动化检查，不是对实际主机的认证。用户执行的 Compose 方式及需主动选择的实机检查见 [平台验证](docs/platform-validation.md)。发布检查通过仓库脚本在本地运行，无需托管 CI 执行器。

## 已完成的项目里程碑

以下里程碑概括了截至 v1.0 已完成的开发阶段。后续维护更新记录于 [更新日志](CHANGELOG.md)。

- [x] `v0.1`：浏览器访问、持久钱包数据、Tor、需主动启用自动融合的 CashFusion 插件，以及历史上的 `testnet4` 覆盖配置。
- [x] `v0.2`：安全插件分发、Flipstarter Helper、无界面模式，以及默认禁用、可选且需密码认证的 JSON-RPC。
- [x] `v0.3`：HTTPS、表单/会话认证、fail2ban、固定且保留持久状态的 CashFusion 首次使用配置，以及加密备份和经过测试的还原。
- [x] `v0.4`：原生 Linux X11 和 macOS XQuartz 桌面访问、为固定 Electron Cash 版本支持的所有网络隔离状态，以及在原生 Linux Docker Engine 上按需启用 Ledger 支持。操作详情见 [访问模式与平台](#访问模式与平台)。
- [x] `v1.0`：运行时和内部 RFB 加固、官方 EC 图形界面语言、本地化 ECD 登录和英西双语用户指南、原生浅色/深色主题、CashFusion 手续费预算和最小 UTXO 控制、持久网页会话，以及支持浏览器恢复的多钱包图形界面正常关闭。详情和支持范围见 [v1.0 发布说明](CHANGELOG.md#v10) 及 [平台验证](docs/platform-validation.md)。

## 项目链接

- [项目仓库](https://github.com/bchforge/electron-cash-docker)
- [用户指南](docs/USER-GUIDE-ZH-CN.md)
  — 设置、会话、恢复、浏览器键盘及完整 CashFusion 配置。
- [无资金试用](docs/USER-GUIDE-ZH-CN.md#无资金试用)
- [更新日志](CHANGELOG.md)
- [平台验证](docs/platform-validation.md)
- [安全政策](SECURITY.md)
- [Tor 供应链](docs/tor-supply-chain.md)

## 许可证

MIT。请参阅 [许可证](LICENSE)。Tor 依据 Tor Project 的三条款 BSD 许可证分发，并附带相关声明。
