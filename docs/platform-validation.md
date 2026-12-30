# Platform validation

Use the [user guide](USER-GUIDE.md#native-gui-and-ledger) for everyday setup.
This page explains which checks exercise a real host, which use simulation and
what each result establishes.

- [Choose a check](#choose-a-check)
- [Run Compose directly](#user-run-compose-paths)
- [Platform checks](#opt-in-maintainer-platform-checks) · [Linux](#linux-desktop--x11) · [macOS](#macos--xquartz) · [Ledger](#ledger--native-linux)
- [Results and cleanup](#results-and-cleanup)
- [When to repeat a check](#physical-validation-applicability)
- [Limits of previous observations](#limits-of-retained-physical-observations)

## Choose a check

Run the appropriate [CI script](../scripts/ci.sh) command from the repository root.

| Command | What it checks | Environment |
| --- | --- | --- |
| `./scripts/ci.sh fast` | Lightweight regression checks | No physical desktop or Ledger required |
| `./scripts/ci.sh gate` | Full acceptance suite, including GUI and Ledger simulations | Xvfb, XQuartz launcher mocks and a synthetic Ledger backend |
| `./scripts/ci.sh linux-x11` | Unattended native X11 integration | Local Xorg or XWayland, including headless Xorg with the dummy driver |
| `./scripts/ci.sh mac-apple-silicon` | Unattended launch, interaction and restart | Apple Silicon Mac with Docker Desktop and XQuartz |
| `./scripts/ci.sh ledger-virtual` | Electron Cash Ledger plugin with the BCH app | Speculos emulator |
| `./scripts/ci.sh platform-run linux-x11` | Interactive Linux desktop | Authenticated local or SSH-forwarded X11 display |
| `./scripts/ci.sh platform-run mac-xquartz` | Interactive macOS desktop | Mac with XQuartz and operator inspection |
| `./scripts/ci.sh platform-run ledger-linux` | Read-only firmware and BCH public path checks | Physical Ledger on Linux with [USB group permissions](#physical-ledger-check) |

> [!NOTE]
> The gate runs all registered acceptance tests. It does not certify a
> physical display, Mac or Ledger. Run the relevant platform check separately.

The gate builds isolated validation images and requires every registered test
to pass. It covers a clean first run with the standard Compose configuration,
pinned state and backup upgrade fixtures, and authenticated Linux GUI access
on an external Xvfb display. The first run uses the default image names and
selected default Buildx builder. If that builder fails, the gate records an
infrastructure failure without switching builders.

## User-run Compose paths

These commands exercise the product directly after following the [Quick Start](../README.md#quick-start)
and configuring `.env` with a nonempty `BASIC_AUTH_PASSWORD`. They do not run
the maintainer acceptance suite.

### Linux X11 desktop

From a local authenticated Linux X11/XWayland session, keep the host
`$DISPLAY`, `$HOME/.Xauthority` (or `$XAUTHORITY`), and `/tmp/.X11-unix` intact.
Compose checks the selected cookie and socket, then prepares a private
UID-10001 cookie copy for the wallet container:

```bash
test -n "${DISPLAY:-}" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

The source authority file and socket are mounted read-only; do not create a
world-readable cookie, `chown` the host file, or use `xhost +`. To return to the
browser deployment:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down &&
docker compose up -d
```

For an SSH-forwarded display, use [`platform-run linux-x11`](#linux-desktop--x11). It
relays the authenticated display through a temporary Unix socket.

### Ledger on native Linux Docker Engine

This user path requires an unlocked supported Ledger with the BCH app open and
host udev permissions for its USB device node. Obtain the exact `/dev/bus/usb`
node from `lsusb`, then derive its group rather than copying a sample GID:

```bash
if read -r -p 'Ledger USB node (/dev/bus/usb/BBB/DDD): ' LEDGER_NODE &&
   [[ "$LEDGER_NODE" =~ ^/dev/bus/usb/[0-9]{3}/[0-9]{3}$ ]] &&
   test -c "$LEDGER_NODE" && test -n "${DISPLAY:-}" &&
   HW_USB_GID=$(stat -c '%g' "$LEDGER_NODE") &&
   [[ "$HW_USB_GID" =~ ^[0-9]+$ ]]; then
  export HW_USB_GID
  docker compose -f docker-compose.yml -f docker-compose.gui.yml \
    -f docker-compose.hw.yml up -d
else
  printf '%s\n' 'Ledger not started: check USB node, group and DISPLAY.' >&2
fi
```

Compose builds the required Ledger support automatically. To stop Ledger
mode, use the same three files with `down` instead of `up -d`.

> [!WARNING]
> The Linux hardware overlay maps the entire host `/dev/bus/usb` bus into the
> wallet container with device access `c 189:* rw`. Other services receive no
> USB access. The backend filters Ledger IDs, but `HW_USB_GID` grants group
> permissions without isolating the selected device. Disconnect unrelated
> sensitive USB devices before starting.

> [!CAUTION]
> Unlock the Ledger and open the BCH app on the device. Never enter a PIN or
> recovery phrase in the terminal or include either in logs.

## Opt-in maintainer platform checks

Select a [command](#choose-a-check) for the host and hardware available.
For a physical Ledger, use the [complete command](#physical-ledger-check)
to derive `HW_USB_GID` from the selected device.

The runners check prerequisites, build only the images required by the
scenario when needed, use the pinned `linux/amd64` application image, create
disposable Chipnet state, and clean up resources claimed by that
run. They do not require the full gate, use a personal wallet or seed, or
approve a transaction. Verified application and Tor image artifacts are
retained; runners do not globally prune or alter unrelated Docker resources.
The interactive `platform-run mac-xquartz` check waits for operator inspection;
Apple Silicon has the unattended canonical command documented below.

Canonical unattended checks retain safe evidence and SHA-256 manifests outside
the repository. Source/build-input fingerprints and immutable image IDs bind
each result to its tested candidate; retained PASS results are not guarantees
for the current checkout. Platform-specific evidence and verifier details follow.

### Linux desktop / X11

Run the unattended Linux X11 check locally.

```bash
./scripts/ci.sh linux-x11
```

This target is independent of `gate`. Its backend preference is
an authenticated usable local Xorg/XWayland session, temporary Xorg with
`modesetting` on usable DRM/KMS, then genuine headless Xorg with the `dummy`
video driver. A known wedged DRM device is skipped. Temporary servers use a
dynamically free display, private Xauthority and `-nolisten tcp`. The dummy
backend uses a separate dedicated seat, disables automatic GPU/device binding,
and provides a 1280×800 depth-24 screen without probing QXL. Xvfb, forwarded
displays and synthetic Qt backends cannot satisfy it. It uses the native GUI
overlay and production `x11-authority` service.
Disposable Chipnet wallet/config volumes and a unique Compose project isolate
the run. A mapped Electron Cash window must match the non-root container Qt
process; real X11 File-menu input must map/dismiss a popup; native Ctrl+Q must
exit with zero status and no crash/restart. Cleanup runs on failure as well.

Prerequisites: local Docker Engine/Compose, `x11-utils` (`xdpyinfo`, `xwininfo`,
`xprop`, `xwd`), `xauth`, `xdotool`, and, for temporary Xorg, `xserver-xorg-core`
plus `xserver-xorg-video-dummy` for the independent headless fallback
and noninteractive sudo. No desktop environment or window manager is needed.
These are test-host packages, not product runtime dependencies. Xvfb may be
installed for other uses, but is never an acceptance backend.

The test automatically reuses local images only after checking saved build
inputs/configuration/modes and immutable image IDs. Proofs are discovered under
`~/.local/state/electron-cash-docker/` (`focused-images*.json`, `image-proof.json`);
`ECD_X11_IMAGE_PROOF` can select one explicitly. Missing/mismatched images are
built individually from the current inputs. No old-image/new-source PASS is
allowed. Safe JSON results and a SHA-256 manifest are retained automatically in
`~/.local/state/electron-cash-docker/v<VERSION>-linux-x11-<UTC-id>/`.
`--evidence-dir` can select a new external directory. Temporary configuration
and cookies live in a temporary directory under the home directory to avoid host `/tmp`
quotas and are removed. Cookies, wallet content and raw application logs are
not retained. Focused harness checks: `python3 tests/test_linux_x11_harness.py`.

Xorg dummy validates native-X11 protocol/application integration, not GPU,
DRM, hardware acceleration or a physical monitor.

#### Interactive Linux desktop

Use `./scripts/ci.sh platform-run linux-x11` for local or forwarded displays.

Run on native Linux Docker Engine with an authenticated X11 display and
Xauthority available. Use a real desktop display; Xvfb is automated regression
coverage, not a real-host display. The runner supports a local display or an
operator-authenticated SSH-forwarded display. For SSH forwarding, it relays the
live display through a temporary Unix socket into the non-root GUI container;
it does not pass the host's `localhost` display into the container or expose a
TCP X11 port.

### macOS / XQuartz

Run the unattended check on an Apple Silicon Mac.

```bash
./scripts/ci.sh mac-apple-silicon
```

One execution validates the macOS/XQuartz desktop and supported Apple Silicon
runtime boundaries through the [platform runner](../scripts/platform_runner.py),
the [macOS launcher](../scripts/mac-gui.sh) and
the production Compose overlays. It requires a real Darwin/arm64 graphical host,
Docker Desktop, XQuartz and X11 tools (`xdotool` is the small test-only
interaction prerequisite; `brew install xdotool`). It is an explicit platform
target, outside the ordinary mandatory gate. No visual confirmation,
Accessibility permission, wallet funds or personal wallet is required.

The wallet remains `linux/amd64` under Desktop emulation; Tor is native
`linux/arm64`. Actual image IDs/platforms and in-container `uname` are checked.
A mapped Qt window must match the UID-10001 wrapper's container PID. Real X11
input must open and dismiss a wallet-process File-menu popup. Ctrl+Q must
remove the window and exit zero without crash or automatic restart. One
bounded production Compose relaunch verifies persisted disposable Chipnet
state, another mapped window, interaction, and a second normal Quit. Existing
user `.env` is not required: the runner selects `.env.example` with temporary
environment variables. Both paths still use the same supported launcher.

XQuartz TCP and XTEST preferences are changed only temporarily, with prior
presence/value and running/access state checked after cleanup. Session-only
authority files and task Docker resources are removed on success/failure.
Safe JSON evidence and command records live under
`~/.local/state/electron-cash-docker/v1.0-mac-apple-silicon-<UTC-id>/`.
An independent Python process reopens saved bytes and verifies artifact hashes,
current source/configuration/product-input hashes and modes, actual immutable
image IDs/platforms, required outcomes, and cleanup/restoration. To reverify:
`python3 tests/test_mac_apple_silicon.py --verify <evidence-directory>`.
Focused guards: `python3 tests/test_mac_apple_silicon_harness.py`.

> [!NOTE]
> A previous physical check passed on Apple M4, macOS 26.7.1, Docker Desktop 4.94.0,
> Docker Engine 29.8.2, Docker Compose 5.5.1 and XQuartz 2.8.6. This records one
> configuration and does not establish minimum requirements.

The interactive `platform-run mac-xquartz` path also uses `mac-gui.sh` from a
graphical session, starting XQuartz if needed with MIT-MAGIC-COOKIE-1 cookies.
Its temporary TCP listener is only for Docker Desktop, never unrestricted
public X11 access or `xhost +`; no noVNC/Xvfb fallback is used. Intel Macs use
amd64 for both images. Apple Silicon's native arm64 Tor avoids amd64-emulation
seccomp limitations. Prior XQuartz running/TCP state is restored on exit,
failure or signal.

### Ledger / native Linux

The recorded physical Ledger check used a real Ledger Nano X over
USB. USB-over-IP was used solely to transport that physical USB connection to
the Linux Docker host. The physical run exercised the non-root production-backend
read-only BCH public path (firmware 2.4.5). It does not claim
transaction signing. This historical physical check is separate from the
virtual regression below.

#### Virtual Ledger check

Run the Electron Cash Ledger plugin against Speculos.

```bash
./scripts/ci.sh ledger-virtual
```

This explicit integration target is outside the default gate. It automatically
verifies/reuses the current wallet image's build inputs, starts official Ledger
Speculos **v0.27.1** (commit `23f17c58fe213dfa1b94b731953c2860731b8050`,
digest-pinned amd64 container), and loads official **Bitcoin Cash 2.4.12** from
`LedgerHQ/app-bitcoin-legacy` commit
`fdace8fa97901c5edb13997cfd47a2ef78db82c0`. The pinned builder compiles
`COIN=bitcoin_cash` for **Nano X / API 27** once; the verified ELF SHA-256 is
`de57955efcd503128aea96f60862b374af992df8569df063294da1be11f71337`.
Submodule, SDK, tool-image and artifact pins are maintained in
[the virtual Ledger test](../tests/test_ledger_virtual.py). Verified caches live outside the repository at
`~/.cache/ecd-ledger-virtual/`; the command needs Docker Engine/Compose, git,
Python 3 and network access only for missing pinned artifacts/build sources.

> [!CAUTION]
> Never fund or reuse the public `BIP39_ABANDON_11_ABOUT_TEST_ONLY` fixture
> outside testing. It uses eleven `abandon` words followed by `about`, an empty
> passphrase and a deterministic random number generator.

A read-only test mount supplies the
exact `btchip-python 0.1.32` / `hidapi 0.14.0.post4` HW dependencies to the
ordinary current wallet image. The only plugin injection replaces
`get_btchip_device` with a Speculos TCP APDU transport. Production plugin/client
initialization, btchip command construction, BCH feature detection, account
`m/44'/145'/0'` and leaf `/0/0` xpub operations remain real. Independent
BIP39/BIP32 CKDpriv, secp256k1 public-key, Base58Check and CashAddr calculations
must match device results; a fresh transport/client repeats the operations.
The bundled plugin source hash must equal the pinned upstream plugin. The
btchip Python-3 `str(bytearray)` address representation is compared exactly;
neither response bytes nor result-level methods are mocked.

The command retains candidate/image proof, pinned emulator/app/dependency
identities, APDU transcript, derivation/reconnect results and cleanup under
`~/.local/state/electron-cash-docker/v<VERSION>-ledger-virtual-<UTC-id>/`.
A separate verifier process reopens durable evidence and checks hashes and
mandatory PASS outcomes. `--evidence-dir` selects a new external directory.
Focused negative controls: `python3 tests/test_ledger_virtual_harness.py`.
The isolated Docker network has no published host ports; emulator,
wallet process and temporary build/config data are removed on exit. Normal ECD
runtime and the production image do not depend on Speculos.

Virtual regression does not test signing or replace physical-device requirements.

#### Physical Ledger check

Ledger validation is limited to native Linux Docker Engine. Run with a
supported physical Ledger available to the Linux USB subsystem, unlocked with
the Bitcoin Cash app open, an authenticated X11 display, and device
permissions configured. Identify the selected Ledger node from `lsusb` and
derive `HW_USB_GID` from that exact node; do not copy an example GID:

```bash
if read -r -p 'Selected Ledger node from lsusb: ' LEDGER_NODE &&
   [[ "$LEDGER_NODE" =~ ^/dev/bus/usb/[0-9]{3}/[0-9]{3}$ ]] &&
   test -c "$LEDGER_NODE" && test -n "${DISPLAY:-}" &&
   HW_USB_GID=$(stat -c '%g' "$LEDGER_NODE") &&
   [[ "$HW_USB_GID" =~ ^[0-9]+$ ]]; then
  export HW_USB_GID
  ./scripts/ci.sh platform-run ledger-linux
else
  printf '%s\n' 'Ledger check not started: check USB node, group and DISPLAY.' >&2
fi
```

Configure host udev permissions so the selected node's group can read/write
the device. The runner uses the hardware-enabled image as the non-root wallet
user with the same bus mapping and group permissions described above.
Its Ledger probe is read-only: it checks firmware and the BCH public path and
discards the returned public key. USB enumeration alone is not a PASS.

## Results and cleanup

| Result | Meaning |
| --- | --- |
| `PASS` | All required assertions and cleanup checks succeeded. |
| `FAIL` | The attempted check failed. |
| `NOT RUN` | A host prerequisite was missing. The command still exits with a nonzero status. |

Each runner cleans up only its own resources, including after failure.
A cleanup or restoration failure prevents a pass. See the [security policy](../SECURITY.md)
for the separate release security requirements.

## Physical-validation applicability

Real physical checks are occasional platform proofs. A PASS remains applicable
across unrelated changes; routine changes are covered by automated regression.
Repeat only the physical test whose tested boundary is materially affected.
There is no age-only expiry and no blanket rerun because a source hash changed.
Historical artifact checksums establish integrity, not a match to today's
checkout. Applicability depends on the frozen original candidate identity and
source/image fingerprints. The Mac verifier also compares current source,
configuration, product-input hashes/modes and immutable images; a changed
checkout cannot pass that verification merely because historical checksums
match. Preserve original evidence and verifier checks; use a matching original
checkout for historical verification or generate fresh evidence for new inputs.

| Change | Check to repeat |
| --- | --- |
| macOS launcher, XQuartz display or authorization | Mac with XQuartz |
| Linux GUI, SSH X11 relay or Xauthority | Linux X11 using the affected display path |
| Docker Desktop or Engine, Compose, XQuartz, host, firmware, dependencies or security controls | Each materially affected platform check |
| Hardware Compose overlay, USB transport, permissions, GID, Ledger plugin, hidapi or Ledger dependencies | Review the affected hardware path and repeat the physical Linux Ledger check where needed. Use `ledger-virtual` for routine compatibility. |
| Tor packages only | Automated Tor runtime and live routing checks. Unrelated physical GUI and Ledger checks need no rerun. |

## Limits of retained physical observations

The Linux real-host observation used Linux Docker Engine with authenticated
remote X11 presentation; it was not a directly attached Linux-monitor test.
The Ledger USB-over-IP observation above did not prove direct USB attachment to
the Linux validation host. These are observation boundaries, not product requirements.
