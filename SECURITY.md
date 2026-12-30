# Security Policy

Electron Cash Docker is self-hosted wallet software. A vulnerability in an image,
the Compose configuration, plugin packaging or documentation can put wallet
data or the host at risk. [Report suspected vulnerabilities privately](#private-reporting).

## Contents

- [Private reporting](#private-reporting)
- [Supported versions](#supported-versions)
- [Automated validation](#automated-validation)
- [Vulnerability management](#vulnerability-management)
- [Web access and recovery controls](#web-access-and-recovery-controls)
- [Backup and restore](#backup-and-restore)
- [Dependency monitoring](#dependency-monitoring)
- [Runtime security boundary](#runtime-security-boundary)

## Private Reporting

> [!CAUTION]
> Give the maintainer an opportunity to assess a suspected vulnerability
> before disclosing it in a public issue.

Use [GitHub private vulnerability reporting](https://github.com/bchforge/electron-cash-docker/security/advisories/new).
If the channel is unavailable, contact a repository maintainer privately
before opening a public issue.

> [!WARNING]
> Never send recovery seeds, wallet or RPC passwords, private keys or production
> configuration, even in a private report. Never post secrets in a public issue.

Include the following information in your report.

- Affected release, commit, image or configuration
- Brief description and security impact
- Reproduction steps or a minimal proof of concept
- Relevant logs with credentials, wallet data and private keys removed
- Suggested mitigations or disclosure constraints, if any

## Supported Versions

| Version | Security support |
|---|---|
| Latest published release | ✅ Supported |
| Default branch (`main`) | ✅ Supported |
| Older releases and tags | ❌ [Upgrade before investigation](docs/USER-GUIDE.md#upgrade-without-losing-wallet-data) |

> [!NOTE]
> Project maintainers handle security fixes. CI and dependency scans cannot
> guarantee detection of every upstream or host vulnerability and do not
> constitute an independent security audit.

## Automated Validation

The four README badges are updated after a gate run and show the result, UTC
date and tested commit. They describe that commit and its images, including
when badge updates are saved in a later commit. Bandit and Trivy report source
checks; release checks include the full gate. The gate writes badge files after recording its final manifest. A completed run
also verifies that the candidate stayed unchanged. Review and commit the
updated files after the run.

> [!IMPORTANT]
> Run `./scripts/ci.sh gate` before every release. Only the results recorded
> for the exact source and images under review apply. A previous report or
> passing badge cannot validate a new build or uncommitted changes.

| Check | Purpose |
|---|---|
| `./scripts/ci.sh fast` | Lightweight regression checks |
| Bandit | Static security analysis |
| Trivy | Scan source and container images for HIGH and CRITICAL vulnerabilities |
| Software bill of materials (SBOM) | Identify the components in each image |
| Human review | Assess applicability, mitigations, limitations and residual risks |
| `./scripts/ci.sh gate` | Run the full mandatory release validation, including runtime acceptance |

### Collect evidence

The [upstream review catalog](security/upstream-reviews.json) lists 19 official
sources and 13 required component families. The validator independently pins
this catalog. Collecting notices alone never authorizes a release.

Use a fresh directory outside the repository for each review. By default, the gate
writes to `$XDG_STATE_HOME/electron-cash-docker/ci/<run-id>`, using
`~/.local/state` when `XDG_STATE_HOME` is unset. For the commands
below, set `CI_REPORT_DIR` to the external directory for this review.

```sh
python3 scripts/release_security.py fetch --report-dir "$CI_REPORT_DIR"
```

A successful fetch reports `FETCHED_NOT_ASSESSED` and exits with status 2.

The full gate downloads sources before building. After scanning the actual
images, it writes `component-inventory.json` and `security-review-ready.json`.
Before runtime acceptance, the gate requires an explicit external
`SECURITY_ATTESTATION`. Set `CI_SECURITY_REVIEW_WAIT_SECONDS` to allow a wait
of 0–3600 seconds for that file (default 0). Waiting never grants approval.

### Review the evidence

Approval requires real analysis. The generated `security-evaluation.pending.json`
is an unapproved template. Copying hashes alone cannot establish approval.

1. Read the downloaded `official-sources/*.raw` files and receipts. Check the
   inventory of immutable image IDs, complete scanner reports, SBOMs and
   evidence of applicability.
2. Record a decision, rationale and limitations for every source and component
   family. Specify the actual approved versions and image IDs.
3. Identify the reviewer and record the review and expiry times in UTC.
   **Approval is valid for at most seven days.** An automated evaluator must
   identify itself and its limitations and cannot claim human approval.

The `review` command validates the supplied evaluation. It cannot verify the
reviewer's human identity or the accuracy of the written assessment.

```sh
python3 scripts/release_security.py review --report-dir "$CI_REPORT_DIR" --evaluation "$CI_REPORT_DIR/security-evaluation.pending.json"
```

Keep the evaluation and `security-attestation.json` outside Git. Weekly renewal
requires no commit.

### Run and verify the full gate

```sh
SECURITY_ATTESTATION="$CI_REPORT_DIR/security-attestation.json" ./scripts/ci.sh gate
```

Even when the review was approved offline, the gate fetches official sources
again. Each semantic hash, the source under review and the actual images must
match the approval. Changed evidence blocks security completion. Remote CI
also blocks if approval is missing.

The execution manifest records hashes of the approval, downloaded evidence,
inventory, scans and SBOMs. Final verification checks them again.

For independently prepared images with fresh scans, the following
`scripts/release_security.py` subcommands use the same run's `gate-manifest.json`.

- `inventory --report-dir "$CI_REPORT_DIR" --trivy <executable>` reads image
  references and IDs and runs read-only probes with networking disabled.
  It cannot approve images. An earlier inventory is historical evidence only.
- `complete --report-dir "$CI_REPORT_DIR" --trivy <executable>` completes
  the security stage. The remaining mandatory tests must still pass.
- `verify --report-dir "$CI_REPORT_DIR"` verifies the security evidence for the run.

The gate cannot pass if a required source is unavailable, coverage is incomplete,
stale or unassessed, a vulnerability is unevaluated, an exception is invalid,
or a mandatory suite is omitted or fails.

## Vulnerability Management

Record each exception in the [vulnerability exception policy](security/vulnerability-exceptions.json)
with its exact scope, justification, owner and review deadline. Reassess
changed sources before renewing approval.

| Advisory | Component | Decision |
|---|---|---|
| [CVE-2024-23342](https://github.com/advisories/GHSA-wj6h-64fc-37mp) | `ecdsa` 0.19.2 | Mitigated. Residual risk accepted only for the scopes below. |
| [CVE-2025-47273](https://github.com/advisories/GHSA-5rjg-fvgr-3xxf) | `setuptools` bundled with pip | Not applicable only if both wheel and scan-layer checks pass. |

### CVE-2024-23342

> [!WARNING]
> The side-channel finding remains unresolved. The maintainer reviewed
> `ecdsa` 0.19.2 on **2026-12-22** and accepted the residual risk only for
> the source, standard image and Ledger image. Reassess by **2027-06-30** or
> sooner if the package, advisory, Electron Cash, backend or mitigation changes.

At the time of review, the advisory listed no fixed version and the
[upstream security policy](https://github.com/tlsfuzzer/python-ecdsa/blob/master/SECURITY.md)
did not plan a fix. Version 0.19.2 addresses a different CVE.

Electron Cash Docker applies its mitigation patch and requires the verified
BCH-specific native `libsecp256k1` backend for private operations. If that
backend is unavailable, private operations fail closed. Tests exercised both
standard and Ledger images. This limited decision does not establish zero
risk or replace the separate release review, valid for at most seven days.

### CVE-2025-47273

Trivy reports the copy of `setuptools` bundled with pip separately. The gate
can mark this finding as inapplicable only when both conditions hold.

1. The image contains the exact verified contents of the pip 26.3.1 wheel,
   which omits the affected `setuptools.package_index` module.
2. The scanner ties the finding uniquely to that wheel's image layer.

All other installations and findings remain subject to the normal policy.

## Web Access and Recovery Controls

### Login and session lifetime

The web form requires a password only. The `auth-session` service and
`forward_auth` enforce the same session check for browser assets, WebSocket
connections and noVNC traffic. The browser does not use a native authentication
challenge or a password-derived verifier.

| Session | Inactivity timeout | Maximum lifetime from login |
|---|---|---|
| Temporary | 30 minutes | 24 hours |
| Remember this session | None | 30 days |

A temporary session ends at whichever limit comes first. Trusted desktop input
resets only the inactivity timer. Passive checks never extend a session.
**Closing the GUI or deleting a wallet does not sign you out of the web interface.**
See the [web session reference](docs/USER-GUIDE.md#web-session-reference).

### Session storage and revocation

The server stores only SHA-256 digests of opaque random bearer tokens in
`/auth-data/sessions.sqlite`. Only the non-root `auth-session` service
(`10001:10001`) mounts this project volume. The directory uses mode `0700`
and the database and sidecars use `0600`. The root filesystem is read-only
and the service has no Linux capabilities.

Short SQLite transactions, bounded lock waits and `FULL` synchronization ensure
creation and revocation commit before success is reported. The stored salted
PBKDF2 password verifier and credential generation revoke all sessions atomically
when the password changes. Recreating containers with the same password preserves
the generation. Stale authorities cannot issue tokens.

Logout and an authentication-only reset persist across restarts. If storage is
corrupt, unavailable or unsupported, the service denies access, reports an
unhealthy state without exposing secrets and neither falls back to memory nor
deletes its data. Token hashes protect against direct token reuse after read-only
disclosure. They cannot protect a writable database or a compromised application.

Authentication storage stays out of wallet backups and restores, source and
release bundles, and sanitized evidence. Follow the
[web authentication reset procedure](docs/USER-GUIDE.md#reset-only-web-authentication)
to reset only that storage.

### Browser recovery

When the GUI ends, the page stops RFB retries and keeps one same-origin HTTP
observer with bounded timeouts and backoff. A new ready generation permits
one direct navigation to the protected page. An explicit `401` permits navigation
to login. Network errors, `5xx` responses and origin-policy `403` responses do
not establish that authentication has expired.

The status response uses `no-store` and reveals only the GUI generation, state
and readiness. It excludes session lists, token and password metadata, and
wallets. Cookie controls (`HttpOnly`, `SameSite` and `Secure` where applicable)
and CSRF rules remain in force.

### Local and public access

> [!WARNING]
> Binding the gateway to `0.0.0.0` exposes it beyond loopback. Review the
> [remote access checklist](docs/USER-GUIDE.md#local-and-protected-remote-access)
> before making the service reachable from the internet.

- **Local access.** The default `CADDY_EDGE_BIND=127.0.0.1` keeps the gateway on
  loopback. HTTP on port 80 and HTTPS on port 443 are independent. Local HTTP
  does not redirect to HTTPS. Local HTTPS uses Caddy's internal CA and may
  require browser or OS trust configuration.
- **Public domain.** Set `CADDY_SITE_ADDRESS` to the domain without a scheme,
  set `CADDY_EDGE_BIND=0.0.0.0` and make ports 80 and 443 reachable. Caddy
  provides TLS and automatic HTTP-to-HTTPS redirects for the public site.

### Failed logins and proxy limits

Fail2ban reads structured `401` records from Caddy and enforces bans in the
shared Caddy network namespace using the direct client address. It ignores
untrusted forwarded headers. With supported proxies, Caddy can block requests
even when the network topology hides the client IP. A packet-level `DROP`
requires direct visibility of that address and depends on the proxy topology.

Read-only `/auth/gui-session` responses with status `401`, including query
variants, do not count as password guesses. Missing or expired cookies are not
failed passwords. Enforcement still applies to failed logins and unauthorized
requests for protected resources.

If a session expires or is revoked between a successful probe and protected HTML
navigation, the response keeps status `401`. It serves only a fixed same-origin
login navigation covered by a CSP hash. It grants no access and reflects neither
credentials nor a navigation target.

## Backup and Restore

> [!IMPORTANT]
> Keep independent recovery material and test an encrypted backup in an isolated
> environment before relying on it. Restoring replaces the selected network's
> current wallet state. See [backup, restore and recovery](docs/USER-GUIDE.md#backup-restore-and-recovery).

The POSIX launcher has been tested on Linux. If a host-side restore-state
directory already exists, the permission check uses GNU `stat -c`. This path
has not been demonstrated with macOS or BSD `stat`. Archives are processed
inside the image.

Backup and restore pause only the Electron Cash writer and use an interactive
passphrase with AES-256 GPG encryption. Restore validates the manifest and
hashes, snapshots the current named volume to a temporary Docker volume and
automatically restores that snapshot if replacement or health verification fails.

## Dependency Monitoring

Runtime images use Ubuntu 24.04 LTS and signed Ubuntu
repositories. Package revisions may change with security updates; inspect the
inventory and vulnerability results for each built image. Application sources,
direct Python dependencies and the Go builder remain explicitly pinned.

The weekly maintenance watch checks official stable releases of Electron Cash,
Tor, Caddy, noVNC, Go and Flipstarter. It warns before exception reviews are due
and reports each failed source separately without suppressing other alerts.
It never applies updates or approves hashes.

Dependabot is configured for Python, GitHub Actions and five Dockerfile
directories. Digest-only base references and system packages may not produce
useful proposals. Inspect official image manifests and package sources during
human review. Scheduled monitoring and bot proposals depend on integration
and administrative configuration in the canonical public repository.

## Runtime Security Boundary

> [!CAUTION]
> A compromised host or Docker administrator can access wallet data. Web
> authentication cannot isolate the wallet from Docker administrators or
> arbitrary peers on the private Compose bridge.

Long-running services use read-only root filesystems, `no-new-privileges`,
PID, CPU and memory limits, and rotating Docker logs. No service runs in
privileged mode.

| Component | Execution identity | Capabilities and access |
|---|---|---|
| Electron Cash GUI and daemon | Non-root, `10001:10001` | No effective capabilities |
| First-use volume initialization | Temporary root process | Only `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID` and `SETGID` to establish ownership |
| X11 cookie-copy helper | Root | `CHOWN` and `DAC_READ_SEARCH`, read-only host mounts, no network |
| Tor | Non-root | No capabilities, `Sandbox=1` |
| `auth-session` | Non-root, `10001:10001` | No capabilities, exclusive access to session storage |
| Caddy | Root | No Linux capabilities. Preserves shared ownership of administrative and ban state. |
| fail2ban | Root | `NET_ADMIN` for packet enforcement in the shared network namespace |
| Ledger wallet | Non-root wallet process | Optional USB access only in [Ledger mode](docs/USER-GUIDE.md#native-gui-and-ledger) |

### Wallet and service isolation

Wallet data and configuration stay in the named wallet volume. Electron Cash
retains control of wallet confirmation, passwords, signing and file deletion
regardless of web authentication.

Browser mode uses a separate project volume for GUI generation and end state.
It contains no wallet data or credentials. Other services mount it read-only
and supervise only processes in their own containers. They have no access to
the Docker socket or host PIDs.

Desktop cache, the session bus, local runtime data and `/tmp` use bounded,
ephemeral `tmpfs` storage. Caddy and fail2ban keep the state, control and log
volumes they require.

### Network isolation

Raw RFB listens only on wallet loopback. Internal noVNC stays on the private
Compose bridge without a host port. Local and remote browser users enter
through Caddy and its session check.

Tor routes explicitly configured SOCKS traffic. It does not enforce a
transparent outbound firewall or automatically route plugins, the host or the
browser. See the [Tor supply chain](docs/tor-supply-chain.md) for source
verification and compatibility controls.

The [user guide](docs/USER-GUIDE.md) covers
[browser keyboard limits](docs/USER-GUIDE.md#browser-keyboard) and
[platform boundaries](docs/USER-GUIDE.md#images-storage-and-security-limits).
