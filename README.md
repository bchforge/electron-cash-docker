<p align="center"><sub><strong>English</strong> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

Electron Cash Docker packages [Electron Cash](https://github.com/Electron-Cash/Electron-Cash),
the Bitcoin Cash SPV wallet, in a Docker deployment. Electron Cash can be used
through the default browser interface via noVNC, in a native desktop window on
Linux/X11 or macOS/XQuartz, or in headless mode with optional JSON-RPC. Wallet
data persists in Docker-managed volumes, wallet traffic uses Tor, and CashFusion
is available for manual use.

## Features

- Electron Cash 4.4.7 with persistent wallet and configuration data.
- Browser GUI through noVNC, plus Linux X11 and macOS XQuartz desktop modes.
- Support for `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet`, and `regtest`.
- Tor sidecar for Electron Cash and CashFusion traffic explicitly configured
  to use it.
- CashFusion enabled by default; automatic fusion is disabled by default.
- Headless mode and optional password-protected JSON-RPC.
- Encrypted, managed wallet backup and restore.
- Non-root wallet container and verified bundled Flipstarter Helper plugin.
- All official Electron Cash GUI languages and localized ECD web login.
- Native Electron Cash startup theme through `DARK_MODE=false|true`.
- Read-only container roots, scoped capabilities, no-new-privileges, bounded
  resources/logs, and loopback-only raw RFB.

## Demo

The demo shows browser login, network connections, and Tor and CashFusion settings with an empty disposable wallet. No real funds or transactions are involved.

![Electron Cash Docker demo](docs/assets/electron-cash-docker-demo.gif)

Try the browser interface without real funds using a disposable `chipnet` wallet.
The [user guide](docs/USER-GUIDE.md#try-it-without-funds) explains how to set up
an isolated local environment and remove only the disposable resources.

## Quick Start

> [!NOTE]
> Use a disposable `chipnet` wallet to explore the interface without real funds.

### Requirements

- Docker Engine 20.10 or newer.
- Docker Compose 2.27 or newer is required by the build configuration. Validation with Compose 2.27.0 covers Caddy builds and startup with prebuilt images. Compose 5.3.1 also resolved the configuration.
- Memory and disk needs vary by platform and workload; fresh builds require additional resources beyond those used to run the images.

### Prepare

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> Keep an existing `.env` when upgrading and compare it with `.env.example`.
> Set `BASIC_AUTH_PASSWORD` to a real password before creating containers.
> Write `$$` for each literal `$` in the password.

### Build

```bash
docker compose build --pull --no-cache
```

### Start

```bash
docker compose up -d
```

Open <http://127.0.0.1/> and enter the password. The first start opens Electron
Cash's wallet setup wizard. Docker Compose creates the
`bchforge-electron-cash-data` volume, mounted at
`/home/electroncash/.electron-cash`. It persists across restarts and normal
`docker compose down` operations. The wallet container runs as UID/GID
`10001:10001`.

### Stop

```bash
docker compose down
```

## Access Modes and Platforms

| Mode | Access and limits |
|---|---|
| Browser | noVNC works with Docker on Windows. Native Windows desktop mode is not supported. |
| Linux desktop | X11 or XWayland with authenticated display |
| macOS desktop | XQuartz and Docker Desktop; see platform instructions |
| Headless | Daemon; JSON-RPC is separate and opt-in |
| Ledger | Native Linux Docker Engine with X11 and supported Ledger device; not supported on macOS, Windows Docker Desktop or other hardware wallets |

See the [user guide](docs/USER-GUIDE.md) for setup and platform limits.

- **Headless:** Start the daemon without a GUI:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC:** Optional, disabled by default, and password-protected when
  enabled. Use the headless and RPC overlays with non-empty JSON-RPC credentials
  in `.env`; the host port is bound to `127.0.0.1`:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  The base Compose configuration still requires `BASIC_AUTH_PASSWORD` during
  interpolation in headless mode. JSON-RPC has separate credentials.

- **Ledger:** Supported only through the documented native Linux Docker Engine
  hardware path, with X11 and a supported Ledger device. It is not supported on
  macOS or Windows Docker Desktop, or for other hardware wallets. See
  [platform validation](docs/platform-validation.md) for the normal Compose
  command, USB group setup, and tested hardware boundaries.

### Linux X11 Desktop

Run from a local Linux graphical session with an authenticated X11/XWayland
display. Keep the host Xauthority file at its normal location; Compose validates
the active cookie and copies it into a private, read-only runtime volume for the
wallet container. No manual cookie conversion, ownership change, or `xhost`
command is needed.

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

The host cookie and X11 socket are mounted read-only; the host cookie is never
rewritten or re-owned. Stop the GUI deployment before switching back to browser
mode:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

For an SSH-forwarded display, use the maintainer platform runner documented in
[platform validation](docs/platform-validation.md); a forwarded
`localhost` display is not mounted directly into the container.

### macOS XQuartz Desktop

See the [macOS setup instructions](docs/USER-GUIDE.md#native-gui-and-ledger)
for Docker Desktop, XQuartz, launcher prerequisites, and platform selection
on Apple Silicon. On Intel Macs, after building the wallet image, run the desktop launcher.
It manages the
temporary XQuartz access needed by Docker Desktop and restores its prior
settings when it exits:

```bash
bash scripts/mac-gui.sh
```

## Networks

Supported networks are `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet`,
and `regtest`. `mainnet` is the default. Set `NETWORK` to select the chain, for
example:

```bash
NETWORK=chipnet docker compose up -d
```

Wallet and configuration state is isolated per network within the persistent
volume. Keep backups for each network separately and select the same network
when restoring. Compose overlays select execution mode, not network; there are
no network-specific Compose overlays.

Test-network servers and CashFusion rounds are not guaranteed to be available.
The `regtest` network requires a reachable compatible server.

## Wallet Backup and Restore

> [!IMPORTANT]
> Keep the recovery seed offline and independent of Docker. Create encrypted
> backups and verify recovery before relying on them.

Use the managed backup and restore scripts on Linux.

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

On Windows, use PowerShell:

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

Backup prompts for an encryption passphrase. Restore validates the archive and
network, warns before replacing the active wallet, and keeps a temporary Docker
volume for rollback if restoration fails. The backup must be restored with the
same `NETWORK` selected; other network data in the volume is preserved. The
POSIX launcher is documented for Linux; on Windows use the PowerShell launcher.

## Tor and CashFusion

Electron Cash and CashFusion use the internal `tor-proxy:9050` SOCKS endpoint by
default. This is not a transparent gateway: it does not route the browser, host,
or other applications through Tor.

CashFusion is enabled by default for manual use, with automatic fusion disabled
by default (`CASHFUSION_AUTO_FUSE=false`). To disable the plugin entirely, set
`CASHFUSION_ENABLED=false` in `.env`. Initial settings only fill missing wallet
preferences; changes made in Electron Cash are preserved. Encrypted wallets
still require their normal wallet password before CashFusion can start.

CashFusion combines coins with other participants to improve transaction privacy;
it does not guarantee anonymity. Configure deployment options in `.env` and
wallet preferences in Electron Cash. See the [CashFusion controls](docs/USER-GUIDE.md#cashfusion-controls)
for all settings and limits.

The bundled Flipstarter Helper is a Qt plugin. Plugins are verified during the
image build and are not downloaded at runtime.

## Configuration and Upgrades

### Language

Electron Cash starts in English (`EC_LANGUAGE=en_US`). New configurations accept
all 38 official Electron Cash 4.4.7 locale codes; `EC_LANGUAGE=` selects System.
Existing configurations retain their saved Settings choice across restarts. The
ECD login follows the effective locale after a page reload. The README and user guide are
available in eight languages. See the [language guide](docs/USER-GUIDE.md#configure-language-and-appearance)
for fallback behavior and browser input.

### Theme

`DARK_MODE=true` selects Electron Cash's native dark theme. Missing, empty or
`false` selects native light, including resetting a persisted dark preference.
Other values fail at startup. It applies once before Qt on each launch; GUI
changes can last for that session. Recreate the containers after changing `.env`.
The theme does not change the password form, noVNC styling or global locale.

### Web session and remote access

Temporary web sessions expire after 30 minutes of inactivity, with a 24-hour
absolute limit. If you select **Remember this session**, the session expires after 30 days. See the
[session reference](docs/USER-GUIDE.md#web-session-reference).

> [!WARNING]
> Public access exposes the gateway to the internet. Use a strong password,
> configure HTTPS and review the [remote access guide](docs/USER-GUIDE.md#local-and-protected-remote-access).

The default gateway listens on localhost. For a public deployment, set
`CADDY_SITE_ADDRESS` to your domain and `CADDY_EDGE_BIND=0.0.0.0`, configure DNS,
and allow inbound TCP ports 80 and 443. Caddy obtains a public TLS certificate
through ACME. For local use, the default `localhost` configuration is available
over HTTP; local HTTPS uses Caddy's internal certificate authority.

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | empty; required | Web gateway password |
| `NETWORK` | `mainnet` | Select the BCH network |
| `EC_LANGUAGE` | `en_US` | Initial language for new configurations |
| `DARK_MODE` | `false` | Select the native dark theme |
| `CASHFUSION_ENABLED` | `true` | Enable the CashFusion plugin |
| `CASHFUSION_AUTO_FUSE` | `false` | Enable automatic fusion |
| `CADDY_SITE_ADDRESS` | `localhost` | Gateway site address |
| `CADDY_EDGE_BIND` | `127.0.0.1` | Gateway host binding |

See the [configuration guide](docs/USER-GUIDE.md#technical-options-and-limits) for
additional settings, defaults and constraints.

### Upgrades

Compare your `.env` with the new `.env.example` when upgrading. Git does not
update `.env`, so preserve your settings while updating version and integrity
pins. Check the resolved images before starting:

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## Security Notes

- Set a wallet password in Electron Cash before using meaningful funds. Keep
  the recovery seed offline and never put it in `.env`.
- A compromised Docker host can read the Docker-managed wallet volume.
- The gateway requires `BASIC_AUTH_PASSWORD`; noVNC is not published directly
  on the host. Keep the default host binding on localhost unless intentionally
  configuring a public deployment.
- Tor applies only to Electron Cash and CashFusion traffic configured for the
  internal SOCKS endpoint; it does not protect the browser, host, or wallet
  volume.
- Persistence is not a backup. Keep independent recovery and encrypted backup
  copies.
- JSON-RPC is disabled by default. When enabled, use non-empty credentials and
  retain the localhost-only host binding.

## Validation

Maintainer validation has a
static/Compose fast path and a full provider-independent release gate:

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

The gate includes a cold Compose first run, multi-network lifecycle and
backup/restore validation, authenticated Linux GUI/Xauthority under Xvfb, macOS
launcher contracts, and the synthetic Ledger backend. These are automated
checks, not physical-host certification. See
[platform validation](docs/platform-validation.md)
for user-run Compose paths and opt-in physical checks. The release gate runs
locally through the repository scripts and does not require a hosted CI runner.

## Completed Project Milestones

The milestones below summarize the completed development stages through v1.0. Subsequent maintenance updates are documented in the [changelog](CHANGELOG.md).

- [x] `v0.1`: browser access, persistent wallet data, Tor, the CashFusion plugin
  with opt-in auto-fusion, and its historical `testnet4` override.
- [x] `v0.2`: secure plugin distribution, Flipstarter Helper, headless mode, and
  optional password-authenticated JSON-RPC disabled by default.
- [x] `v0.3`: HTTPS, form/session authentication, fail2ban, a fixed
  persistence-preserving CashFusion first-use profile, plus encrypted backup
  and tested restoration.
- [x] `v0.4`: native Linux X11 and macOS XQuartz desktop access, isolated state
  for every network supported by the pinned Electron Cash version, and opt-in
  Ledger support on native Linux Docker Engine.
  See [access modes and platforms](#access-modes-and-platforms) for operating
  details.
- [x] `v1.0`: runtime and internal RFB hardening, official EC GUI locales,
  localized ECD login and English/Spanish user guides, native light/dark themes, CashFusion fee-budget and minimum-UTXO
  controls, persistent web sessions, and clean multi-wallet GUI shutdown with
  browser recovery. See the [v1.0 release notes](CHANGELOG.md#v10) and
  [platform validation](docs/platform-validation.md) for details and supported boundaries.

## Project Links

- [Project repository](https://github.com/bchforge/electron-cash-docker)
- [User guide](docs/USER-GUIDE.md)
  — setup, sessions, recovery, browser keyboard and full CashFusion configuration.
- [Try it without funds](docs/USER-GUIDE.md#try-it-without-funds)
- [Changelog](CHANGELOG.md)
- [Platform validation](docs/platform-validation.md)
- [Security policy](SECURITY.md)
- [Tor supply chain](docs/tor-supply-chain.md)

## License

MIT. See the [license](LICENSE). Tor is distributed under the Tor Project's 3-clause
BSD license with its bundled notices.
