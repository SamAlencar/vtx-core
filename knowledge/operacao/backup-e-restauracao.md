# Backup e restauração

## Escopo e princípio

O backup de repositórios deve ficar fora do GitHub e ter restauração testada.
O destino precisa ser independente da conta/serviço de origem. A escolha de
armazenamento com custo, retenção paga ou infraestrutura adicional é decisão A2.

O automatizador é local e não escolhe provedor nem caminho de armazenamento:
o operador informa um manifesto e um destino externo. Não grave o manifesto
com URLs de repositórios privados neste repositório público. Mantenha-o em
arquivo local protegido ou em armazenamento privado.

## Procedimento automatizado

O script `scripts/backup.py` executa, para cada repositório listado:

1. Cria um espelho Git ou atualiza as refs existentes sem `--prune`, evitando
   que exclusões na origem apaguem refs já copiadas.
2. Executa `git fsck --full --strict` no espelho.
3. Cria um arquivo `.bundle` datado por execução, sem sobrescrever snapshots
   anteriores, e executa `git bundle verify`.
4. Restaura o bundle em diretório temporário, executa novo `fsck` e compara
   todas as refs restauradas com as refs do espelho.
5. Registra status, duração, quantidade de refs e nome do snapshot por
   repositório. Falhas individuais também são registradas; o processo retorna
   código diferente de zero se qualquer repositório falhar.
6. Grava um relatório JSON com timestamp no nome, preservando evidências de
   execuções anteriores.

URLs HTTP(S) com usuário/senha/token são rejeitadas para impedir que credenciais
sejam gravadas em relatórios ou mensagens. Use autenticação Git já configurada
no ambiente (Credential Manager ou SSH agent). O manifesto também recusa nome
duplicado só por caixa (`Teste`/`teste` colidiriam em sistema de arquivos
insensível a caixa), usuário/host/caminho começando com `-` (opção disfarçada de
origem), porta inválida (inclusive `ssh://git@host:99999/...`, que não
casa com a forma SCP sem esquema), `file://` com host remoto ou usuário e
espaço/barra invertida fora de caminho local. Percent-encoding em
usuário/host também recusa (o Git decodifica depois da validação:
`%2d` vira `-`, `%3a` injeta senha no userinfo SSH, `%40` confunde o
host), bem como usuário SSH vazio; caminho SCP começando com `%2d`
idem (decodifica para `-`), e `%` no restante do caminho segue
legítimo. Controle ou invisível (bidi, largura zero, uso privado,
não atribuído e afins) em qualquer posição da URL também recusa,
inclusive caminho local e a `remote.origin.url` da config do
espelho: a origem lida não pode divergir da real sem sinal visível;
acento combinante e percent-encoding no caminho seguem aceitos.

Exemplo de manifesto local:

    vtx-core https://github.com/SamAlencar/vtx-core.git
    outro-repo git@github.com:organizacao/outro-repo.git

Execução:

    python scripts/backup.py --manifesto /caminho/seguro/repositorios.txt --destino /volume-externo/vtx-backups

O destino deve ser montado em volume independente; uma pasta no mesmo disco da
máquina de trabalho não satisfaz, por si só, o requisito de cópia externa
resiliente.

## Classes de ativos e política operacional proposta

A política abaixo separa o que o backup Git já cobre do que exige outro mecanismo.
As frequências e retenções são uma **proposta de operação sem serviço pago**,
não uma garantia de proteção já ativa. Só podem ser executadas quando houver
destino externo existente, independente da conta GitHub e com capacidade
suficiente. Não criar bucket, VPS, assinatura ou armazenamento pago para
cumprir esta tarefa.

