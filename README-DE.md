<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <strong>Deutsch</strong> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker verpackt [Electron Cash](https://github.com/Electron-Cash/Electron-Cash),
die Bitcoin-Cash-SPV-Wallet, als Docker-Bereitstellung. Electron Cash lässt sich
über die standardmäßige Browseroberfläche mit noVNC, in einem nativen Desktopfenster unter
Linux/X11 oder macOS/XQuartz oder ohne Oberfläche mit optionalem JSON-RPC nutzen. Die Wallet-Daten
bleiben in von Docker verwalteten Volumes erhalten, der Wallet-Datenverkehr nutzt Tor, und CashFusion
steht zur manuellen Nutzung bereit.

## Funktionen

- Electron Cash 4.4.7 mit dauerhafter Speicherung von Wallet- und Konfigurationsdaten.
- Browseroberfläche über noVNC sowie Desktopmodi für Linux X11 und macOS XQuartz.
- Unterstützung für `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` und `regtest`.
- Tor-Sidecar für ausdrücklich dafür konfigurierten Datenverkehr von Electron Cash und CashFusion.
- CashFusion standardmäßig aktiviert; automatische Fusion standardmäßig deaktiviert.
- Betrieb ohne Oberfläche und optionales passwortgeschütztes JSON-RPC.
- Verschlüsselte, verwaltete Wallet-Sicherung und -Wiederherstellung.
- Wallet-Container ohne Root-Rechte und geprüftes, mitgeliefertes Flipstarter-Helper-Plugin.
- Alle offiziellen Sprachen der Electron-Cash-Oberfläche und übersetzte ECD-Webanmeldung.
- Natives Electron-Cash-Startdesign über `DARK_MODE=false|true`.
- Schreibgeschützte Container-Dateisystemwurzeln, eingeschränkte Capabilities, no-new-privileges,
  begrenzte Ressourcen und Protokolle sowie direkter RFB-Zugriff ausschließlich über Loopback.

## Demo

Die Demo zeigt die Anmeldung im Browser, die Netzwerkverbindungen und die Einstellungen für Tor und CashFusion mit einer leeren Wegwerf-Wallet. Es werden weder echte Guthaben verwendet noch Transaktionen durchgeführt.

![Electron Cash Docker-Demo](docs/assets/electron-cash-docker-demo.gif)

Testen Sie die Browseroberfläche ohne echtes Guthaben mit einer temporären `chipnet`-Wallet.
Die [Benutzeranleitung](docs/USER-GUIDE-DE.md#ohne-guthaben-ausprobieren) erklärt, wie Sie
eine isolierte lokale Umgebung einrichten und ausschließlich deren temporäre Ressourcen entfernen.

## Schnellstart

> [!NOTE]
> Verwenden Sie eine temporäre `chipnet`-Wallet, um die Oberfläche ohne echtes Guthaben zu erkunden.

### Voraussetzungen

- Docker Engine 20.10 oder neuer.
- Die Build-Konfiguration benötigt Docker Compose 2.27 oder neuer. Die Validierung mit Compose 2.27.0 umfasst Caddy-Builds und den Start mit vorab gebauten Images. Auch Compose 5.3.1 konnte die Konfiguration auflösen.
- Speicher- und Festplattenbedarf hängen von Plattform und Auslastung ab; neue Builds benötigen zusätzliche Ressourcen über den Bedarf zum Ausführen der Images hinaus.

### Vorbereiten

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> Behalten Sie beim Aktualisieren eine vorhandene `.env` bei und vergleichen Sie sie mit `.env.example`.
> Setzen Sie `BASIC_AUTH_PASSWORD` vor dem Erstellen der Container auf ein echtes Passwort.
> Schreiben Sie für jedes wörtliche `$` im Passwort `$$`.

### Bauen

```bash
docker compose build --pull --no-cache
```

### Starten

```bash
docker compose up -d
```

Öffnen Sie <http://127.0.0.1/> und geben Sie das Passwort ein. Beim ersten Start öffnet sich
der Assistent zur Wallet-Einrichtung von Electron Cash. Docker Compose erstellt das
Volume `bchforge-electron-cash-data`, das unter
`/home/electroncash/.electron-cash` eingehängt wird. Es bleibt bei Neustarts und normalen
`docker compose down`-Vorgängen erhalten. Der Wallet-Container läuft mit UID/GID
`10001:10001`.

### Stoppen

```bash
docker compose down
```

## Zugriffsmodi und Plattformen

| Modus | Zugriff und Einschränkungen |
|---|---|
| Browser | noVNC funktioniert mit Docker unter Windows. Ein nativer Windows-Desktopmodus wird nicht unterstützt. |
| Linux-Desktop | X11 oder XWayland mit authentifiziertem Display |
| macOS-Desktop | XQuartz und Docker Desktop; siehe Plattformanweisungen |
| Ohne Oberfläche | Daemon; JSON-RPC ist separat und ausdrücklich zuschaltbar |
| Ledger | Native Linux Docker Engine mit X11 und unterstütztem Ledger-Gerät; nicht unterstützt unter macOS, Windows Docker Desktop oder für andere Hardware-Wallets |

Einrichtung und Plattformgrenzen erläutert die [Benutzeranleitung](docs/USER-GUIDE-DE.md).

- **Ohne Oberfläche:** Starten Sie den Daemon ohne grafische Oberfläche:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC:** Optional, standardmäßig deaktiviert und bei Aktivierung
  passwortgeschützt. Verwenden Sie die Headless- und RPC-Overlays mit nicht leeren JSON-RPC-Zugangsdaten
  in `.env`; der Hostport ist an `127.0.0.1` gebunden:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  Die Compose-Basiskonfiguration benötigt auch ohne Oberfläche `BASIC_AUTH_PASSWORD`
  bei der Interpolation. JSON-RPC hat eigene Zugangsdaten.

- **Ledger:** Wird ausschließlich über den dokumentierten Hardwarepfad mit nativer Linux Docker Engine,
  X11 und einem unterstützten Ledger-Gerät unterstützt. Unter
  macOS oder Windows Docker Desktop sowie für andere Hardware-Wallets besteht keine Unterstützung. Die
  [Plattformvalidierung](docs/platform-validation.md) beschreibt den normalen Compose-Befehl,
  die USB-Gruppeneinrichtung und die getesteten Hardwaregrenzen.

### Linux-X11-Desktop

Führen Sie dies in einer lokalen grafischen Linux-Sitzung mit authentifiziertem X11/XWayland-Display
aus. Lassen Sie die Xauthority-Datei des Hosts an ihrem üblichen Ort; Compose prüft
das aktive Cookie und kopiert es in ein privates, schreibgeschütztes Laufzeit-Volume für den
Wallet-Container. Manuelles Konvertieren des Cookies, Ändern der Eigentümerschaft oder ein `xhost`-Befehl
sind nicht nötig.

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

Host-Cookie und X11-Socket werden schreibgeschützt eingehängt; das Host-Cookie wird nie
überschrieben und sein Eigentümer wird nicht geändert. Stoppen Sie die GUI-Bereitstellung, bevor Sie zum Browsermodus
zurückwechseln:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

Für ein per SSH weitergeleitetes Display verwenden Sie den in der
[Plattformvalidierung](docs/platform-validation.md) dokumentierten Plattform-Runner für Maintainer; ein weitergeleitetes
`localhost`-Display wird nicht direkt in den Container eingehängt.

### macOS-XQuartz-Desktop

Die [macOS-Einrichtungsanweisungen](docs/USER-GUIDE-DE.md#native-oberfläche-und-ledger)
beschreiben Docker Desktop, XQuartz, die Voraussetzungen des Startskripts und die Plattformauswahl
auf Apple Silicon. Auf Intel-Macs führen Sie nach dem Bauen des Wallet-Images das Desktop-Startskript aus.
Es verwaltet den
vorübergehend für Docker Desktop benötigten XQuartz-Zugriff und stellt beim Beenden die vorherigen
Einstellungen wieder her:

```bash
bash scripts/mac-gui.sh
```

## Netzwerke

Unterstützt werden `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet`
und `regtest`. Standard ist `mainnet`. Wählen Sie die Blockchain mit `NETWORK`, zum
Beispiel:

```bash
NETWORK=chipnet docker compose up -d
```

Wallet- und Konfigurationszustand werden innerhalb des dauerhaften Volumes für jedes Netzwerk
getrennt gespeichert. Bewahren Sie Sicherungen je Netzwerk getrennt auf und wählen Sie bei der
Wiederherstellung dasselbe Netzwerk. Compose-Overlays wählen den Ausführungsmodus, nicht das Netzwerk; es gibt
keine netzwerkspezifischen Compose-Overlays.

Die Verfügbarkeit von Testnetz-Servern und CashFusion-Runden ist nicht garantiert.
Das Netzwerk `regtest` benötigt einen erreichbaren kompatiblen Server.

## Wallet-Sicherung und -Wiederherstellung

> [!IMPORTANT]
> Bewahren Sie den Wiederherstellungs-Seed offline und unabhängig von Docker auf. Erstellen Sie verschlüsselte
> Sicherungen und prüfen Sie die Wiederherstellung, bevor Sie sich darauf verlassen.

Verwenden Sie unter Linux die verwalteten Sicherungs- und Wiederherstellungsskripte.

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

Verwenden Sie unter Windows PowerShell:

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

Die Sicherung fragt nach einer Verschlüsselungspassphrase. Die Wiederherstellung prüft Archiv und
Netzwerk, warnt vor dem Ersetzen der aktiven Wallet und behält ein temporäres Docker-Volume
zur Rücksetzung bei, falls die Wiederherstellung fehlschlägt. Beim Wiederherstellen der Sicherung muss
dasselbe `NETWORK` ausgewählt sein; Daten anderer Netzwerke im Volume bleiben erhalten. Das
POSIX-Startskript ist für Linux dokumentiert; unter Windows verwenden Sie das PowerShell-Startskript.

## Tor und CashFusion

Electron Cash und CashFusion verwenden standardmäßig den internen SOCKS-Endpunkt `tor-proxy:9050`.
Dies ist kein transparentes Gateway: Es leitet weder den Browser noch den Host
oder andere Anwendungen über Tor.

CashFusion ist standardmäßig zur manuellen Nutzung aktiviert; automatische Fusion ist
standardmäßig deaktiviert (`CASHFUSION_AUTO_FUSE=false`). Um das Plugin vollständig zu deaktivieren, setzen
Sie `CASHFUSION_ENABLED=false` in `.env`. Anfangseinstellungen ergänzen nur fehlende Wallet-Präferenzen;
Änderungen in Electron Cash bleiben erhalten. Verschlüsselte Wallets
benötigen weiterhin ihr normales Wallet-Passwort, bevor CashFusion starten kann.

CashFusion kombiniert Coins mit denen anderer Teilnehmer, um die Privatsphäre von Transaktionen zu verbessern;
es garantiert keine Anonymität. Konfigurieren Sie Bereitstellungsoptionen in `.env` und
Wallet-Präferenzen in Electron Cash. Alle Einstellungen und Grenzen erläutern die
[CashFusion-Steuerungen](docs/USER-GUIDE-DE.md#cashfusion-steuerungen).

Der mitgelieferte Flipstarter Helper ist ein Qt-Plugin. Plugins werden beim Image-Build geprüft
und nicht zur Laufzeit heruntergeladen.

## Konfiguration und Aktualisierungen

### Sprache

Electron Cash startet auf Englisch (`EC_LANGUAGE=en_US`). Neue Konfigurationen akzeptieren
alle 38 offiziellen Sprachcodes von Electron Cash 4.4.7; `EC_LANGUAGE=` wählt System.
Vorhandene Konfigurationen behalten ihre gespeicherte Auswahl aus den Einstellungen über Neustarts hinweg bei. Die
ECD-Anmeldung folgt nach einem Neuladen der Seite der wirksamen Sprache. Die README und die Benutzeranleitung sind
in acht Sprachen verfügbar. Die [Sprachanleitung](docs/USER-GUIDE-DE.md#sprache-und-erscheinungsbild-konfigurieren)
erläutert das Rückfallverhalten und die Browsereingabe.

### Design

`DARK_MODE=true` wählt das native dunkle Design von Electron Cash. Fehlend, leer oder
`false` wählt das native helle Design und setzt auch eine gespeicherte dunkle Einstellung zurück.
Andere Werte führen beim Start zum Fehler. Die Einstellung wird bei jedem Start einmal vor Qt angewendet;
Änderungen in der Oberfläche können für diese Sitzung gelten. Erstellen Sie die Container nach Änderungen an `.env` neu.
Das Design verändert weder das Passwortformular noch das noVNC-Design oder die globale Spracheinstellung.

### Websitzung und Fernzugriff

Temporäre Websitzungen laufen nach 30 Minuten Inaktivität ab, spätestens nach
24 Stunden. Wenn Sie **Diese Sitzung merken** auswählen, läuft die Sitzung nach 30 Tagen ab. Siehe die
[Websitzungsreferenz](docs/USER-GUIDE-DE.md#websitzungsreferenz).

> [!WARNING]
> Öffentlicher Zugriff macht das Gateway aus dem Internet erreichbar. Verwenden Sie ein starkes Passwort,
> konfigurieren Sie HTTPS und lesen Sie die [Fernzugriffsanleitung](docs/USER-GUIDE-DE.md#lokaler-und-geschützter-fernzugriff).

Das Gateway lauscht standardmäßig auf localhost. Setzen Sie für eine öffentliche Bereitstellung
`CADDY_SITE_ADDRESS` auf Ihre Domain und `CADDY_EDGE_BIND=0.0.0.0`, konfigurieren Sie DNS
und erlauben Sie eingehende TCP-Verbindungen auf Ports 80 und 443. Caddy bezieht über ACME ein öffentliches
TLS-Zertifikat. Bei lokaler Nutzung steht die Standardkonfiguration `localhost`
über HTTP zur Verfügung; lokales HTTPS verwendet Caddys interne Zertifizierungsstelle.

### Konfiguration

| Variable | Standard | Zweck |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | leer; erforderlich | Passwort des Webgateways |
| `NETWORK` | `mainnet` | BCH-Netzwerk auswählen |
| `EC_LANGUAGE` | `en_US` | Anfangssprache für neue Konfigurationen |
| `DARK_MODE` | `false` | Natives dunkles Design auswählen |
| `CASHFUSION_ENABLED` | `true` | CashFusion-Plugin aktivieren |
| `CASHFUSION_AUTO_FUSE` | `false` | Automatische Fusion aktivieren |
| `CADDY_SITE_ADDRESS` | `localhost` | Websiteadresse des Gateways |
| `CADDY_EDGE_BIND` | `127.0.0.1` | Host-Bindung des Gateways |

Die [Konfigurationsanleitung](docs/USER-GUIDE-DE.md#technische-optionen-und-grenzen) enthält
weitere Einstellungen, Standardwerte und Einschränkungen.

### Aktualisierungen

Vergleichen Sie beim Aktualisieren Ihre `.env` mit der neuen `.env.example`. Git aktualisiert
`.env` nicht; behalten Sie deshalb Ihre Einstellungen bei, während Sie Versions- und Integritätsfestlegungen
aktualisieren. Prüfen Sie vor dem Start die aufgelösten Images:

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## Sicherheitshinweise

- Setzen Sie in Electron Cash ein Wallet-Passwort, bevor Sie nennenswertes Guthaben verwenden. Bewahren
  Sie den Wiederherstellungs-Seed offline auf und tragen Sie ihn niemals in `.env` ein.
- Ein kompromittierter Docker-Host kann das von Docker verwaltete Wallet-Volume lesen.
- Das Gateway benötigt `BASIC_AUTH_PASSWORD`; noVNC wird nicht direkt
  auf dem Host veröffentlicht. Behalten Sie die standardmäßige Host-Bindung an localhost bei, sofern Sie nicht bewusst
  eine öffentliche Bereitstellung konfigurieren.
- Tor gilt nur für den auf den internen SOCKS-Endpunkt konfigurierten Datenverkehr von Electron Cash und CashFusion;
  es schützt weder Browser noch Host oder Wallet-Volume.
- Dauerhafte Speicherung ist keine Sicherung. Bewahren Sie unabhängige Wiederherstellungsunterlagen und verschlüsselte
  Sicherungskopien auf.
- JSON-RPC ist standardmäßig deaktiviert. Verwenden Sie bei Aktivierung nicht leere Zugangsdaten und
  behalten Sie die auf localhost beschränkte Host-Bindung bei.

## Validierung

Die Maintainer-Validierung besteht aus
einem schnellen statischen/Compose-Prüfpfad und einer vollständigen, anbieterunabhängigen Freigabeprüfung:

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

Die Freigabeprüfung umfasst einen kalten Compose-Erststart, den Lebenszyklus mehrerer Netzwerke und
Sicherungs-/Wiederherstellungsprüfungen, authentifizierte Linux-GUI/Xauthority unter Xvfb, macOS-Startskriptverträge
sowie das synthetische Ledger-Backend. Dies sind automatisierte Prüfungen,
keine Zertifizierung physischer Hosts. Die
[Plattformvalidierung](docs/platform-validation.md)
beschreibt Compose-Pfade für Benutzer und freiwillige physische Prüfungen. Die Freigabeprüfung läuft
lokal über die Repository-Skripte und benötigt keinen gehosteten CI-Runner.

## Abgeschlossene Projektmeilensteine

Die folgenden Meilensteine fassen die abgeschlossenen Entwicklungsphasen bis v1.0 zusammen. Spätere Wartungsaktualisierungen sind im [Änderungsprotokoll](CHANGELOG.md) dokumentiert.

- [x] `v0.1`: Browserzugriff, dauerhafte Wallet-Daten, Tor, das CashFusion-Plugin
  mit ausdrücklich zuschaltbarer automatischer Fusion und dessen historische `testnet4`-Überschreibung.
- [x] `v0.2`: sichere Plugin-Verteilung, Flipstarter Helper, Betrieb ohne Oberfläche und
  optionales passwortauthentifiziertes JSON-RPC, standardmäßig deaktiviert.
- [x] `v0.3`: HTTPS, Formular-/Sitzungsauthentifizierung, fail2ban, ein festes,
  bestehende Daten erhaltendes CashFusion-Erstnutzungsprofil sowie verschlüsselte Sicherungen
  und getestete Wiederherstellung.
- [x] `v0.4`: nativer Linux-X11- und macOS-XQuartz-Desktopzugriff, isolierter Zustand
  für jedes von der festgelegten Electron-Cash-Version unterstützte Netzwerk und ausdrücklich zuschaltbare
  Ledger-Unterstützung auf nativer Linux Docker Engine.
  Betriebsdetails finden Sie unter [Zugriffsmodi und Plattformen](#zugriffsmodi-und-plattformen).
- [x] `v1.0`: Härtung der Laufzeit und des internen RFB, offizielle EC-Oberflächensprachen,
  übersetzte ECD-Anmeldung und englische/spanische Benutzeranleitungen, native helle/dunkle Designs, CashFusion-Gebührenbudget- und Mindest-UTXO-Steuerungen, dauerhafte Websitzungen und sauberes Beenden der Oberfläche mit mehreren Wallets sowie
  Browser-Wiederaufnahme. Details und unterstützte Grenzen beschreiben die [Versionshinweise zu v1.0](CHANGELOG.md#v10) und die
  [Plattformvalidierung](docs/platform-validation.md).

## Projektlinks

- [Projekt-Repository](https://github.com/bchforge/electron-cash-docker)
- [Benutzeranleitung](docs/USER-GUIDE-DE.md)
  — Einrichtung, Sitzungen, Wiederherstellung, Browsertastatur und vollständige CashFusion-Konfiguration.
- [Ohne Guthaben ausprobieren](docs/USER-GUIDE-DE.md#ohne-guthaben-ausprobieren)
- [Änderungsprotokoll](CHANGELOG.md)
- [Plattformvalidierung](docs/platform-validation.md)
- [Sicherheitsrichtlinie](SECURITY.md)
- [Tor-Lieferkette](docs/tor-supply-chain.md)

## Lizenz

MIT. Siehe die [Lizenz](LICENSE). Tor wird unter der BSD-Lizenz mit 3 Klauseln des Tor-Projekts
mit den mitgelieferten Hinweisen verteilt.
