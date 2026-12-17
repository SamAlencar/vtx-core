# VTX-252 — supressão controlada pelo alvo não esconde achado (2026-12-17)

Estado: **parcial nomeada, não concluída**. A VTX-252 segue
`em andamento`: escopo de repositórios de clientes é decisão de
Samuel, rotação de eventual achado futuro é A2 dele e, com esta
correção, a varredura dos quatro históricos precisa ser redisparada
pós-merge pela coordenação para revalidar o resultado com a
supressão desligada. Nenhuma varredura nova foi disparada nesta
rodada e nenhum valor de segredo foi lido, impresso ou registrado —
tudo sintético.

## Lacuna reproduzida (só sintético/documental)

Auditoria do comando embutido em
`.github/workflows/vtx-252-varredura-historico.yml` na `main`
`de823e97`, contra a documentação oficial do Gitleaks, reproduziu
fail-open de supressão: o scanner era chamado sem `--config`, sem
`--gitleaks-ignore-path` e sem `--ignore-gitleaks-allow`. Sem
`--config`, a precedência documentada é `--config`, variável
`GITLEAKS_CONFIG`, variável `GITLEAKS_CONFIG_TOML` e
`(alvo)/.gitleaks.toml`; o `.gitleaksignore` padrão é `.` e
comentários `gitleaks:allow` no histórico suprimem o achado daquela
linha. Ou seja, configuração/allowlist do próprio repositório
varrido — ou um `gitleaks:allow` commitado junto de um segredo —
podia transformar achado em `achados: 0` sem nenhum erro.

Conferência pela API em 2026-12-17: nenhum dos quatro alvos tem
`.gitleaks.toml` ou `.gitleaksignore` na HEAD atual
(`vtx-acompanhamento` `844741fd`, `plataforma-projetos` `7fa44ca0`,
`4medco-med-hub` `30b98e3a`, `painel-central` `092cfabd`), mas
`gitleaks:allow` em commit histórico não é descartável sem nova
varredura. O resultado já registrado (run `49983272630`, zero
achados) foi obtido sem essas proteções e só volta a valer como
revalidação depois do redisparo pós-merge; esta evidência não
reivindica histórico limpo novo.

Variantes do mesmo mecanismo no sanitizador: achado com `Commit`
bem formado mas ausente do histórico varrido era aceito como
atribuível ao alvo, e o relatório era lido inteiro antes de qualquer
teto de tamanho.

## Correção

No mesmo workflow, sem mudar escopo, matriz, permissões, versão ou
checksum do Gitleaks:

- configuração explícita gerada no job, fora do alvo, só com
  `[extend] useDefault = true` (regras padrão do Gitleaks 8.30.1),
  passada com `--config`; `GITLEAKS_CONFIG` e
  `GITLEAKS_CONFIG_TOML` removidas do ambiente do passo;
- `--gitleaks-ignore-path` apontando para `.gitleaksignore` vazio
  gerado no job, fora do alvo;
- `--ignore-gitleaks-allow`: comentário no histórico não suprime;
- `--exit-code 1` explícito, mantendo a consistência código x
  relatório já exigida pelo sanitizador;
- configuração e ignore apagados no fim do job, junto do relatório
  e do log brutos;
- sanitizador: conjunto de commits de `rev-list --all` conferido
  contra a contagem e a HEAD, achado só com `Commit` presente nesse
  histórico e relatório acima de 64 MiB recusado antes da leitura,
  sempre erro nomeado com saída 2 e sem ecoar valor.

Revisão independente em 2026-12-17 sondou variantes do mesmo
mecanismo no patch que o scanner lê (`git log -p`) e reproduziu,
só com sintético, mais quatro esconderijos: `.gitattributes` com
`binary` ou `-diff` e arquivo com byte NUL suprimiam o patch,
typechange (symlink que vira arquivo) era excluído pelo
`--diff-filter=tuxdb` padrão do Gitleaks e segredo introduzido só
na resolução de um merge não gerava diff. Correção do revisor no
mesmo workflow: `--log-opts` repetindo os padrões
(`--full-history --all`) sem excluir typechange
(`--diff-filter=uxdb`) e forçando patch textual e de merge
(`--diff-merges=separate --text --no-textconv --no-ext-diff`),
com regressão de contrato no mesmo teste; sincronização em união
sem reversão com a `main` pós-#694/#693 (diário/mestre/frequência/
INDEX preservando a VTX-300). Continuação da revisão em
2026-12-17 sincronizou em união sem reversão com a `main`
pós-#692/VTX-081 (diário/mestre/frequência preservando a tarefa
mesclada) e sondou, só com sintético, variantes de atributos no
patch (`diff` customizado, macro redefinida, `filter`,
`working-tree-encoding` declarado, symlink, rename com
modificação e cópia): nenhuma escondeu a linha sintética do
`git log -p` com as opções acima. Limite conhecido fora desta
correção: mensagem de commit, tag anotada, conteúdo dentro de
arquivo compactado ou em codificação não textual e caminhos da
allowlist global das próprias regras padrão do Gitleaks
(gerados/vendor/binários/lockfiles, que o `extend` só amplia,
nunca remove) não são lidos pelo modelo de patch do scanner; o
redisparo pós-merge segue necessário e nenhuma varredura nova
foi disparada na revisão.

O `.gitleaksignore` versionado do próprio `vtx-core`, usado pela
varredura do CI principal sobre ele mesmo, é decisão revisada fora
deste escopo e não foi alterado.

## Evidência

- Regressões em `tests/test_vtx252_varredura_historico.py`: contrato
  da supressão desligada (configuração só padrão fora do alvo,
  ignore vazio, `--ignore-gitleaks-allow`, variáveis removidas,
  criação antes do scanner e remoção no fim) e sanitizador
  executável sintético recusando achado fora do histórico e
  relatório gigante esparso, com achado válido agora amarrado à
  HEAD real do repositório sintético.
- Local nesta rodada: 21/21 testes dos dois arquivos da VTX-252
  (`test_vtx252_varredura_historico` 16/16 e
  `test_vtx252_relatorio_varredura` 5/5), YAML do workflow válido e
  `py_compile` do teste; ruff indisponível localmente e suíte
  completa não rodada localmente (declarado); CI integral na HEAD
  exata do PR é a verificação completa.

## Pendências nomeadas (parcial, não concluída)

- **Redisparo pós-merge (dono: coordenação)**: disparar o workflow
  na `main` após o merge e registrar o relatório sanitizado; só
  então o zero achados dos quatro históricos fica revalidado sem
  supressão controlada pelo alvo.
- **Escopo de repositórios de clientes (dono: Samuel)**: definir se
  há repositórios de clientes além dos cinco conhecidos da operação
  e como varrê-los; sem isso o aceite não fecha.
- **Rotação de eventual achado (dono: Samuel, A2)**: achado real
  futuro exige rotação/revogação decidida por Samuel, registrada de
  forma sanitizada, sem expor o valor.

Sem A2 executada, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa/de visibilidade. ROADMAP sem mudança de
status/contagem, só pelo gerador (paridade no gate de CI). Produtor
não mescla nem revisa o próprio PR.

## Declaração de reuso

Reaproveitados sem duplicar: o workflow somente-leitura e o
sanitizador fail-closed já mesclados da VTX-252 (mesma versão e
checksum do Gitleaks, matriz dos quatro alvos, saída sanitizada), os
testes de contrato existentes estendidos no mesmo arquivo e as
evidências anteriores da tarefa. O código novo é só desligar a
supressão controlada pelo alvo, amarrar o achado ao histórico
varrido, o teto do relatório, as regressões e esta reconciliação.