| Classe | Ativos | Mecanismo | Frequência proposta | Retenção proposta | Estado |
|---|---|---|---|---|---|
| A — código e histórico | Repositórios Git, branches, tags e refs | `scripts/backup.py`, espelho + bundle + restauração | Em cada dia útil com alteração; adicional antes de mudança destrutiva | 7 snapshots diários, 4 semanais e 3 mensais, sujeitos à capacidade | Automatizado em teste local, retenção simulada por padrão; execução real pendente |
| B — configuração de plataforma | Regras de branch, Actions, variáveis, secrets, permissões e configurações | Exportação/inventário específico por plataforma, sem valores secretos | Revisão mensal e antes/depois de mudança administrativa | Evidência sanitizada versionada; segredos permanecem no cofre | Não coberto pelo bundle Git |
| C — colaboração e entrega | Issues, PRs, comentários, releases e anexos | Exportação via API ou ferramenta própria, a definir | Mensal como proposta inicial | 3 exportações mensais, se houver mecanismo e destino aprovados | Não coberto pelo bundle Git |
| D — conhecimento e artefatos externos | Wikis, arquivos LFS, documentos de gestão e arquivos de projeto | Backup nativo da origem ou cópia versionada/criptografada conforme classificação | Conforme criticidade e mudança; definir por projeto | A definir com o responsável pelo ativo | Não coberto integralmente |
| E — credenciais e dados pessoais | Tokens, senhas, chaves, bases e dados de clientes | Cofre/backup criptografado próprio, com controle de acesso e restauração segregada | Política do cofre e do projeto; nunca copiar para bundle público | Conforme política de segurança e retenção legal | Fora do escopo do script; não armazenar neste repositório |

**Limite de custo:** se não existir destino externo já disponível, não há
backup externo operacional. Nesse caso, registrar o bloqueio e manter apenas
os ensaios locais; não chamar isso de proteção contra perda da conta GitHub.
A retenção proposta deve ser revista se exceder a capacidade disponível. A
eliminação de snapshots antigos nunca pode ocorrer antes de verificar que a
retenção mínima continua atendida.

## RPO e RTO: medição, não promessa

- **RPO observado:** diferença entre o instante da última alteração recuperável
  na origem e o instante do snapshot restaurável mais recente. Registrar
  separadamente por classe; para Git, usar a data/hora do commit mais recente
  coberto e declarar que alterações não commitadas não entram no cálculo.
- **RTO observado:** tempo decorrido desde o início da restauração até a
  validação de integridade e disponibilidade do ativo restaurado. Para Git,
  registrar o tempo do clone do bundle, `git fsck` e comparação de refs.
- **Meta aprovada (A2-2026-014, 2026-12-19):** perder no máximo um dia
  de trabalho (**RPO ≤ 24 h**) e voltar em no máximo um dia
  (**RTO ≤ 24 h**), com destino em espelho em repositório privado
  gratuito, já escolhido por Samuel em 2026-12-14, sem custo novo. Vale
  para a operação atual, sem cliente pagante; apertar a meta quando
  houver cliente, com o contrato na mão. A meta não é SLA comprovado:
  manifesto real, destino externo independente em operação e
  restauração operacional completa seguem pendências nomeadas, e só o
  RPO/RTO observado em ensaio representativo prova atendimento.
- **Registro mínimo do ensaio:** classe, ativo sanitizado, origem/destino
  (sem URL privada), tamanho, instante do último dado recuperável, instante
  do snapshot, RPO observado, início/fim da restauração, RTO observado,
  integridade, refs/objetos verificados, falhas e limitações.

O relatório JSON por repositório registra:
- `snapshot_em`: instante UTC capturado imediatamente antes de iniciar
  `git bundle create`; é a referência temporal usada no cálculo do RPO,
  não o instante de conclusão da gravação do bundle;
- `ultimo_dado_recuperavel_em`: data do commit mais recente alcançável por
  qualquer ref (`git log --all`, data do committer);
- `rpo_observado_segundos`: diferença entre o instante do snapshot e a data
  do commit mais recente. É uma aproximação observável para o histórico Git,
  não mede alterações não commitadas nem dados externos ao Git;
