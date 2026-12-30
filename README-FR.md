<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <strong>Français</strong> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker intègre [Electron Cash](https://github.com/Electron-Cash/Electron-Cash),
le portefeuille SPV Bitcoin Cash, dans un déploiement Docker. Electron Cash s'utilise
avec l'interface navigateur par défaut via noVNC, dans une fenêtre de bureau native sous
Linux/X11 ou macOS/XQuartz, ou sans interface graphique avec JSON-RPC facultatif. Les données
du portefeuille persistent dans des volumes gérés par Docker, le trafic du portefeuille passe par Tor et CashFusion
est disponible pour une utilisation manuelle.

## Fonctionnalités

- Electron Cash 4.4.7 avec conservation des données du portefeuille et de la configuration.
- Interface graphique dans le navigateur via noVNC, et modes bureau Linux X11 et macOS XQuartz.
- Prise en charge de `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` et `regtest`.
- Conteneur Tor auxiliaire pour le trafic d'Electron Cash et de CashFusion explicitement configuré
  pour l'utiliser.
- CashFusion activé par défaut ; fusion automatique désactivée par défaut.
- Mode sans interface graphique et JSON-RPC facultatif protégé par mot de passe.
- Sauvegarde et restauration chiffrées et gérées du portefeuille.
- Conteneur du portefeuille sans privilèges root et extension Flipstarter Helper intégrée et vérifiée.
- Toutes les langues officielles de l'interface Electron Cash et connexion web ECD traduite.
- Thème natif d'Electron Cash au démarrage via `DARK_MODE=false|true`.
- Racines des conteneurs en lecture seule, capacités limitées, no-new-privileges, ressources
  et journaux bornés, et accès RFB brut limité à la boucle locale.

## Démonstration

La démonstration présente la connexion dans le navigateur, les connexions réseau et les paramètres de Tor et CashFusion avec un portefeuille temporaire vide. Aucun fonds réel n’est utilisé et aucune transaction n’est effectuée.

![Démonstration d’Electron Cash Docker](docs/assets/electron-cash-docker-demo.gif)

Essayez l'interface navigateur sans fonds réels avec un portefeuille `chipnet` jetable.
Le [guide d'utilisation](docs/USER-GUIDE-FR.md#essayer-sans-fonds) explique comment créer
un environnement local isolé et supprimer uniquement ses ressources jetables.

## Démarrage rapide

> [!NOTE]
> Utilisez un portefeuille `chipnet` jetable pour découvrir l'interface sans fonds réels.

### Prérequis

- Docker Engine 20.10 ou version ultérieure.
- La configuration de construction nécessite Docker Compose 2.27 ou version ultérieure. La validation avec Compose 2.27.0 couvre la construction de Caddy et le démarrage avec des images déjà construites. Compose 5.3.1 a également résolu la configuration.
- Les besoins en mémoire et en espace disque varient selon la plateforme et la charge ; les nouvelles constructions nécessitent des ressources supplémentaires par rapport à l'exécution des images.

### Préparer

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> Conservez un fichier `.env` existant lors d'une mise à niveau et comparez-le à `.env.example`.
> Donnez à `BASIC_AUTH_PASSWORD` un véritable mot de passe avant de créer les conteneurs.
> Écrivez `$$` pour chaque `$` littéral du mot de passe.

### Construire

```bash
docker compose build --pull --no-cache
```

### Démarrer

```bash
docker compose up -d
```

Ouvrez <http://127.0.0.1/> et saisissez le mot de passe. Le premier démarrage ouvre
l'assistant de configuration du portefeuille Electron Cash. Docker Compose crée le
volume `bchforge-electron-cash-data`, monté dans
`/home/electroncash/.electron-cash`. Il persiste après les redémarrages et les opérations
`docker compose down` normales. Le conteneur du portefeuille utilise l'UID/GID
`10001:10001`.

### Arrêter

```bash
docker compose down
```

## Modes d'accès et plateformes

| Mode | Accès et limites |
|---|---|
| Navigateur | noVNC fonctionne avec Docker sous Windows. Le mode bureau natif Windows n'est pas pris en charge. |
| Bureau Linux | X11 ou XWayland avec affichage authentifié |
| Bureau macOS | XQuartz et Docker Desktop ; voir les instructions de la plateforme |
| Sans interface graphique | Démon ; JSON-RPC est distinct et facultatif |
| Ledger | Docker Engine natif Linux avec X11 et appareil Ledger compatible ; non pris en charge sous macOS, Windows Docker Desktop ou avec d'autres portefeuilles matériels |

Consultez le [guide d'utilisation](docs/USER-GUIDE-FR.md) pour la configuration et les limites des plateformes.

- **Sans interface graphique :** démarrez le démon sans interface graphique :

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC :** facultatif, désactivé par défaut et protégé par mot de passe lorsqu'il est
  activé. Utilisez les surcharges headless et RPC avec des identifiants JSON-RPC non vides
  dans `.env` ; le port de l'hôte est lié à `127.0.0.1` :

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  La configuration Compose de base nécessite toujours `BASIC_AUTH_PASSWORD` pendant
  l'interpolation en mode sans interface graphique. JSON-RPC utilise des identifiants distincts.

- **Ledger :** pris en charge uniquement par la procédure matérielle documentée pour Docker Engine natif
  Linux, avec X11 et un appareil Ledger compatible. Il n'est pas pris en charge sous
  macOS, Windows Docker Desktop ou avec d'autres portefeuilles matériels. Voir la
  [validation des plateformes](docs/platform-validation.md) pour la commande Compose normale,
  la configuration du groupe USB et les limites matérielles testées.

### Bureau Linux X11

Exécutez depuis une session graphique Linux locale avec un affichage X11/XWayland
authentifié. Laissez le fichier Xauthority de l'hôte à son emplacement habituel ; Compose vérifie
le cookie actif et le copie dans un volume d'exécution privé en lecture seule pour le
conteneur du portefeuille. Aucune conversion manuelle du cookie, modification de propriétaire ou commande `xhost`
n'est nécessaire.

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

Le cookie de l'hôte et le socket X11 sont montés en lecture seule ; le cookie n'est jamais
réécrit et son propriétaire n'est jamais modifié. Arrêtez le déploiement graphique avant de revenir au mode
navigateur :

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

Pour un affichage transféré par SSH, utilisez l'outil de plateforme destiné aux mainteneurs décrit dans
la [validation des plateformes](docs/platform-validation.md) ; un affichage `localhost`
transféré n'est pas monté directement dans le conteneur.

### Bureau macOS XQuartz

Consultez les [instructions macOS](docs/USER-GUIDE-FR.md#interface-native-et-ledger)
pour Docker Desktop, XQuartz, les prérequis du lanceur et le choix de plateforme
sur Apple Silicon. Sur les Mac Intel, après construction de l'image du portefeuille, exécutez le lanceur du bureau.
Il gère
l'accès temporaire à XQuartz nécessaire à Docker Desktop et restaure les paramètres
précédents à sa fermeture :

```bash
bash scripts/mac-gui.sh
```

## Réseaux

Les réseaux pris en charge sont `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet`
et `regtest`. `mainnet` est la valeur par défaut. Définissez `NETWORK` pour choisir la chaîne, par
exemple :

```bash
NETWORK=chipnet docker compose up -d
```

L'état du portefeuille et de la configuration est isolé par réseau dans le volume
persistant. Conservez des sauvegardes distinctes pour chaque réseau et sélectionnez le même réseau
lors de la restauration. Les surcharges Compose sélectionnent le mode d'exécution, pas le réseau ; il n'existe
aucune surcharge Compose propre à un réseau.

La disponibilité des serveurs de test et des tours CashFusion n'est pas garantie.
Le réseau `regtest` nécessite un serveur compatible accessible.

## Sauvegarde et restauration du portefeuille

> [!IMPORTANT]
> Conservez la graine de récupération hors ligne, indépendamment de Docker. Créez des sauvegardes
> chiffrées et vérifiez la récupération avant de vous y fier.

Utilisez les scripts de sauvegarde et de restauration gérées sous Linux.

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

Sous Windows, utilisez PowerShell :

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

La sauvegarde demande une phrase secrète de chiffrement. La restauration vérifie l'archive et
le réseau, avertit avant de remplacer le portefeuille actif et conserve un volume Docker temporaire
pour le retour arrière si la restauration échoue. La sauvegarde doit être restaurée avec le
même `NETWORK` sélectionné ; les données des autres réseaux dans le volume sont préservées. Le
lanceur POSIX est documenté pour Linux ; sous Windows, utilisez le lanceur PowerShell.

## Tor et CashFusion

Electron Cash et CashFusion utilisent par défaut le point d'accès SOCKS interne `tor-proxy:9050`.
Ce n'est pas une passerelle transparente : elle ne fait pas passer le navigateur, l'hôte
ou les autres applications par Tor.

CashFusion est activé par défaut pour une utilisation manuelle, avec la fusion automatique désactivée
par défaut (`CASHFUSION_AUTO_FUSE=false`). Pour désactiver totalement l'extension, définissez
`CASHFUSION_ENABLED=false` dans `.env`. Les paramètres initiaux complètent uniquement les préférences manquantes
du portefeuille ; les modifications dans Electron Cash sont préservées. Les portefeuilles chiffrés
nécessitent toujours leur mot de passe habituel avant le démarrage de CashFusion.

CashFusion combine les pièces avec celles d'autres participants pour améliorer la confidentialité des transactions ;
il ne garantit pas l'anonymat. Configurez les options de déploiement dans `.env` et
les préférences du portefeuille dans Electron Cash. Voir les [commandes CashFusion](docs/USER-GUIDE-FR.md#commandes-cashfusion)
pour tous les paramètres et limites.

Flipstarter Helper fourni est une extension Qt. Les extensions sont vérifiées pendant la
construction de l'image et ne sont pas téléchargées à l'exécution.

## Configuration et mises à niveau

### Langue

Electron Cash démarre en anglais (`EC_LANGUAGE=en_US`). Les nouvelles configurations acceptent
les 38 codes de langue officiels d'Electron Cash 4.4.7 ; `EC_LANGUAGE=` sélectionne Système.
Les configurations existantes conservent leur choix enregistré dans les paramètres après redémarrage. La
connexion ECD suit la langue effective après rechargement de la page. Le README et le guide utilisateur sont
disponibles en huit langues. Voir le [guide des langues](docs/USER-GUIDE-FR.md#configurer-la-langue-et-lapparence)
pour le comportement de repli et la saisie dans le navigateur.

### Thème

`DARK_MODE=true` sélectionne le thème sombre natif d'Electron Cash. Une valeur absente, vide ou
`false` sélectionne le thème clair natif, y compris en réinitialisant une préférence sombre enregistrée.
Les autres valeurs font échouer le démarrage. Ce paramètre est appliqué une fois avant Qt à chaque lancement ; les modifications
dans l'interface peuvent durer le temps de la session. Recréez les conteneurs après modification de `.env`.
Le thème ne modifie ni le formulaire du mot de passe, ni le style noVNC, ni les paramètres linguistiques globaux.

### Session web et accès distant

Les sessions web temporaires expirent après 30 minutes d'inactivité, avec une limite absolue de
24 heures. Si vous choisissez **Se souvenir de cette session**, la session expire après 30 jours. Voir la
[référence des sessions](docs/USER-GUIDE-FR.md#référence-des-sessions-web).

> [!WARNING]
> L'accès public expose la passerelle à Internet. Utilisez un mot de passe fort,
> configurez HTTPS et consultez le [guide d'accès distant](docs/USER-GUIDE-FR.md#accès-local-et-distant-protégé).

La passerelle écoute par défaut sur localhost. Pour un déploiement public, définissez
`CADDY_SITE_ADDRESS` avec votre domaine et `CADDY_EDGE_BIND=0.0.0.0`, configurez le DNS
et autorisez les ports TCP entrants 80 et 443. Caddy obtient un certificat TLS public
via ACME. Pour une utilisation locale, la configuration `localhost` par défaut est disponible
via HTTP ; HTTPS local utilise l'autorité de certification interne de Caddy.

### Configuration

| Variable | Valeur par défaut | Rôle |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | vide ; obligatoire | Mot de passe de la passerelle web |
| `NETWORK` | `mainnet` | Sélectionner le réseau BCH |
| `EC_LANGUAGE` | `en_US` | Langue initiale des nouvelles configurations |
| `DARK_MODE` | `false` | Sélectionner le thème sombre natif |
| `CASHFUSION_ENABLED` | `true` | Activer l'extension CashFusion |
| `CASHFUSION_AUTO_FUSE` | `false` | Activer la fusion automatique |
| `CADDY_SITE_ADDRESS` | `localhost` | Adresse du site de la passerelle |
| `CADDY_EDGE_BIND` | `127.0.0.1` | Adresse d'écoute de la passerelle sur l'hôte |

Voir le [guide de configuration](docs/USER-GUIDE-FR.md#options-techniques-et-limites) pour
les autres paramètres, valeurs par défaut et contraintes.

### Mises à niveau

Comparez votre `.env` au nouveau `.env.example` lors d'une mise à niveau. Git ne met pas
`.env` à jour ; préservez donc vos paramètres tout en actualisant les versions et les valeurs
fixées d'intégrité. Vérifiez les images résolues avant de démarrer :

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## Consignes de sécurité

- Définissez un mot de passe de portefeuille dans Electron Cash avant d'utiliser des fonds importants. Conservez
  la graine de récupération hors ligne et ne la mettez jamais dans `.env`.
- Un hôte Docker compromis peut lire le volume du portefeuille géré par Docker.
- La passerelle nécessite `BASIC_AUTH_PASSWORD` ; noVNC n'est pas publié directement
  sur l'hôte. Conservez l'écoute par défaut sur localhost, sauf si vous configurez intentionnellement
  un déploiement public.
- Tor s'applique uniquement au trafic d'Electron Cash et CashFusion configuré pour le
  point d'accès SOCKS interne ; il ne protège ni le navigateur, ni l'hôte, ni le volume
  du portefeuille.
- La persistance n'est pas une sauvegarde. Conservez des moyens de récupération indépendants et des copies de sauvegarde
  chiffrées.
- JSON-RPC est désactivé par défaut. Si vous l'activez, utilisez des identifiants non vides et
  conservez l'écoute de l'hôte limitée à localhost.

## Validation

La validation des mainteneurs comporte
un parcours rapide statique/Compose et un contrôle de publication complet indépendant des fournisseurs :

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

Ce contrôle inclut un premier démarrage Compose à froid, le cycle de vie multiréseau et la
validation sauvegarde/restauration, l'interface Linux/Xauthority authentifiée sous Xvfb, les contrats
 du lanceur macOS et le moteur Ledger synthétique. Il s'agit de vérifications automatisées,
pas d'une certification de machines physiques. Voir la
[validation des plateformes](docs/platform-validation.md)
pour les procédures Compose destinées aux utilisateurs et les vérifications physiques facultatives. Le contrôle de publication s'exécute
localement avec les scripts du dépôt et ne nécessite pas de runner CI hébergé.

## Jalons du projet achevés

Les jalons ci-dessous résument les étapes de développement achevées jusqu'à v1.0. Les mises à jour de maintenance ultérieures sont documentées dans le [journal des modifications](CHANGELOG.md).

- [x] `v0.1` : accès navigateur, données persistantes du portefeuille, Tor, extension CashFusion
  avec fusion automatique facultative et sa surcharge `testnet4` historique.
- [x] `v0.2` : distribution sécurisée des extensions, Flipstarter Helper, mode sans interface graphique et
  JSON-RPC facultatif authentifié par mot de passe, désactivé par défaut.
- [x] `v0.3` : HTTPS, authentification par formulaire/session, fail2ban, profil fixe
  de première utilisation de CashFusion préservant les données persistantes, et sauvegarde chiffrée
  avec restauration testée.
- [x] `v0.4` : accès bureau natif Linux X11 et macOS XQuartz, état isolé
  pour chaque réseau pris en charge par la version fixée d'Electron Cash et prise en charge
  facultative de Ledger sur Docker Engine natif Linux.
  Voir les [modes d'accès et plateformes](#modes-daccès-et-plateformes) pour les détails
  d'utilisation.
- [x] `v1.0` : durcissement de l'exécution et du RFB interne, langues officielles de l'interface EC,
  connexion ECD traduite et guides d'utilisation anglais/espagnol, thèmes natifs clair/sombre, commandes
  de budget de frais et d'UTXO minimum CashFusion, sessions web persistantes et arrêt propre de l'interface multiportefeuille avec
  récupération dans le navigateur. Voir les [notes de publication v1.0](CHANGELOG.md#v10) et la
  [validation des plateformes](docs/platform-validation.md) pour les détails et les limites prises en charge.

## Liens du projet

- [Dépôt du projet](https://github.com/bchforge/electron-cash-docker)
- [Guide d'utilisation](docs/USER-GUIDE-FR.md)
  — configuration, sessions, récupération, clavier navigateur et configuration CashFusion complète.
- [Essayer sans fonds](docs/USER-GUIDE-FR.md#essayer-sans-fonds)
- [Journal des modifications](CHANGELOG.md)
- [Validation des plateformes](docs/platform-validation.md)
- [Politique de sécurité](SECURITY.md)
- [Chaîne d'approvisionnement de Tor](docs/tor-supply-chain.md)

## Licence

MIT. Voir la [licence](LICENSE). Tor est distribué sous la licence BSD à 3 clauses du Tor Project
avec les mentions fournies.
