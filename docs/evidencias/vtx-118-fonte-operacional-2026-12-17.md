# Evidência — VTX-118: fonte operacional de conexões por projeto

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-118); PRs abertos conferidos antes de escrever, sem duplicação
de VTX-253/#647, VTX-187/#645, VTX-255, VTX-097 nem das frentes do
ChatGPT em VTX-160/154/152. Estado reivindicado: **parcial nomeada**
(não concluída). Sem A2 executada, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa. Produtor não mescla nem
revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-118, "Interface web: ferramentas e conexões por
projeto", fase F11, entregável `vtx-acompanhamento/web/`, depende de
VTX-096, VTX-117 e VTX-112, status `em andamento`. Parcial anterior
(2026-12-17): aba com filtros por projeto/ferramenta/ambiente/estado,
links do catálogo F12 e fixture exclusivamente sintética mesclada no
`vtx-acompanhamento` PR #14 (merge `ff643832`) e reconciliada neste
repositório no PR #626. Faltava a fonte operacional a partir dos
manifestos declarativos VTX-115 (`projects/<projeto>/conexoes.yaml`).

## Entrega desta rodada

Implementação no `SamAlencar/vtx-acompanhamento` PR #18, branch
`feat/vtx-118-fonte-operacional-2026-12-17`, HEAD do produtor
`8dcbe5259bb2f98042400a646008f3e17d60c248` sobre a main `54032a21`,
CI `preview-and-generator-tests` **success** nessa HEAD exata (run
50002467764); revisor independente aprovou como parcial nomeada
nessa HEAD (veredito 7799077571) e mesclou (merge `3c2dcbb1`,
merged=true confirmado; cadeia: acompanhamento antes do núcleo):

- `gerador/conexoes.py`: CLI somente leitura que lê manifestos
  VTX-115 explicitamente declarados (`--manifesto`, repetível) e um
  payload de catálogo F12 declarado (`--catalogo-json`), valida
  fail-closed espelhando o schema VTX-115 e o validador web (campos
  exatos, enums, ids únicos, chave YAML duplicada recusada, escopo
  `recurso:ação`, ferramenta fora do catálogo e URL externa
  recusadas) e gera o JSON privado `private-project-connections`
  fora da árvore Git com modo 0600, reusando `gravar_privado` de
  `gerador/gerar.py` (não alterado; área da VTX-097 preservada). O
  `segredo_ref` é validado no formato do contrato e descartado: não
  entra na saída nem como presença/ausência e nenhuma referência é
  resolvida. Manifesto vazio aparece como projeto com zero conexões;
  sem manifesto declarado a CLI recusa inventar fonte.
- `web/conexoes-logica.js` aceita também a fonte privada (id de
  projeto no padrão VTX-115, sem exigir `demo-*`), mantendo campos
  exatos e a recusa de `segredo_ref`/credenciais nos dois kinds;
  `web/conexoes.js` tenta `data/conexoes.private.json` (só existe
  atrás do Access), volta para a fixture sintética em 404 e trata
  fonte privada inválida como erro explícito.
- Contrato `docs/contrato-conexoes-operacional.md`, exemplo sintético
  `gerador/conexoes-catalogo.synthetic.json` e evidência naquele
  repositório.

## Verificação

- Acompanhamento: 8 testes novos em `tests/test_conexoes_gerador.py`
  (8/8 locais) e 2 novos em `tests/conexoes.test.mjs` (8/8 locais);
  `node --check` verde; CI do PR #18 verde na HEAD exata acima.
- Ensaio da CLI com manifesto sintético vazio e catálogo de exemplo:
  JSON privado gerado fora da árvore (1 projeto, 0 conexões
  declaradas, modo 600). Só dado sintético em testes e ensaio;
  nenhum manifesto real foi versionado.
- Neste repositório: teste de contrato
  `tests/test_vtx118_fonte_operacional.py` sobre mestre, diário e
  esta evidência. Ruff não está instalado no ambiente do produtor e
  não foi executado localmente (declarado); a suíte completa roda no
  CI deste PR.

## Declaração de reuso

Reuso: contrato e vocabulário VTX-115 (`projects/CONEXOES.md` e
schema), fixture e validador estrito da aba (PR #14 do
acompanhamento), `gravar_privado` e padrões de segredo de
`gerador/gerar.py`, padrão de fonte declarada da VTX-091
(`gerador/atividade.py`), unittest, Node built-in test runner e os
workflows CI existentes. Nenhuma dependência, biblioteca, skill ou
ferramenta externa nova.

## Limites e pendências nomeadas

VTX-118 segue parcial nomeada, `em andamento` no mestre e no diário
de 2026-12-17 (uma entrada): alimentar a fonte com os manifestos
reais atrás do Access e a publicação protegida/teste negativo sem
login são da VTX-096 (dono Samuel). Até lá a prévia pública mostra
somente a fixture sintética. O estado exibido é declarativo, não
medição de saúde; nenhuma conexão é ativada, testada ou consultada.
ROADMAP sem diff esperado (status e contagem inalterados);
regeneração somente pelo gerador oficial.