- `rto_observado_segundos`: tempo medido desde imediatamente antes da
  criação do diretório temporário até depois de sua limpeza, incluindo clone
  do bundle, `git fsck`, comparação de todas as refs e remoção do temporário;
- `bundle_bytes`, `bundle_sha256` e `integridade`: tamanho, SHA-256 do
  arquivo do snapshot e resultado das verificações `bundle verify` + `fsck`.
  O hash é o que permite ao monitoramento provar que o conteúdo no destino
  ainda é o snapshot registrado, e não só um arquivo do mesmo tamanho.

A duração total do processo e a duração por repositório continuam registradas
separadamente. Um repositório sem commits alcançáveis não gera bundle válido:
`git bundle create --all` falha, a falha é registrada para esse repositório e
não há relatório de métricas RPO/RTO para ele. Portanto, o campo RPO nulo não
é produzido nesse cenário pela implementação atual. Métricas ausentes não
são preenchidas por estimativa. Os valores são observações do ensaio local e
não constituem metas/SLA nem comprovam cópia para destino externo.

## Limitações explícitas

O snapshot bundle preserva refs e objetos Git alcançáveis no momento da execução.
Não preserva automaticamente issues, pull requests, comentários, Actions,
releases anexos, secrets, variáveis, regras de proteção, configurações do
repositório, wikis armazenadas separadamente ou objetos Git LFS. Esses ativos
exigem inventário e estratégia próprios antes do aceite integral.

Os bundles datados são imutáveis por execução. A retenção da classe A
(7 diários, 4 semanais, 3 mensais, relativos ao snapshot mais recente) é
automatizada por `scripts/backup.py` em modo de **simulação por padrão**:
o relatório JSON lista `retencao.removeria` sem apagar nada. Só com
`--aplicar-retencao` os bundles fora da retenção são removidos — nunca o
mais recente, nunca o snapshot recém-criado, nunca arquivo de outro
repositório ou com nome não reconhecido (preservado e listado em
`nao_reconhecidos_preservados`). Link simbólico — inclusive pendurado — não
conta como snapshot: não é o "mais recente" que autoriza apagar os bundles
reais antigos, e é preservado e listado como não reconhecido. Bundle
datado no futuro também não conta: como referência da janela GFS ele
empurraria todos os snapshots reais para fora da retenção e autorizaria
apagar o histórico inteiro; é preservado e listado como não reconhecido.
Bundle corrompido com nome/carimbo válidos também não conta: só entra no
conjunto mantido quem prova restauração (clone espelho + `fsck` em
temporário, como no `--verificar`); quem não prova é preservado como não
reconhecido e a seleção é refeita sem ele, para a retenção mínima nunca
ficar só com lixo que não restaura nada. Bundle válido de outro
repositório também não conta nem autoriza apagar: snapshot deste
repositório só tem commits alcançáveis da referência (snapshot
recém-criado, ou o mais recente) — compartilhar um commit não basta,
fork plantado com história própria é preservado como não reconhecido.
No conjunto mantido a seleção é refeita sem ele e no excedente ele não
é apagado (corrompido continua removível). Histórico reescrito ou
branch apagada depois do snapshot é preservado pelo mesmo critério,
nunca apagado no escuro. O custo é
proporcional ao conjunto mantido e ao excedente conferido.
Qualquer entrada conhecida do espelho (`HEAD`, `config`, `objects`,
`refs`, `packed-refs`, `hooks`, `info`) como link simbólico recusa a
execução antes de qualquer operação Git no espelho — e link em qualquer
profundidade também (`refs/heads`, `objects/<fanout>`, arquivo em
`hooks/` escrevem/executam fora do destino). A config local do espelho só
pode ter o perfil que o `clone --mirror` grava, com valores conferidos
(inclusive `remote.origin.tagopt = --no-tags` do Git atual; chave
duplicada, valor plantado ou obrigatória ausente também recusa):
chave de comando plantada
no destino (`core.sshCommand`, `credential.helper`, `core.hooksPath`,
`include.path`, `remote.origin.uploadpack` etc.) recusa antes de qualquer
operação Git, assim como `commondir`/`config.worktree`/`shallow`/
`info/grafts`/`objects/info/alternates`, que redirecionam o Git, truncam
ou reescrevem a história ou fazem o bundle incluir objetos de outro
repositório. Hook plantado em `hooks/` (arquivo regular, não só link)
também recusa antes de qualquer operação Git — o `clone --mirror` só
grava amostras `.sample`, ignoradas pelo Git; hook legítimo vem do
ambiente, nunca do destino. Autenticação legítima vem do
ambiente (SSH agent, Credential Manager global, `GIT_SSH_COMMAND`), nunca
da config local do espelho. O
relatório é gravado por temporário imprevisível criado com `O_EXCL` e
link final sem sobrescrita: link plantado no destino não redireciona a
escrita para fora dele nem apaga relatório existente. Janelas são ajustáveis por
`--retencao-diarios/--retencao-semanais/--retencao-mensais` (mínimo de
1 diário; política inválida falha antes de qualquer backup). A cópia para
armazenamento externo continua dependendo de destino e decisão próprios. A atualização do
espelho não usa `--prune`; refs removidas na origem podem permanecer no espelho,
enquanto cada bundle registra o conjunto de refs presente naquela execução.
O espelho usa a refspec `+refs/*:refs/*`, então um force push na origem
sobrescreve a ref correspondente no espelho na execução seguinte, e o `gc` pode
descartar os commits antigos. Só os bundles anteriores preservam esse estado:
a proteção contra force push depende da retenção dos bundles.

