# Frequência de acesso a arquivos (VTX-076)

> Decisão de Samuel em 2026-12-16: controlar a frequência de acesso dos
> agentes aos arquivos para identificar lacunas, arquivos desnecessários,
> consistência do fluxo, melhorias nos prompts, aproveitamento de recursos,
> eficiência de produção e coordenação. Ligado à coleta da VTX-076
> (2026-12-15 a 2027-01-13); estende o instrumento do PR #335
> (`scripts/arsenal/medir_uso.py`), sem duplicá-lo.

## Regra

Ao fim de **cada execução/PR**, o agente acrescenta **uma linha** ao arquivo
do mês (`AAAA-MM.jsonl` neste diretório), no mesmo PR da entrega quando
houver PR. O revisor confere a linha como confere o diário: sem registro, a
entrega está incompleta. Quem despacha inclui a obrigação no pacote da
tarefa.

Cada linha segue [`esquema.json`](esquema.json):

| Campo | Conteúdo |
|---|---|
| `versao`, `id`, `data` | `1`, id único (ex.: `2026-12-16-vtx-076-produtor`), data da execução |
| `tarefa`, `projeto`, `papel`, `pr`, `resultado` | tarefa do backlog, slug do projeto (ex.: `vtx-core`), papel do agente, PR (ou `null`) e resultado da execução |
| `origem` | `declarado` (pelo próprio agente, ao fim) ou `retrospectivo` (reconstruído depois) |
| `fonte` | caminho versionado que comprova o registro; **obrigatório** se retrospectivo |
| `arquivos[]` | `caminho` relativo, `tipo` (`skill`, `knowledge`, `script`, `template`, `prompt`, `codigo`, `backlog`, `outro`), `uso` (`reaproveitado` = o conteúdo entrou no trabalho; `consultado` = lido para decidir) e `utilidade` declarada (`util`, `neutro`, `nao_util`) |
| `sucesso_fluxo` | `desfecho_tarefa` (`fechada`, `parcial`, `falha`, `em_andamento`), `ci` (`verde`, `vermelho`, `nao_aplicavel`, `desconhecido`) e `retrabalho_revisao` (ciclos de correção após revisão; `null` = ainda não observável, nunca estimado) |
| `lacunas[]` | `tipo` (`nao_encontrado`, `desatualizado`, `incompleto`, `conflitante`), `procurado` curto e agregável, `descricao` de uma frase |

Sem dado pessoal, segredo, URL, texto de prompt ou conteúdo de cliente: só
caminhos, tipos e descrições curtas de lacuna. A validação
(`validar_registro_acesso` em `scripts/arsenal/medir_uso.py`) falha fechada
e conta linhas inválidas, id repetido e arquivo duplicado no mesmo registro.

Caminho é **canônico**: uma única grafia por arquivo, sem `./`, `//`,
segmento `.` ou `..`, espaços nas bordas nem fragmento `#` em
`arquivos[].caminho` (fragmento `#L<n>` só em `fonte`). Grafia alternativa
dividiria a frequência e marcaria arquivo acessado como "sem acesso
registrado" — ausência fabricada. `data` é só `AAAA-MM-DD` de calendário.
Linha com UTF-8 quebrado, chave JSON duplicada ou constante `NaN`/`Infinity`
conta como inválida, sem derrubar o relatório. Período `--inicio`/`--fim`
inválido ou invertido e caminho de `--acessos` inexistente fazem o
agregador falhar sem relatório, em vez de fingir cobertura zero.

Segundo endurecimento (2026-12-17): campo com tipo malformado (lista/dict
onde vai enum/caminho) conta inválido sem derrubar o validador; `data` no
futuro (margem de 1 dia de fuso), `pr`/retrabalho/arquivos/lacunas acima dos
tetos do esquema, caminho com controle/invisível, percent-encoding, grafia
NFD ou duplicado por caixa no mesmo registro são recusados; diretório sem
nenhum `.jsonl` (descoberta em qualquer caixa) falha sem relatório; o
agregador recusa registro não validado ou id duplicado passado direto à API
e agrupa lacuna ignorando acento. Evento de invocação/tokens exige campos
exatos, rotina slug canônica, data não futura e teto de tokens; arquivo de
eventos ausente é sinalizado no relatório (`eventos_fonte_presente`), para
zero não fingir evidência de zero usos.
Revisão independente (2026-12-17) fechou variantes do mesmo mecanismo:
lacuna repetida no registro, segredo/contato em grafia disfarçada
(fullwidth, acento trocado, chave entre aspas, `api key`, `[at]`/`[dot]`),
caminho fullwidth ou com seletor de variação, tetos de `id`/`tarefa`/
`projeto`, arquivo `.jsonl` vazio ou aninhado/linkado fora do contrato
mensal e universo duplicado por caixa.

