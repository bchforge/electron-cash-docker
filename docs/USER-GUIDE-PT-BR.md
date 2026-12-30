# Electron Cash Docker — Guia do usuário

<!-- English source SHA-256: 9faa91323017038bd8712bc40e9675d1696ac26b34bd29fe4b75bed325284155 -->

## O que é o Electron Cash Docker?

O Electron Cash Docker (ECD) permite executar a carteira de Bitcoin Cash (BCH) Electron Cash 4.4.7 em um computador sob seu controle. Você pode criar ou recuperar uma carteira, receber BCH, conferir e enviar pagamentos. O Docker empacota o aplicativo e suas dependências. O Docker Compose compila e inicia os serviços em conjunto.

O ECD atende a quem deseja uma instalação consistente da carteira e sabe instalar o Docker, editar um arquivo de configuração e executar comandos no terminal. Em geral, usa-se **o navegador no mesmo computador**. Ele exibe o desktop real do Electron Cash via noVNC. A carteira é executada no contêiner, fora do navegador. Janelas nativas e automação são alternativas opcionais.

> [!IMPORTANT]
> Os dados da carteira persistem em um volume do Docker, mas esse volume **não é um backup**.
> Guarde a frase de recuperação offline e faça backups criptografados separados.
> As senhas de acesso web, de criptografia da carteira e do backup têm finalidades diferentes.
> O Docker não protege a carteira contra um host comprometido
> nem contra o administrador do Docker. O Tor e o CashFusion manual estão disponíveis,
> sem garantia de anonimato.

Este guia descreve a v1.0.1. Consulte o [registro de alterações](../CHANGELOG.md) para ver o histórico das versões.

### Índice