## Monitoramento de falhas e defasagem

Backup que parou de rodar em silêncio é o modo de falha mais comum. O mesmo
script monitora o destino em modo somente-leitura, sem apagar nem corrigir
nada no destino (a prova de integridade restaura o bundle em diretório
temporário descartável):

    python scripts/backup.py --verificar --destino /volume-externo/vtx-backups --manifesto /caminho/seguro/repositorios.txt --idade-maxima-horas 72

- Saída JSON sanitizada (nomes, idades e alertas; sem caminho nem URL) e
  código de saída 0 somente quando saudável; qualquer alerta sai 1, para
  agendador ou rotina de conferência tratar como falha.
- Alerta quando: destino ausente; nenhum relatório reconhecido; relatório
  mais recente corrompido/incompleto, defasado ou com data futura;
  repositório do manifesto fora do último relatório; última execução com
  falha registrada; integridade/restauração não registradas; bundle citado
  ausente ou com tamanho divergente do relatório; snapshot defasado ou no
  futuro; bundle datado mais novo que o relatório (execução interrompida
  antes de gravar o relatório).
- Evidência inconsistente não declara saúde: chave JSON duplicada ou
  constante `NaN`/`Infinity` no relatório; instante fora do formato canônico
  que o script grava (data só, formato básico, espaço ou sem fuso); campo
  `executado_em`/`snapshot_em` divergente do carimbo do nome do arquivo
  (relatório/bundle antigos no nome com campos recentes alertam, e a idade
  usa o carimbo mais antigo); relatório ou bundle como link simbólico;
  `bundle_bytes` não inteiro; `bundle_sha256` ausente ou divergente do
  conteúdo atual. Relatório gravado antes do campo de hash alerta
  `bundle_sem_hash` até a próxima execução do backup gravá-lo; snapshot
  fora do intervalo da execução registrada (`executado_em` é o fim, com
  `duracao_total_segundos` válida) alerta `snapshot_fora_da_execucao` e
  RPO divergente da diferença entre as datas declaradas (ou presente sem
  último dado, e vice-versa, ou último dado posterior ao snapshot além
  de 1 h de relógio de committer, com RPO zero) alerta
  `rpo_inconsistente`. Hash certo
  não basta, nem o prefixo `PACK`: com tamanho e hash conferindo, o
  bundle precisa restaurar íntegro em diretório temporário descartável
  (clone espelho + `git fsck --full --strict`, refs restauradas
  idênticas às do cabeçalho), senão alerta `bundle_formato_invalido` —
  zeros, pack truncado/corrompido ou ref sem objeto, com tamanho e
  SHA-256 forjados em conjunto com o relatório, não são snapshot
  restaurável. Pré-requisito no cabeçalho (história incompleta) e
  capability fora de `object-format` (ex.: `filter`, bundle parcial)
  também recusam, e contagem `refs` do relatório divergente das refs
  do bundle alerta `bundle_refs_divergentes`. Duração do item maior que
  a duração total registrada, RTO maior que a duração do item ou soma
  das durações dos itens maior que o total também alertam
  `metricas_inconsistentes`: métrica maior que o intervalo que a contém
  é evidência montada, não medição. O destino não é tocado; o
  custo da verificação é proporcional ao tamanho do snapshot. `refs` não inteiro positivo, métricas RPO/RTO/duração fora
  do formato gravado ou `ultimo_dado_recuperavel_em` não canônico alertam
  `metricas_inconsistentes`; nome duplicado só por caixa alerta
  `repositorio_duplicado` e relatório com nome fora do padrão no destino
  alerta `relatorio_nao_reconhecido`, sem ser ignorado ao lado de
  evidência saudável. Métrica gigante (inteiro de centenas de dígitos
  ou float fora de escala) alerta em vez de derrubar o monitoramento
  com exceção (inclusive duração dentro do teto que estouraria a
  aritmética de calendário da cronologia), e carimbo de nome de
  bundle/relatório fora do formato
  gravado (microssegundo curto, mês de um dígito) não é reconhecido.
