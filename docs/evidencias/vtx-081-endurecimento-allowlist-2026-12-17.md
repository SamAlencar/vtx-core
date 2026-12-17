# Evidência — VTX-081: lista permitida de comandos e prosa (parcial)

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
`skills/`. Base: main `238f6970`. Sem A2 executado, custo,
publicação, segredo ou dado real ou pessoal; só sintético.
Produtor não mescla nem revisa o próprio PR. Classe de risco:
sensível (skill de ferramenta de agente) — PR com etiqueta
"precisa do Samuel", CI verde e revisão independente na HEAD
exata, conforme a porta para produção.

## Aceite e reverificação

Backlog mestre (`backlog/projeto.yaml`): VTX-081, "Skills: receitas
curtas que usam o arsenal de scripts", status `aguardando`,
entregável `skills/`, dependências VTX-077 (cancelada), VTX-078,
VTX-079 e VTX-080 — os três últimos dependem da coleta da VTX-076
até 2027-01-13, que não foi antecipada. Diário de 2026-12-17: uma
entrada `aguardando`. ROADMAP lista a VTX-081. As quatro receitas
dos scripts existentes e o primeiro endurecimento do contrato já
estão mesclados; `revisao.py`, `seguranca.py`,
`prontidao_deploy.py` e `scaffold.py` não existem na árvore da
main, portanto nenhuma receita nova pode fechar nesta rodada sem
documentar comando inexistente.

## Lacuna reproduzida (sintético)

Sondagem sobre cópia sintética da estrutura da main, com arquivos
de presença para os scripts citados, mostrou que o contrato
vigente falhava aberto em duas superfícies:

- bloco de comando aceitava qualquer script existente com
  argumento simples: `partida.py` sem `--check-only` (o modo que
  prepara o clone e instala o hook local), `backup.py` com destino
  livre, `sincronizar_regras.py`, ensaio de rotação de segredos e
  `medir_uso.py` com flag de saída — existir não é estar na receita
  nem ser somente leitura;
- a prosa da receita, que o agente lê como instrução, aceitava URL
  externa, contato, documento formatado, atribuição de senha,
  padrão de token e caractere invisível partindo um comando
  proibido, sem nenhuma conferência; link para fora do repositório
  ou para arquivo inexistente também passava.

## Correção

- Lista permitida exata por receita em
  `tests/test_vtx081_skills_arsenal.py`: script e argumentos
  fechados; só o id da tarefa (`VTX-<número>`) e as datas da
  coleta variam, em formato exato e data real. Os comandos de cada
  receita conferem com a lista esperada, sem remoção nem troca
  silenciosa; bloco no README só aceita comando da união permitida.
- Prosa conferida fail-closed nas quatro receitas e no índice:
  sem caractere invisível ou de controle, sem URL externa, contato,
  documento ou telefone formatados, padrão de segredo (token,
  chave, JWT, autorização, atribuição) — a varredura normaliza
  NFKC e remove invisíveis antes de procurar, e o invisível em si
  já recusa.
- Links só relativos, dentro do repositório, sem segmento link
  simbólico e para arquivo existente; `description` do frontmatter
  começa com "Use ", como nas receitas entregues.
- Regra registrada em `skills/README.md`; mestre e diário de
  2026-12-17 reconciliados (uma entrada, `aguardando` preservado);
  registro de frequência do produtor.

## Evidência executada

- Conferência pela API antes de escrever: main `238f6970` (a main
  avançou de `be5eecb5` com o merge da VTX-117 durante a produção;
  mestre, diário e frequência ressincronizados sem reversão); PR
  aberto #691 (VTX-149) no vtx-core, área disjunta; nenhum PR da
  VTX-081.
- Sondagem sintética: os seis comandos fora da receita e os quatro
  textos de prosa acima passavam no contrato anterior e são
  recusados pelo novo, com regressões no próprio teste (comando de
  outra receita, data impossível, id fora do padrão, contato, URL,
  documento, atribuição, token, invisível, autorização e links
  fora/externo/inexistente).
- Contrato executado localmente sobre cópia da estrutura da main
  (receitas, README, backlog e diário reais; scripts citados como
  arquivos de presença, inclusive os da sondagem): 8/8 testes.
- YAML do mestre e do diário validados localmente; diário segue
  com uma única entrada da VTX-081; frequência com ids únicos.
- Ruff indisponível no ambiente do produtor (declarado) e suíte
  completa não rodada localmente; a CI integral do PR, na HEAD
  exata, é a evidência de lint e suíte, conferida pelo revisor.
- ROADMAP: status (`aguardando`), título e entregável não mudam,
  portanto o gerador oficial produz o mesmo arquivo e o ROADMAP
  fica fora do diff; paridade conferida pelo gate de qualidade.

## Declaração de reuso

Reaproveita as quatro receitas, o índice e o contrato já mesclados
da VTX-081, o padrão de endurecimento fail-closed com sondagem
sintética das entregas recentes da VTX e o formato de evidência,
reconciliação e registro de frequência já adotados. Nenhuma
dependência nova, nenhum script novo, nenhuma receita nova e
nenhum código copiado de fora do repositório.

## Limites nomeados (parcial)

- Receita do checklist de revisão: aguarda VTX-078
  (`scripts/arsenal/revisao.py`), após a coleta da VTX-076 até
  2027-01-13 (tempo; dono da coleta: VTX-076).
- Receita das verificações de segurança: aguarda VTX-079
  (`scripts/arsenal/seguranca.py`), mesma coleta.
- Receita da prontidão pré-deploy: aguarda VTX-080
  (`scripts/arsenal/prontidao_deploy.py`), mesma coleta.
- VTX-077 cancelada: nenhuma receita de scaffold.
- VTX-081 permanece `aguardando`; fecha quando as três receitas
  restantes entrarem com os scripts e o contrato cobrir o conjunto
  inteiro, atualizando lista permitida, índice e pendências no
  mesmo PR.

## Correção do revisor (2026-12-17)

Revisão independente sondou variantes do mesmo mecanismo, só com
sintético, e fechou no mesmo contrato, sem ampliar o escopo:

- comando inline na prosa fora do bloco cercado
  (`python scripts/backup.py` com destino livre, `partida.py` sem
  `--check-only`) e script de outra receita citado na prosa
  passavam; agora comando só existe no bloco cercado validado e
  script citado na prosa é da própria receita; cerca ou comando em
  lista/citação também falha;
- link com título, link por referência e link HTML/autolink
  escapavam da validação de links; agora falham fechado;
- padrão sensível em outra grafia passava: atribuição com prefixo
  ou aspas (`access_token`, `senha"`), `api key`, contato ofuscado
  (`[at]`/`arroba`), documento sem formatação ou agrupado com
  espaços, telefone sem parênteses, `Bearer` solto, `ftp://`,
  domínio nu e endereço relativo ao protocolo; a varredura também
  remove acentos decompostos antes de procurar proibidos e
  sensíveis.

Regressões sintéticas de cada variante no próprio contrato e regra
registrada em `skills/README.md`. A main avançou durante a revisão
(merges dos PRs #691/VTX-149, `de823e97`, e #694/VTX-300, `6f877b6b`, e #693/VTX-251, `c2ad21b1`): sincronização em união sem
reversão de diário, mestre e frequência, preservando VTX-149, VTX-300, VTX-251 e
VTX-081, com registro de frequência do revisor. CI integral na
HEAD final exata conferida pelo revisor antes do veredito.
VTX-081 segue parcial nomeada, `aguardando` preservado; restante
inalterado acima, sem antecipar a coleta da VTX-076.
