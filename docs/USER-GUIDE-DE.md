# Electron Cash Docker — Benutzeranleitung

<!-- English source SHA-256: 9faa91323017038bd8712bc40e9675d1696ac26b34bd29fe4b75bed325284155 -->

## Was ist Electron Cash Docker?

Mit Electron Cash Docker (ECD) betreiben Sie die Bitcoin-Cash-Wallet
(BCH) Electron Cash 4.4.7 auf einem Computer unter Ihrer Kontrolle. Sie können eine Wallet erstellen oder wiederherstellen,
BCH empfangen sowie Zahlungen prüfen und senden. Docker verpackt die Anwendung mit
ihren Abhängigkeiten; Docker Compose baut und startet die Dienste gemeinsam.

ECD richtet sich an Personen, die Docker installieren, eine Einstellungsdatei bearbeiten und
Terminalbefehle ausführen können und eine einheitliche Wallet-Installation wünschen. Der
übliche Weg ist **Ihr Browser auf demselben Computer**. Er zeigt den tatsächlichen
Electron-Cash-Desktop über noVNC an; Ihre Wallet läuft im Container, nicht im
Browser. Native Desktopfenster und Automatisierung sind optionale Wege.

> [!IMPORTANT]
> Ihre Wallet-Daten bleiben in einem Docker-Volume erhalten, dieses Volume ist aber **keine Sicherung**.
> Bewahren Sie Ihren Wiederherstellungs-Seed offline auf und erstellen Sie separate verschlüsselte Sicherungen. Das Passwort der
> Webanmeldung, das Wallet-Verschlüsselungspasswort und das Sicherungspasswort schützen unterschiedliche
> Dinge. Docker schützt Ihre Wallet nicht vor einem kompromittierten Host oder einem
> Docker-Administrator. Tor und manuelles CashFusion stehen bereit, ohne
> Anonymitätsgarantie.

Diese Anleitung beschreibt v1.0.1. Den Versionsverlauf finden Sie im [Änderungsprotokoll](../CHANGELOG.md).

### Inhaltsverzeichnis

