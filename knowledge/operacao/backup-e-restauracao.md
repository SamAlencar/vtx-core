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
no ambiente (Credential Manager ou SSH agent).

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
- **Meta desejada:** permanece **não definida**. Não converter a frequência
  proposta em SLA. Samuel aprova metas de RPO/RTO por classe após observar
  pelo menos um ensaio representativo.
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
- `bundle_bytes` e `integridade`: tamanho do snapshot e resultado das
  verificações `bundle verify` + `fsck`.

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
`nao_reconhecidos_preservados`). Janelas são ajustáveis por
`--retencao-diarios/--retencao-semanais/--retencao-mensais` (mínimo de
1 diário; política inválida falha antes de qualquer backup). A cópia para
armazenamento externo continua dependendo de destino e decisão próprios. A atualização do
espelho não usa `--prune`; refs removidas na origem podem permanecer no espelho,
enquanto cada bundle registra o conjunto de refs presente naquela execução.
O espelho usa a refspec `+refs/*:refs/*`, então um force push na origem
sobrescreve a ref correspondente no espelho na execução seguinte, e o `gc` pode
descartar os commits antigos. Só os bundles anteriores preservam esse estado:
a proteção contra force push depende da retenção dos bundles.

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
`tests/test_backup.py`. Manifesto real, destino externo e metas de RPO/RTO
seguem pendentes (custo é A2).

Backup sem ensaio de restauração é esperança, não backup.
