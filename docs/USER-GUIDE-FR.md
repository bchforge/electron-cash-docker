# Electron Cash Docker — Guide d'utilisation

<!-- English source SHA-256: 9faa91323017038bd8712bc40e9675d1696ac26b34bd29fe4b75bed325284155 -->

## Qu'est-ce qu'Electron Cash Docker ?

Electron Cash Docker (ECD) vous permet d'exécuter le portefeuille Bitcoin Cash
(BCH) Electron Cash 4.4.7 sur un ordinateur que vous contrôlez. Vous pouvez créer ou restaurer un portefeuille,
recevoir des BCH, examiner et envoyer des paiements. Docker regroupe l'application et
ses dépendances ; Docker Compose construit et démarre les services ensemble.

ECD s'adresse aux personnes à l'aise avec l'installation de Docker, la modification d'un fichier de paramètres et
l'exécution de commandes dans un terminal, qui souhaitent une installation cohérente du portefeuille. Le
parcours habituel est **votre navigateur sur le même ordinateur**. Il affiche le véritable
bureau d'Electron Cash via noVNC ; votre portefeuille s'exécute dans le conteneur, pas dans
le navigateur. Les fenêtres natives et l'automatisation sont des possibilités facultatives.

> [!IMPORTANT]
> Les données de votre portefeuille persistent dans un volume Docker, mais ce volume **n'est pas une sauvegarde**.
> Conservez votre graine de récupération hors ligne et créez des sauvegardes chiffrées distinctes. Le mot de passe
> de connexion web, le mot de passe de chiffrement du portefeuille et celui de sauvegarde protègent des éléments
> différents. Docker ne protège pas votre portefeuille contre un hôte compromis ou un
> administrateur Docker. Tor et CashFusion manuel sont disponibles, sans garantie
> d'anonymat.

Ce guide décrit v1.0.1. Voir le [journal des modifications](../CHANGELOG.md) pour l'historique des versions.

### Table des matières