- [Einrichtung auswählen](#einrichtung-auswählen)
- [Installieren, anmelden und erste Wallet erstellen](#installation-und-erster-start)
- [Tägliche Nutzung und Beenden](#tägliche-nutzung-und-beenden)
- [Einstellungen, Privatsphäre und Plugins](#einstellungen-privatsphäre-und-plugins)
- [Sicherung, Wiederherstellung und Wiedergewinnung](#sicherung-wiederherstellung-und-wiedergewinnung)
- [Weitere Zugriffsmodi](#weitere-zugriffsmodi)
- [Fehlerbehebung und Aktualisierung](#fehlerbehebung-und-aktualisierung)
- [Ohne Guthaben ausprobieren](#ohne-guthaben-ausprobieren)
- [Technische Optionen und Grenzen](#technische-optionen-und-grenzen)

## Einrichtung auswählen

Beginnen Sie für eine persönliche Wallet mit **lokalem Browserzugriff**. „Lokal“ bedeutet,
dass Docker und Browser auf demselben Computer laufen: Die standardmäßige Loopback-Adresse
nimmt keine Verbindungen von anderen Computern an. Wählen Sie einen anderen Weg nur,
wenn Sie dessen Möglichkeiten benötigen. Ein entfernter Browser benötigt ausdrücklich konfiguriertes HTTPS.

| Ihre Umgebung oder Aufgabe | Weg |
|---|---|
| Linux, macOS oder Windows mit verfügbarem Docker | Lokaler Browser. Folgen Sie dem [Schnellstart](#installation-und-erster-start). |
| Linux-Desktop mit X11/XWayland | [Natives Fenster](#native-oberfläche-und-ledger) mit der GUI-Compose-Datei |
| macOS-Desktop | [Natives Fenster](#native-oberfläche-und-ledger) mit Docker Desktop und XQuartz |
| Windows-Desktop | Browserzugriff; kein unterstützter nativer Windows-Fenstermodus |
| Ledger-Hardware-Wallet | [Nur native Linux Docker Engine](#native-oberfläche-und-ledger), mit GUI- und Hardwaredateien |
| Automatisierung ohne Fenster | [Headless-Daemon](#headless-und-rpc); JSON-RPC wird separat ausdrücklich zugeschaltet |
| Browser auf einem anderen Computer | [Geschützter Fernzugriff](#lokaler-und-geschützter-fernzugriff) |

Erforderlich ist Docker Engine 20.10 oder neuer. Die Build-Konfiguration benötigt
Docker Compose 2.27 oder neuer.

Die Validierung mit Compose 2.27.0 umfasst Caddy-Builds und den Start mit vorab gebauten Images. Compose 5.3.1 konnte die aktuelle Konfiguration auflösen (zusätzliche Compose-Dateien verwenden
`!reset`). Speicher- und Festplattenbedarf hängen von Plattform und Auslastung ab; planen Sie zusätzliche
Ressourcen für neue Builds ein. Download- und Build-Dauer variieren.
Docker Desktop stellt die Docker-Umgebung für den dokumentierten macOS-Weg
und den Windows-Browserzugriff mit Linux-Containern bereit. XQuartz wird nur
für das native macOS-Fenster benötigt, nicht für den Browser.

Führen Sie Befehle im Repository-Stammverzeichnis aus. Der [Schnellstart](#installation-und-erster-start) verwendet ein POSIX-Terminal
unter Linux/macOS; verwenden Sie unter Windows PowerShell mit dem unten genannten Kopierbefehl oder ein
WSL-/Git-Bash-Terminal mit Docker-Zugriff. Docker-Befehle ohne Shell-Zuweisungen
funktionieren in beiden Terminalarten. Linux-Skripte benötigen weiterhin ihre dokumentierte
Linux-Umgebung; Bash unter Windows macht nicht jeden Linux-Modus unterstützt.

Behalten Sie dasselbe Compose-Projekt und dieselben Zusatzdateien (auch Overlays genannt) für
Start, Stopp, Sicherung und Aktualisierung bei. Wenn Sie vor dem Erstellen einer echten
Wallet erst testen möchten, verwenden Sie den [isolierten `chipnet`-Test](#ohne-guthaben-ausprobieren).

## Installation und erster Start

> [!NOTE]
> Diese Schritte starten die lokale Browseroberfläche auf **`mainnet`**, dem Netzwerk für echtes BCH.
> Folgen Sie für einen Test den isolierten `chipnet`-Anweisungen, statt diese
> Installation in eine Demo umzuwandeln.

1. Beschaffen Sie den Quelltext der Version, die Sie ausführen möchten. Ist Git installiert,
   laden diese Befehle das öffentliche Repository herunter und wechseln in dessen Stammverzeichnis:

   ```bash
   git clone https://github.com/bchforge/electron-cash-docker
   cd electron-cash-docker
   ```

2. Erstellen Sie `.env`, Ihre lokale Einstellungsdatei. **Überspringen Sie diesen Schritt, wenn sie bereits existiert**,
   damit Ihre Einstellungen nicht überschrieben werden. In einem Linux/macOS-POSIX-Terminal:

   ```bash
   cp .env.example .env
   ```

   Verwenden Sie in Windows PowerShell anstelle von `cp`:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Öffnen Sie `.env` in einem lokalen Texteditor und setzen Sie ein starkes, einzigartiges
   `BASIC_AUTH_PASSWORD`. Dies ist das **Passwort für die Webanmeldung**, nicht die Wallet-Verschlüsselung.
   Die Vorlage lässt es leer, daher müssen Sie es vor dem Start festlegen. Schreiben Sie `$$`
   für ein wörtliches `$` in nicht in Anführungszeichen gesetzten Compose-dotenv-Werten. Behalten Sie diese Einstellungen für
   den normalen lokalen Weg bei:

   | Einstellung | Für lokale Nutzung beibehalten |
   |---|---|
   | `NETWORK` | `mainnet` |
   | `CADDY_EDGE_BIND` | `127.0.0.1` |
   | `CADDY_SITE_ADDRESS` | `localhost` |
   | `WALLET_AUTO_CREATE` | `false` — erstellen Sie Ihre Wallet in Electron Cash |
   | `JSONRPC_ENABLED` | `false` |

   Tragen Sie niemals einen Wiederherstellungs-Seed oder ein echtes Wallet-Passwort in `.env`, Befehle oder Protokolle ein.
   Git ignoriert `.env`, sie bleibt aber eine sensible lokale Datei. Schützen Sie sie;
   auch die aufgelöste Compose-Ausgabe kann ihre Geheimnisse enthalten.

4. Bauen und starten Sie (diese Docker-Befehle funktionieren auch in PowerShell):

   ```bash
   docker compose build --pull --no-cache
   docker compose up -d
   docker compose ps
   ```

   Warten Sie, bis die Dienste bereit sind. Der erste Build lädt geprüfte
   Abhängigkeiten herunter und kann länger dauern als spätere Starts.

5. Öffnen Sie **`http://127.0.0.1/`** auf diesem Computer. Geben Sie Ihr Webpasswort ein und
   wählen Sie **Verbinden**; es gibt keinen Benutzernamen. Lassen Sie **Diese Sitzung merken**
   für eine kurze Sitzung deaktiviert oder wählen Sie es nur auf einem vertrauenswürdigen Gerät.
   Anschließend sollten Sie Electron Cash und bei einem neuen Volume dessen Wallet-Assistenten sehen.

   Falls Port 80 belegt ist, setzen Sie `CADDY_HTTP_HOST_PORT=18080` (oder einen anderen freien
   Port), führen Sie erneut `docker compose up -d` aus und öffnen Sie `http://127.0.0.1:18080/`.
   Behalten Sie `CADDY_EDGE_BIND=127.0.0.1` bei. Falls die Seite noch nicht bereit ist, verwenden Sie die
   [Symptomtabelle](#diagnose-nach-symptom).

### Erste Wallet erstellen oder wiederherstellen

Verwenden Sie den Assistenten in **Electron Cash**, nicht das Webanmeldeformular. Geben Sie der
Wallet einen wiedererkennbaren Namen und wählen Sie den passenden Weg:

- **Neue Wallet:** Wählen Sie für eine gewöhnliche persönliche Wallet den Standard-Wallet-Typ
  und erzeugen Sie einen neuen Seed. Schreiben Sie die Wörter in der richtigen Reihenfolge auf Papier oder ein anderes
  Offline-Medium. Bewahren Sie diese Kopie an einem
  privaten, vor Verlust oder Beschädigung geschützten Ort getrennt von diesem Computer auf.
  Schließen Sie die Seed-Prüfung des Assistenten **vor dem Empfang von Guthaben** ab. Wer
  den Seed erhält, kann die Wallet kontrollieren; ein Wallet-Passwort kann einen
  offengelegten Seed nicht ungültig machen.
- **Vorhandene Wallet:** Wählen Sie Wiederherstellen/Importieren und geben Sie Ihren Seed oder
  Ihre Schlüssel auf einem vertrauenswürdigen Computer direkt in das vorgesehene Wallet-Feld ein. Folgen Sie dem
  Assistenten für diesen Wallet-Typ. Falls Sie eine Seed-Erweiterung/Ableitungspassphrase
  verwendet haben, bewahren Sie auch diese auf und geben Sie sie ein; sie ist nicht das Wallet-Verschlüsselungspasswort.
  Ein `.ecd.gpg`-Archiv bietet einen anderen Wiederherstellungsweg:
  Folgen Sie den [Anweisungen zur Archivwiederherstellung](#archiv-wiederherstellen).

Legen Sie vor der Nutzung nennenswerten Guthabens ein Wallet-Verschlüsselungspasswort fest und schließen Sie den
Assistenten ab. Prüfen Sie vor der Wallet-Nutzung Netzwerk und Verbindungsstatus.
Halten Sie Seeds, private Schlüssel und Wallet-Passwörter aus Supportanfragen,
Screenshots, Browser-Zwischenablagen und gemeinsam genutzten Testwerkzeugen heraus. Die Bezeichnungen der Oberfläche
können je nach gewählter Sprache und Wallet-Typ variieren.

Diese Geheimnisse dienen unterschiedlichen Zwecken; behandeln Sie sie nicht als austauschbar:

| Geheimnis | Was es schützt oder wiederherstellt |
|---|---|
| `BASIC_AUTH_PASSWORD` | Zugriff auf den Browserdesktop |
| Wallet-Passwort | Verschlüsselte private Wallet-Daten und von der Wallet autorisierte Vorgänge |
| Wiederherstellungs-Seed | Wiederherstellung der Wallet-Schlüssel; jeder Besitzer kann das Guthaben kontrollieren |
| Passwort des Sicherungsarchivs | Entschlüsselung einer `.ecd.gpg`-Sicherung |

Ein Seed stellt die Schlüssel der zugehörigen Wallet wieder her; er stellt nicht unbedingt
Beschriftungen, andere Metadaten oder Plugin-Einstellungen wieder her. Wallets mit importierten Schlüsseln und reine Beobachtungs-Wallets
haben möglicherweise keinen Wiederherstellungs-Seed: Bewahren Sie die ursprünglichen Wiederherstellungsunterlagen Ihres
Wallet-Typs auf. Behalten Sie zusätzlich zu unabhängigen Offline-Wiederherstellungsunterlagen
auch ein verschlüsseltes Archiv.

## Tägliche Nutzung und Beenden

### BCH empfangen und senden

**Empfangen:** Öffnen Sie die gewünschte Wallet in Electron Cash und verwenden Sie deren Empfangsansicht,
um eine Empfangsadresse zu erhalten. Prüfen Sie das ausgewählte Netzwerk
und teilen Sie dann die Adresse oder ihren QR-Code mit dem Absender. Beobachten Sie den Transaktionsverlauf
auf Eingang und Bestätigungen. Eine Testnetzadresse ist kein Zahlungsziel für `mainnet`.

**Senden:** Verwenden Sie die Sendeansicht von Electron Cash, geben Sie BCH-Adresse und
Betrag des Empfängers ein und prüfen Sie Ziel, Netzwerk, Betrag und Gebühr vor der Freigabe.
Entsperren Sie die verschlüsselte Wallet auf Aufforderung. Wenn Sie beispielsweise eine Rechnung
über `0.001 BCH` bezahlen, prüfen Sie, dass der Betrag in BCH und nicht in einer anderen Anzeigeeinheit angegeben ist.
Prüfen Sie nach dem Senden den Transaktionsverlauf und Bestätigungsstatus.
Das Schließen eines Tabs kann eine bereits übertragene Zahlung nicht stornieren.
Eine reine Beobachtungs-Wallet kann keine Zahlungen signieren: Sie benötigen die zugehörigen privaten
Schlüssel oder ein Signiergerät, nicht nur eine Adresse oder einen öffentlichen Schlüssel.

### Wo Ihre Daten liegen

Das standardmäßige Docker-Volume ist `bchforge-electron-cash-data`: von Docker verwalteter
Speicher, eingehängt unter `/home/electroncash/.electron-cash`. Wallet-Dateien und
Konfiguration bleiben bei Container-Neustart, Neuerstellung und `docker compose down` erhalten.

> [!WARNING]
> Ein dauerhaftes Volume ist keine Sicherung. Verwenden Sie bei echten Daten niemals `down --volumes`.

Verwenden Sie bei der Rückkehr zur Wallet dasselbe Volume und Projekt.

### Browser-GUI-Sitzung beenden und neu starten

Das Schließen eines Browsertabs trennt diesen Browser; es schließt nicht die Wallet.
In Electron Cash 4.4.7 schließen **Datei → Beenden** oder **Strg+Q** das aktuelle Wallet-Fenster.
Beim Schließen eines Fensters bleibt dessen Wallet-Datei erhalten. **Datei → Löschen…** entfernt die ausgewählte
Wallet-Datei nach Bestätigung/Passwortprüfung und Abschlussdialog von Electron Cash;
dies ist kein Weg, ein Fenster zu schließen. Abbruch oder fehlgeschlagenes Löschen
beenden für sich genommen die Sitzung nicht.

Andere offene Wallets, auch minimierte oder verborgene, und aktive Öffnen-/Erstellen-/Wiederherstellen-Dialoge halten die Anwendung am Laufen. Wenn Sie die letzte Wallet schließen und den letzten Assistenten
abschließen oder abbrechen, **stoppt das standardmäßige Browserprojekt**: Electron
Cash, die Webdienste (auth-session, Caddy und fail2ban) sowie Tor. Die noVNC-Seite
meldet das Sitzungsende und beendet die Wiederverbindungsversuche. Unabhängige Headless-/RPC-Projekte laufen weiter; native Modi haben eigene Stoppanweisungen.

Zur Rückkehr führen Sie aus:

```bash
docker compose up -d
```

Lassen Sie denselben Tab geöffnet: Er kann den Desktop automatisch wiederherstellen, solange
Web-Cookie und Serversitzung gültig sind; andernfalls kehrt er zur Anmeldung zurück.
Rechnen Sie nach Bereitschaft mit etwa 35 Sekunden zuzüglich Seitenladezeit für die Wiederaufnahme nach
einem Ausfall. Das Beenden der Oberfläche ist **keine Webabmeldung**. Geschlossene Wallets behalten ihre
Daten; gelöschte Wallets werden nicht neu erstellt. Falls keine verbleibt, bietet der Start den
normalen Öffnen-/Erstellen-Assistenten an.

So stoppen Sie das Projekt im Terminal, ohne Container zu entfernen:

```bash
docker compose stop
```

`docker compose start` startet vorhandene Container. Verwenden Sie nach einer durch die Anwendung beendeten
Sitzung oder einer Einstellungsänderung bevorzugt `up -d`. So entfernen Sie die Container des Projekts,
während seine dauerhaften Volumes erhalten bleiben:

```bash
docker compose down
```

Bei vorübergehenden Verbindungsfehlern wird die Verbindung wiederhergestellt. Ein unerwarteter Wallet-Absturz hat
auf `on-failure:5` begrenzte Wiederholungen; ein ungesunder Status allein löst keinen
automatischen Neustart aus.

### Webanmeldung und Sitzungsdauer

Der Browser speichert ein HTTP-Sitzungs-Cookie; der Server speichert den Sitzungseintrag
getrennt von Ihrer Wallet. Ohne **Diese Sitzung merken** läuft der Zugriff
**nach 30 Minuten ohne Desktopinteraktion** ab, spätestens **24 Stunden**
nach der Anmeldung. Mit dieser Option bleibt der Zugriff bis zu **30 Tage** ab Anmeldung bestehen.

Maus- und Tastaturaktivität auf dem Desktop setzt den Inaktivitätszähler zurück.
Hintergrundprüfungen tun dies nicht.
Aktivität wird höchstens alle 10 Sekunden gemeldet; deshalb kann die Sitzung bis zu
10 Sekunden vor Ablauf von 30 Minuten seit der letzten Interaktion enden. Das Schließen des Tabs, das Beenden von Electron Cash
oder das Stoppen der Container widerruft die Websitzung für sich genommen nicht.

Bei einer temporären Sitzung löscht die Rückkehr zur Stammadresse `/` der Website diese
Sitzung und zeigt das Anmeldeformular. Eine gültige gemerkte Sitzung führt stattdessen zum
Desktop zurück. Der Abmelde-Endpunkt und weitere Ablauf-/Widerrufsregeln stehen in der
[Websitzungsreferenz](#websitzungsreferenz). Eine Änderung des Webpassworts mit
Neuerstellung der Container macht frühere Sitzungen ungültig. Wallet-Sicherungen enthalten keine Websitzungen.
Verlassen Sie sich nicht darauf, dass das Schließen des Browsers ein Cookie entfernt: Manche Browser
stellen Sitzungs-Cookies beim erneuten Öffnen wieder her.

### Eingaben in der Wallet

Klicken Sie vor dem Tippen in das gewünschte Electron-Cash-Feld. Browser-/Systemtastenkürzel
können Tasten abfangen; die noVNC-Werkzeugleiste bietet zusätzliche Tasten und fordert, soweit unterstützt,
eine Bildschirmtastatur an. Prüfen Sie nach Fensterwechseln den Fokus. Informationen zu Tastaturlayouts,
festhängenden Modifikatortasten und virtueller Eingabe finden Sie unter [Browsertastatur](#browsertastatur).
Fügen Sie niemals einen Seed in die Browser-Zwischenablage ein; virtuelle Eingabe schützt nicht
vor einem kompromittierten Computer.

## Einstellungen, Privatsphäre und Plugins

### Sprache und Erscheinungsbild konfigurieren

Electron Cash startet standardmäßig auf Englisch (`EC_LANGUAGE=en_US`). Setzen Sie für eine **neue
Konfiguration** `EC_LANGUAGE` in `.env` auf eine von der festgelegten Electron-Cash-Version unterstützte Sprache.
Alle 38 offiziellen EC-4.4.7-Sprachcodes werden unterstützt;
ein leerer Wert (`EC_LANGUAGE=`) wählt System.
Nur ungültige Codes stoppen den Start vor der Wallet-Initialisierung. Vorhandene Konfigurationen
behalten ihre gespeicherte Einstellung bei, einschließlich System oder eines historisch nicht gesetzten Schlüssels.
Wählen Sie in den Electron-Cash-Einstellungen eine andere Sprache; Änderungen bleiben über Neustarts erhalten und
die ECD-Anmeldung übernimmt sie beim Neuladen ohne Container-Neustart. Regionale
Varianten und Rechts-nach-links-Schrift werden unterstützt; die README und die Benutzeranleitung sind in acht Sprachen verfügbar.
`DARK_MODE=true` wählt das native dunkle Design; fehlend, leer oder `false`
wählt hell und löscht auch eine gespeicherte dunkle Einstellung. Der Parser ignoriert
umgebende Leerzeichen und Groß-/Kleinschreibung; andere Werte als true/false werden abgewiesen.

Erstellen Sie die Container nach Bearbeitung von `.env` mit `docker compose up -d` neu und verwenden Sie gegebenenfalls
dieselben zusätzlichen Compose-Dateien. Ein bloßes `restart` behält die alte
Container-Umgebung bei. Die Sprache initialisiert nur neue Konfigurationen, einschließlich nativer Fenster
und Headless-Modus; das Design wird bei jedem Start angewendet und überschreibt die gespeicherte Designwahl.
Designänderungen in der Oberfläche können für die aktuelle Sitzung bestehen bleiben. Diese Optionen ändern weder
`LANG`, `LC_ALL`, `LANGUAGE` noch die Bedienelemente von noVNC; Headless hat keine Oberfläche. Die Anmeldeseite
folgt der konfigurierten Sprache; siehe [Spracheinstellungen](../README-DE.md#sprache).

### Tor und CashFusion

Tor kann die Offenlegung der IP-Adresse Ihrer Verbindung gegenüber Wallet-Servern verringern.
Es verbirgt keine Wallet-Dateien und schützt keinen kompromittierten Computer.
`USE_TOR=true` leitet konfigurierten Electron-Cash-SPV-Datenverkehr (die Serververbindungen
der Wallet) über `socks5:tor-proxy:9050`. CashFusion verwendet den internen Tor-Endpunkt. Dies leitet **nicht** Ihren Browser, Ihren Host oder sämtliche Plugins durch Tor.
`USE_TOR=false` deaktiviert den SPV-Proxy. Ein gesunder lokaler SOCKS-Endpunkt
garantiert nicht, dass externe Server erreichbar sind.

CashFusion soll die Analyse von Transaktionsverknüpfungen erschweren, indem es
geeignete Coins mit denen anderer Teilnehmer kombiniert. Es ist mit
`CASHFUSION_ENABLED=true` installiert und verfügbar, während
`CASHFUSION_AUTO_FUSE=false` automatische Teilnahme standardmäßig ausgeschaltet lässt.
Beginnen Sie mit den manuellen GUI-Steuerungen; verschlüsselte Wallets benötigen weiterhin ihr normales
Entsperren. Setzen Sie `CASHFUSION_ENABLED=false`, um das Plugin zu deaktivieren.
Weder Server noch geeignete Coins, abgeschlossene Runden oder Anonymität werden garantiert. Fusionsdienste
in Testnetzen können fehlen; der nachfolgende `chipnet`-Test darf keine Runde starten.

Anfangseinstellungen ergänzen nur fehlende Werte: Ihre GUI-Änderungen bleiben bei Neustarts erhalten,
wie Sprachentscheidungen, aber anders als Designentscheidungen. Das Anfangsprofil verwendet Tiefe 3
und eine anzahlbasierte Auswahl mit Ziel 10 Coins; dies verspricht weder eine abgeschlossene Runde
noch eine endgültige Coin-Anzahl. Automatische Teilnahme bleibt aus. Verwenden Sie die
[CashFusion-Referenz](#cashfusion-steuerungen), wenn Sie Auswahlverfahren, vorgemerkte
Runden oder separate Gebühren-/Input-Grenzen ändern. Ungültige Einstellungen stoppen den Start vor
Konfigurationsänderungen.

### Das richtige Netzwerk wählen

Behalten Sie für echtes BCH `NETWORK=mainnet` bei. Andere Netzwerke speichern Wallet- und
Konfigurationsdaten getrennt im Volume; ein Netzwerkwechsel kann daher eine
andere oder leere Wallet zeigen. Setzen Sie `NETWORK` in `.env` und erstellen Sie die Container mit denselben
Modusdateien neu. Sichern und wiederherstellen müssen Sie mit dem passenden Netzwerk. Die
[Netzwerkreferenz](#netzwerke-und-lebenszyklus) nennt unterstützte Netzwerke und
Einschränkungen; der [isolierte `chipnet`-Test](#ohne-guthaben-ausprobieren) ist der Weg
zum Üben ohne Guthaben.

### Plugins

Der mitgelieferte **Flipstarter Helper** ist als Qt-Desktop-Plugin verfügbar; er ist
keine Headless-Flipstarter-Schnittstelle. Plugins werden beim Build und Start geprüft,
nicht während der Nutzung heruntergeladen. Das Ändern eines mitgelieferten Plugins erfordert eine Quelltextprüfung
und einen neuen Build; siehe [Plugin-Herkunft](#plugin-herkunft).

## Sicherung, Wiederherstellung und Wiedergewinnung

Verwenden Sie den Seed oder die ursprünglichen Schlüssel, um Wallet-Schlüssel wiederzugewinnen; verwenden Sie ein verschlüsseltes
Archiv, um gespeicherte Wallet-Dateien und Metadaten des ausgewählten Netzwerks wiederherzustellen.
Keines ersetzt das andere. Bewahren Sie Archive auf separatem sicherem Speicher
abseits des Docker-Hosts auf und das Archivpasswort getrennt davon.
**Testen Sie die Wiederherstellung in einer isolierten Bereitstellung, bevor Sie sich auf eine Sicherung verlassen.**

Das Archiv umfasst den Wallet-Zustand des ausgewählten Netzwerks, nicht die gesamte Installation.
Bewahren Sie Ihre `.env` und Bereitstellungseinstellungen anderweitig sicher auf; RPC-Zugangsdaten
werden aus der archivierten Konfiguration entfernt und der Webauthentifizierungsspeicher ist nicht enthalten.

Der Linux-Wrapper ist `scripts/backup.sh`; unter Windows gibt es `scripts/backup.ps1`.
Der POSIX-Wrapper wurde unter Linux validiert. Seine Berechtigungsprüfung mit GNU `stat -c`
bedeutet, dass die Wiederherstellung auf einem macOS-Host kein nachgewiesener Wrapper-Pfad ist; macOS-Desktopunterstützung bedeutet keine Unterstützung für den Sicherungs-/Wiederherstellungs-Wrapper.

Beide Wrapper benötigen Docker/Compose, das gebaute Wallet-Image und ein vorhandenes
ausgewähltes Wallet-Volume. Stimmen Sie `COMPOSE_FILE`,
`COMPOSE_PROJECT_NAME`, `ECD_WALLET_VOLUME` und `NETWORK` auf Ihre Bereitstellung ab, einschließlich zusätzlicher
Modusdateien. Das Hilfsimage wird zuerst über Host-`IMAGE`, dann
`ELECTRON_CASH_IMAGE` und danach `electron-cash:<EC_VERSION>` ausgewählt; es wählt nicht automatisch
`ECD_HW_IMAGE`. Setzen Sie für Ledger-Sicherungen zusätzlich zum Beibehalten der GUI-/Hardwaredateien Host-`IMAGE` auf Ihr gebautes Hardware-Image. `BACKUP_DIR` und `IMAGE` sind
Wrapper-Umgebungsvariablen: Setzen Sie sie im Terminal, nicht nur in `.env`.
Lassen Sie keine andere Bereitstellung in dasselbe Wallet-Volume schreiben.

### Sicherung erstellen

1. Schließen Sie laufende Wallet-Vorgänge ab. Wählen Sie im Repository-Stammverzeichnis einen neuen Archivnamen
   (Buchstaben, Ziffern, `.`, `_`, `-`; keine Pfade oder `..`):

   ```bash
   ./scripts/backup.sh backup wallet-copy
   ```

   Alternative für Windows PowerShell:

   ```powershell
   .\scripts\backup.ps1 backup wallet-copy
   ```

2. Geben Sie bei den Abfragen ein starkes Archivpasswort ein und bestätigen Sie es. Übergeben Sie es nicht
   als Argument oder Umgebungsvariable. Das Skript stoppt Electron Cash vorübergehend,
   falls es läuft, um eine konsistente Kopie anzulegen, und versetzt den Dienst bei Erfolg in seinen
   vorherigen Zustand zurück. War er gestoppt, bleibt er gestoppt. Prüfen Sie gemeldete
   Neustartfehler: Ein fertiges Archiv bedeutet nicht, dass der Dienst neu gestartet wurde.
3. Prüfen Sie die Erfolgsmeldung und bewahren Sie **`backups/wallet-copy.ecd.gpg`** auf.
   `BACKUP_DIR` ändert das Ziel; verwenden Sie einen absoluten Host-Verzeichnispfad.
   Ein vorhandenes Archiv wird nicht überschrieben.
   Kopieren Sie die verschlüsselte Datei auf einen anderen Rechner; sie verwendet AES-256-GPG-Verschlüsselung und enthält
   das ausgewählte Netzwerk, ein Manifest und Datei-Hashes.

Wählen Sie beispielsweise für eine Headless-Linux-Bereitstellung dieselben Modusdateien:

```bash
COMPOSE_FILE=docker-compose.yml:docker-compose.headless.yml ./scripts/backup.sh backup wallet-copy
```

Setzen Sie unter Windows `COMPOSE_FILE` in der Umgebung mit dem Windows-Dateilistenseparator `;`
und `COMPOSE_PROJECT_NAME` passend zur Bereitstellung, bevor Sie den
PowerShell-Wrapper verwenden. Behalten Sie auch bei anderen Modi deren vollständige Dateiliste bei.

Beispielsweise für ein Headless-Projekt namens `my-wallet` in Windows PowerShell:

```powershell
$env:COMPOSE_FILE = 'docker-compose.yml;docker-compose.headless.yml'
$env:COMPOSE_PROJECT_NAME = 'my-wallet'
.\scripts\backup.ps1 backup wallet-copy
```

Verwenden Sie Ihren tatsächlichen Projektnamen, nicht den Beispielnamen, und behalten Sie diese Auswahl zur
Wiederherstellung bei. Sie bleibt in diesem Terminal gesetzt; öffnen Sie ein neues Terminal oder löschen Sie sie,
bevor Sie mit einer anderen Installation arbeiten.

### Archiv wiederherstellen

**Die Wiederherstellung ersetzt den aktuellen Wallet-Zustand des ausgewählten Netzwerks.** Sie ist nicht
der nächste Schritt nach jeder Sicherung. Üben Sie zuerst in einer isolierten temporären
Bereitstellung mit sauberem, initialisiertem Volume ohne echte Wallet; stellen Sie sicher, dass deren
Volume, Projekt, Images und Ports nicht mit Ihrer aktiven Einrichtung überlappen. Behalten Sie dasselbe
Archivnetzwerk bei und verwenden Sie ein Image mit **derselben im Archiv vermerkten Electron-Cash-Version**.
Die Skripte prüfen
Archivformat, Netzwerk und Hashes; sie sind keine beliebigen Wallet-Formatkonverter.

1. Bewahren Sie vor dem Ersetzen vorhandener Daten eine aktuelle Sicherung auf. Legen Sie das Archiv in
   `backups/` (oder dem gewählten `BACKUP_DIR`) ab und prüfen Sie Bereitstellung, Volume,
   Netzwerk und Moduseinstellungen. Daten anderer Netzwerke bleiben erhalten.
2. Führen Sie nur den Wiederherstellungsbefehl für Ihren Host aus:

   ```bash
   ./scripts/backup.sh restore wallet-copy
   ```

   Alternative für Windows PowerShell:

   ```powershell
   .\scripts\backup.ps1 restore wallet-copy
   ```

3. Lesen Sie die Überschreibwarnung, bestätigen Sie nur bei korrektem Ziel und geben Sie
   das Archivpasswort ein. Abbruch, falsches Passwort, ungültiges Archiv oder
   abweichendes Netzwerk müssen vorhandene Wallet-Daten unverändert lassen. Das Skript
   prüft vor dem Ersetzen und sichert das aktuelle Volume für die Rücksetzung.
4. Prüfen Sie das Ergebnis. Lief Electron Cash, startet der Wrapper es neu und
   prüft Start/Gesundheitsstatus. **War es gestoppt, bleibt es gestoppt**; in diesem Fall gibt es
   keine erzwungene Start-/Gesundheitsprüfung. Starten Sie den gewünschten Modus selbst, wenn
   Sie bereit sind, mit `docker compose up -d` und denselben Projekt- und Modusdateien und
   prüfen Sie die wiederhergestellte Wallet samt Metadaten in Electron Cash. Ein Wallet-Verschlüsselungspasswort kann nach Entschlüsselung des Archivs weiterhin erforderlich sein.

> [!WARNING]
> Schlagen das Ersetzen oder der anschließende Start fehl, versucht der Wrapper den gesicherten
> Zustand wiederherzustellen. Kann die Rücksetzung nicht abgeschlossen werden, behält er das Wiederherstellungs-Volume
> und den offenen Vorgangseintrag und meldet einen Fehler. Bewahren Sie beide sowie bereinigte Protokolle auf;
> löschen Sie keine Volumes, verwerfen Sie den offenen Eintrag nicht und wiederholen Sie das Ersetzen nicht blind.
> Beim nächsten Aufruf prüft der Wrapper auf eine unterbrochene Wiederherstellung und
> versucht vor dem Fortfahren die Wiederherstellung. Ein erfolgreich erstelltes Archiv allein
> beweist nicht, dass Sie es wiederherstellen können.

## Weitere Zugriffsmodi

Verwenden Sie diese Wege für Fernzugriff, ein natives Fenster, Hardware oder
Automatisierung. Schließen Sie zuerst die `.env`-Einrichtung ab und bauen Sie die benötigten Images. Entfernen Sie vor
Moduswechseln die Container des aktuellen Modus mit dessen normalem `down`
(ohne `--volumes`) und starten Sie dann den neuen Modus. Behalten Sie die vollständige Compose-Dateiliste
für Start, Stopp, Sicherung und Aktualisierung bei. Lassen Sie niemals zwei Wallet-Prozesse auf
dasselbe Volume zugreifen und aktivieren Sie in einer nativen/Headless-Bereitstellung keine Webdienstprofile.

### Lokaler und geschützter Fernzugriff

Standardwerte sind `CADDY_EDGE_BIND=127.0.0.1`, HTTP-Port 80, HTTPS-Port 443 und
`CADDY_SITE_ADDRESS=localhost`. Lokales HTTP leitet nicht um; lokales HTTPS verwendet
Caddys interne Zertifizierungsstelle und benötigt entsprechendes Browser-/Betriebssystemvertrauen.
Verwenden Sie `CADDY_HTTP_HOST_PORT` / `CADDY_HTTPS_HOST_PORT` bei Host-Portkonflikten.
Es gibt keine unterstützte direkte `NOVNC_BIND`/`NOVNC_HOST_PORT`-Zuordnung.

> [!WARNING]
> Fernzugriff erfordert die eigenständige Verwaltung von Domain, Firewall und Zertifikaten.

1. Verwenden Sie ein starkes einzigartiges `BASIC_AUTH_PASSWORD`; behalten Sie Sitzungsschutz und fail2ban bei.
2. Setzen Sie `CADDY_SITE_ADDRESS=wallet.example.com` (nur Domain),
   `CADDY_TLS_MODE=auto`, `CADDY_EDGE_BIND=0.0.0.0` und Hostports 80/443.
3. Konfigurieren Sie selbst DNS-A/AAAA-Einträge der Domain und eingehendes TCP 80/443.
   Die Ausstellung öffentlicher Zertifikate hängt von DNS, Erreichbarkeit und der Zertifizierungsstelle
   ab. Erstellen Sie das Projekt nach der Konfigurationsänderung neu.
4. Prüfen Sie von einem unabhängigen Client gültiges HTTPS und HTTP-zu-HTTPS-Umleitung,
   die Ablehnung nicht authentifizierter Ressourcen/WebSocket-Verbindungen und zeitweilige
   fail2ban-Sperren, ohne einen anderen Client zu sperren.
5. Veröffentlichen Sie niemals internes VNC 5900/noVNC 6080 oder unauthentifiziertes RPC. Beschränken Sie RPC
   auf Loopback. Deaktivieren Sie nicht die Zertifikatsprüfung und ändern Sie nicht leichtfertig
   vertrauenswürdige Proxybereiche; beliebige weitergeleitete Header belegen keine Clientidentität.

Caddy prüft die Websitzung, bevor geschützter Desktop-Datenverkehr weitergeleitet wird. Die
historische Bezeichnung Basic Auth bedeutet nicht, dass ein Benutzername oder ein browsernativer
Basic-Auth-Dialog erforderlich wäre. Fail2ban verwendet standardmäßig fünf Fehler in 600 Sekunden
und eine Sperre von 3600 Sekunden; Loopback wird ignoriert. Passive GUI-Status-401-Antworten sind keine
Passwortrateversuche. Bei unterstützten Proxys können Sperren logisch in Caddy erfolgen,
statt als DROP von Paketen der IP des endgültigen Clients.

### Native Oberfläche und Ledger

**Natives Linux-Fenster.** Verwenden Sie einen lokalen authentifizierten X11/XWayland-Desktop.
`DISPLAY` kennzeichnet das Display; Xauthority ist das private Cookie, das Zugriff
ermöglicht. Lassen Sie das Host-Cookie an seinem normalen Ort (`XAUTHORITY`, falls gesetzt).
Der Helfer kopiert es in ein privates schreibgeschütztes Laufzeit-Volume. Verwenden Sie weder
`xhost +` noch Änderungen der Host-Cookie-Eigentümerschaft. Nach dem Bauen der Basisimages:

```bash
test -n "$DISPLAY" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

Sie sollten ein natives Electron-Cash-Fenster ohne noVNC/Webdienste erhalten.
Stoppen Sie mit denselben Dateien, bevor Sie zum Browsermodus zurückkehren:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
```

**Natives macOS-Fenster.** Installieren/starten Sie Docker Desktop und XQuartz. Das Startskript
benötigt Compose **2.24.4+** für seine erzeugte `!override`-Datei. Außerdem benötigt es
Host-Python 3 und XQuartz-`xauth` im PATH Ihrer Shell
(normalerweise `/opt/X11/bin`) sowie die üblichen macOS-Werkzeuge. Entfernen Sie Container/Netzwerk des aktuellen
Modus mit dessen normalem `down`, ohne Volumes zu löschen:
Das Startskript verweigert ein Projekt, das diese Ressourcen bereits besitzt.
Führen Sie auf **Intel** nach dem Bauen des Basis-Wallet-Images aus:

```bash
bash scripts/mac-gui.sh
```

Wählen Sie auf **Apple Silicon** ausdrücklich die unterstützten Image-Plattformen: Wallet
`linux/amd64` unter Emulation und Tor `linux/arm64`. Das Startskript akzeptiert eine
validierte `ECD_PLATFORM_OVERRIDE`-Datei; es wählt diese Plattformen nicht automatisch
aus. Dieses POSIX-Beispiel erstellt eine temporäre Datei, baut das passende
Wallet-Image, führt das Startskript aus und entfernt die temporäre Datei beim Beenden:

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

Das Startskript verwaltet temporäre Display-Cookies/Listener-Einstellungen und stellt beim Beenden die
vorherigen Einstellungen wieder her. Schließen Sie Assistenten ab oder brechen Sie sie ab und schließen Sie das letzte Wallet-Fenster, um das im Vordergrund laufende Startskript zu beenden;
es entfernt seine Container und behält die Wallet-Volumes bei. Dies ist lokaler Desktopzugriff,
kein öffentliches X11. Tors natives arm64-Image vermeidet dessen seccomp-Einschränkungen unter amd64-Emulation;
deaktivieren Sie die Sandbox nicht als Umgehung.
Die [Plattformvalidierung](platform-validation.md) beschreibt beobachtete Konfigurationen,
native Architekturgrenzen und SSH-Display-Anweisungen für Maintainer.

**Ledger.** Verwenden Sie ausschließlich native Linux Docker Engine, die GUI-Datei und
`docker-compose.hw.yml`. Setzen Sie `HW_USB_GID` auf die Gruppe, der der Ledger-USB-Geräteknoten auf dem Host gehört, und richten Sie die nötigen Host-Geräteberechtigungen ein; siehe
[Plattformvalidierung](platform-validation.md#ledger--native-linux).

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml build --pull --no-cache electron-cash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml up -d
```

Entsperren Sie das Gerät und öffnen Sie dessen BCH-App **auf dem Gerät**. Geben Sie seine PIN oder
seinen Seed niemals in Browser, Terminal oder Protokolle ein. Nur das Hardware-Wallet-Image erhält
USB-Zugriff; es benötigt keinen privilegierten Container. Das Backend filtert Ledger-Kennungen, aber die Zusatzdatei gibt den Linux-USB-Bus des Hosts frei, nicht nur
ein Gerät. Halten Sie unbeteiligte sensible USB-Geräte von diesem Pfad fern. Es besteht kein Anspruch auf
Kompatibilität mit allen Modellen, andere Hardware-Wallet-Backends, Ledger-Unterstützung unter Docker
Desktop oder eine Zertifizierung der Transaktionssignierung.

### Headless und RPC

Headless führt den Daemon ohne Desktop aus und richtet sich an Betreiber, die mit
Wallet-CLI-Nutzung vertraut sind. Starten Sie ihn nach dem Build und warten Sie auf Gesundheit/Bereitschaft:

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
docker compose -f docker-compose.yml -f docker-compose.headless.yml exec --user 10001:10001 electron-cash /opt/electroncash-venv/bin/electron-cash daemon status
```

Fügen Sie für ein anderes Netzwerk als `mainnet` dessen CLI-Flag, etwa `--chipnet`, vor
`daemon status` ein. Xvfb/Openbox/RFB/websockify werden nicht gestartet. Die Basiskonfiguration
benötigt weiterhin `BASIC_AUTH_PASSWORD` zur Compose-Interpolation, obwohl die Webdienste
nicht starten. Echte verschlüsselte Wallets müssen vom Betreiber geladen/entsperrt werden;
`WALLET_AUTO_CREATE` ist eine Testfunktion ausschließlich für temporäre Wallets auf `chipnet`, keine
Einrichtungsmethode für den Produktivbetrieb. Warten Sie vor CLI-Vorgängen auf Bereitschaft: Verfrühte
Befehle können während der Initialisierung Upstream-Konfiguration schreiben. Start und
Gesundheitsprüfungen selbst verwenden einen schreibgeschützten lokalen Daemon-Ping.

JSON-RPC ermöglicht die Wallet-Steuerung durch Automatisierung. Es ist standardmäßig deaktiviert
(`JSONRPC_ENABLED=false`) und benötigt **eigene**, nicht leere `JSONRPC_USER` und
`JSONRPC_PASSWORD` in `.env`. Nur die ausdrückliche RPC-Datei aktiviert und veröffentlicht es:

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml -f docker-compose.rpc.yml up -d
```

Die Host-Bindung ist `127.0.0.1:50001`; `JSONRPC_HOST_PORT` ändert den Hostport
und `JSONRPC_PORT` den internen Port. Auch der interne Daemon erfordert Passwortauthentifizierung.
Halten Sie Zugangsdaten aus URLs, Shell-Verlauf und gemeinsam genutzten Protokollen heraus.
Native GUI- und RPC-Dateien lassen sich nicht kombinieren. Veröffentlichen Sie niemals Signier-/Automatisierungsbefugnisse;
stoppen Sie nach Abschluss mit derselben vollständigen Dateiliste.

## Fehlerbehebung und Aktualisierung

Builds verwenden Ubuntu 24.04 und signierte Ubuntu-Repositories. Neue Builds laden das
aktuelle 24.04-Basisimage.
Betriebssystem-Paketrevisionen können sich durch Sicherheitsaktualisierungen ändern; getrennte
Builds sind daher nicht unbedingt byteidentisch. Kritische Anwendungsquellen und
direkte Python-Abhängigkeiten bleiben festgelegt und geprüft; prüfen Sie vor Nutzung jedes Builds dessen
Paketinventar und Sicherheitsbefunde.

Aktualisierungsüberwachung und ihre Grenzen sind in der [Sicherheitsrichtlinie](../SECURITY.md) beschrieben;
Warnungen erfordern eine menschliche Prüfung vor Änderungen an festgelegten Quellen oder Image-Digests.

Falls das Limit der anonymen GitLab-API die Sicherheitsprüfung blockiert, kann ein Betreiber,
dessen `glab` bereits bei GitLab authentifiziert ist, die Freigabeprüfung optional mit
dessen vorhandenem Token in der Befehlsumgebung ausführen. Deaktivieren Sie zuerst Shell-Tracing und
schreiben Sie das Token nicht in `.env`, Protokolle oder Berichte:

```bash
GITLAB_TOKEN="$(glab config get token --host gitlab.com)" ./scripts/ci.sh gate
```

Authentifizierung ist optional und ersetzt nicht die erforderliche Quelltextprüfung und menschliche
Sicherheitsprüfung.

### Aktualisieren ohne Verlust von Wallet-Daten

1. Erstellen Sie vor dem Aktualisieren eine verschlüsselte Sicherung und prüfen Sie die Wiederherstellung.
2. Beschaffen Sie die gewünschte geprüfte Version. Vergleichen Sie die neue `.env.example` mit
   Ihrer `.env`, ohne Geheimnisse zu überschreiben; prüfen Sie Versions-/Hash-Einträge und Image-Auswahl. Prüfen Sie die aufgelöste Compose-Konfiguration lokal und entfernen Sie vertrauliche Daten vor der Weitergabe.
3. Schließen Sie offene Wallet-Vorgänge ab und stoppen Sie die aktuelle Bereitstellung mit
   `docker compose stop` und deren vollständiger Modusdateiliste. Bewahren Sie `.env`, Wallet-Daten und dauerhafte Volumes. Bauen Sie die Images neu und erstellen Sie die Container mit
   genau **demselben Compose-Projekt und denselben Modusdateien** neu. Für den Standardmodus:

   ```bash
   docker compose --env-file .env config --images
   docker compose build --pull --no-cache
   docker compose up -d
   ```

4. Öffnen Sie die Wallet, prüfen Sie Netzwerk und Daten und melden Sie sich bei Bedarf erneut an.

Behalten Sie beim Update v1.0 → v1.0.1 `.env`, das Compose-Projekt und
dauerhafte Volumes bei. Vergleichen Sie `EC_VERSION`, `EC_COMMIT` und `EC_ARCHIVE_SHA256`,
`NOVNC_VERSION`, `NOVNC_COMMIT` und `NOVNC_ARCHIVE_SHA256` sowie jedes
Paar `CADDY_VERSION`/`CADDY_ARCHIVE_SHA256` und `TOR_VERSION`/`TOR_SOURCE_SHA256`
mit der geprüften `.env.example`; aktualisieren Sie zusammengehörige Festlegungen gemeinsam vor dem
Neubau. Speichern Sie eine separate verschlüsselte Sicherung sowie den vorherigen geprüften Quelltext
und die Einstellungen, damit Wiederherstellung oder Rücksetzung die frühere Version verwenden können. Entfernen Sie
keine Volumes. Prüfen Sie nach Aktualisierung oder Rücksetzung Start, Netzwerk und Wallet-Daten.

Der unterstützte Weg v0.4 → v1.0 benötigt **keine Wallet-Dateikonvertierung**. Vorhandene
Plugin-/Fusion-Einstellungen und die Eigentümerschaftsmarkierung bleiben erhalten; es existiert keine Zwischenversion.
Änderungen an Umgebungseinstellungen werden bei Neuerstellung wirksam.
Das Upgrade von rein speicherbasierter Webauthentifizierung erfordert das Laden des neuen
Clients und eine frische Anmeldung: Verlorene rein speicherbasierte Sitzungen lassen sich nicht wiederherstellen.
Verwenden Sie zum Aktualisieren niemals `down --volumes`.

### Diagnose nach Symptom

Beginnen Sie mit `docker compose ps` und `docker compose logs`, jeweils mit denselben
Modusdateien wie Ihre Bereitstellung. Teilen Sie nur bereinigte Protokolle, niemals `.env`, Seeds,
Wallet-Dateien, Authentifizierungsdatenbanken oder Zugangsdaten.

| Symptom | Erste Prüfung und nicht destruktiver nächster Schritt |
|---|---|
| Anmeldung abgelehnt oder Zugriff verweigert | Prüfen Sie Hostnamen, Cookie-/Sitzungsablauf und Passwort-Escaping in `.env` (`$$`). Erstellen Sie nach Einstellungsänderungen die Container mit `up -d` neu; melden Sie sich erneut an. Ein 403 kann ein Herkunftsrichtlinienfehler sein, nicht ein falsches Passwort. |
| Seite kann keine Verbindung herstellen | Prüfen Sie Dienstbereitschaft und gewählten HTTP-Port. Ändern Sie bei Konflikten die Edge-Hostports; veröffentlichen Sie noVNC nicht direkt. |
| Meldung zum Sitzungsende oder leerer Desktop | Wenn letztes Fenster/Assistent beendet wurde, verwenden Sie `up -d` und lassen Sie den Tab offen. Prüfen Sie andernfalls Wallet-Protokolle auf Absturz oder Startfehler; löschen Sie keine Daten. |
| Tor gesund, aber Wallet offline | Prüfen Sie Tor-Protokolle und die Erreichbarkeit externer Netzwerke/Server. Lokale SOCKS-Bereitschaft belegt keine Internetverbindung. Teilen Sie zur Diagnose niemals Seeds. |
| Leere Wallet oder falsches Netzwerk | Prüfen Sie `NETWORK` und geerbte Shell-Variablen; wählen Sie das gewünschte Netzwerk und erstellen Sie Container neu, bevor Sie eine Wiederherstellung erwägen. Andere Netzwerke haben getrennten Zustand. |
| Sicherung oder Wiederherstellung schlägt fehl | Prüfen Sie gewähltes Volume/Netzwerk/Modus, Archivpfad und Passwortabfragen. Bewahren Sie offene Wiederherstellungseinträge/Snapshots auf; folgen Sie dem gemeldeten Rücksetzungsergebnis, statt Volumes zu löschen. |
| Natives Fenster öffnet nicht | Prüfen Sie unter Linux `DISPLAY`, Xauthority und lokales X11/XWayland. Prüfen Sie unter macOS Docker Desktop, XQuartz und Startskriptausgabe; verwenden Sie die [Plattformvalidierungsanleitung](platform-validation.md), nicht `xhost +` oder deaktiviertes seccomp. |
| Tastaturlayout oder Tastenkürzel funktionieren nicht | Fokussieren Sie das Feld, verwenden Sie noVNC-Zusatztasten/virtuelle Eingabe oder wählen Sie den nativen Modus; siehe [Browsertastatur](#browsertastatur). |
| Ungültige Sprach-/Design-/Fusion-/Netzwerkeinstellung | Korrigieren Sie `.env` und erstellen Sie die Container neu. Der Start weist ungültige Werte zurück, statt still eine andere Einstellung zu wählen. |

### Nur Webauthentifizierung zurücksetzen

Verwenden Sie diesen fortgeschrittenen Wiederherstellungsschritt erst, nachdem Sie ein Problem mit dem
Websitzungsspeicher erkannt haben. Ist er beschädigt, nicht lesbar, nicht beschreibbar oder nicht unterstützt,
verweigert die Authentifizierung den Zugriff, statt ihn zu ersetzen oder auf Arbeitsspeicher zurückzufallen.
Wallet-Daten sind getrennt. Siehe [Steuerungen für Webzugriff und Wiederherstellung](../SECURITY.md#web-access-and-recovery-controls).

Ermitteln und prüfen Sie in einer POSIX-Shell mit Host-Python 3 das **genaue** Auth-Volume
dieser Bereitstellung und stoppen/entfernen Sie deren Container ohne Löschen von Volumes:

```bash
AUTH_VOLUME="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["volumes"]["auth-session-data"]["name"])')"
docker compose down
docker volume inspect "$AUTH_VOLUME"
```

Prüfen Sie, dass der untersuchte Name ausschließlich zum Authentifizierungsspeicher dieser Bereitstellung
gehört. Entfernen Sie erst dann genau dieses Volume und erstellen Sie die Container neu:

```bash
docker volume rm "$AUTH_VOLUME"
docker compose up -d
```

Benutzer müssen sich erneut anmelden. Entfernen Sie keine Wallet-/Tor-Volumes und verwenden Sie nicht
`down --volumes`. Halten Sie Authentifizierungsdatenbanken aus Protokollen und geteilten Paketen heraus.

## Ohne Guthaben ausprobieren

Erkunden Sie den Browserdesktop mit einer separaten temporären Quelltextkopie und einer neuen,
ungedeckten `chipnet`-Wallet. Importieren Sie niemals eine echte Wallet, einen Seed oder private Schlüssel;
senden Sie kein Guthaben und veröffentlichen Sie keine Finanzierungsadresse.

1. Folgen Sie den [Voraussetzungen](#einrichtung-auswählen). Erstellen Sie **vor dem Bauen oder Starten**
   `.env` in der temporären Kopie nur, wenn sie fehlt, und setzen Sie ein einzigartiges
   `BASIC_AUTH_PASSWORD` (`$$` für wörtliches `$`), `NETWORK=chipnet`,
   `ECD_WALLET_VOLUME=ecd-v1-demo-wallet` und `ECD_TOR_VOLUME=ecd-v1-demo-tor`.
   Behalten Sie `MODE=novnc`, `USE_TOR=true`, `CASHFUSION_AUTO_FUSE=false`,
   `WALLET_AUTO_CREATE=false` und `JSONRPC_ENABLED=false` bei. Verwenden Sie nur die Basis-Compose-Datei ohne native/RPC-Dateien.
2. Behalten Sie `CADDY_EDGE_BIND=127.0.0.1` und `CADDY_SITE_ADDRESS=localhost` bei. Wählen Sie
   freie Hostports, etwa `CADDY_HTTP_HOST_PORT=18080` und
   `CADDY_HTTPS_HOST_PORT=18443`. Geben Sie allen fünf Image-Ausgaben unbenutzte, nur für die Demo bestimmte
   lokale Tags über `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`,
   `CADDY_IMAGE` und `FAIL2BAN_IMAGE`.
3. Prüfen Sie, dass Projekt `ecd-v1-demo`, beide ausdrücklichen Volumenamen, alle projektpräfixierten
   Volumes, Image-Tags und Ports unbenutzt sind; wählen Sie bei Belegung andere Namen/Ports.
   Verwenden Sie eine Shell ohne geerbte Compose-/Laufzeiteinstellungen: Shell-Variablen
   überschreiben `.env`. Prüfen Sie das aufgelöste Modell lokal (es enthält das Passwort;
   teilen Sie es nicht). Bestätigen Sie ausschließlich `chipnet`, Loopback-Ports und temporäre Ressourcen:

```bash
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo config
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo build --pull --no-cache
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo up -d
```

Öffnen Sie `http://127.0.0.1:18080/` (an Ihren gewählten Port anpassen), melden Sie sich an und erstellen Sie
die neue `chipnet`-Wallet interaktiv. Testen Sie Tastatur, Sprache/Design und
das Schließen/Wiederöffnen der Anwendung. Wiederholen Sie zum Neustart oder Neuerstellen denselben
begrenzten `up -d`-Befehl. Halten Sie Seeds und Passwörter geheim. Externe Testdienste
können nicht verfügbar sein; das Prüfen von CashFusion-Einstellungen belegt keine
Fusion auf `chipnet`, und **dieser Test darf keine Runde starten**.

Stoppen Sie mit `docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo down`.
Wiederholen Sie erst nach Bestätigung, dass **jedes aufgelöste Volume ausschließlich zu diesem
temporären Test gehört**, diesen Befehl mit `--volumes`, um dessen Daten zu löschen.
Behalten Sie dieselbe `.env`, Compose-Datei und dasselbe Projekt bei. Wenden Sie diese Bereinigung niemals auf echte
Wallet-Ressourcen an und verwenden Sie kein globales Docker-Prune.

## Technische Optionen und Grenzen

Verwenden Sie diesen Abschnitt, wenn Sie genaue Konfiguration oder Sitzungsverhalten benötigen.
Für den Alltag genügen die Einstellungen im [Schnellstart](#installation-und-erster-start).

### Browsertastatur

noVNC leitet normalen Text und Bearbeitungstasten weiter, aber Browser oder Betriebssystem
können Tastenkürzel etwa zum Anwendungswechsel oder Fokussieren der
Adressleiste abfangen. Verwenden Sie die Zusatztasten-Schaltflächen für Strg/Alt und Strg-Alt-Entf. Prüfen
Sie den Fokus nach Fensterwechseln und lösen Sie nach Fokusverlust festhängende Modifikatortasten.

Die Tastaturschaltfläche fordert über ein verborgenes Textfeld die Bildschirmtastatur Ihres Geräts/Browsers
an. Sie ist kein anklickbares Tastaturraster; Desktopbrowser zeigen möglicherweise
keine Bildschirmtastatur. Text gelangt in das entfernte Feld; Sondertasten verwenden die
Werkzeugleiste. Layouts, Tottasten und Eingabemethoden (IME) variieren. Testen Sie virtuelle Texteingabe
oder ein unterstütztes natives Fenster, wenn Ihr Layout nicht gut funktioniert. Fügen Sie niemals einen
Seed in die Browser-Zwischenablage ein. Eine virtuelle Tastatur schützt weder vor
Bildschirmaufzeichnung noch vor jedem Keylogger. Unterstützung umfasst erprobte Browser-/Gerätekombinationen,
keine universelle IME-Kompatibilität; diese Steuerungen gelten nicht für
native oder Headless-Modi.

### Netzwerke und Lebenszyklus

`NETWORK=mainnet` ist der Standard für echtes BCH. Electron Cash 4.4.7 unterstützt
genau `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` und `regtest`;
leere/unbekannte Werte stoppen den Start. Setzen Sie `NETWORK` in `.env` und erstellen Sie die Container neu. Für
eine vorübergehende Auswahl ausschließlich in Bash:

```bash
NETWORK=chipnet docker compose up -d
```

Wiederholen Sie diese Auswahl bei folgenden Vorgängen oder speichern Sie sie in `.env`, um nicht
versehentlich zu `mainnet` zurückzukehren. Das Netzwerk `mainnet` verwendet die Volume-Wurzel; andere Netzwerke
haben separate Unterverzeichnisse für Wallets, Konfiguration und externen Plugin-Zustand. Zusätzliche Compose-Dateien wählen Fähigkeiten, nicht Netzwerke. Entfernen Sie
veraltete `CHIPNET=true` und `TESTNET4=true`; überschreiben Sie Netzwerke, Wallet-Pfade
oder GUI-Sprache nicht über `ELECTRONCASH_ARGS` (verwenden Sie `EC_LANGUAGE` für neue Konfigurationen
und die Electron-Cash-Einstellungen für vorhandene Konfigurationen).
Testserver können nicht verfügbar sein. Das Netzwerk `regtest` benötigt einen erreichbaren kompatiblen
Electrum-Server; diese Bereitstellung enthält keinen BCH-Full-Node.

### Websitzungsreferenz

- `BASIC_AUTH_PASSWORD` muss nicht leer sein, darf höchstens 256 Zeichen und keine
  Zeilenumbrüche, Wagenrückläufe oder NUL enthalten und nicht mit dem Platzhalter `CHANGE_ME` beginnen.
  Dies sind Annahmegrenzen, keine Prüfung der Passwortstärke.
- Temporäre Cookies haben weder `Max-Age` noch `Expires`; ihre Serversitzung läuft
  nach 30 Minuten Inaktivität ab, mit einer absoluten Grenze von 24 Stunden ab Anmeldung.
  Desktopinteraktion erneuert die Inaktivitätsfrist; passive Abfragen nicht.
  Gemerkte Cookies haben `Max-Age` und eine feste Serverfrist von 30 Tagen.
- Die Anwendung speichert das Anmeldepasswort nicht in `localStorage`,
  `sessionStorage` oder URLs. Die Authentifizierung verwendet ein `HttpOnly`-, `SameSite=Strict`-HTTP-Cookie, bei HTTPS mit `Secure`. Automatisches Ausfüllen durch Browser-Passwortmanager ist erlaubt;
  dies verspricht nicht, dass Ihr Browser keine Zugangsdaten oder Spuren speichert.
- Gültige Sitzungen überstehen Neustart, Neuerstellung und down/up nur, solange Browser-Cookie, eigenes Auth-Volume und ursprüngliche Frist erhalten bleiben. Neuerstellen mit
  demselben Passwort erhält sie. Ändern und Neuerstellen widerruft sie;
  Zurückändern lässt alte Sitzungen nicht wieder aufleben.
- Der Besuch von `/` widerruft eine temporäre Sitzung; eine gültige gemerkte Sitzung leitet
  zum Desktop um. Ein Same-Origin-POST an `/auth/logout` widerruft beide Arten.
  Status-/Wiederaufnahmeprüfungen anderer Tabs melden Sie nicht ab. Netzwerkfehler, 5xx und
  403 beweisen keinen Ablauf; ein ausdrückliches 401 führt zur Anmeldung zurück.
- Wallet-Löschung, -Sicherung und -Wiederherstellung kopieren Websitzungen nicht und setzen sie nicht zurück.
  Der Serverspeicher enthält einen Hash jedes undurchsichtigen Sitzungstokens, nicht das wiederverwendbare Token;
  genaue SQLite-, Zugangsdaten-Erzeugungs- und Kompromittierungsgrenzen stehen unter
  [Steuerungen für Webzugriff und Wiederherstellung](../SECURITY.md#web-access-and-recovery-controls).

### Plugin-Herkunft

`plugins.json` verzeichnet Quellen, Versionen, Quelltext-/ZIP-SHA-256-Hashes und Aktivierung mitgelieferter Plugins. Builds weisen Hash-Abweichungen zurück und der Start prüft die
mitgelieferten Artefakte erneut. Es gibt weder eine offene Plugin-Registry noch Plugin-Downloads zur Laufzeit.
Prüfen Sie zum Ändern eines Plugins dessen Quelltext, aktualisieren Sie bewusst Versions-/Hash-Einträge und bauen Sie neu. Übereinstimmende Hashes bestätigen die Identität der deklarierten Dateien.
Sie belegen nicht, dass beliebiger Plugin-Code sicher ist.

### CashFusion-Steuerungen

Diese Anfangsstandardwerte gelten nur für fehlende Wallet-Präferenzen:

| Variable | Standard / Bedeutung |
|---|---|
| `CASHFUSION_FUSION_MODE` | `custom` |
| `CASHFUSION_FUSE_DEPTH` | `3` Runden; `0` bedeutet unbegrenzt in Electron Cash |
| `CASHFUSION_SELF_FUSE_PLAYERS` | `1`, keine Fusion mit sich selbst |
| `CASHFUSION_SELECTOR_MODE` | `count`; Alternativen `size`, `fraction` |
| `CASHFUSION_SELECTOR_COUNT` | `10` Ziel-Coins |
| `CASHFUSION_SELECTOR_SIZE_BCH` | `0.0001` BCH für größenbasierte Auswahl |
| `CASHFUSION_SELECTOR_FRACTION` | `1.0`, Bereich 0.0–1.0, für anteilsbasierte Auswahl |
| `CASHFUSION_QUEUED_AUTOFUSE` | `4` |
| `CASHFUSION_AUTOFUSE_CONFIRMED_ONLY` | `true` |

Das Anfangsprofil verwendet Modus `custom`, einen Teilnehmer aus der Wallet pro
Runde (keine Fusion mit sich selbst) und automatische Teilnahme nur, wenn alle Wallet-Coins
bestätigt sind. Warteschlangen- und Auswahleinstellungen aktivieren automatische Fusion
nicht, solange `CASHFUSION_AUTO_FUSE=false` gilt. Unterstützte Modi sind `normal`, `consolidate`,
`fan-out` und `custom`; Tiefe 0–10, Teilnehmer 1–2, Anzahl 10–9999 und Warteschlange
1–10. Größenbasierte Auswahl muss mindestens 0.0001 BCH mit höchstens acht Dezimalstellen
betragen; der Anteil muss 0.0–1.0 sein. Verwenden Sie in `.env` unabhängig von
der GUI-Sprache einen Dezimalpunkt.

Separate Bereitstellungssteuerungen gelten für manuelle und automatische Fusion:

- `CASHFUSION_FEE_BUDGET=0` fügt keine Gebührenobergrenze hinzu. Eine positive Ganzzahl begrenzt den zurechenbaren
  Miner-Gebührenbeitrag der Quell-Wallet pro Runde in Satoshis; geprüft wird
  die endgültige Transaktion vor dem Signieren. Dies ist kein kumulatives Ausgabenbudget.
- `CASHFUSION_MIN_UTXO=1000` schließt Inputs unter 1.000 Satoshis aus; Gleichheit ist
  vorbehaltlich der normalen Eignung erlaubt. Null fügt keinen Schwellenwert hinzu. Ist ein Input
  zu klein, wird seine ganze native Adressgruppe ausgeschlossen, wobei Verknüpfungen
  und native Ausschlüsse eingefrorener Coins, Token und Bestätigungen erhalten bleiben.
- Eine positive Obergrenze weist rohe/gemischte Quellherkunft oder mehrere Teilnehmer aus
  derselben Wallet zurück, wenn deren Beitrag nicht sicher begrenzt werden kann.
  Grenzen sind an jedes Fusionsobjekt gebunden; Wiederholungen prüfen die endgültige Transaktion erneut,
  ohne gemeinsame Ausgabendatenbank. Gespeicherte Wallet-Präferenzen können sie nicht deaktivieren.
- Beide Werte müssen Ganzzahlen von 0 bis 2.100.000.000.000.000 sein. Leere, negative,
  gebrochene, fehlerhafte oder größere Werte verhindern den Start. Erstellen Sie nach Bearbeitung
  von `.env` die Container neu. Diese Bereitstellungssteuerungen sind per Hash an Electron Cash 4.4.7 gebunden,
  keine Upstream-Präferenzen. `CASHFUSION_TARGET` wird nicht unterstützt; verwenden Sie die nativen
  Anzahl-/Größen-/Anteils-Auswahlverfahren.

### Images, Speicher und Sicherheitsgrenzen

[`.env.example`](../.env.example) ist die Konfigurationsreferenz. Sie legt
Electron Cash, noVNC, Tor und Caddy anhand von Quellidentitäten/Hashes fest. `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`, `CADDY_IMAGE` und
`FAIL2BAN_IMAGE` benennen optional lokale Build-Ausgaben; die Gateway-Standardwerte verwenden lokale
v1.0-Tags. Bauen Sie neu, statt ungeprüfte entfernte Images einzusetzen.

Wallet-Prozesse laufen mit UID/GID 10001:10001. Der Start weist unsichere Eigentümerschaft
oder symbolische Links zurück, statt unbekannte Inhalte still zu reparieren; beschreibbarer
dauerhafter Wallet-Zustand verbleibt unter `/home/electroncash/.electron-cash`.
Websitzungen verwenden ein separates projekteigenes Volume `auth-session-data`, das
nur in auth-session unter `/auth-data/` eingehängt wird (Datenbank `/auth-data/sessions.sqlite`).
GUI-Lebenszyklusbenachrichtigungen benötigen weder Docker-Socket noch Host-PID-Zugriff oder zusätzliche
Capabilities. Der passive Wiederaufnahmebeobachter verwendet 3 Sekunden Anfragezeitlimit,
5 Sekunden Intervall im beendeten Zustand und eine auf 30 Sekunden begrenzte Ausfallwartezeit; Webdienste
haben vor dem Stoppen bis zu sechs Sekunden, die geladene Seite zu benachrichtigen.

Schreibgeschützte Wurzeldateisysteme, begrenzter temporärer Speicher/Ressourcen, eingeschränkte Capabilities,
Wallet-Prozesse ohne Root-Rechte, Websitzungen/TLS/fail2ban und verschlüsselte Sicherungen sind
Schutzschichten, **kein Audit und keine absolute Sicherheitsgarantie**. Ein
kompromittierter Host oder Docker-Administrator kann Wallet-Daten lesen. Die ungepatchte
`ecdsa`-Sicherheitsmeldung **CVE-2024-23342** besteht fort; private Vorgänge benötigen das
geprüfte native BCH-secp256k1-Backend, ohne Behauptung einer Upstream-Korrektur.

Lesen Sie die [Sicherheitsrichtlinie](../SECURITY.md) und [Plattformvalidierung](platform-validation.md)
für genaue Grenzen und beobachtete Plattformgrenzen. Maintainer-Validierungsbefehle
und Nachweise stehen im [Validierungsabschnitt der README](../README-DE.md#validierung);
synthetische Prüfungen zertifizieren nicht sämtliche macOS-Systeme, Hardwaremodelle, Architekturen
oder öffentlichen Bereitstellungen.