- A idade máxima padrão de 72 horas acompanha a frequência proposta da
  classe A (dia útil com alteração, cobrindo um fim de semana); é limiar de
  alerta operacional, não meta de RPO. Samuel pode apertar o limiar ao
  aprovar metas por classe.
- O monitoramento só prova que o destino informado tem relatório e bundle
  recentes, consistentes entre nome e campos, com conteúdo idêntico ao
  SHA-256 registrado e restaurável íntegro em temporário. Não prova que
  o destino é externo/independente, nem substitui o ensaio operacional
  de restauração completa documentada com desvios.

## Inventário e cobertura de ativos fora do Git

O bundle cobre só a classe A. Para as demais, a cobertura definida é a
abaixo; "definida" não significa ativa: cada linha só vira proteção real
quando o mecanismo roda sobre ativo real e gera evidência sanitizada.

| Ativo fora do Git | Classe | Mecanismo de cópia definido | Evidência esperada | Dono | Estado |
|---|---|---|---|---|---|
| Rulesets/proteção de branch, permissões e configurações do repositório | B | Retrato versionado reconciliado com a API (ex.: `.github/rulesets/`) | Diff retrato × estado vivo sem divergência | Agente, com mudança administrativa só por Samuel | Parcial: retrato existe; reconciliação periódica não agendada |
| Workflows e definições de Actions | B | Já versionados em `.github/workflows/` no próprio Git | Bundle da classe A cobre o arquivo | Agente | Coberto como código; histórico de runs não |
| Secrets e variáveis de Actions/ambiente | B/E | Nunca copiar valor; inventário só de nomes/escopo, valor permanece no cofre (Bitwarden) e no provedor | Lista de nomes conferida, sem valor | Samuel | Não executado; exige conferência na conta |
| Issues, PRs, comentários e revisões | C | Exportação somente-leitura via API para arquivo no destino externo, sem dado pessoal além do já público/interno autorizado | Exportação datada com contagens por repositório | Agente, após destino existir | Definido, não implementado |
| Releases e anexos/binários | C | Download dos anexos para o destino externo junto da exportação | Lista de releases com tamanho e hash | Agente, após destino existir | Definido, não implementado |
| Wiki do repositório | D | É um repositório Git separado (`<repo>.wiki.git`): entrar no manifesto como repositório próprio quando existir | Bundle próprio no relatório | Agente | Definido; conferir existência por repositório |
| Objetos Git LFS | D | `git lfs fetch --all` no espelho antes do bundle, ou cópia do armazenamento LFS; bundle sozinho não carrega o conteúdo | Contagem/tamanho de objetos LFS no relatório | Agente | Não implementado; nenhum uso de LFS confirmado |
| Documentos de gestão e arquivos de projeto fora do Git | D | Cópia versionada ou criptografada conforme classificação do projeto | Inventário por projeto com destino | Responsável pelo projeto | A definir por projeto |
| Bases de dados e dados de clientes | E | Backup nativo/criptografado do provedor, segregado, fora deste script | Ensaio de restauração do provedor | Samuel/projeto | Fora do escopo do script |