- [Choisir votre configuration](#choisir-votre-configuration)
- [Installer, se connecter et créer votre premier portefeuille](#installation-et-premier-lancement)
- [Utilisation quotidienne et fermeture](#utilisation-quotidienne-et-fermeture)
- [Préférences, confidentialité et extensions](#préférences-confidentialité-et-extensions)
- [Sauvegarde, restauration et récupération](#sauvegarde-restauration-et-récupération)
- [Autres modes d'accès](#autres-modes-daccès)
- [Dépannage et mise à niveau](#dépannage-et-mise-à-niveau)
- [Essayer sans fonds](#essayer-sans-fonds)
- [Options techniques et limites](#options-techniques-et-limites)

## Choisir votre configuration

Pour un portefeuille personnel, commencez par **l'accès navigateur local**. « Local » signifie
que Docker et le navigateur tournent sur le même ordinateur : l'adresse de boucle locale par défaut
n'accepte aucune connexion d'autres ordinateurs. Choisissez un autre parcours uniquement
si vous avez besoin de ses possibilités. Un navigateur distant nécessite HTTPS explicitement configuré.

| Votre environnement ou tâche | Parcours |
|---|---|
| Linux, macOS ou Windows avec Docker disponible | Navigateur local. Suivez le [démarrage rapide](#installation-et-premier-lancement). |
| Bureau Linux avec X11/XWayland | [Fenêtre native](#interface-native-et-ledger) avec le fichier Compose GUI |
| Bureau macOS | [Fenêtre native](#interface-native-et-ledger) avec Docker Desktop et XQuartz |
| Bureau Windows | Parcours navigateur ; aucun mode fenêtre native Windows pris en charge |
| Portefeuille matériel Ledger | [Docker Engine natif Linux uniquement](#interface-native-et-ledger), avec les fichiers GUI et matériel |
| Automatisation sans fenêtre | [Démon sans interface graphique](#mode-sans-interface-graphique-et-rpc) ; JSON-RPC est une option distincte |
| Navigateur sur un autre ordinateur | [Accès distant protégé](#accès-local-et-distant-protégé) |

Docker Engine 20.10 ou version ultérieure est requis. La configuration de construction nécessite
Docker Compose 2.27 ou version ultérieure.

La validation avec Compose 2.27.0 couvre la construction de Caddy et le démarrage avec des images déjà construites. Compose 5.3.1 a résolu la configuration actuelle (les fichiers Compose supplémentaires utilisent
`!reset`). Les besoins en mémoire et en espace disque varient selon la plateforme et la charge ; prévoyez des ressources
supplémentaires pour les nouvelles constructions. Les temps de téléchargement et de construction varient.
Docker Desktop fournit l'environnement Docker pour le parcours macOS documenté
et le parcours navigateur Windows utilisant des conteneurs Linux. XQuartz est uniquement nécessaire
pour la fenêtre native macOS, pas pour le navigateur.

Exécutez les commandes depuis la racine du dépôt. Le [démarrage rapide](#installation-et-premier-lancement) utilise un terminal POSIX
sous Linux/macOS ; sous Windows, utilisez PowerShell et sa commande de copie ci-dessous, ou un
terminal WSL/Git Bash avec accès à Docker. Les commandes Docker sans affectation de variables du shell
fonctionnent dans les deux terminaux. Les scripts Linux nécessitent toujours leur environnement
Linux documenté ; disposer de Bash sous Windows ne rend pas tous les modes Linux pris en charge.

Conservez le même projet Compose et les mêmes fichiers supplémentaires (aussi appelés surcharges) pour
le démarrage, l'arrêt, la sauvegarde et la mise à niveau. Pour découvrir l'application avant de créer un véritable
portefeuille, utilisez l'[essai `chipnet` isolé](#essayer-sans-fonds).

## Installation et premier lancement

> [!NOTE]
> Ces étapes démarrent l'interface navigateur locale sur **`mainnet`**, le réseau des BCH réels.
> Pour un essai, suivez les instructions `chipnet` isolées plutôt que de transformer cette
> installation en démonstration.

1. Procurez-vous les sources de la version que vous souhaitez utiliser. Avec Git installé,
   ces commandes téléchargent le dépôt public et ouvrent son répertoire racine :

   ```bash
   git clone https://github.com/bchforge/electron-cash-docker
   cd electron-cash-docker
   ```

2. Créez `.env`, votre fichier de paramètres local. **Ignorez cette étape s'il existe déjà**
   pour ne pas écraser vos paramètres. Dans un terminal POSIX Linux/macOS :

   ```bash
   cp .env.example .env
   ```

   Dans Windows PowerShell, utilisez ceci à la place de `cp` :

   ```powershell
   Copy-Item .env.example .env
   ```

3. Ouvrez `.env` dans un éditeur de texte local et définissez un
   `BASIC_AUTH_PASSWORD` fort et unique. C'est le **mot de passe de connexion web**, pas le chiffrement du portefeuille.
   Le modèle le laisse vide ; vous devez donc le définir avant de démarrer. Écrivez `$$`
   pour un `$` littéral dans les valeurs dotenv Compose sans guillemets. Conservez ces paramètres pour
   le parcours local normal :

   | Paramètre | Valeur à conserver en local |
   |---|---|
   | `NETWORK` | `mainnet` |
   | `CADDY_EDGE_BIND` | `127.0.0.1` |
   | `CADDY_SITE_ADDRESS` | `localhost` |
   | `WALLET_AUTO_CREATE` | `false` — créez votre portefeuille dans Electron Cash |
   | `JSONRPC_ENABLED` | `false` |

   Ne mettez jamais de graine de récupération ni de véritable mot de passe de portefeuille dans `.env`, les commandes ou les journaux.
   Git ignore `.env`, mais cela reste un fichier local sensible. Protégez-le ;
   la sortie Compose résolue peut également contenir ses secrets.

4. Construisez et démarrez (ces commandes Docker fonctionnent aussi dans PowerShell) :

   ```bash
   docker compose build --pull --no-cache
   docker compose up -d
   docker compose ps
   ```

   Attendez que les services soient prêts. La construction initiale télécharge des dépendances
   vérifiées et peut prendre plus de temps que les démarrages suivants.

5. Ouvrez **`http://127.0.0.1/`** sur cet ordinateur. Saisissez votre mot de passe web et
   choisissez **Se connecter** ; il n'y a pas de nom d'utilisateur. Laissez **Se souvenir de cette session**
   décoché pour une session courte, ou cochez-le uniquement sur un appareil de confiance.
   Vous devriez ensuite voir Electron Cash et, sur un volume neuf, son assistant de portefeuille.

   Si le port 80 est occupé, définissez `CADDY_HTTP_HOST_PORT=18080` (ou un autre port
   libre), relancez `docker compose up -d` et ouvrez `http://127.0.0.1:18080/`.
   Conservez `CADDY_EDGE_BIND=127.0.0.1`. Si la page n'est pas prête, utilisez le
   [tableau des symptômes](#diagnostiquer-par-symptôme).

### Créer ou restaurer votre premier portefeuille

Utilisez l'assistant dans **Electron Cash**, pas le formulaire de connexion web. Donnez au
portefeuille un nom reconnaissable, puis choisissez le parcours approprié :

- **Nouveau portefeuille :** pour un portefeuille personnel ordinaire, choisissez le type standard
  et générez une nouvelle graine. Notez les mots, dans l'ordre, sur papier ou sur un autre
  support hors ligne. Conservez cette copie dans un endroit
  privé, protégé contre la perte ou les dommages, séparément de cet ordinateur.
  Terminez la vérification de la graine par l'assistant **avant de recevoir des fonds**. Toute personne qui
  obtient la graine peut contrôler le portefeuille ; un mot de passe ne peut pas révoquer une
  graine divulguée.
- **Portefeuille existant :** choisissez la restauration/importation et saisissez votre graine ou
  vos clés directement dans le champ prévu du portefeuille sur un ordinateur de confiance. Suivez
  l'assistant pour ce type de portefeuille. Si vous avez utilisé une extension de graine/phrase secrète
  de dérivation, conservez-la et saisissez-la également ; ce n'est pas le mot de passe de chiffrement du portefeuille.
  Une archive `.ecd.gpg` est un autre moyen de récupération :
  suivez les [instructions de restauration d'archive](#restaurer-une-archive).

Définissez un mot de passe de chiffrement avant d'utiliser des fonds importants et terminez
l'assistant. Vérifiez le réseau et l'état de connexion avant d'utiliser le portefeuille.
Ne mettez pas de graines, de clés privées ou de mots de passe dans les demandes d'assistance,
les captures d'écran, les presse-papiers du navigateur et les outils de test partagés. Les libellés de l'interface
peuvent varier selon la langue et le type de portefeuille choisis.

Ces secrets ont des fonctions différentes ; ne les considérez pas comme interchangeables :

| Secret | Ce qu'il protège ou récupère |
|---|---|
| `BASIC_AUTH_PASSWORD` | Accès au bureau dans le navigateur |
| Mot de passe du portefeuille | Données privées chiffrées et opérations autorisées par le portefeuille |
| Graine de récupération | Récupération des clés du portefeuille ; quiconque la possède peut contrôler les fonds |
| Mot de passe de l'archive de sauvegarde | Déchiffrement d'une sauvegarde `.ecd.gpg` |

Une graine récupère les clés du portefeuille correspondant ; elle ne récupère pas nécessairement
les libellés, les autres métadonnées ou les paramètres des extensions. Les portefeuilles à clés importées et ceux en lecture seule
peuvent ne pas avoir de graine : préservez les éléments de récupération d'origine adaptés à votre
type de portefeuille. Conservez une archive chiffrée ainsi que des éléments de récupération
indépendants hors ligne.

## Utilisation quotidienne et fermeture

### Recevoir et envoyer des BCH

**Pour recevoir :** ouvrez le portefeuille voulu dans Electron Cash et utilisez sa vue Recevoir
pour obtenir une adresse de réception. Vérifiez que vous êtes sur le réseau voulu,
puis partagez l'adresse ou son code QR avec l'expéditeur. Surveillez l'historique des transactions
pour voir l'arrivée et les confirmations. Une adresse de test n'est pas une destination de paiement
`mainnet`.

**Pour envoyer :** utilisez la vue Envoyer d'Electron Cash, saisissez l'adresse BCH du destinataire
et le montant, puis vérifiez la destination, le réseau, le montant et les frais avant d'approuver.
Déverrouillez le portefeuille chiffré à la demande. Par exemple, pour payer une facture
de `0.001 BCH`, vérifiez que le montant est en BCH, pas dans une autre unité d'affichage.
Après diffusion, vérifiez l'historique des transactions et l'état des confirmations.
Fermer un onglet ne permet pas d'annuler un paiement déjà diffusé.
Un portefeuille en lecture seule ne peut pas signer de paiements : vous avez besoin des clés privées
correspondantes ou de l'appareil de signature, pas seulement d'une adresse ou d'une clé publique.

### Emplacement de vos données

Le volume Docker par défaut est `bchforge-electron-cash-data` : un stockage géré
par Docker, monté dans `/home/electroncash/.electron-cash`. Les fichiers du portefeuille et
la configuration survivent aux redémarrages et recréations des conteneurs et à `docker compose down`.

> [!WARNING]
> Un volume persistant n'est pas une sauvegarde. N'utilisez jamais `down --volumes` avec de vraies données.

Utilisez le même volume et le même projet lorsque vous revenez à votre portefeuille.

### Terminer et relancer une session graphique dans le navigateur

Fermer un onglet déconnecte ce navigateur ; cela ne ferme pas le portefeuille.
Dans Electron Cash 4.4.7, **Fichier → Quitter** ou **Ctrl+Q** ferme la fenêtre du portefeuille courant.
Fermer une fenêtre conserve son fichier de portefeuille. **Fichier → Effacer…** supprime le fichier
du portefeuille sélectionné après confirmation/vérification du mot de passe et dialogue de fin
d'Electron Cash ; ce n'est pas un moyen de fermer une fenêtre. L'annulation ou l'échec de suppression
ne termine pas à lui seul la session.

Les autres portefeuilles ouverts, même réduits ou masqués, et les dialogues actifs d'ouverture/création/restauration
maintiennent l'application en cours d'exécution. Lorsque vous fermez le dernier portefeuille et terminez
ou annulez le dernier assistant, **le projet navigateur par défaut s'arrête** : Electron
Cash, les services web (auth-session, Caddy et fail2ban) et Tor. La page noVNC
indique que la session est terminée et cesse de se reconnecter. Les projets headless/RPC indépendants
continuent de fonctionner ; les modes natifs ont leurs propres instructions d'arrêt.

Pour revenir, exécutez :

```bash
docker compose up -d
```

Gardez le même onglet ouvert : il peut récupérer automatiquement le bureau tant que son
cookie web et sa session serveur restent valides ; sinon, il revient à la connexion.
Prévoyez environ 35 secondes après la disponibilité des services, plus le chargement de la page, pour la récupération après
une interruption. Terminer l'interface graphique **n'est pas une déconnexion web**. Les portefeuilles fermés conservent leurs
données ; les portefeuilles supprimés ne sont pas recréés. S'il n'en reste aucun, le démarrage propose
l'assistant normal d'ouverture/création.

Pour arrêter le projet depuis le terminal sans supprimer les conteneurs :

```bash
docker compose stop
```

`docker compose start` démarre les conteneurs existants. Préférez `up -d` après une
session terminée par l'application ou une modification de paramètres. Pour supprimer les conteneurs
du projet tout en conservant ses volumes persistants :

```bash
docker compose down
```

Les interruptions temporaires entraînent une reconnexion. Un plantage inattendu du portefeuille donne lieu
à des tentatives limitées par `on-failure:5` ; un état non sain ne déclenche pas à lui seul
un redémarrage automatique.

### Connexion web et durée des sessions

Le navigateur conserve un cookie de session HTTP ; le serveur conserve l'enregistrement de la session
séparément de votre portefeuille. Sans **Se souvenir de cette session**, l'accès expire
**après 30 minutes sans interaction avec le bureau**, au plus tard **24 heures**
après la connexion. Avec cette option, l'accès dure jusqu'à **30 jours** après la connexion.

L'activité de la souris et du clavier sur le bureau réinitialise le délai d'inactivité.
Les vérifications en arrière-plan ne le font pas.
L'activité est signalée au plus une fois toutes les 10 secondes ; l'expiration peut donc se produire jusqu'à
10 secondes avant que 30 minutes se soient écoulées depuis la dernière interaction. Fermer l'onglet, fermer Electron Cash
ou arrêter les conteneurs ne révoque pas à lui seul la session web.

Pour une session temporaire, revenir à l'adresse racine `/` du site efface cette
session et affiche le formulaire de connexion. Une session mémorisée valide revient au
bureau. Le point d'accès de déconnexion et les autres règles d'expiration/révocation figurent dans la
[référence des sessions](#référence-des-sessions-web). Changer le mot de passe web et
recréer les conteneurs invalide les sessions précédentes. Les sauvegardes du portefeuille ne contiennent pas de sessions
web. Ne comptez pas sur la fermeture d'un navigateur pour supprimer un cookie : certains navigateurs
restaurent les cookies de session à leur réouverture.

### Saisir dans le portefeuille

Cliquez sur le champ voulu d'Electron Cash avant de taper. Les raccourcis du navigateur/système
peuvent intercepter les touches ; la barre d'outils de noVNC fournit des touches supplémentaires et demande un clavier
à l'écran lorsque cela est pris en charge. Vérifiez le focus après un changement de fenêtre. Pour les dispositions,
les touches modificatrices bloquées et la saisie virtuelle, voir le [clavier navigateur](#clavier-du-navigateur).
Ne collez jamais de graine dans le presse-papiers du navigateur ; la saisie virtuelle ne protège pas
contre un ordinateur compromis.

## Préférences, confidentialité et extensions

### Configurer la langue et l'apparence

Electron Cash démarre en anglais par défaut (`EC_LANGUAGE=en_US`). Pour une **nouvelle
configuration**, définissez `EC_LANGUAGE` dans `.env` avec toute langue prise en charge par la version
fixée d'Electron Cash. Les 38 codes de langue officiels d'EC 4.4.7 sont pris en charge ;
une valeur vide (`EC_LANGUAGE=`) sélectionne Système.
Seuls les codes non valides arrêtent le démarrage avant l'initialisation du portefeuille. Les configurations existantes
conservent leur choix enregistré dans les paramètres, y compris Système ou une clé historiquement non définie.
Choisissez une autre langue dans les paramètres d'Electron Cash ; les modifications survivent aux redémarrages et
la connexion ECD les reflète après rechargement sans redémarrage du conteneur. Les variantes régionales
et l'écriture de droite à gauche sont prises en charge ; le README et le guide utilisateur sont disponibles en huit langues.
`DARK_MODE=true` sélectionne le thème sombre natif ; une valeur absente, vide ou `false`
sélectionne le thème clair, y compris en effaçant une préférence sombre enregistrée. L'analyseur ignore
les espaces autour de la valeur et la casse ; toute valeur autre que true/false est rejetée.

Après modification de `.env`, recréez les conteneurs avec `docker compose up -d`, en conservant
les mêmes fichiers Compose supplémentaires si nécessaire. Un simple `restart` conserve l'ancien
environnement du conteneur. La langue initialise uniquement les nouvelles configurations, y compris les fenêtres natives
et le mode sans interface ; le thème s'applique à chaque lancement et remplace le thème enregistré.
Les modifications du thème dans l'interface peuvent durer la session en cours. Ces options ne modifient pas
`LANG`, `LC_ALL`, `LANGUAGE` ni les commandes de noVNC ; le mode headless n'a pas d'interface graphique. La page de connexion
suit la langue configurée ; voir les [paramètres de langue](../README-FR.md#langue).

### Tor et CashFusion

Tor peut réduire la divulgation de l'adresse IP de votre connexion aux serveurs du portefeuille.
Il ne masque pas les fichiers du portefeuille et ne protège pas un ordinateur compromis.
`USE_TOR=true` envoie le trafic SPV configuré d'Electron Cash (les connexions du portefeuille
aux serveurs) via `socks5:tor-proxy:9050`. CashFusion utilise le point d'accès Tor
interne. Cela ne fait **pas** passer votre navigateur, votre hôte ou toutes les extensions par Tor.
`USE_TOR=false` désactive le proxy SPV. Un point d'accès SOCKS local sain ne
garantit pas l'accessibilité des serveurs externes.

CashFusion vise à rendre l'analyse des liens entre transactions plus difficile en combinant
les pièces admissibles avec celles d'autres participants. Il est installé
et disponible avec `CASHFUSION_ENABLED=true`, tandis que
`CASHFUSION_AUTO_FUSE=false` désactive par défaut la participation automatique.
Commencez par les commandes manuelles de l'interface ; les portefeuilles chiffrés nécessitent toujours leur déverrouillage
habituel. Définissez `CASHFUSION_ENABLED=false` pour désactiver l'extension.
Aucun serveur, pièce admissible, tour terminé ou anonymat n'est garanti. Les services de fusion
de test peuvent être absents ; l'essai `chipnet` ci-dessous ne doit pas démarrer de tour.

Les préférences initiales du portefeuille complètent seulement les valeurs manquantes : vos modifications dans l'interface survivent
aux redémarrages, comme les choix de langue mais contrairement au thème. Le profil initial utilise une profondeur de 3
et une sélection par nombre visant 10 pièces ; cela ne promet ni tour terminé
ni nombre final de pièces. La participation automatique reste désactivée. Utilisez la
[référence CashFusion](#commandes-cashfusion) pour modifier les sélecteurs, les tours en attente
ou les limites distinctes de frais/entrées. Les paramètres non valides arrêtent le démarrage avant
modification de la configuration.

### Choisir le bon réseau

Conservez `NETWORK=mainnet` pour les BCH réels. Les autres réseaux stockent séparément les données du portefeuille
et de la configuration dans le volume ; un changement de réseau peut donc afficher
un portefeuille différent ou vide. Définissez `NETWORK` dans `.env`, puis recréez les conteneurs avec les mêmes
fichiers de mode. Sauvegardez et restaurez avec le réseau correspondant. La
[référence des réseaux](#réseaux-et-cycle-de-vie) répertorie les réseaux pris en charge et les
restrictions ; l'[essai `chipnet` isolé](#essayer-sans-fonds) est le moyen
de s'entraîner sans fonds.

### Extensions

**Flipstarter Helper** fourni est disponible comme extension Qt de bureau ; ce n'est
pas une interface Flipstarter sans interface graphique. Les extensions sont vérifiées à la construction et au démarrage,
pas téléchargées pendant l'utilisation. Modifier une extension intégrée nécessite une revue de son code
et une reconstruction ; voir la [provenance des extensions](#provenance-des-extensions).

## Sauvegarde, restauration et récupération

Utilisez la graine ou les clés d'origine pour récupérer les clés d'un portefeuille ; utilisez une archive
chiffrée pour récupérer les fichiers et métadonnées enregistrés du réseau sélectionné.
L'une ne remplace pas l'autre. Conservez les archives sur un stockage sécurisé distinct,
à l'écart de l'hôte Docker, et leur mot de passe séparément.
**Testez la récupération dans un déploiement isolé avant de vous fier à une sauvegarde.**

L'archive couvre l'état du portefeuille du réseau sélectionné, pas toute l'installation.
Conservez votre `.env` et vos paramètres de déploiement en sécurité ailleurs ; les identifiants RPC
sont retirés de la configuration archivée et le stockage d'authentification web n'est pas inclus.

Le script d'encapsulation Linux est `scripts/backup.sh` ; Windows dispose de `scripts/backup.ps1`.
Le script POSIX a été validé sous Linux. Sa vérification des permissions avec GNU `stat -c`
signifie que la récupération sur hôte macOS n'est pas un parcours démontré ; la prise en charge du bureau
macOS n'implique pas celle du script de sauvegarde/restauration.

Les deux scripts nécessitent Docker/Compose, l'image du portefeuille construite et un volume de portefeuille
sélectionné existant. Faites correspondre `COMPOSE_FILE`,
`COMPOSE_PROJECT_NAME`, `ECD_WALLET_VOLUME` et `NETWORK` à votre déploiement, y compris les fichiers
supplémentaires de mode. L'image auxiliaire est sélectionnée d'après `IMAGE` sur l'hôte, puis
`ELECTRON_CASH_IMAGE`, puis `electron-cash:<EC_VERSION>` ; elle ne sélectionne pas automatiquement
`ECD_HW_IMAGE`. Pour les sauvegardes Ledger, définissez aussi `IMAGE` sur l'hôte avec votre image matérielle
construite, tout en conservant les fichiers GUI/matériel. `BACKUP_DIR` et `IMAGE` sont des variables
d'environnement du script : définissez-les dans le terminal, pas seulement dans `.env`.
Ne laissez pas un autre déploiement écrire dans le même volume de portefeuille.

### Créer une sauvegarde

1. Terminez les opérations du portefeuille en cours. À la racine du dépôt, choisissez un nouveau nom d'archive
   (lettres, chiffres, `.`, `_`, `-` ; pas de chemins ni de `..`) :

   ```bash
   ./scripts/backup.sh backup wallet-copy
   ```

   Alternative Windows PowerShell :

   ```powershell
   .\scripts\backup.ps1 backup wallet-copy
   ```

2. Saisissez et confirmez un mot de passe d'archive fort aux invites. Ne le transmettez pas
   comme argument ou variable d'environnement. Le script arrête temporairement Electron
   Cash s'il tourne pour créer une copie cohérente, puis remet ce service dans son état
   précédent en cas de succès. S'il était arrêté, il le reste. Vérifiez tout échec de redémarrage
   signalé : une archive terminée n'implique pas que le service ait redémarré.
3. Vérifiez le message de succès et conservez **`backups/wallet-copy.ecd.gpg`**.
   `BACKUP_DIR` modifie la destination ; utilisez un chemin absolu de répertoire sur l'hôte.
   Une archive existante n'est pas écrasée.
   Copiez le fichier chiffré hors de l'hôte ; il utilise le chiffrement GPG AES-256 et contient
   le réseau sélectionné, le manifeste et les empreintes des fichiers.

Pour un déploiement Linux sans interface graphique, par exemple, sélectionnez les mêmes fichiers de mode :

```bash
COMPOSE_FILE=docker-compose.yml:docker-compose.headless.yml ./scripts/backup.sh backup wallet-copy
```

Sous Windows, définissez `COMPOSE_FILE` dans l'environnement avec le séparateur de liste
`;` de Windows et `COMPOSE_PROJECT_NAME` correspondant au déploiement avant d'utiliser le
script PowerShell. Pour les autres modes, conservez également leur liste complète de fichiers.

Par exemple, pour un projet headless nommé `my-wallet` dans Windows PowerShell :

```powershell
$env:COMPOSE_FILE = 'docker-compose.yml;docker-compose.headless.yml'
$env:COMPOSE_PROJECT_NAME = 'my-wallet'
.\scripts\backup.ps1 backup wallet-copy
```

Utilisez votre véritable nom de projet, pas celui de l'exemple, et conservez ces choix pour la
restauration. Ils restent définis dans ce terminal ; ouvrez un nouveau terminal ou effacez-les
avant de travailler sur une autre installation.

### Restaurer une archive

**La restauration remplace l'état courant du portefeuille du réseau sélectionné.** Ce n'est pas
l'étape suivante après chaque sauvegarde. Répétez d'abord la procédure dans un déploiement jetable isolé
avec un volume propre initialisé et sans véritable portefeuille ; assurez-vous que son
volume, son projet, ses images et ses ports ne chevauchent pas votre installation active. Conservez le même
réseau que l'archive et une image avec **la même version d'Electron Cash que celle enregistrée
dans l'archive**. Les scripts vérifient
le format de l'archive, le réseau et les empreintes ; ils ne convertissent pas des formats de portefeuille arbitraires.

1. Conservez une sauvegarde récente avant de remplacer les données existantes. Placez l'archive dans
   `backups/` (ou le `BACKUP_DIR` choisi) et confirmez le déploiement, le volume,
   le réseau et les paramètres de mode. Les données des autres réseaux seront préservées.
2. Exécutez uniquement la commande de restauration de votre hôte :

   ```bash
   ./scripts/backup.sh restore wallet-copy
   ```

   Alternative Windows PowerShell :

   ```powershell
   .\scripts\backup.ps1 restore wallet-copy
   ```

3. Lisez l'avertissement d'écrasement, confirmez uniquement si la cible est correcte et saisissez
   le mot de passe de l'archive. Une annulation, un mauvais mot de passe, une archive non valide ou
   un réseau différent doivent laisser les données existantes intactes. Le script
   vérifie avant le remplacement et conserve le volume actuel pour un retour arrière.
4. Vérifiez le résultat. Si Electron Cash tournait, le script le redémarre et
   vérifie son démarrage et sa santé. **S'il était arrêté, il le reste** ; aucun test de
   démarrage/santé n'est imposé dans ce cas. Démarrez vous-même le mode voulu lorsque
   vous êtes prêt, avec `docker compose up -d`, le même projet et les mêmes fichiers de mode, et
   vérifiez le portefeuille et les métadonnées récupérés dans Electron Cash. Un mot de passe
   de chiffrement du portefeuille peut rester nécessaire après le déchiffrement de l'archive.

> [!WARNING]
> Si le remplacement ou le démarrage suivant échoue, le script tente de restaurer
> l'état sauvegardé. Si le retour arrière ne peut pas aboutir, il conserve le volume de récupération
> et l'enregistrement en attente et signale l'échec. Préservez les deux et des journaux expurgés ;
> ne supprimez pas de volumes, n'abandonnez pas l'enregistrement en attente et ne répétez pas aveuglément le remplacement.
> Au prochain appel, le script vérifie si une restauration a été interrompue et
> tente la récupération avant de continuer. La seule réussite de création d'une archive
> ne prouve pas que vous pouvez la récupérer.

## Autres modes d'accès

Utilisez ces parcours pour l'accès distant, une fenêtre native, le matériel ou
l'automatisation. Terminez d'abord la configuration de `.env` et construisez les images nécessaires. Avant
un changement de mode, supprimez les conteneurs du mode courant avec son `down` normal
(sans `--volumes`), puis démarrez le nouveau mode. Conservez la liste complète des fichiers Compose
pour démarrer, arrêter, sauvegarder et mettre à niveau. N'exécutez jamais deux processus de portefeuille sur
le même volume et n'activez pas les profils des services web dans un déploiement natif/headless.

### Accès local et distant protégé

Les valeurs par défaut sont `CADDY_EDGE_BIND=127.0.0.1`, port HTTP 80, port HTTPS 443 et
`CADDY_SITE_ADDRESS=localhost`. HTTP local ne redirige pas ; HTTPS local utilise
l'autorité de certification interne de Caddy et nécessite la confiance adéquate du navigateur/système.
Utilisez `CADDY_HTTP_HOST_PORT` / `CADDY_HTTPS_HOST_PORT` en cas de conflit de ports sur l'hôte.
Aucun mappage direct `NOVNC_BIND`/`NOVNC_HOST_PORT` n'est pris en charge.

> [!WARNING]
> L'accès distant exige de gérer vous-même le domaine, le pare-feu et les certificats.

1. Utilisez un `BASIC_AUTH_PASSWORD` fort et unique ; conservez la protection des sessions et fail2ban.
2. Définissez `CADDY_SITE_ADDRESS=wallet.example.com` (domaine seul),
   `CADDY_TLS_MODE=auto`, `CADDY_EDGE_BIND=0.0.0.0` et les ports hôtes 80/443.
3. Configurez vous-même les enregistrements DNS A/AAAA du domaine et TCP entrant 80/443.
   L'émission du certificat public dépend du DNS, de l'accessibilité et de l'autorité
   de certification. Recréez le projet après modification de la configuration.
4. Depuis un client indépendant, vérifiez la validité HTTPS et la redirection HTTP vers HTTPS,
   le rejet des ressources/connexions WebSocket non authentifiées et le blocage temporaire
   par fail2ban sans bloquer un autre client.
5. Ne publiez jamais VNC interne 5900/noVNC 6080 ni RPC non authentifié. Limitez RPC
   à la boucle locale. Ne désactivez pas la vérification des certificats et ne modifiez pas à la légère
   les plages de proxys de confiance ; des en-têtes transférés arbitraires ne prouvent pas l'identité du client.

Caddy vérifie la session web avant de transmettre le trafic protégé du bureau. La
terminologie historique Basic Auth ne signifie pas qu'un nom d'utilisateur ou un dialogue Basic Auth
natif du navigateur est requis. Fail2ban utilise par défaut cinq échecs en 600 secondes
et un bannissement de 3600 secondes ; la boucle locale est ignorée. Les 401 passifs d'état graphique ne sont pas
des essais de mots de passe. Avec les proxys pris en charge, le blocage peut être logique dans Caddy
plutôt qu'un DROP des paquets de l'IP du client final.

### Interface native et Ledger

**Fenêtre native Linux.** Utilisez un bureau local X11/XWayland authentifié.
`DISPLAY` identifie l'affichage ; Xauthority est le cookie privé qui autorise
l'accès. Conservez le cookie de l'hôte à son emplacement normal (`XAUTHORITY` s'il est défini).
L'outil auxiliaire le copie dans un volume d'exécution privé en lecture seule. N'utilisez pas
`xhost +` et ne changez pas le propriétaire du cookie de l'hôte. Après construction des images de base :

```bash
test -n "$DISPLAY" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

Vous devriez obtenir une fenêtre Electron Cash native, sans noVNC ni services web.
Arrêtez avec les mêmes fichiers avant de revenir au mode navigateur :

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
```

**Fenêtre native macOS.** Installez/démarrez Docker Desktop et XQuartz. Le lanceur
nécessite Compose **2.24.4+** pour son fichier `!override` généré. Il nécessite aussi
Python 3 sur l'hôte et le `xauth` de XQuartz dans le PATH du shell
(normalement `/opt/X11/bin`), ainsi que les outils macOS standard. Supprimez les conteneurs/réseau du mode
courant avec son `down` normal sans supprimer les volumes :
le lanceur refuse un projet qui possède déjà ces ressources.
Sur **Intel**, après construction de l'image de base du portefeuille, exécutez :

```bash
bash scripts/mac-gui.sh
```

Sur **Apple Silicon**, choisissez explicitement les plateformes d'image prises en charge : portefeuille
`linux/amd64` sous émulation et Tor `linux/arm64`. Le lanceur accepte un fichier
`ECD_PLATFORM_OVERRIDE` validé ; il ne sélectionne pas ces plateformes
automatiquement. Cet exemple POSIX crée un fichier temporaire, construit l'image
correspondante du portefeuille, exécute le lanceur et supprime le fichier temporaire à la sortie :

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

Le lanceur gère les cookies d'affichage/paramètres d'écoute temporaires et restaure les
paramètres précédents à la sortie. Terminez ou annulez les assistants et fermez la dernière fenêtre
du portefeuille pour terminer le lanceur au premier plan ;
il supprime ses conteneurs tout en conservant les volumes du portefeuille. Il s'agit d'un accès bureau local,
pas de X11 public. L'image arm64 native de Tor évite ses limites seccomp sous émulation amd64 ;
ne désactivez pas le bac à sable pour les contourner.
Voir la [validation des plateformes](platform-validation.md) pour les configurations observées,
les limites d'architecture native et les instructions d'affichage SSH des mainteneurs.

**Ledger.** Utilisez uniquement Docker Engine natif Linux, le fichier GUI et
`docker-compose.hw.yml`. Définissez `HW_USB_GID` avec le groupe propriétaire du nœud USB
Ledger de l'hôte et configurez les autorisations nécessaires sur l'hôte ; voir la
[validation des plateformes](platform-validation.md#ledger--native-linux).

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml build --pull --no-cache electron-cash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml up -d
```

Déverrouillez l'appareil et ouvrez son application BCH **sur l'appareil**. Ne saisissez jamais son code PIN ou
sa graine dans le navigateur, le terminal ou les journaux. Seule l'image matérielle du portefeuille obtient
l'accès USB ; elle ne nécessite pas de conteneur privilégié. Le moteur filtre les identifiants
Ledger, mais le fichier supplémentaire expose le bus USB Linux de l'hôte, pas seulement
un appareil. Écartez de ce parcours les appareils USB sensibles sans rapport. Aucune compatibilité
avec tous les modèles, aucun autre moteur de portefeuille matériel, aucune prise en charge Ledger sous Docker
Desktop ni certification de signature de transactions n'est revendiquée.

### Mode sans interface graphique et RPC

Ce mode exécute le démon sans bureau, pour les opérateurs à l'aise avec
l'interface en ligne de commande du portefeuille. Après construction, démarrez-le et attendez son état sain/prêt :

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
docker compose -f docker-compose.yml -f docker-compose.headless.yml exec --user 10001:10001 electron-cash /opt/electroncash-venv/bin/electron-cash daemon status
```

Pour un réseau autre que `mainnet`, ajoutez son option CLI, comme `--chipnet`, avant
`daemon status`. Aucun Xvfb/Openbox/RFB/websockify n'est démarré. La configuration de base
nécessite toujours `BASIC_AUTH_PASSWORD` pour l'interpolation Compose, bien que les services
web ne démarrent pas. Les véritables portefeuilles chiffrés nécessitent le chargement/déverrouillage par l'opérateur ;
`WALLET_AUTO_CREATE` est une fonction de test réservée aux portefeuilles jetables sur `chipnet`, pas une
méthode de configuration en production. Attendez la disponibilité avant les opérations CLI : des commandes
prématurées peuvent écrire la configuration amont pendant l'initialisation. Le démarrage et
les contrôles de santé utilisent eux-mêmes un ping local du démon en lecture seule.

JSON-RPC permet à l'automatisation de contrôler le portefeuille. Il est désactivé par défaut
(`JSONRPC_ENABLED=false`) et nécessite des `JSONRPC_USER` et
`JSONRPC_PASSWORD` **distincts** et non vides dans `.env`. Seul le fichier RPC explicite l'active et le publie :

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml -f docker-compose.rpc.yml up -d
```

L'écoute sur l'hôte est `127.0.0.1:50001` ; `JSONRPC_HOST_PORT` change le port hôte
et `JSONRPC_PORT` le port interne. Le démon interne exige aussi une authentification par
mot de passe. Ne mettez pas les identifiants dans les URL, l'historique du shell ou les journaux partagés.
Les fichiers GUI natif et RPC ne peuvent pas être combinés. N'exposez jamais publiquement le pouvoir de signature/automatisation ;
arrêtez avec la même liste complète de fichiers une fois terminé.

## Dépannage et mise à niveau

Les constructions utilisent Ubuntu 24.04 et les dépôts Ubuntu signés. Les nouvelles constructions récupèrent
l'image de base 24.04 actuelle.
Les révisions des paquets système peuvent changer avec les mises à jour de sécurité ; des constructions
séparées ne sont donc pas nécessairement identiques octet pour octet. Les sources critiques de l'application et
les dépendances Python directes restent fixées et vérifiées ; examinez l'inventaire des paquets et les résultats de sécurité
de chaque construction avant utilisation.

La surveillance des mises à jour et ses limites sont décrites dans la [politique de sécurité](../SECURITY.md) ;
les alertes exigent une revue humaine avant modification des sources fixées ou des empreintes d'images.

Si la limite de l'API GitLab anonyme bloque la revue de sécurité, un opérateur
ayant déjà `glab` authentifié auprès de GitLab peut facultativement lancer le contrôle avec
son jeton existant dans l'environnement de la commande. Désactivez d'abord le traçage du shell et
ne mettez pas le jeton dans `.env`, les journaux ou les rapports :

```bash
GITLAB_TOKEN="$(glab config get token --host gitlab.com)" ./scripts/ci.sh gate
```

L'authentification est facultative et ne remplace pas la revue des sources et la revue humaine
de sécurité requises.

### Mettre à niveau sans perdre les données du portefeuille

1. Créez une sauvegarde chiffrée et vérifiez la récupération avant la mise à niveau.
2. Procurez-vous la version révisée voulue. Comparez le nouveau `.env.example` à
   votre `.env` sans écraser les secrets ; vérifiez les entrées de version/empreinte et les choix
   d'images. Examinez Compose résolu localement en retirant les secrets avant tout partage.
3. Terminez les opérations du portefeuille en attente et arrêtez le déploiement actuel avec
   `docker compose stop`, en utilisant sa liste complète de fichiers de mode. Préservez `.env`, les données
   du portefeuille et les volumes persistants. Reconstruisez et recréez les conteneurs avec
   exactement **le même projet Compose et les mêmes fichiers de mode**. Pour le mode par défaut :

   ```bash
   docker compose --env-file .env config --images
   docker compose build --pull --no-cache
   docker compose up -d
   ```

4. Ouvrez le portefeuille, vérifiez le réseau et les données, puis reconnectez-vous si nécessaire.

Pour la mise à jour v1.0 → v1.0.1, conservez `.env`, le projet Compose et
les volumes persistants. Comparez `EC_VERSION`, `EC_COMMIT` et `EC_ARCHIVE_SHA256`,
`NOVNC_VERSION`, `NOVNC_COMMIT` et `NOVNC_ARCHIVE_SHA256`, ainsi que chaque
paire `CADDY_VERSION`/`CADDY_ARCHIVE_SHA256` et `TOR_VERSION`/`TOR_SOURCE_SHA256`
avec le `.env.example` révisé ; mettez à jour les valeurs associées ensemble avant
la reconstruction. Conservez une sauvegarde chiffrée distincte ainsi que les sources et paramètres précédents
révisés pour que la récupération ou le retour arrière puisse utiliser l'ancienne version. Ne supprimez pas
les volumes. Après mise à jour ou retour arrière, vérifiez le démarrage, le réseau et les données du portefeuille.

Le parcours v0.4 → v1.0 pris en charge ne nécessite **aucune conversion des fichiers de portefeuille**. Les préférences
existantes des extensions/Fusion et le marqueur de propriétaire restent ; aucune version intermédiaire
n'existe. Les modifications d'environnement prennent effet à la recréation.
La mise à niveau depuis l'authentification web uniquement en mémoire nécessite le chargement du nouveau
client et une nouvelle connexion : les sessions uniquement en mémoire perdues ne sont pas récupérables.
N'utilisez jamais `down --volumes` pour mettre à niveau.

### Diagnostiquer par symptôme

Commencez par `docker compose ps` et `docker compose logs`, avec les mêmes
fichiers de mode que votre déploiement. Partagez uniquement des journaux expurgés, jamais `.env`, les graines,
les fichiers de portefeuille, les bases d'authentification ou les identifiants.

| Symptôme | Première vérification et prochaine étape non destructive |
|---|---|
| Connexion rejetée ou accès refusé | Vérifiez le nom d'hôte, l'expiration du cookie/de la session et l'échappement du mot de passe dans `.env` (`$$`). Après modification des paramètres, recréez les conteneurs avec `up -d` ; reconnectez-vous. Un 403 peut signaler une erreur de politique d'origine, pas un mauvais mot de passe. |
| La page ne se connecte pas | Vérifiez la disponibilité des services et le port HTTP choisi. Changez les ports hôtes de la passerelle en cas de conflit ; ne publiez pas noVNC directement. |
| Message de fin de session ou bureau vide | Si la dernière fenêtre/le dernier assistant s'est terminé, utilisez `up -d` et gardez l'onglet ouvert. Sinon, examinez les journaux du portefeuille pour un plantage ou une erreur de démarrage ; ne supprimez pas les données. |
| Tor sain mais portefeuille hors ligne | Vérifiez les journaux Tor et l'accessibilité des réseaux/serveurs externes. La disponibilité SOCKS locale ne prouve pas la connexion Internet. Ne partagez jamais de graines pour ce diagnostic. |
| Portefeuille vide ou mauvais réseau | Vérifiez `NETWORK` et les variables héritées du shell ; sélectionnez le réseau voulu et recréez les conteneurs avant d'envisager la restauration. Les autres réseaux ont un état distinct. |
| Échec de sauvegarde ou restauration | Vérifiez volume/réseau/mode sélectionnés, chemin d'archive et invites de mot de passe. Conservez tout enregistrement/instantané de récupération en attente ; suivez le résultat du retour arrière signalé plutôt que de supprimer les volumes. |
| La fenêtre native ne s'ouvre pas | Sous Linux, vérifiez `DISPLAY`, Xauthority et X11/XWayland local. Sous macOS, vérifiez Docker Desktop, XQuartz et la sortie du lanceur ; utilisez le [guide de validation des plateformes](platform-validation.md), pas `xhost +` ni seccomp désactivé. |
| Disposition du clavier ou raccourcis défaillants | Donnez le focus au champ, utilisez les touches supplémentaires/la saisie virtuelle de noVNC ou le mode natif ; voir le [clavier navigateur](#clavier-du-navigateur). |
| Paramètre langue/thème/Fusion/réseau non valide | Corrigez `.env` et recréez les conteneurs. Le démarrage rejette les valeurs non valides plutôt que de choisir silencieusement un autre paramètre. |

### Réinitialiser uniquement l'authentification web

Utilisez cette étape avancée de récupération uniquement après avoir identifié un problème avec le stockage
des sessions web. S'il est corrompu, illisible, non inscriptible ou non pris en charge,
l'authentification refuse l'accès plutôt que de le remplacer ou de revenir au stockage en mémoire.
Les données du portefeuille sont séparées. Voir les [contrôles d'accès web et de récupération](../SECURITY.md#web-access-and-recovery-controls).

Dans un shell POSIX avec Python 3 sur l'hôte, résolvez et examinez le volume d'authentification **exact**
de ce déploiement, en arrêtant/supprimant ses conteneurs sans supprimer les volumes :

```bash
AUTH_VOLUME="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["volumes"]["auth-session-data"]["name"])')"
docker compose down
docker volume inspect "$AUTH_VOLUME"
```

Vérifiez que le nom examiné appartient uniquement au stockage d'authentification de ce
déploiement. Alors seulement, supprimez ce volume précis et recréez les conteneurs :

```bash
docker volume rm "$AUTH_VOLUME"
docker compose up -d
```

Les utilisateurs doivent se reconnecter. Ne supprimez pas les volumes du portefeuille/Tor et n'utilisez pas
`down --volumes`. Ne mettez pas les bases d'authentification dans les journaux ni les lots partagés.

## Essayer sans fonds

Découvrez le bureau dans le navigateur avec une copie distincte et jetable des sources et un nouveau
portefeuille `chipnet` sans fonds. N'importez jamais de véritable portefeuille, graine ou clé privée ;
n'envoyez pas de fonds et ne publiez pas d'adresse de financement.

1. Suivez les [prérequis](#choisir-votre-configuration). **Avant de construire ou démarrer**,
   créez `.env` seulement s'il est absent de la copie jetable et définissez un
   `BASIC_AUTH_PASSWORD` unique (`$$` pour un `$` littéral), `NETWORK=chipnet`,
   `ECD_WALLET_VOLUME=ecd-v1-demo-wallet` et `ECD_TOR_VOLUME=ecd-v1-demo-tor`.
   Conservez `MODE=novnc`, `USE_TOR=true`, `CASHFUSION_AUTO_FUSE=false`,
   `WALLET_AUTO_CREATE=false` et `JSONRPC_ENABLED=false`. Utilisez uniquement le fichier Compose
   de base, sans fichiers natifs/RPC.
2. Conservez `CADDY_EDGE_BIND=127.0.0.1` et `CADDY_SITE_ADDRESS=localhost`. Choisissez
   des ports hôtes libres, par exemple `CADDY_HTTP_HOST_PORT=18080` et
   `CADDY_HTTPS_HOST_PORT=18443`. Donnez aux cinq images produites des étiquettes locales inutilisées et réservées
   à la démonstration via `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`,
   `CADDY_IMAGE` et `FAIL2BAN_IMAGE`.
3. Vérifiez que le projet `ecd-v1-demo`, les deux noms de volumes explicites, tous les volumes préfixés
   par le projet, les étiquettes d'images et les ports sont libres ; choisissez d'autres noms/ports si nécessaire.
   Utilisez un shell sans paramètres Compose/d'exécution hérités : les variables du shell
   remplacent `.env`. Examinez le modèle résolu localement (il contient le mot de passe ;
   ne le partagez pas). Confirmez uniquement `chipnet`, des ports de boucle locale et des ressources jetables :

```bash
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo config
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo build --pull --no-cache
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo up -d
```

Ouvrez `http://127.0.0.1:18080/` (adaptez le port choisi), connectez-vous et créez
le nouveau portefeuille `chipnet` de façon interactive. Essayez le clavier, la langue/le thème et
la fermeture/réouverture de l'application. Répétez la même commande `up -d` délimitée
pour redémarrer ou recréer. Gardez les graines et mots de passe privés. Les services externes de test
peuvent être indisponibles ; examiner les paramètres CashFusion ne démontre pas la
fusion sur `chipnet`, et **cet essai ne doit pas démarrer de tour**.

Arrêtez avec `docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo down`.
Seulement après avoir confirmé que **chaque volume résolu appartient exclusivement à cet
essai jetable**, répétez cette commande avec `--volumes` pour effacer ses données.
Conservez les mêmes `.env`, fichier Compose et projet. N'appliquez jamais ce nettoyage aux véritables
ressources de portefeuille et n'utilisez pas de purge Docker globale.

## Options techniques et limites

Utilisez cette section pour connaître précisément la configuration ou le comportement des sessions.
Au quotidien, les paramètres du [démarrage rapide](#installation-et-premier-lancement) suffisent.

### Clavier du navigateur

noVNC transmet le texte ordinaire et les touches d'édition, mais le navigateur ou le système
d'exploitation peut intercepter les raccourcis de changement d'application ou de sélection de la
barre d'adresse. Utilisez les boutons supplémentaires pour Ctrl/Alt et Ctrl-Alt-Suppr. Vérifiez
le focus après un changement de fenêtre et relâchez les touches modificatrices bloquées après une perte de focus.

Le bouton clavier demande le clavier à l'écran de votre appareil/navigateur via
un champ texte masqué. Ce n'est pas une grille de clavier cliquable ; les navigateurs de bureau peuvent
ne montrer aucun clavier à l'écran. Le texte va au champ distant ; les touches spéciales utilisent la
barre d'outils. Les dispositions, touches mortes et méthodes de saisie (IME) varient. Essayez la saisie de texte virtuelle
ou une fenêtre native prise en charge si votre disposition fonctionne mal. Ne collez jamais de
graine dans le presse-papiers du navigateur. Un clavier virtuel ne protège pas contre
la capture d'écran ni tous les enregistreurs de frappe. La prise en charge couvre les combinaisons navigateur/appareil
exercées, pas une compatibilité IME universelle ; ces commandes ne s'appliquent pas aux
modes natif ou sans interface graphique.

### Réseaux et cycle de vie

`NETWORK=mainnet` est la valeur par défaut pour les BCH réels. Electron Cash 4.4.7 prend en charge
exactement `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` et `regtest` ;
les valeurs vides/inconnues arrêtent le démarrage. Définissez `NETWORK` dans `.env` et recréez les conteneurs. Pour
une sélection temporaire uniquement sous Bash :

```bash
NETWORK=chipnet docker compose up -d
```

Répétez cette sélection lors des opérations suivantes ou enregistrez-la dans `.env` pour éviter de
revenir accidentellement à `mainnet`. Le réseau `mainnet` utilise la racine du volume ; les autres réseaux
ont des sous-répertoires distincts pour les portefeuilles, la configuration et l'état des extensions
externes. Les fichiers Compose supplémentaires choisissent des possibilités, pas des réseaux. Supprimez
les anciens `CHIPNET=true` et `TESTNET4=true` ; ne remplacez pas réseaux, chemins des portefeuilles
ou langue de l'interface par `ELECTRONCASH_ARGS` (utilisez `EC_LANGUAGE` pour les nouvelles configurations
et les paramètres d'Electron Cash pour les configurations existantes).
Les serveurs de test peuvent être indisponibles. Le réseau `regtest` nécessite un serveur Electrum compatible
accessible ; ce déploiement ne contient pas de nœud BCH complet.

### Référence des sessions web

- `BASIC_AUTH_PASSWORD` doit être non vide, faire au plus 256 caractères, ne contenir aucun
  saut de ligne, retour chariot ou NUL et ne pas commencer par la valeur indicative `CHANGE_ME`.
  Ce sont des limites d'acceptation, pas un contrôle de robustesse du mot de passe.
- Les cookies temporaires n'ont ni `Max-Age` ni `Expires` ; leur session serveur expire
  après 30 minutes d'inactivité, avec une limite absolue de 24 heures après connexion.
  L'interaction avec le bureau renouvelle la limite d'inactivité ; les sondes passives ne le font pas.
  Les cookies mémorisés ont un `Max-Age` et une échéance serveur fixe de 30 jours.
- L'application n'enregistre pas le mot de passe de connexion dans `localStorage`,
  `sessionStorage` ou les URL. L'authentification utilise un cookie HTTP `HttpOnly`, `SameSite=Strict`,
  avec `Secure` sous HTTPS. Le remplissage automatique par le gestionnaire de mots de passe du navigateur est autorisé ;
  cela ne promet pas que votre navigateur ne conserve aucun identifiant ni trace.
- Les sessions valides survivent au redémarrage, à la recréation et à down/up seulement tant que le cookie
  du navigateur, le volume d'authentification dédié et l'échéance initiale restent. Recréer avec
  le même mot de passe les préserve. Le changer et recréer les révoque ;
  revenir à l'ancien ne réactive pas les anciennes sessions.
- Visiter `/` révoque une session temporaire ; une session mémorisée valide redirige
  vers le bureau. Un POST de même origine vers `/auth/logout` révoque les deux types.
  Les vérifications d'état/récupération des autres onglets ne vous déconnectent pas. Les erreurs réseau, 5xx et
  403 ne prouvent pas l'expiration ; un 401 explicite vous ramène à la connexion.
- La suppression, la sauvegarde et la restauration du portefeuille ne copient ni ne réinitialisent les sessions web.
  Le stockage serveur conserve une empreinte de chaque jeton de session opaque, pas le jeton réutilisable ;
  les limites détaillées de SQLite, de génération des identifiants et de compromission sont dans les
  [contrôles d'accès web et de récupération](../SECURITY.md#web-access-and-recovery-controls).

### Provenance des extensions

`plugins.json` enregistre sources, versions, empreintes SHA-256 des sources/ZIP
et activation des extensions intégrées. Les constructions rejettent les empreintes différentes et le démarrage revérifie les
éléments fournis. Il n'existe ni registre ouvert d'extensions ni téléchargement d'extension à l'exécution.
Pour modifier une extension, examinez son code, actualisez délibérément les entrées de version/empreinte
et reconstruisez. Des empreintes correspondantes confirment l'identité des fichiers déclarés.
Elles n'établissent pas que du code arbitraire d'extension est sûr.

### Commandes CashFusion

Ces valeurs initiales ne s'appliquent qu'aux préférences manquantes du portefeuille :

| Variable | Valeur par défaut / signification |
|---|---|
| `CASHFUSION_FUSION_MODE` | `custom` |
| `CASHFUSION_FUSE_DEPTH` | `3` tours ; `0` signifie illimité dans Electron Cash |
| `CASHFUSION_SELF_FUSE_PLAYERS` | `1`, sans autofusion entre participants du même portefeuille |
| `CASHFUSION_SELECTOR_MODE` | `count` ; alternatives `size`, `fraction` |
| `CASHFUSION_SELECTOR_COUNT` | `10` pièces visées |
| `CASHFUSION_SELECTOR_SIZE_BCH` | `0.0001` BCH pour la sélection par taille |
| `CASHFUSION_SELECTOR_FRACTION` | `1.0`, intervalle 0.0–1.0, pour la sélection par fraction |
| `CASHFUSION_QUEUED_AUTOFUSE` | `4` |
| `CASHFUSION_AUTOFUSE_CONFIRMED_ONLY` | `true` |

Le profil initial utilise le mode `custom`, un participant du portefeuille par
tour (pas de fusion avec lui-même) et la participation automatique uniquement lorsque toutes les pièces du portefeuille
sont confirmées. La file d'attente et la sélection n'activent pas la fusion automatique
tant que `CASHFUSION_AUTO_FUSE=false`. Les modes pris en charge sont `normal`, `consolidate`,
`fan-out` et `custom` ; profondeur 0–10, participants 1–2, nombre 10–9999 et file
1–10. La sélection par taille doit être d'au moins 0.0001 BCH avec au plus huit décimales ;
la fraction doit être comprise entre 0.0–1.0. Utilisez un point décimal dans `.env`, quelle que soit
la langue de l'interface.

Des commandes de déploiement distinctes s'appliquent à la fusion manuelle comme automatique :

- `CASHFUSION_FEE_BUDGET=0` n'ajoute pas de plafond de frais. Un entier positif plafonne la contribution
  attribuable du portefeuille source aux frais de minage par tour, en satoshis, vérifiée
  sur la transaction finale avant signature. Ce n'est pas un budget cumulatif de dépenses.
- `CASHFUSION_MIN_UTXO=1000` exclut les entrées inférieures à 1 000 satoshis ; l'égalité est
  autorisée sous réserve de l'admissibilité normale. Zéro n'ajoute aucun seuil. Si une entrée est
  trop petite, tout son groupe d'adresse natif est exclu, préservant les liens
  et les exclusions natives de pièces gelées/jetons/confirmations.
- Un plafond positif rejette la provenance source brute/mixte ou plusieurs participants du
  même portefeuille lorsque sa contribution ne peut pas être bornée de manière sûre.
  Les limites se lient à chaque objet de fusion ; les nouvelles tentatives revérifient la transaction finale,
  sans base de dépenses partagée. Les préférences enregistrées du portefeuille ne peuvent pas les désactiver.
- Les deux valeurs doivent être des entiers de 0 à 2 100 000 000 000 000. Les valeurs vides, négatives,
  fractionnaires, mal formées ou supérieures empêchent le démarrage. Recréez les conteneurs après modification
  de `.env`. Ces commandes de déploiement sont liées par empreinte à Electron Cash 4.4.7,
  ce ne sont pas des préférences amont. `CASHFUSION_TARGET` n'est pas pris en charge ; utilisez les sélecteurs natifs
  par nombre/taille/fraction.

### Images, stockage et limites de sécurité

[`.env.example`](../.env.example) est la référence de configuration. Elle fixe
Electron Cash, noVNC, Tor et Caddy avec leurs identités/empreintes sources. `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`, `CADDY_IMAGE` et
`FAIL2BAN_IMAGE` nomment facultativement les images produites localement ; les valeurs de passerelle utilisent des étiquettes
v1.0 locales. Reconstruisez plutôt que de remplacer par des images distantes non vérifiées.

Les processus du portefeuille s'exécutent avec UID/GID 10001:10001. Le démarrage rejette les propriétaires non sûrs
ou les liens symboliques plutôt que de réparer silencieusement un contenu inconnu ; l'état persistant
modifiable du portefeuille reste sous `/home/electroncash/.electron-cash`.
Les sessions web utilisent un volume distinct `auth-session-data` appartenant au projet et monté
uniquement dans auth-session sous `/auth-data/` (base `/auth-data/sessions.sqlite`).
La notification du cycle de vie graphique ne nécessite ni socket Docker, ni accès aux PID de l'hôte, ni capacités
supplémentaires. Son observateur passif de récupération utilise un délai de requête de 3 secondes,
un intervalle de 5 secondes à l'état terminé et un recul après panne plafonné à 30 secondes ; les services
web ont jusqu'à six secondes pour notifier la page chargée avant de s'arrêter.

Racines en lecture seule, stockage temporaire/ressources limités, capacités restreintes,
processus du portefeuille sans root, sessions web/TLS/fail2ban et sauvegardes chiffrées sont des
couches de protection, **pas un audit ni une garantie absolue de sécurité**. Un
hôte compromis ou un administrateur Docker peut lire les données du portefeuille. L'avis `ecdsa`
non corrigé **CVE-2024-23342** reste applicable ; les opérations privées nécessitent le
moteur natif BCH secp256k1 vérifié, sans prétendre à une correction amont.

Lisez la [politique de sécurité](../SECURITY.md) et la [validation des plateformes](platform-validation.md)
pour les limites détaillées et les frontières observées des plateformes. Les commandes de validation des mainteneurs
et leurs preuves figurent dans la [section validation du README](../README-FR.md#validation) ;
les vérifications synthétiques ne certifient pas tous les systèmes macOS, modèles matériels, architectures
ou déploiements publics.
