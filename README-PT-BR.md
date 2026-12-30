<p align="center"><sub><a href="README.md">English</a> · <a href="README-ES.md">Español</a> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <strong>Português (Brasil)</strong> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

O Electron Cash Docker reúne em uma instalação Docker o [Electron Cash](https://github.com/Electron-Cash/Electron-Cash), a carteira SPV de Bitcoin Cash, e suas dependências. Use a interface padrão no navegador via noVNC, uma janela nativa no Linux/X11 ou macOS/XQuartz ou o modo sem interface gráfica (headless) com JSON-RPC opcional. A carteira mantém os dados em volumes gerenciados pelo Docker, usa o Tor para o tráfego e permite o uso manual do CashFusion.

## Recursos

- Electron Cash 4.4.7 com armazenamento persistente dos dados da carteira e das configurações.
- Interface gráfica no navegador via noVNC e modos de desktop Linux X11 e macOS XQuartz.
- Suporte a `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` e `regtest`.
- Contêiner auxiliar do Tor para o tráfego do Electron Cash e do CashFusion configurado explicitamente para usá-lo.
- Por padrão, o CashFusion está ativado e a fusão automática está desativada.
- Modo headless e JSON-RPC opcional protegido por senha.
- Backup criptografado e restauração da carteira por scripts.
- Contêiner da carteira executado sem privilégios de root e plugin Flipstarter Helper incluído e verificado.
- Todos os idiomas oficiais da interface gráfica do Electron Cash e tela de acesso web do ECD traduzida.
- Tema nativo do Electron Cash na inicialização com `DARK_MODE=false|true`.
- Sistemas de arquivos raiz somente para leitura, permissões restritas, no-new-privileges, limites de recursos e logs e RFB direto apenas por loopback.

## Demonstração

A demonstração mostra o login pelo navegador, as conexões de rede e as configurações do Tor e do CashFusion com uma carteira vazia e descartável. Não são usados fundos reais nem realizadas transações.

![Demonstração do Electron Cash Docker](docs/assets/electron-cash-docker-demo.gif)

Experimente a interface no navegador com uma carteira descartável da `chipnet`, sem fundos reais. O [guia do usuário](docs/USER-GUIDE-PT-BR.md#experimente-sem-fundos) explica como preparar um ambiente local isolado e remover apenas os recursos descartáveis.

## Início rápido

> [!NOTE]
> Use uma carteira descartável da `chipnet` para explorar a interface sem fundos reais.

### Requisitos

- Docker Engine 20.10 ou posterior.
- A configuração de compilação exige Docker Compose 2.27 ou posterior. A validação com o Compose 2.27.0 cobre a compilação do Caddy e a inicialização com imagens já criadas. O Compose 5.3.1 também conseguiu resolver a configuração.
- Os requisitos de memória e disco variam conforme a plataforma e a carga. Compilar do zero exige recursos adicionais além dos necessários para executar as imagens.

### Preparar

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> Ao atualizar, mantenha o `.env` existente e compare-o com `.env.example`.
> Defina uma senha real em `BASIC_AUTH_PASSWORD` antes de criar os contêineres.
> Escreva `$$` para cada `$` literal na senha.

### Compilar

```bash
docker compose build --pull --no-cache
```

### Iniciar

```bash
docker compose up -d
```

Abra <http://127.0.0.1/> e digite a senha. Na primeira inicialização, o Electron Cash abre o assistente de configuração da carteira. O Docker Compose cria o volume `bchforge-electron-cash-data`, montado em `/home/electroncash/.electron-cash`. Ele persiste após reinicializações e operações normais de `docker compose down`. O contêiner da carteira usa o UID/GID `10001:10001`.

### Parar

```bash
docker compose down
```

## Modos de acesso e plataformas

| Modo | Acesso e limitações |
|---|---|
| Navegador | O noVNC funciona com o Docker no Windows. Não há suporte ao modo de desktop nativo do Windows. |
| Desktop Linux | X11 ou XWayland com tela autenticada |
| Desktop macOS | XQuartz e Docker Desktop. Consulte as instruções da plataforma. |
| Headless | Serviço em segundo plano. O JSON-RPC é independente e opcional. |
| Ledger | Docker Engine nativo do Linux com X11 e dispositivo Ledger compatível. Sem suporte no macOS, no Docker Desktop para Windows ou com outras carteiras de hardware. |

Consulte o [guia do usuário](docs/USER-GUIDE-PT-BR.md) para instalar e conhecer as limitações de cada plataforma.

- **Headless:** inicie o serviço sem interface gráfica:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC:** opcional, desativado por padrão e protegido por senha quando ativado. Use os arquivos adicionais dos modos headless e RPC com credenciais JSON-RPC não vazias no `.env`. A porta do host fica vinculada a `127.0.0.1`:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  A configuração base do Compose ainda exige `BASIC_AUTH_PASSWORD` para interpolar as variáveis no modo headless. O JSON-RPC tem credenciais próprias.

- **Ledger:** só há suporte pelo procedimento documentado com Docker Engine nativo do Linux, X11 e um dispositivo Ledger compatível. Não há suporte no macOS, no Docker Desktop para Windows ou com outras carteiras de hardware. Consulte a [validação de plataformas](docs/platform-validation.md) para ver o comando padrão do Compose, a configuração do grupo USB e os limites dos testes de hardware.

### Desktop Linux com X11

Execute em uma sessão gráfica local do Linux com tela X11/XWayland autenticada. Mantenha o arquivo Xauthority do host no local habitual. O Compose valida o cookie ativo e o copia para um volume privado de execução, somente para leitura no contêiner da carteira. Não é preciso converter o cookie manualmente, alterar o proprietário nem executar `xhost`.

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

O cookie e o socket X11 do host são montados somente para leitura. O cookie original não é regravado nem muda de proprietário. Pare a interface gráfica antes de voltar ao navegador:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

Para uma tela encaminhada por SSH, use o executor de testes de plataforma descrito em [validação de plataformas](docs/platform-validation.md). Uma tela encaminhada por `localhost` não é montada diretamente no contêiner.

### Desktop macOS com XQuartz

Consulte as [instruções de instalação no macOS](docs/USER-GUIDE-PT-BR.md#interface-nativa-e-ledger) para configurar o Docker Desktop e o XQuartz, conferir os requisitos do inicializador e selecionar a plataforma no Apple Silicon. Em Macs Intel, depois de compilar a imagem da carteira, execute o inicializador do desktop. Ele gerencia o acesso temporário ao XQuartz exigido pelo Docker Desktop e restaura as configurações anteriores ao sair:

```bash
bash scripts/mac-gui.sh
```

## Redes

As redes disponíveis são `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` e `regtest`. A rede padrão é `mainnet`. Defina `NETWORK` para selecionar a cadeia, por exemplo:

```bash
NETWORK=chipnet docker compose up -d
```

Os dados da carteira e da configuração ficam isolados por rede no volume persistente. Guarde backups separados de cada rede e selecione a mesma rede ao restaurar. Os arquivos adicionais do Compose selecionam o modo de execução e não variam por rede.

A disponibilidade de servidores de teste e de rodadas do CashFusion não é garantida. A rede `regtest` exige um servidor compatível e acessível.

## Backup e restauração da carteira

> [!IMPORTANT]
> Mantenha a frase de recuperação offline e separada do Docker. Crie backups criptografados
> e teste a recuperação antes de depender deles.

No Linux, use os scripts de backup e restauração fornecidos.

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

No Windows, use o PowerShell:

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

O backup solicita uma senha de criptografia. A restauração valida o arquivo e a rede, avisa antes de substituir a carteira ativa e mantém um volume temporário do Docker para reverter a operação se ela falhar. Selecione a mesma `NETWORK` para restaurar o backup. Os dados das outras redes no volume são preservados. O inicializador POSIX está documentado para Linux. No Windows, use o inicializador do PowerShell.

## Tor e CashFusion

Por padrão, o Electron Cash e o CashFusion usam o endereço SOCKS interno `tor-proxy:9050`. Ele não funciona como gateway transparente e não encaminha o tráfego do navegador, do host ou de outros aplicativos pelo Tor.

Por padrão, o CashFusion está ativo para uso manual e a fusão automática está desativada (`CASHFUSION_AUTO_FUSE=false`). Para desativar o plugin por completo, defina `CASHFUSION_ENABLED=false` no `.env`. Os ajustes iniciais só preenchem preferências ausentes na carteira e preservam as alterações feitas no Electron Cash. Carteiras criptografadas continuam exigindo a senha normal da carteira antes de iniciar o CashFusion.

O CashFusion combina moedas com as de outros participantes para aumentar a privacidade das transações, sem garantir o anonimato. Configure a instalação no `.env` e as preferências da carteira no Electron Cash. Consulte os [controles do CashFusion](docs/USER-GUIDE-PT-BR.md#controles-do-cashfusion) para ver todos os ajustes e limites.

O Flipstarter Helper incluído é um plugin Qt. Os plugins são verificados durante a compilação da imagem e não são baixados durante a execução.

## Configuração e atualizações

### Idioma

O Electron Cash inicia em inglês (`EC_LANGUAGE=en_US`). Novas configurações aceitam os 38 códigos de idioma oficiais do Electron Cash 4.4.7. O valor `EC_LANGUAGE=` seleciona Sistema. As configurações existentes mantêm a escolha salva nas preferências após reiniciar. A tela de acesso do ECD acompanha o idioma em uso ao recarregar a página. O README e o guia do usuário estão disponíveis em oito idiomas. Veja no [guia de idiomas](docs/USER-GUIDE-PT-BR.md#configurar-idioma-e-aparência) como funcionam a seleção de idioma alternativo e a entrada pelo navegador.

### Tema

`DARK_MODE=true` seleciona o tema escuro nativo do Electron Cash. Se o valor estiver ausente, vazio ou for `false`, será usado o tema claro nativo, mesmo que o escuro tenha sido salvo. Outros valores impedem a inicialização. O tema é aplicado uma vez antes do Qt a cada inicialização. Alterações na interface podem durar a sessão atual. Recrie os contêineres após alterar o `.env`. O tema não afeta o formulário de senha, o estilo do noVNC nem a configuração regional global.

### Sessão web e acesso remoto

As sessões web temporárias expiram após 30 minutos de inatividade, com limite absoluto de 24 horas. Se você selecionar **Lembrar esta sessão**, a sessão expirará em 30 dias. Consulte a [referência de sessões](docs/USER-GUIDE-PT-BR.md#referência-de-sessões-web).

> [!WARNING]
> O acesso público expõe o gateway à internet. Use uma senha forte,
> configure o HTTPS e leia o [guia de acesso remoto](docs/USER-GUIDE-PT-BR.md#acesso-local-e-remoto-protegido).

Por padrão, o gateway escuta em localhost. Para uma instalação pública, defina o domínio em `CADDY_SITE_ADDRESS` e use `CADDY_EDGE_BIND=0.0.0.0`, configure o DNS e permita conexões TCP de entrada nas portas 80 e 443. O Caddy obtém um certificado TLS público via ACME. Para uso local, a configuração padrão `localhost` está disponível por HTTP. O HTTPS local usa a autoridade certificadora interna do Caddy.

### Configuração

| Variável | Valor padrão | Finalidade |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | vazio, obrigatório | Senha do gateway web |
| `NETWORK` | `mainnet` | Selecionar a rede BCH |
| `EC_LANGUAGE` | `en_US` | Idioma inicial de novas configurações |
| `DARK_MODE` | `false` | Selecionar o tema escuro nativo |
| `CASHFUSION_ENABLED` | `true` | Ativar o plugin CashFusion |
| `CASHFUSION_AUTO_FUSE` | `false` | Ativar a fusão automática |
| `CADDY_SITE_ADDRESS` | `localhost` | Endereço do site do gateway |
| `CADDY_EDGE_BIND` | `127.0.0.1` | Endereço de escuta do gateway no host |

Consulte o [guia de configuração](docs/USER-GUIDE-PT-BR.md#opções-técnicas-e-limites) para conhecer outros ajustes, valores padrão e restrições.

### Atualizações

Ao atualizar, compare seu `.env` com o novo `.env.example`. O Git não atualiza o `.env`. Preserve seus ajustes ao atualizar as versões fixadas e os valores de integridade. Confira as imagens resolvidas antes de iniciar:

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## Notas de segurança

- Defina uma senha para a carteira no Electron Cash antes de usar valores significativos. Guarde a frase de recuperação offline e nunca a inclua no `.env`.
- Um host Docker comprometido pode ler o volume da carteira gerenciado pelo Docker.
- O gateway exige `BASIC_AUTH_PASSWORD`. O noVNC não é publicado diretamente no host. Mantenha o endereço padrão localhost, a menos que esteja configurando acesso público de propósito.
- O Tor cobre apenas o tráfego do Electron Cash e do CashFusion configurado para o endereço SOCKS interno. Ele não protege o navegador, o host ou o volume da carteira.
- A persistência não substitui o backup. Mantenha meios de recuperação independentes e backups criptografados.
- O JSON-RPC vem desativado. Ao ativá-lo, use credenciais não vazias e mantenha a porta do host restrita a localhost.

## Validação

Os mantenedores contam com verificações rápidas de análise estática e do Compose e uma validação completa de lançamento independente do provedor:

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

A validação completa inclui a primeira inicialização do Compose do zero, o ciclo de vida em várias redes, backup e restauração, a interface Linux autenticada com Xauthority no Xvfb, os contratos do inicializador do macOS e um backend simulado do Ledger. Essas verificações automatizadas não certificam equipamentos físicos. Consulte a [validação de plataformas](docs/platform-validation.md) para ver os procedimentos do Compose executados pelo usuário e os testes físicos opcionais. A validação de lançamento usa scripts locais do repositório e dispensa um executor de CI hospedado.

## Marcos concluídos do projeto

Os marcos abaixo resumem as etapas concluídas até a v1.0. As atualizações de manutenção posteriores constam no [registro de alterações](CHANGELOG.md).

- [x] `v0.1`: acesso pelo navegador, dados persistentes da carteira, Tor, plugin CashFusion com fusão automática opcional e configuração histórica específica da `testnet4`.
- [x] `v0.2`: distribuição segura de plugins, Flipstarter Helper, modo headless e JSON-RPC opcional autenticado por senha e desativado por padrão.
- [x] `v0.3`: HTTPS, autenticação por formulário e sessão, fail2ban, perfil inicial fixo do CashFusion que preserva preferências, backup criptografado e restauração testada.
- [x] `v0.4`: acesso nativo nos desktops Linux X11 e macOS XQuartz, dados isolados para cada rede compatível com a versão fixada do Electron Cash e suporte opcional ao Ledger no Docker Engine nativo do Linux. Consulte os [modos de acesso e plataformas](#modos-de-acesso-e-plataformas) para detalhes de uso.
- [x] `v1.0`: reforço da segurança na execução e no RFB interno, idiomas oficiais da interface do EC, acesso localizado do ECD e guias em inglês e espanhol, temas nativos claro e escuro, controles de orçamento de taxas e UTXO mínimo do CashFusion, sessões web persistentes e encerramento correto da interface com várias carteiras e recuperação no navegador. Leia as [notas da versão v1.0](CHANGELOG.md#v10) e a [validação de plataformas](docs/platform-validation.md) para ver detalhes e limites de suporte.

## Links do projeto

- [Repositório do projeto](https://github.com/bchforge/electron-cash-docker)
- [Guia do usuário](docs/USER-GUIDE-PT-BR.md) — instalação, sessões, recuperação, teclado do navegador e configuração completa do CashFusion.
- [Experimente sem fundos](docs/USER-GUIDE-PT-BR.md#experimente-sem-fundos)
- [Registro de alterações](CHANGELOG.md)
- [Validação de plataformas](docs/platform-validation.md)
- [Política de segurança](SECURITY.md)
- [Cadeia de fornecimento do Tor](docs/tor-supply-chain.md)

## Licença

MIT. Consulte a [licença](LICENSE). O Tor é distribuído sob a licença BSD de três cláusulas do Projeto Tor, com os avisos incluídos.