Regra de fechamento: nenhuma classe B–E pode ser declarada coberta por
analogia com a classe A. Cada uma fecha com a evidência da própria linha, e
custo novo, conta nova ou cópia de dado pessoal/cliente exigem decisão de
Samuel antes.

## Ensaio e evidências

Cada execução registra data/hora, duração total e por repositório, escopo,
snapshots, refs e falhas. O teste automatizado usa repositórios Git locais
descartáveis. O aceite operacional exige execução sobre o manifesto real e
restauração independente documentada.

Ensaio local executado em 2026-12-16 (parcial nomeada, dados sintéticos):
backup pelo script, perda simulada da origem/trabalho/espelho e restauração
só do bundle em repositório descartável, com HEAD, arquivos (SHA-256),
branch e tag conferidos e bundle corrompido recusado. Procedimento de
restauração: `git clone -b <branch> <bundle> <destino>` — o bundle de
espelho não carrega HEAD simbólico utilizável, então a branch é escolhida
explicitamente — seguido de `git fsck --full --strict` e
`git bundle verify`. Evidência e limites:
`docs/evidencias/vtx-251-ensaio-restauracao-2026-12-16.md`; regressão em
`tests/test_backup.py`. Manifesto real e destino externo seguem
pendentes (custo é A2); as metas de RPO/RTO foram decididas em
2026-12-19 (A2-2026-014: 24 h e 24 h), sem virar SLA comprovado. Monitoramento de falhas/defasagem
(`--verificar`) e inventário/cobertura fora do Git entregues em
2026-12-17 (parcial nomeada):
`docs/evidencias/vtx-251-monitoramento-inventario-2026-12-17.md`.
Endurecimento fail-closed do monitoramento/retenção/manifesto (hash do
bundle, consistência nome × campos, JSON estrito, link simbólico não conta
como snapshot) também em 2026-12-17, parcial nomeada:
`docs/evidencias/vtx-251-endurecimento-monitoramento-2026-12-17.md`.
Segundo endurecimento em 2026-12-17 (bundle datado no futuro não autoriza
apagar os reais na retenção, relatório gravado sem seguir link nem
sobrescrever, bundle forjado com hash certo sem formato Git não declara
saúde), parcial nomeada:
`docs/evidencias/vtx-251-endurecimento-evidencia-2026-12-17.md`.
Terceiro endurecimento em 2026-12-17 (bundle corrompido recente não
autoriza apagar os reais na retenção, link aninhado/config executável/
redirecionamento no espelho recusados, cronologia e RPO do relatório
conferidos contra as próprias datas), parcial nomeada:
`docs/evidencias/vtx-251-endurecimento-destino-2026-12-17.md`.

Backup sem ensaio de restauração é esperança, não backup.