- [Escolha da instalação](#escolha-da-instalação)
- [Instalação, acesso e criação da primeira carteira](#instalação-e-primeira-inicialização)
- [Uso diário e encerramento](#uso-diário-e-encerramento)
- [Preferências, privacidade e plugins](#preferências-privacidade-e-plugins)
- [Backup, restauração e recuperação](#backup-restauração-e-recuperação)
- [Outros modos de acesso](#outros-modos-de-acesso)
- [Solução de problemas e atualização](#solução-de-problemas-e-atualização)
- [Experimente sem fundos](#experimente-sem-fundos)
- [Opções técnicas e limites](#opções-técnicas-e-limites)

## Escolha da instalação

Para uma carteira pessoal, comece pelo **acesso local no navegador**. O Docker e o navegador devem estar no mesmo computador, pois o endereço de loopback padrão não aceita conexões de outros computadores. Escolha outro modo apenas se precisar dos recursos dele. O acesso remoto exige configurar o HTTPS explicitamente.

| Ambiente ou tarefa | Modo de acesso |
|---|---|
| Linux, macOS ou Windows com Docker | Navegador local. Siga o [início rápido](#instalação-e-primeira-inicialização). |
| Desktop Linux com X11/XWayland | [Janela nativa](#interface-nativa-e-ledger) com o arquivo Compose da interface gráfica |
| Desktop macOS | [Janela nativa](#interface-nativa-e-ledger) com Docker Desktop e XQuartz |
| Desktop Windows | Navegador. Não há suporte a janelas nativas no Windows. |
| Carteira de hardware Ledger | [Somente Docker Engine nativo do Linux](#interface-nativa-e-ledger), com os arquivos de interface gráfica e hardware |
| Automação sem janela | [Serviço headless](#headless-e-rpc). O JSON-RPC é ativado separadamente. |
| Navegador em outro computador | [Acesso remoto protegido](#acesso-local-e-remoto-protegido) |

É necessário o Docker Engine 20.10 ou posterior. A configuração de compilação exige o Docker Compose 2.27 ou posterior.

A validação com o Compose 2.27.0 cobre a compilação do Caddy e a inicialização com imagens já criadas. O Compose 5.3.1 resolveu a configuração atual (os arquivos adicionais usam `!reset`). O consumo de memória e disco varia conforme a plataforma e a carga. Reserve recursos extras para compilar do zero. O tempo de download e compilação varia. O Docker Desktop fornece o ambiente Docker com contêineres Linux para o procedimento documentado no macOS e o acesso pelo navegador no Windows. Só a janela nativa do macOS exige XQuartz.

Execute os comandos na raiz do repositório. O [início rápido](#instalação-e-primeira-inicialização) usa um terminal POSIX no Linux/macOS. No Windows, use o PowerShell com o comando de cópia abaixo ou um terminal WSL/Git Bash com acesso ao Docker. Comandos Docker sem atribuições de variáveis do shell funcionam em ambos. Os scripts Linux ainda exigem o ambiente Linux documentado. Ter Bash no Windows não garante suporte a todos os modos do Linux.

Mantenha o mesmo projeto Compose e os mesmos arquivos adicionais (overlays) para iniciar, parar, fazer backup e atualizar. Para explorar a interface antes de criar uma carteira real, use o [teste isolado com `chipnet`](#experimente-sem-fundos).

## Instalação e primeira inicialização

> [!NOTE]
> Estes passos iniciam a interface local no navegador na **`mainnet`**, a rede de BCH reais.
> Para experimentar, siga as instruções de teste isolado com `chipnet`
> em vez de adaptar esta instalação para uma demonstração.

1. Obtenha o código da versão que deseja usar. Com o Git instalado, estes comandos baixam o repositório público e abrem seu diretório raiz:

   ```bash
   git clone https://github.com/bchforge/electron-cash-docker
   cd electron-cash-docker
   ```

2. Crie o arquivo de configurações locais `.env`. **Pule esta etapa se ele já existir** para não sobrescrever suas configurações. Em um terminal POSIX no Linux/macOS:

   ```bash
   cp .env.example .env
   ```

   No PowerShell do Windows, use este comando em vez de `cp`:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Abra o `.env` em um editor de texto local e defina uma senha forte e exclusiva em `BASIC_AUTH_PASSWORD`. Essa é a **senha de acesso web**, diferente da senha de criptografia da carteira. O modelo deixa o campo vazio. Preencha-o antes de iniciar. Escreva `$$` para representar um `$` literal nos valores sem aspas do arquivo dotenv do Compose. Para uso local normal, mantenha estes valores:

   | Ajuste | Valor para uso local |
   |---|---|
   | `NETWORK` | `mainnet` |
   | `CADDY_EDGE_BIND` | `127.0.0.1` |
   | `CADDY_SITE_ADDRESS` | `localhost` |
   | `WALLET_AUTO_CREATE` | `false` — crie sua carteira no Electron Cash |
   | `JSONRPC_ENABLED` | `false` |

   Nunca coloque uma frase de recuperação ou a senha de uma carteira real no `.env`, em comandos ou em logs. Mesmo ignorado pelo Git, o `.env` contém dados sigilosos. Proteja-o. A saída do Compose com os valores resolvidos também pode revelar segredos.

4. Compile e inicie (os comandos Docker a seguir também funcionam no PowerShell):

   ```bash
   docker compose build --pull --no-cache
   docker compose up -d
   docker compose ps
   ```

   Aguarde até que os serviços estejam prontos. A primeira compilação baixa dependências verificadas e pode demorar mais que as próximas inicializações.

5. Abra **`http://127.0.0.1/`** nesse computador. Digite a senha web e selecione **Conectar** (**Connect** em inglês). Não há nome de usuário. Para uma sessão curta, deixe **Lembrar esta sessão** (**Remember this session**) desmarcada. Só marque a opção em um dispositivo confiável. O Electron Cash aparecerá e, em um volume novo, abrirá o assistente da carteira.

   Se a porta 80 estiver em uso, defina `CADDY_HTTP_HOST_PORT=18080` (ou outra porta livre), execute `docker compose up -d` novamente e abra `http://127.0.0.1:18080/`. Mantenha `CADDY_EDGE_BIND=127.0.0.1`. Se a página não estiver pronta, consulte a [tabela de sintomas](#diagnóstico-por-sintoma).

### Criar ou restaurar sua primeira carteira

Use o assistente do **Electron Cash**, e não o formulário de acesso web. Dê à carteira um nome fácil de reconhecer e escolha o procedimento adequado:

- **Nova carteira:** para uso pessoal comum, selecione a carteira padrão e gere uma nova frase de recuperação. Anote as palavras em ordem no papel ou em outra mídia offline. Guarde a cópia longe deste computador em local privado e protegido contra perdas ou danos. Conclua a verificação da frase no assistente **antes de receber fundos**. Quem obtiver a frase poderá controlar a carteira. A senha da carteira não invalida uma frase já exposta.
- **Carteira existente:** escolha restaurar ou importar. Em um computador confiável, digite sua frase ou suas chaves diretamente no campo apropriado da carteira. Siga o assistente para esse tipo de carteira. Se usou uma extensão da frase de recuperação ou senha de derivação, guarde-a e informe-a também. Ela é diferente da senha de criptografia da carteira. Para recuperar a partir de um arquivo `.ecd.gpg`, siga as [instruções de restauração de arquivos](#restaurar-um-arquivo).

Defina uma senha de criptografia da carteira antes de usar valores significativos e conclua o assistente. Confira a rede e o estado da conexão antes de usar a carteira. Mantenha frases de recuperação, chaves privadas e senhas da carteira fora de pedidos de suporte, capturas de tela, áreas de transferência do navegador e ferramentas de teste compartilhadas. Os nomes dos controles podem variar conforme o idioma e o tipo de carteira.

Cada segredo tem uma função diferente. Não use um no lugar do outro:

| Segredo | O que protege ou recupera |
|---|---|
| `BASIC_AUTH_PASSWORD` | Acesso ao desktop pelo navegador |
| Senha da carteira | Dados privados criptografados da carteira e operações autorizadas por ela |
| Frase de recuperação | Recupera as chaves da carteira. Quem tiver a frase poderá controlar os fundos. |
| Senha do arquivo de backup | Descriptografa um backup `.ecd.gpg` |

A frase recupera as chaves da carteira correspondente, mas nem sempre recupera rótulos, outros metadados ou configurações dos plugins. Carteiras com chaves importadas ou somente para consulta podem não ter frase de recuperação. Guarde o material de recuperação original do seu tipo de carteira. Além desse material offline e independente, mantenha um arquivo criptografado.

## Uso diário e encerramento

### Receber e enviar BCH

**Para receber:** abra a carteira desejada no Electron Cash e obtenha um endereço na tela de recebimento. Confira a rede e compartilhe o endereço ou o código QR com o remetente. Acompanhe a chegada e as confirmações no histórico de transações. Um endereço de teste não serve para receber pagamentos na `mainnet`.

**Para enviar:** na tela de envio do Electron Cash, digite o endereço BCH do destinatário e o valor. Confira destino, rede, valor e taxa antes de aprovar. Desbloqueie a carteira criptografada quando solicitado. Por exemplo, ao pagar uma fatura de `0.001 BCH`, confira se a unidade exibida é BCH. Após transmitir a transação, confira o histórico e as confirmações. Fechar uma aba não cancela um pagamento já transmitido. Uma carteira somente para consulta não assina pagamentos. É preciso ter as chaves privadas correspondentes ou o dispositivo de assinatura. Um endereço ou chave pública não basta.

### Onde ficam os dados

O volume padrão `bchforge-electron-cash-data` é gerenciado pelo Docker e montado em `/home/electroncash/.electron-cash`. Os arquivos e as configurações da carteira persistem ao reiniciar ou recriar contêineres e ao executar `docker compose down`.

> [!WARNING]
> Um volume persistente não substitui um backup. Nunca use `down --volumes` com dados reais.

Volte à carteira com o mesmo volume e projeto.

### Encerrar e reiniciar a interface gráfica no navegador

Fechar uma aba desconecta o navegador, mas mantém a carteira aberta. No Electron Cash 4.4.7, **Arquivo → Sair** (**File → Quit**) ou **Ctrl+Q** fecha a janela atual e preserva o arquivo da carteira. **Arquivo → Excluir…** (**File → Delete…**) apaga o arquivo da carteira selecionada após as confirmações, verificações de senha e diálogo final do Electron Cash. Não use essa opção para fechar uma janela. Cancelar a exclusão ou uma falha ao excluir não encerra a sessão por si só.

Outras carteiras abertas, mesmo minimizadas ou ocultas, e caixas de diálogo ativas para abrir, criar ou restaurar carteiras mantêm o aplicativo em execução. Ao fechar a última carteira e concluir ou cancelar o último assistente, **o projeto padrão do navegador é interrompido**. Isso inclui o Electron Cash, os serviços web (auth-session, Caddy e fail2ban) e o Tor. A página do noVNC informa que a sessão terminou e para de tentar se reconectar. Projetos headless/RPC independentes continuam em execução. Os modos nativos têm instruções próprias de encerramento.

Para voltar, execute:

```bash
docker compose up -d
```

Deixe a mesma aba aberta. Ela pode recuperar o desktop automaticamente enquanto o cookie e a sessão do servidor forem válidos. Caso contrário, volta à tela de acesso. Após uma interrupção, aguarde cerca de 35 segundos depois que os serviços estiverem prontos, mais o tempo de carregamento da página. Encerrar a interface gráfica **não encerra a sessão web**. Carteiras fechadas mantêm seus dados. Carteiras excluídas não são recriadas. Se nenhuma restar, o assistente habitual de abertura ou criação será exibido na inicialização.

Para parar o projeto pelo terminal sem remover os contêineres:

```bash
docker compose stop
```

`docker compose start` inicia os contêineres existentes. Prefira `up -d` se o aplicativo encerrou a sessão ou se a configuração mudou. Para remover os contêineres do projeto mantendo os volumes persistentes:

```bash
docker compose down
```

Falhas temporárias de conexão permitem reconexão. Se a carteira falhar inesperadamente, o número de tentativas é limitado por `on-failure:5`. O estado unhealthy, por si só, não provoca reinicialização automática.

### Acesso web e duração da sessão

O navegador mantém um cookie de sessão HTTP. O servidor guarda o registro da sessão separado da carteira. Sem **Lembrar esta sessão**, o acesso expira **após 30 minutos sem interação com o desktop**, até o limite de **24 horas** após o acesso. Ao marcar a opção, o acesso dura até **30 dias** a partir da entrada.

A atividade do mouse e do teclado no desktop reinicia o contador de inatividade. As verificações em segundo plano não o reiniciam. A atividade é informada no máximo uma vez a cada 10 segundos. Por isso, a sessão pode expirar até 10 segundos antes de completar 30 minutos desde a última interação. Fechar a aba, sair do Electron Cash ou parar os contêineres não revoga automaticamente a sessão web.

Em uma sessão temporária, voltar à raiz do site `/` encerra a sessão e mostra o formulário de acesso. Uma sessão válida salva volta ao desktop. Consulte a [referência de sessões](#referência-de-sessões-web) para conhecer o endereço de encerramento e as demais regras de expiração e revogação. Alterar a senha web e recriar os contêineres invalida as sessões anteriores. Backups da carteira não incluem sessões web. Fechar o navegador não garante a remoção do cookie, pois alguns navegadores restauram cookies de sessão ao reabrir.

### Digitar na carteira

Clique no campo desejado do Electron Cash antes de digitar. Atalhos do navegador ou sistema podem interceptar teclas. A barra do noVNC oferece teclas adicionais e permite solicitar o teclado virtual quando disponível. Confira o foco ao trocar de janela. Para layouts, modificadores presos e entrada virtual, veja o [teclado do navegador](#teclado-do-navegador). Nunca cole a frase de recuperação na área de transferência do navegador. A entrada virtual não protege contra um computador comprometido.

## Preferências, privacidade e plugins

### Configurar idioma e aparência

Por padrão, o Electron Cash inicia em inglês (`EC_LANGUAGE=en_US`). Para uma **nova configuração**, defina `EC_LANGUAGE` no `.env` com qualquer código de idioma aceito pela versão fixada do Electron Cash. Há suporte aos 38 códigos oficiais do EC 4.4.7. Um valor vazio (`EC_LANGUAGE=`) seleciona Sistema. Apenas códigos inválidos interrompem a inicialização antes de abrir a carteira. Configurações existentes mantêm a preferência salva, inclusive Sistema ou uma chave ausente em configurações antigas. Selecione outro idioma nas preferências do Electron Cash. A escolha persiste ao reiniciar e a tela de acesso do ECD a reflete ao recarregar a página, sem reiniciar o contêiner. Há suporte a variantes regionais e escrita da direita para a esquerda. O README e o guia do usuário estão disponíveis em oito idiomas. `DARK_MODE=true` seleciona o tema escuro nativo. Um valor ausente, vazio ou `false` seleciona o claro e remove uma preferência escura salva. O analisador ignora espaços nas extremidades e diferenças entre maiúsculas e minúsculas. Valores diferentes de true/false são rejeitados.

Depois de editar o `.env`, recrie os contêineres com `docker compose up -d` e os mesmos arquivos adicionais do Compose, se aplicável. Um simples `restart` mantém o ambiente antigo. O idioma só inicializa configurações novas, inclusive em janelas nativas e no modo headless. O tema é aplicado a cada inicialização e substitui o tema salvo. Alterações na interface podem durar a sessão atual. Essas opções não alteram `LANG`, `LC_ALL`, `LANGUAGE` nem os controles do noVNC. O modo headless não tem interface gráfica. A tela de acesso segue o idioma configurado. Consulte as [configurações de idioma](../README-PT-BR.md#idioma).

### Tor e CashFusion

O Tor pode reduzir a exposição do seu endereço IP aos servidores da carteira. Ele não oculta os arquivos da carteira nem protege um computador comprometido. `USE_TOR=true` encaminha o tráfego SPV configurado do Electron Cash (conexões da carteira com servidores) por `socks5:tor-proxy:9050`. O CashFusion usa o endereço interno do Tor. Isso **não** encaminha pelo Tor o navegador, o host ou todos os plugins. `USE_TOR=false` desativa o proxy SPV. O funcionamento do SOCKS local não garante acesso aos servidores externos.

O CashFusion combina moedas elegíveis com as de outros participantes para dificultar a análise dos vínculos entre transações. Está instalado e disponível com `CASHFUSION_ENABLED=true`. O padrão `CASHFUSION_AUTO_FUSE=false` desativa a participação automática. Comece pelos controles manuais da interface. Carteiras criptografadas ainda exigem o desbloqueio habitual. Defina `CASHFUSION_ENABLED=false` para desativar o plugin. Não há garantia de servidor, moedas elegíveis, rodada concluída ou anonimato. Pode não haver serviços de fusão nas redes de teste. O teste com `chipnet` abaixo não deve iniciar uma rodada.

As preferências iniciais da carteira só preenchem valores ausentes. As mudanças na interface persistem ao reiniciar, assim como o idioma, ao contrário do tema. O perfil inicial usa profundidade 3 e seleção por quantidade com meta de 10 moedas. Isso não garante uma rodada completa nem uma quantidade final de moedas. A participação automática continua desativada. Consulte a [referência do CashFusion](#controles-do-cashfusion) ao alterar seletores, rodadas na fila ou limites separados de taxas e entradas. Configurações inválidas interrompem a inicialização antes de alterar os ajustes.

### Escolher a rede correta

Mantenha `NETWORK=mainnet` para BCH reais. As demais redes guardam dados e configurações separados no volume. Mudar de rede pode exibir outra carteira ou uma carteira vazia. Defina `NETWORK` no `.env` e recrie os contêineres com os mesmos arquivos de modo. Faça o backup e a restauração com a rede correspondente. A [referência de redes](#redes-e-ciclo-de-vida) lista as redes e restrições. Para praticar sem fundos, use o [teste isolado com `chipnet`](#experimente-sem-fundos).

### Plugins

O **Flipstarter Helper** incluído é um plugin Qt para desktop. Ele não oferece uma interface headless do Flipstarter. Os plugins são verificados na compilação e na inicialização e não são baixados durante o uso. Alterar um plugin incluído exige revisar a origem e recompilar. Consulte a [procedência dos plugins](#procedência-dos-plugins).

## Backup, restauração e recuperação

Use a frase de recuperação ou as chaves originais para recuperar as chaves da carteira. Use um arquivo criptografado para recuperar os arquivos e metadados salvos da carteira na rede selecionada. Um método não substitui o outro. Guarde os arquivos em armazenamento seguro separado, fora do host Docker, e a senha em outro local. **Teste a recuperação em uma instalação isolada antes de confiar em um backup.**

O arquivo contém o estado da carteira na rede selecionada, não a instalação inteira. Guarde o `.env` e as configurações da instalação em outro lugar seguro. As credenciais RPC são removidas da configuração arquivada e os dados de autenticação web ficam de fora.

No Linux, use `scripts/backup.sh`. No Windows, use `scripts/backup.ps1`. O script POSIX foi validado no Linux. Como ele verifica as permissões com o comando GNU `stat -c`, a recuperação pelo script em um host macOS não foi demonstrada. O suporte ao desktop macOS não implica suporte aos scripts de backup e restauração.

Ambos exigem Docker/Compose, a imagem da carteira compilada e o volume selecionado já existente. Use os mesmos `COMPOSE_FILE`, `COMPOSE_PROJECT_NAME`, `ECD_WALLET_VOLUME` e `NETWORK` da instalação, inclusive os arquivos adicionais do modo usado. A imagem auxiliar é selecionada nesta ordem: `IMAGE` do host, `ELECTRON_CASH_IMAGE` e `electron-cash:<EC_VERSION>`. O script não seleciona `ECD_HW_IMAGE` automaticamente. Para backups do Ledger, defina `IMAGE` no host com a imagem de hardware compilada e mantenha os arquivos da interface e de hardware. Defina as variáveis de ambiente `BACKUP_DIR` e `IMAGE` do script no terminal, não apenas no `.env`. Não permita que outra instalação grave no mesmo volume da carteira.

### Fazer um backup

1. Conclua as operações em andamento na carteira. Na raiz do repositório, escolha um nome novo para o arquivo (letras, números, `.`, `_`, `-`, sem caminhos nem `..`):

   ```bash
   ./scripts/backup.sh backup wallet-copy
   ```

   Alternativa no PowerShell do Windows:

   ```powershell
   .\scripts\backup.ps1 backup wallet-copy
   ```

2. Quando solicitado, digite e confirme uma senha forte para o arquivo. Não a passe como argumento nem variável de ambiente. Se o Electron Cash estiver em execução, o script o interrompe temporariamente para obter uma cópia consistente e, em caso de sucesso, restaura o estado anterior do serviço. Se estava parado, continuará parado. Verifique qualquer falha de reinicialização indicada. A criação do arquivo não garante que o serviço tenha reiniciado.
3. Confira a mensagem de sucesso e guarde **`backups/wallet-copy.ecd.gpg`**. Para mudar o destino, defina `BACKUP_DIR` com um caminho absoluto de diretório no host. Arquivos existentes não são sobrescritos. Copie o arquivo criptografado para fora do host. Ele usa criptografia GPG AES-256 e contém a rede selecionada, o manifesto e os hashes dos arquivos.

Em uma instalação headless no Linux, por exemplo, selecione os mesmos arquivos de modo:

```bash
COMPOSE_FILE=docker-compose.yml:docker-compose.headless.yml ./scripts/backup.sh backup wallet-copy
```

No Windows, antes de usar o script do PowerShell, defina `COMPOSE_FILE` no ambiente com o separador de arquivos `;` do Windows e ajuste `COMPOSE_PROJECT_NAME` de acordo com a instalação. Para os outros modos, mantenha também a lista completa dos arquivos.

Por exemplo, para um projeto headless chamado `my-wallet` no PowerShell do Windows:

```powershell
$env:COMPOSE_FILE = 'docker-compose.yml;docker-compose.headless.yml'
$env:COMPOSE_PROJECT_NAME = 'my-wallet'
.\scripts\backup.ps1 backup wallet-copy
```

Use o nome real do projeto em vez do exemplo e mantenha essas opções para a restauração. Elas continuam definidas nesse terminal. Abra outro terminal ou limpe as variáveis antes de operar outra instalação.

### Restaurar um arquivo

**A restauração substitui o estado atual da carteira na rede selecionada.** Não é uma etapa de rotina após cada backup. Primeiro, pratique em uma instalação isolada e descartável com um volume limpo e inicializado, sem carteira real. Verifique se o volume, o projeto, as imagens e as portas são distintos dos usados em produção. Mantenha a rede do arquivo e use uma imagem com a **mesma versão do Electron Cash registrada no arquivo**. Os scripts validam formato, rede e hashes. Não convertem formatos arbitrários de carteira.

1. Antes de substituir dados existentes, guarde um backup atualizado. Coloque o arquivo em `backups/` ou no `BACKUP_DIR` escolhido e confira a instalação, o volume, a rede e o modo. Os dados das outras redes serão preservados.
2. Execute apenas o comando de restauração para seu host:

   ```bash
   ./scripts/backup.sh restore wallet-copy
   ```

   Alternativa no PowerShell do Windows:

   ```powershell
   .\scripts\backup.ps1 restore wallet-copy
   ```

3. Leia o aviso de substituição, confirme apenas se o destino estiver correto e digite a senha do arquivo. Cancelamento, senha incorreta, arquivo inválido ou rede incompatível devem deixar os dados atuais intactos. O script valida antes de substituir e guarda o volume atual para eventual reversão.
4. Confira o resultado. Se o Electron Cash estava em execução, o script o reinicia e verifica a inicialização e o estado do serviço. **Se estava parado, continuará parado**, sem inicialização ou verificação de estado forçada. Quando estiver pronto, inicie o modo desejado com `docker compose up -d`, usando o mesmo projeto e os mesmos arquivos de modo. Confira a carteira recuperada e os metadados no Electron Cash. Mesmo após descriptografar o arquivo, pode ser necessário informar a senha de criptografia da carteira.

> [!WARNING]
> Se a substituição ou a inicialização seguinte falhar, o script tentará recuperar o estado salvo.
> Se a reversão não terminar, ele preservará o volume de recuperação
> e o registro pendente e informará a falha. Guarde ambos e os logs sem dados sigilosos.
> Não apague volumes, não descarte o registro nem repita a substituição às cegas.
> Na próxima execução, o script verifica se houve uma restauração interrompida
> e tenta recuperar os dados antes de continuar. Criar um arquivo com sucesso
> não comprova que seja possível recuperá-lo.

## Outros modos de acesso

Use estas opções para acesso remoto, janela nativa, hardware ou automação. Primeiro, configure o `.env` e compile as imagens necessárias. Antes de trocar de modo, remova os contêineres do modo atual com o comando `down` habitual (sem `--volumes`) e inicie o novo modo. Mantenha a lista completa de arquivos do Compose ao iniciar, parar, fazer backup e atualizar. Nunca execute dois processos da carteira no mesmo volume nem ative os perfis de serviços web em uma instalação nativa ou headless.

### Acesso local e remoto protegido

Os padrões são `CADDY_EDGE_BIND=127.0.0.1`, porta HTTP 80, porta HTTPS 443 e `CADDY_SITE_ADDRESS=localhost`. O HTTP local não redireciona. O HTTPS local usa a autoridade certificadora interna do Caddy e requer a confiança correspondente do navegador ou sistema. Para conflitos de portas, use `CADDY_HTTP_HOST_PORT` e `CADDY_HTTPS_HOST_PORT`. Não há suporte ao mapeamento direto de `NOVNC_BIND`/`NOVNC_HOST_PORT`.

> [!WARNING]
> Para acesso remoto, você precisa administrar o domínio, o firewall e os certificados.

1. Use uma `BASIC_AUTH_PASSWORD` forte e exclusiva. Mantenha a proteção de sessão e o fail2ban.
2. Defina `CADDY_SITE_ADDRESS=wallet.example.com` (apenas o domínio), `CADDY_TLS_MODE=auto`, `CADDY_EDGE_BIND=0.0.0.0` e as portas 80/443 do host.
3. Configure os registros DNS A/AAAA do domínio e as conexões TCP de entrada nas portas 80/443. A emissão do certificado público depende do DNS, da acessibilidade e da autoridade certificadora. Recrie o projeto após mudar a configuração.
4. De um cliente independente, confira a validade do HTTPS, o redirecionamento de HTTP para HTTPS, a recusa de recursos e conexões WebSocket sem autenticação e o bloqueio temporário pelo fail2ban sem afetar outro cliente.
5. Nunca publique as portas internas VNC 5900/noVNC 6080 nem RPC sem autenticação. Restrinja o RPC ao loopback. Não desative a verificação de certificados nem altere sem avaliação os intervalos de proxies confiáveis. Cabeçalhos encaminhados arbitrariamente não confirmam a identidade do cliente.

O Caddy verifica a sessão web antes de encaminhar o tráfego protegido do desktop. A expressão histórica Basic Auth não significa que seja necessário um nome de usuário ou uma caixa de diálogo de autenticação nativa do navegador. Por padrão, o fail2ban bloqueia por 3600 segundos após cinco falhas em 600 segundos e ignora o loopback. Respostas 401 a consultas passivas da interface não contam como tentativas de senha. Com proxies compatíveis, o bloqueio pode ser lógico no Caddy em vez de um DROP de pacotes do IP do cliente final.

### Interface nativa e Ledger

**Janela nativa no Linux.** Use um desktop X11/XWayland local autenticado. `DISPLAY` identifica a tela. Xauthority contém o cookie privado que permite o acesso. Mantenha o cookie do host no local habitual (`XAUTHORITY` quando definido). O auxiliar o copia para um volume de execução privado e somente para leitura. Não use `xhost +` nem altere o proprietário do cookie no host. Depois de compilar as imagens base:

```bash
test -n "$DISPLAY" &&
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

Deve aparecer uma janela nativa do Electron Cash, sem noVNC ou serviços web. Pare com os mesmos arquivos antes de voltar ao navegador:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
```

**Janela nativa no macOS.** Instale e inicie o Docker Desktop e o XQuartz. O inicializador exige Compose **2.24.4+** para o arquivo `!override` gerado. Também requer Python 3 no host, `xauth` do XQuartz no PATH do shell (normalmente `/opt/X11/bin`) e as ferramentas padrão do macOS. Remova os contêineres e a rede do modo atual com o `down` habitual, sem excluir volumes. O inicializador recusa projetos que já possuam esses recursos. Em Macs **Intel**, depois de compilar a imagem base da carteira, execute:

```bash
bash scripts/mac-gui.sh
```

No **Apple Silicon**, selecione explicitamente as plataformas compatíveis das imagens: carteira `linux/amd64` sob emulação e Tor `linux/arm64`. O inicializador aceita um arquivo `ECD_PLATFORM_OVERRIDE` validado e não escolhe essas plataformas automaticamente. Este exemplo POSIX cria um arquivo temporário, compila a imagem correspondente da carteira, executa o inicializador e remove o arquivo temporário ao sair:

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

O inicializador gerencia os cookies temporários e os ajustes de escuta da tela e restaura a configuração anterior ao sair. Conclua ou cancele os assistentes e feche a última janela da carteira para encerrar o inicializador em primeiro plano. Ele remove seus contêineres e mantém os volumes da carteira. O acesso é local, sem X11 público. A imagem nativa arm64 do Tor evita as limitações do seccomp na emulação amd64. Não desative o isolamento para contorná-las. Consulte a [validação de plataformas](platform-validation.md) para configurações observadas, limites de arquitetura nativa e instruções para mantenedores sobre telas via SSH.

**Ledger.** Use apenas o Docker Engine nativo do Linux com o arquivo da interface gráfica e `docker-compose.hw.yml`. Defina `HW_USB_GID` com o grupo proprietário do dispositivo USB Ledger no host e configure as permissões necessárias no host. Consulte a [validação de plataformas](platform-validation.md#ledger--native-linux).

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml build --pull --no-cache electron-cash
docker compose -f docker-compose.yml -f docker-compose.gui.yml -f docker-compose.hw.yml up -d
```

Desbloqueie o dispositivo e abra o aplicativo BCH **no próprio dispositivo**. Nunca digite o PIN ou a frase de recuperação no navegador, terminal ou logs. Só a imagem da carteira de hardware recebe acesso USB e não precisa de contêiner privilegiado. O backend filtra identificadores do Ledger, mas o arquivo adicional expõe o barramento USB do host Linux inteiro, não apenas um dispositivo. Mantenha outros dispositivos USB sensíveis fora desse barramento. Não há garantia de compatibilidade com todos os modelos, outros tipos de carteira de hardware ou Ledger no Docker Desktop, nem certificação de assinatura de transações.

### Headless e RPC

O modo headless executa o serviço sem desktop para quem sabe operar a carteira por linha de comando. Depois da compilação, inicie-o e aguarde até que esteja pronto e saudável:

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
docker compose -f docker-compose.yml -f docker-compose.headless.yml exec --user 10001:10001 electron-cash /opt/electroncash-venv/bin/electron-cash daemon status
```

Para outra rede além da `mainnet`, adicione a opção correspondente, como `--chipnet`, antes de `daemon status`. Xvfb, Openbox, RFB e websockify não são iniciados. A configuração base ainda exige `BASIC_AUTH_PASSWORD` na interpolação do Compose, mesmo sem iniciar os serviços web. O operador precisa carregar e desbloquear carteiras reais criptografadas. `WALLET_AUTO_CREATE` serve apenas para testes com carteiras descartáveis na `chipnet`, nunca para configurar produção. Aguarde o serviço ficar pronto antes de usar a linha de comando. Comandos prematuros podem gravar configurações do Electron Cash durante a inicialização. As verificações de inicialização e de estado usam apenas um ping local de leitura ao serviço.

O JSON-RPC permite controlar a carteira por automação. Vem desativado (`JSONRPC_ENABLED=false`) e exige credenciais **separadas** e não vazias em `JSONRPC_USER` e `JSONRPC_PASSWORD` no `.env`. Somente o arquivo RPC explícito ativa e publica o serviço:

```bash
docker compose -f docker-compose.yml -f docker-compose.headless.yml -f docker-compose.rpc.yml up -d
```

O endereço no host é `127.0.0.1:50001`. `JSONRPC_HOST_PORT` altera a porta do host e `JSONRPC_PORT` a interna. O serviço interno também exige autenticação por senha. Mantenha as credenciais fora de URLs, histórico do shell e logs compartilhados. Não combine arquivos da interface nativa e do RPC. Nunca exponha publicamente o controle de assinaturas ou automação. Ao terminar, pare com a mesma lista completa de arquivos.

## Solução de problemas e atualização

As compilações usam Ubuntu 24.04 e repositórios Ubuntu assinados. Compilações do zero baixam a imagem base atual da série 24.04. Revisões de pacotes do sistema podem mudar com as atualizações de segurança, portanto compilações diferentes podem variar em nível de bytes. As fontes críticas do aplicativo e as dependências diretas do Python continuam fixadas e verificadas. Revise o inventário de pacotes e os resultados de segurança de cada compilação antes de usá-la.

A [política de segurança](../SECURITY.md) descreve o monitoramento de atualizações e seus limites. Os avisos exigem revisão humana antes de alterar fontes ou digests de imagens fixados.

Se o limite de consultas anônimas à API do GitLab bloquear a revisão de segurança, quem já tiver o `glab` autenticado no GitLab pode executar a validação completa com o token existente no ambiente do comando. Antes, desative o rastreamento do shell e nunca coloque o token no `.env`, em logs ou relatórios:

```bash
GITLAB_TOKEN="$(glab config get token --host gitlab.com)" ./scripts/ci.sh gate
```

A autenticação é opcional e não substitui a revisão exigida das fontes e a análise humana de segurança.

### Atualizar sem perder os dados da carteira

1. Faça um backup criptografado e verifique a recuperação antes de atualizar.
2. Obtenha a versão revisada desejada. Compare o novo `.env.example` com seu `.env` sem sobrescrever segredos. Confira as versões, os hashes e as imagens selecionadas. Inspecione localmente a configuração efetiva do Compose e oculte os segredos antes de compartilhá-la.
3. Conclua as operações pendentes na carteira e pare a instalação atual com `docker compose stop`, incluindo a lista completa dos arquivos de modo. Preserve o `.env`, os dados da carteira e os volumes persistentes. Recompile e recrie os contêineres usando exatamente **o mesmo projeto Compose e os mesmos arquivos de modo**. Para o modo padrão:

   ```bash
   docker compose --env-file .env config --images
   docker compose build --pull --no-cache
   docker compose up -d
   ```

4. Abra a carteira, confira a rede e os dados e entre novamente, se necessário.

Ao passar da v1.0 para a v1.0.1, mantenha o `.env`, o projeto Compose e os volumes persistentes. Compare `EC_VERSION`, `EC_COMMIT` e `EC_ARCHIVE_SHA256`, `NOVNC_VERSION`, `NOVNC_COMMIT` e `NOVNC_ARCHIVE_SHA256`, além dos pares `CADDY_VERSION`/`CADDY_ARCHIVE_SHA256` e `TOR_VERSION`/`TOR_SOURCE_SHA256`, com o `.env.example` revisado. Atualize os valores correspondentes em conjunto antes de recompilar. Guarde um backup criptografado separado, o código revisado anterior e suas configurações para poder usar a versão anterior em caso de recuperação ou reversão. Não remova volumes. Após atualizar ou reverter, verifique a inicialização, a rede e os dados da carteira.

A atualização compatível da v0.4 para a v1.0 **não exige conversão de arquivos da carteira**. As preferências de plugins e do Fusion e o marcador de propriedade permanecem. Não existe versão intermediária. As alterações de ambiente entram em vigor ao recriar os contêineres. Ao migrar da autenticação web apenas em memória, carregue o cliente novo e entre novamente uma vez. Sessões perdidas que existiam apenas em memória não podem ser recuperadas. Nunca use `down --volumes` para atualizar.

### Diagnóstico por sintoma

Comece por `docker compose ps` e `docker compose logs`, incluindo os mesmos arquivos de modo da instalação. Compartilhe apenas logs sem dados sigilosos. Nunca compartilhe `.env`, frases de recuperação, arquivos de carteira, bancos de autenticação ou credenciais.

| Sintoma | Primeira verificação e próximo passo sem perda de dados |
|---|---|
| Entrada recusada ou acesso negado | Confira o nome do host, a validade do cookie e da sessão e o escape da senha no `.env` (`$$`). Após mudar os ajustes, recrie os contêineres com `up -d` e entre de novo. Um erro 403 pode estar ligado à política de origem, mesmo com a senha correta. |
| A página não conecta | Confira se os serviços estão prontos e a porta HTTP selecionada. Se houver conflitos, troque as portas do gateway no host. Não publique o noVNC diretamente. |
| Mensagem de sessão encerrada ou desktop em branco | Se a última janela ou assistente foi fechado, use `up -d` e mantenha a aba aberta. Caso contrário, procure falhas ou erros de inicialização nos logs da carteira. Não exclua dados. |
| Tor saudável, mas carteira offline | Confira os logs do Tor e o acesso à rede externa e aos servidores. O SOCKS local pronto não comprova conectividade com a internet. Nunca compartilhe frases de recuperação para diagnóstico. |
| Carteira vazia ou rede errada | Confira `NETWORK` e as variáveis herdadas do shell. Selecione a rede desejada e recrie os contêineres antes de considerar uma restauração. Cada rede tem dados próprios. |
| Falha de backup ou restauração | Confira volume, rede, modo, caminho do arquivo e solicitações de senha. Preserve os registros e instantâneos de recuperação pendentes. Siga o resultado informado da reversão sem excluir volumes. |
| A janela nativa não abre | No Linux, confira `DISPLAY`, Xauthority e X11/XWayland local. No macOS, verifique o Docker Desktop, o XQuartz e a saída do inicializador. Consulte o [guia de validação de plataformas](platform-validation.md). Não use `xhost +` nem desative o seccomp. |
| Falhas no layout ou nos atalhos do teclado | Coloque o foco no campo, use as teclas extras ou a entrada virtual do noVNC ou escolha o modo nativo. Veja o [teclado do navegador](#teclado-do-navegador). |
| Idioma, tema, Fusion ou rede inválidos | Corrija o `.env` e recrie os contêineres. A inicialização rejeita valores inválidos em vez de selecionar outra opção silenciosamente. |

### Redefinir apenas a autenticação web

Use esta etapa avançada de recuperação somente após identificar um problema no armazenamento de sessões web. Se estiver corrompido, ilegível, sem permissão de escrita ou em formato incompatível, a autenticação negará acesso sem substituir os dados ou recorrer à memória. Os dados da carteira são separados. Consulte os [controles de acesso web e recuperação](../SECURITY.md#web-access-and-recovery-controls).

Em um shell POSIX com Python 3 no host, determine e inspecione o volume de autenticação **exato** desta instalação. Pare e remova os contêineres sem excluir volumes:

```bash
AUTH_VOLUME="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["volumes"]["auth-session-data"]["name"])')"
docker compose down
docker volume inspect "$AUTH_VOLUME"
```

Confirme que o nome inspecionado corresponde apenas ao armazenamento de autenticação desta instalação. Só então remova esse volume específico e recrie os contêineres:

```bash
docker volume rm "$AUTH_VOLUME"
docker compose up -d
```

Os usuários precisarão entrar novamente. Não remova volumes da carteira ou do Tor nem use `down --volumes`. Mantenha os bancos de autenticação fora dos logs e pacotes compartilhados.

## Experimente sem fundos

Explore o desktop no navegador com uma cópia separada e descartável do código e uma nova carteira `chipnet` sem fundos. Nunca importe carteira real, frase de recuperação ou chaves privadas. Não envie fundos nem publique um endereço para recebê-los.

1. Siga os [pré-requisitos](#escolha-da-instalação). **Antes de compilar ou iniciar**, crie o `.env` apenas se não existir na cópia descartável. Defina uma `BASIC_AUTH_PASSWORD` exclusiva (`$$` para `$` literal), `NETWORK=chipnet`, `ECD_WALLET_VOLUME=ecd-v1-demo-wallet` e `ECD_TOR_VOLUME=ecd-v1-demo-tor`. Mantenha `MODE=novnc`, `USE_TOR=true`, `CASHFUSION_AUTO_FUSE=false`, `WALLET_AUTO_CREATE=false` e `JSONRPC_ENABLED=false`. Use apenas o arquivo base do Compose, sem os arquivos de modo nativo ou RPC.
2. Mantenha `CADDY_EDGE_BIND=127.0.0.1` e `CADDY_SITE_ADDRESS=localhost`. Escolha portas livres no host, como `CADDY_HTTP_HOST_PORT=18080` e `CADDY_HTTPS_HOST_PORT=18443`. Atribua às cinco imagens tags locais livres e exclusivas da demonstração com `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`, `CADDY_IMAGE` e `FAIL2BAN_IMAGE`.
3. Confirme que o projeto `ecd-v1-demo`, os dois nomes explícitos de volumes, todos os volumes com o prefixo do projeto, as tags de imagens e as portas estão livres. Troque os nomes e portas já usados. Use um shell sem configurações herdadas do Compose ou do ambiente de execução, pois as variáveis do shell prevalecem sobre o `.env`. Inspecione o modelo resolvido localmente (ele contém a senha, não o compartilhe). Confirme o uso de `chipnet`, portas de loopback e somente recursos descartáveis:

```bash
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo config
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo build --pull --no-cache
docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo up -d
```

Abra `http://127.0.0.1:18080/` (ajuste a porta se necessário), entre e crie interativamente a nova carteira `chipnet`. Teste o teclado, o idioma, o tema e o fechamento e a reabertura do aplicativo. Para reiniciar ou recriar, repita o mesmo comando `up -d` com os parâmetros de isolamento anteriores. Mantenha frases de recuperação e senhas em sigilo. Serviços externos de teste podem estar indisponíveis. Inspecionar as opções do CashFusion não comprova uma fusão na `chipnet` e **este teste não deve iniciar nenhuma rodada**.

Pare com `docker compose --env-file .env -f docker-compose.yml -p ecd-v1-demo down`. Somente após confirmar que **todos os volumes resolvidos pertencem exclusivamente a este teste descartável**, repita o comando com `--volumes` para apagar os dados. Mantenha o mesmo `.env`, arquivo Compose e projeto. Nunca aplique essa limpeza a recursos de carteiras reais nem use uma limpeza global do Docker com prune.

## Opções técnicas e limites

Consulte esta seção para detalhes da configuração ou do funcionamento das sessões. Para uso diário, bastam os ajustes do [início rápido](#instalação-e-primeira-inicialização).

### Teclado do navegador

O noVNC encaminha texto comum e teclas de edição, mas o navegador ou sistema pode interceptar atalhos como a troca de aplicativos ou o foco na barra de endereços. Use os botões de teclas extras para Ctrl/Alt e Ctrl-Alt-Delete. Confira o foco ao mudar de janela e solte modificadores presos depois de perder o foco.

O botão de teclado solicita o teclado virtual do dispositivo ou navegador por um campo de texto oculto. Não é uma grade de teclas clicáveis. Navegadores de desktop podem não exibir teclado virtual. O texto vai para o campo remoto. Use a barra de ferramentas para teclas especiais. Layouts, teclas mortas e métodos de entrada (IME) variam. Se o layout funcionar mal, experimente a entrada de texto virtual ou uma janela nativa compatível. Nunca cole a frase de recuperação na área de transferência do navegador. O teclado virtual não protege contra captura de tela ou todos os registradores de teclas. O suporte cobre as combinações testadas de navegadores e dispositivos, sem garantir compatibilidade universal com IME. Esses controles não se aplicam aos modos nativo e headless.

### Redes e ciclo de vida

`NETWORK=mainnet` é o padrão para BCH reais. O Electron Cash 4.4.7 aceita exatamente `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` e `regtest`. Valores vazios ou desconhecidos impedem a inicialização. Defina `NETWORK` no `.env` e recrie os contêineres. Para selecionar uma rede temporariamente, apenas no Bash:

```bash
NETWORK=chipnet docker compose up -d
```

Repita a seleção nas próximas operações ou salve-a no `.env` para não voltar à `mainnet` por engano. A `mainnet` usa a raiz do volume. As demais redes têm subdiretórios separados para carteiras, configurações e dados de plugins externos. Os arquivos adicionais do Compose selecionam funcionalidades, não redes. Remova os ajustes obsoletos `CHIPNET=true` e `TESTNET4=true`. Não altere redes, caminhos da carteira ou idioma da interface por `ELECTRONCASH_ARGS` (use `EC_LANGUAGE` em configurações novas e as preferências do Electron Cash nas existentes). Servidores de teste podem estar indisponíveis. A rede `regtest` exige um servidor Electrum compatível e acessível. Esta instalação não inclui um nó completo de BCH.

### Referência de sessões web

- `BASIC_AUTH_PASSWORD` não pode ser vazia, exceder 256 caracteres, conter nova linha, retorno de carro ou NUL nem começar com `CHANGE_ME`. Esses limites de aceitação não verificam a força da senha.
- Cookies temporários não têm `Max-Age` nem `Expires`. A sessão do servidor expira após 30 minutos de inatividade, com limite absoluto de 24 horas desde o acesso. A interação com o desktop reinicia o contador de inatividade. Consultas passivas não o reiniciam. Cookies de sessões salvas têm `Max-Age` e prazo fixo de 30 dias no servidor.
- O aplicativo não salva a senha de acesso em `localStorage`, `sessionStorage` ou URLs. A autenticação usa um cookie HTTP com `HttpOnly`, `SameSite=Strict` e, em HTTPS, `Secure`. É permitido o preenchimento automático pelo gerenciador de senhas do navegador. Isso não garante que o navegador não armazene credenciais ou vestígios.
- Sessões válidas sobrevivem a reinicializações, recriações e down/up apenas enquanto forem mantidos o cookie do navegador, o volume exclusivo de autenticação e o prazo original. Recriar com a mesma senha preserva as sessões. Alterá-la e recriar revoga as sessões. Restaurar a senha antiga não as reativa.
- Visitar `/` revoga uma sessão temporária. Uma sessão salva válida redireciona ao desktop. Um POST da mesma origem para `/auth/logout` revoga qualquer um dos tipos. Verificações de estado ou recuperação de outras abas não encerram a sessão. Erros de rede, 5xx e 403 não comprovam expiração. Uma resposta 401 explícita leva de volta à tela de acesso.
- Excluir carteiras, fazer backup e restaurar não copia nem redefine sessões web. O servidor guarda um hash de cada token opaco de sessão, sem guardar o token reutilizável. Veja as limitações do SQLite, da geração de credenciais e de situações de comprometimento nos [controles de acesso web e recuperação](../SECURITY.md#web-access-and-recovery-controls).

### Procedência dos plugins

`plugins.json` registra fontes, versões, hashes SHA-256 do código e dos ZIPs e a ativação dos plugins incluídos. A compilação rejeita diferenças nos hashes e a inicialização verifica os artefatos novamente. Não há catálogo aberto de plugins nem downloads durante a execução. Para trocar um plugin, revise sua fonte, atualize de forma deliberada a versão e os hashes e recompile. A correspondência dos hashes confirma a identidade dos arquivos declarados, sem garantir que qualquer código de plugin seja seguro.

### Controles do CashFusion

Estes padrões iniciais só se aplicam às preferências ausentes na carteira:

| Variável | Padrão / significado |
|---|---|
| `CASHFUSION_FUSION_MODE` | `custom` |
| `CASHFUSION_FUSE_DEPTH` | `3` rodadas. `0` significa ilimitado no Electron Cash |
| `CASHFUSION_SELF_FUSE_PLAYERS` | `1`, sem fusão entre participantes da mesma carteira |
| `CASHFUSION_SELECTOR_MODE` | `count`. Alternativas: `size`, `fraction` |
| `CASHFUSION_SELECTOR_COUNT` | Meta de `10` moedas |
| `CASHFUSION_SELECTOR_SIZE_BCH` | `0.0001` BCH para seleção por tamanho |
| `CASHFUSION_SELECTOR_FRACTION` | `1.0`, intervalo 0.0–1.0, para seleção por fração |
| `CASHFUSION_QUEUED_AUTOFUSE` | `4` |
| `CASHFUSION_AUTOFUSE_CONFIRMED_ONLY` | `true` |

O perfil inicial usa o modo `custom`, um participante da carteira por rodada (sem fusão entre participantes da mesma carteira) e participação automática somente quando todas as moedas da carteira estiverem confirmadas. Os ajustes de fila e seleção não ativam a fusão automática enquanto `CASHFUSION_AUTO_FUSE=false`. Os modos aceitos são `normal`, `consolidate`, `fan-out` e `custom`. A profundidade varia de 0 a 10, os participantes de 1 a 2, a quantidade de 10 a 9999 e a fila de 1 a 10. A seleção por tamanho exige pelo menos 0.0001 BCH e no máximo oito casas decimais. A fração deve ficar entre 0.0 e 1.0. Use ponto decimal no `.env`, independentemente do idioma da interface.

Os controles separados da instalação valem para fusões manuais e automáticas:

- `CASHFUSION_FEE_BUDGET=0` não acrescenta limite de taxa. Um inteiro positivo limita, por rodada e em satoshis, a contribuição da carteira de origem para a taxa de mineração. A verificação ocorre na transação final antes da assinatura. Não é um orçamento cumulativo de gastos.
- `CASHFUSION_MIN_UTXO=1000` exclui entradas abaixo de 1.000 satoshis. O valor exato é permitido, sujeito aos critérios normais. Zero não acrescenta limite mínimo. Se uma entrada for pequena demais, todo o grupo nativo do endereço é excluído, preservando os vínculos e as exclusões nativas por congelamento de moedas, tokens e confirmações.
- Um limite positivo rejeita origens brutas ou mistas ou vários participantes da mesma carteira quando não for possível limitar com segurança a contribuição dessa carteira. Os limites se aplicam a cada objeto de fusão. Novas tentativas verificam novamente a transação final, sem um banco de gastos compartilhado. As preferências salvas da carteira não podem desativá-los.
- Ambos os valores devem ser inteiros entre 0 e 2.100.000.000.000.000. Valores vazios, negativos, fracionários, malformados ou maiores impedem a inicialização. Recrie os contêineres após editar o `.env`. Esses controles da instalação estão vinculados por hash ao Electron Cash 4.4.7 e não são preferências do aplicativo original. `CASHFUSION_TARGET` não é aceito. Use os seletores nativos por quantidade, tamanho ou fração.

### Imagens, armazenamento e limites de segurança

[`.env.example`](../.env.example) é a referência de configuração. Fixa o Electron Cash, o noVNC, o Tor e o Caddy por identificadores e hashes das fontes. `ELECTRON_CASH_IMAGE`, `TOR_IMAGE`, `AUTH_SESSION_IMAGE`, `CADDY_IMAGE` e `FAIL2BAN_IMAGE` permitem nomear as imagens compiladas localmente. Por padrão, o gateway usa tags locais da v1.0. Recompile em vez de substituir por imagens remotas não verificadas.

Os processos da carteira usam UID/GID 10001:10001. A inicialização rejeita propriedade ou links simbólicos inseguros em vez de corrigir conteúdo desconhecido silenciosamente. Os dados persistentes graváveis da carteira ficam em `/home/electroncash/.electron-cash`. As sessões web usam o volume separado `auth-session-data` do projeto, montado apenas no serviço auth-session em `/auth-data/` (banco `/auth-data/sessions.sqlite`). A notificação do ciclo de vida da interface não precisa do socket do Docker, acesso aos PIDs do host nem permissões adicionais. O monitor passivo de recuperação usa um tempo limite de 3 segundos por solicitação, um intervalo de 5 segundos após o encerramento e esperas progressivas de até 30 segundos durante interrupções. Os serviços web têm até seis segundos para avisar a página carregada antes de parar.

Sistemas raiz somente para leitura, armazenamento temporário e recursos limitados, permissões restritas, processos da carteira sem root, sessões web/TLS/fail2ban e backups criptografados oferecem camadas de proteção, **sem constituir uma auditoria ou garantia absoluta de segurança**. Um host comprometido ou administrador do Docker pode ler dados da carteira. O aviso **CVE-2024-23342** de `ecdsa` continua sem correção. As operações privadas exigem o backend nativo BCH secp256k1 verificado. Isso não significa que a falha tenha sido corrigida na origem.

Consulte a [política de segurança](../SECURITY.md) e a [validação de plataformas](platform-validation.md) para conhecer os limites detalhados e as plataformas observadas. Os comandos e as evidências de validação dos mantenedores estão na [seção de validação do README](../README-PT-BR.md#validação). Os testes simulados não certificam todos os sistemas macOS, modelos de hardware, arquiteturas ou instalações públicas.
