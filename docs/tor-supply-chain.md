# Tor supply chain

Electron Cash Docker builds its own Tor proxy from the official Tor Project
source release. The [Tor Dockerfile](../docker/tor/Dockerfile) verifies the
source before compilation.

## Upstream sources and version pins

Check the [Tor download page](https://www.torproject.org/download/tor/) and
[official distribution directory](https://dist.torproject.org/) when reviewing a release.

| Input | Value |
| --- | --- |
| `TOR_VERSION` | `0.4.9.18` |
| Source archive | [tor-0.4.9.18.tar.gz](https://dist.torproject.org/tor-0.4.9.18.tar.gz) |
| Checksum | [SHA-256 file](https://dist.torproject.org/tor-0.4.9.18.tar.gz.sha256sum) |
| Detached signature | [OpenPGP signature](https://dist.torproject.org/tor-0.4.9.18.tar.gz.sha256sum.asc) |
| `TOR_SOURCE_SHA256` | `d40321e3b9fadd8783e2c9d1606586592f2c65184b1c6e81d1fbe3fd586cdc59` |

The SHA-256 value is maintained in [`.env.example`](../.env.example) as `TOR_SOURCE_SHA256` and
is passed to the Tor Docker build as a required argument. The build downloads
the exact-version archive and checksum files from `dist.torproject.org`,
verifies the checksum file with `gpgv`, checks the expected signer fingerprints,
then verifies the archive against both the signed checksum and the configured
SHA-256 value.

After archive/signature verification, [the compatibility script](../docker/tor/signal-mask-compat.py) checks
the exact `sandbox.c` SHA-256 and applies one scoped compatibility correction.
It enables the existing `rt_sigprocmask(SIG_BLOCK)` predicate for glibc's
worker-thread mask save/restore sequence. Without it, a denied save can be
followed by restoring uninitialized mask bytes, leaving SIGTERM blocked.
The script fails closed if the pinned source or expected block differs.
`Sandbox=1`, the upstream archive pin, all other filter predicates and zero
runtime capabilities are preserved. The image fingerprint includes the local patch, so the resulting binary
differs from an unmodified upstream build.

## Release signing keys

The Tor Project's [source verification instructions](https://support.torproject.org/little-t-tor/getting-started/verifying/)
list the release developers, fingerprints, and direct public-key links. The
repository stores the keys from those links. To reproduce the key export,
run these commands in an empty temporary directory.

```bash
curl --fail --location --output tor-alexander.asc \
  https://keys.openpgp.org/vks/v1/by-fingerprint/1C1BC007A9F607AA8152C040BEA7B180B1491921
curl --fail --location --output tor-david.asc \
  https://keys.openpgp.org/vks/v1/by-fingerprint/B74417EDDF22AC9F9E90F49142E86A2A11F48D36
cat tor-alexander.asc tor-david.asc > tor-release-keys.asc
```

The [repository keyring](../docker/tor/tor-release-keys.asc) contains the
reviewed keys. The primary fingerprints were checked against the Tor Project's
verification page.

| Signer | Key | Fingerprint |
| --- | --- | --- |
| David Goulet | Primary | `B74417EDDF22AC9F9E90F49142E86A2A11F48D36` |
| Alexander Faeroy | Primary | `1C1BC007A9F607AA8152C040BEA7B180B1491921` |
| Alexander Faeroy | Signing subkey for this release | `514102454D0A87DB0767A1EBBE6A0531C18A9179` |

> [!IMPORTANT]
> The build downloads release files over the network. Signature verification
> uses only the repository keyring and fails if either expected `VALIDSIG`
> record is missing. No keyserver lookup is needed during the build.

## Build stages

The default base is `ubuntu:24.04` (Ubuntu 24.04 LTS). The base image and
system package revisions can change between builds. The Tor version, source
hash and signature checks remain explicit.

| Stage | Purpose |
| --- | --- |
| `tor-verifier` | Downloads and verifies the archive, checksum and signature without a compiler. Invalid or missing verification data stops the build. |
| `tor-builder` | Compiles verified, patched source with relay and directory authority modules disabled. |
| `runtime` | Copies Tor, its required data files, license and local SOCKS health check. Documentation generators, systemd integration and unit tests stay out of the image. |

## Runtime isolation

`tor-proxy` runs as a standalone service. In the default browser setup,
quitting Electron Cash or closing the last wallet window also stops the
associated Tor service. Separate headless and RPC projects run independently.

> [!WARNING]
> Only traffic explicitly routed through `tor-proxy:9050` uses Tor. This includes
> Electron Cash SPV connections and CashFusion. Other container, host and
> browser traffic is not automatically routed through Tor.

The runtime user is UID/GID `10001:10001`. Compose adds `cap_drop: ALL`,
`no-new-privileges`, and a read-only root filesystem. Tor's only writable path
is `/var/lib/tor`, backed by the explicit Docker volume
`bchforge-electron-cash-tor-data`. This is Tor client state and is separate
from `bchforge-electron-cash-data`; Tor has no wallet-volume mount.

The [Tor configuration](../docker/tor/torrc) enables only the following features.

- SOCKS5 on `0.0.0.0:9050` for the private Compose network.
- Client-only operation and Tor's libseccomp sandbox.
- Foreground notice logging to Docker stdout.

There is no ControlPort, HTTP proxy, DNS proxy, transparent proxy, relay,
directory port, bridge relay, onion service, Nyx, or Lyrebird. Compose uses
`expose`, not `ports`, so 9050 is not published on the host. The healthcheck
performs a local SOCKS5 greeting against `127.0.0.1:9050`. It never contacts an
external website. It checks the real Tor process as PID 1 or as the direct
child of the GUI lifecycle supervisor. End-to-end tests separately wait for Tor's
`Bootstrapped 100%` message and verify a Tor-routed connection through the internal endpoint.

The Tor source `LICENSE` is copied into the runtime image at
`/usr/share/doc/tor/LICENSE`. It is the Tor Project's 3-clause BSD license plus
the bundled third-party notices. The repository's MIT license does not replace
those upstream obligations.

## Verification

Follow the [Quick Start](../README.md#quick-start) to configure `.env`,
including a nonempty `BASIC_AUTH_PASSWORD`. From the repository root,
validate the configuration without printing it and build only the Tor service.

```bash
docker compose --env-file .env config --quiet &&
  docker compose --env-file .env build --pull --no-cache tor-proxy
```

Check the version using the default image name below. If you set `TOR_IMAGE`,
substitute that image name.

```bash
docker run --rm --entrypoint /usr/local/bin/tor \
  bchforge/electron-cash-docker-tor:0.4.9.18 --version
```

To start the **full stack** and inspect the Tor logs, run the following commands
after building the other services as described in the Quick Start.

```bash
docker compose --env-file .env up -d &&
  docker compose --env-file .env logs tor-proxy
```

### Negative integrity test

The following command deliberately supplies an incorrect source hash.
Confirm that verification fails on the hash mismatch before compilation.

```bash
docker build --target tor-verifier \
  --build-arg TOR_VERSION=0.4.9.18 \
  --build-arg TOR_SOURCE_SHA256=0000000000000000000000000000000000000000000000000000000000000000 \
  ./docker/tor
```

Run [the Tor test suite](../tests/test_tor_proxy.py) with
`python3 tests/test_tor_proxy.py` for repository provenance checks,
negative verification, isolated hardening inspection, Tor bootstrap, SOCKS
validation, Electron Cash/noVNC startup, and restart/recreation coverage.

## Updating Tor

1. Select a stable release listed on the Tor Project download page.
2. Obtain its archive, `.sha256sum`, and `.sha256sum.asc` from
   `dist.torproject.org` and verify the checksum signature using the Tor
   Project's published signing-key fingerprints.
3. Update `TOR_VERSION` and `TOR_SOURCE_SHA256` in `.env.example`.
4. Update `docker/tor/tor-release-keys.asc` and the expected signer checks in
   `docker/tor/Dockerfile` if the release uses a new Tor Project authority.
5. Run the full Tor test suite and the existing persistence and CashFusion
   suites before changing any release documentation.

> [!CAUTION]
> Keep the official versioned archive and signed checksum. A community image,
> floating URL, unsigned artifact or hash calculated solely from an untrusted
> download cannot establish provenance.

## Limitations

Tor covers only traffic explicitly configured to use `tor-proxy:9050`, including
the Electron Cash SPV path and CashFusion plugin. A working SOCKS listener and a
successful Tor circuit do not protect the wallet from a compromised host or
unsafe wallet operations.