Consistência semântica (2026-12-19, watchdog 13:50): `resultado`
`aprovado`/`mesclado`/`correcao_solicitada` exige `pr` inteiro e
`concluido_sem_pr` exige `pr` nulo/ausente (`pr_aberto` segue livre, pois o
produtor declara antes de o número existir); registro com `data` fora do
mês do arquivo mensal `AAAA-MM.jsonl` conta inválido; e `fonte` citada,
declarada ou retrospectiva, precisa existir versionada quando a raiz é
conhecida — caminho qualquer não comprova o registro. Na revisão
do PR 846: arquivo `.jsonl` com nome fora do contrato mensal `AAAA-MM.jsonl`
conta inválido (renomear não escapa da regra do mês), nada dentro do
diretório do registro serve de `fonte` — arquivo mensal, esquema, README
e fixture sintética são a própria coleta/contrato (prova circular),
inclusive o espelho em `templates/projeto/` — e fragmento
`#L<n>` exige a linha citada existente no arquivo versionado.

## Contrato para a plataforma de acompanhamento (F11)

Decisão de Samuel em 2026-12-16 (22:05): o controle também vai para a
plataforma de acompanhamento (`vtx-acompanhamento`, sequência F11;
formatos de registro na VTX-087, gerador de dados na VTX-089). Este
registro é a fonte: JSONL agregável, fragmentável por `projeto` e
`papel`, com frequência (`arquivos[]`), utilidade (`utilidade` por
arquivo), sucesso do fluxo (`sucesso_fluxo`) e lacunas (`lacunas[]`). A
tela web consome o agregado de `medir_uso.py` (`por_projeto`,
`sucesso_fluxo_por_projeto`, `frequencia_por_arquivo`,
`lacunas_recorrentes`) ou lê o JSONL direto validando contra
`esquema.json`; nenhum campo novo entra sem atualizar esquema, validação
e este README no mesmo PR.

A tela já foi mesclada no `SamAlencar/vtx-acompanhamento` PR #10 (merge
`beeaec43`): aba de métricas fragmentável por projeto e papel, com fixture
sintética alinhada a este esquema; dado real somente atrás do Access da
VTX-096, sem publicação nova.

Fixture sintética idêntica ao contrato, para gerar a tela
sem dado real: [`fixture-sintetica.exemplo.json`](fixture-sintetica.exemplo.json)
(um registro completo; arquivo `.json`, fora da coleta `.jsonl`). Copiar a
estrutura e trocar valores mantendo enums e tipos produz fixture válida;
o teste de contrato valida a fixture contra o mesmo validador da coleta.

## O que a métrica é — e o que não é

- É **frequência declarada**: conta o que o agente registrou. Execução sem
  registro não aparece; arquivo sem registro é "sem acesso registrado",
  nunca prova de desuso.
- Retrospectivo só entra com evidência versionada citada (retrospectiva,
  evidência, diff de PR). Acesso passado sem fonte **não** é reconstruído
  por memória — fabricar acesso invalida a coleta inteira.
- Commits que tocam um arquivo medem manutenção, não leitura (amostra do
  PR #335); as duas séries nunca se somam.
- O universo dos "sem acesso registrado" é declarado: `knowledge/`,
  `agents/`, `.github/prompts/` e `scripts/` rastreados pelo Git. Fora dele
  a ausência não é interpretada.

## Relatório

```bash
python scripts/arsenal/medir_uso.py --formato markdown
python scripts/arsenal/medir_uso.py --inicio 2026-12-15 --fim 2027-01-13
```

O relatório traz cobertura e viés de declaração, frequência por
arquivo/tipo/papel, reaproveitamento por tarefa, lacunas recorrentes
(agrupadas por tipo + procurado) e arquivos do universo sem acesso
registrado no período.

## Como alimenta prompt e coordenação

- **Lacuna recorrente** vira tarefa de base ou correção do documento — não
  memória de conversa. `desatualizado` repetido no mesmo arquivo pede dono
  e revisão, não outro documento.
- **Muito consultado, pouco reaproveitado**: o prompt, o índice ou o
  roteamento estão fazendo o agente ler sem usar; revisar descoberta e
  pacote de contexto antes de criar documento novo.
- **Sem acesso registrado em janela longa**: candidato a revisão de
  necessidade (arquivar, fundir, melhorar descoberta), com decisão
  registrada. Nunca exclusão automática por esta métrica.
- **Reaproveitamento por tarefa/papel**: orienta o despacho — o pacote de
  contexto de cada papel passa a carregar o que aquele papel de fato
  reaproveita, e sai o que só é consultado por hábito.
- **Consistência do fluxo**: papel que nunca registra lacuna nem
  reaproveitamento está fora do fluxo ou registrando mal; o Orquestrador
  trata como achado de coordenação, não como desempenho individual.

## Coleta VTX-076

Período: **2026-12-15 a 2027-01-13**. O primeiro relatório real está em
`docs/evidencias/vtx-076/primeiro-relatorio-frequencia-2026-12-16.md`, com
cobertura parcial declarada. Ao fechar o período, o relatório final decide
com evidência o que sai, o que muda de prompt e o que vira tarefa; sem
amostra suficiente, a VTX-076 segue parcial nomeada, sem fechar por
inferência.
