# Evidência — VTX-118: catálogo JSON sem chave duplicada

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-118); nenhum PR aberto nos dois repositórios ao despachar, sem
duplicar as frentes do ChatGPT VTX-285/292 nem o produtor VTX-152
desta rodada. Estado reivindicado: **parcial nomeada** (não
concluída). Sem A2 executada, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa; só sintético. Produtor não
mescla nem revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-118, "Interface web: ferramentas e conexões por
projeto", fase F11, entregável `vtx-acompanhamento/web/`, status
`em andamento`; diário de 2026-12-17 com uma entrada `em andamento`;
ROADMAP lista a tarefa. Aba (acompanhamento PR #14) e fonte
operacional declarativa dos manifestos VTX-115 (PR #18, merge
`3c2dcbb1`) já mescladas; o manifesto YAML já recusava chave
duplicada. A frente do ChatGPT encerrou sem PR identificando a
lacuna restante no catálogo JSON.

## Lacuna reproduzida e correção

`gerador/conexoes.py`, em `carregar_catalogo()`, usava `json.loads()`
sem rejeitar chaves duplicadas (o último valor esconde o primeiro).
Reproduzido com sintético sobre a main `6089eb92` do
`vtx-acompanhamento`: primeiro `catalog` com URL externa atrás de um
segundo válido, `url` externa atrás da válida, chave escapada
(`\u0063atalog`) e `id` duplicado eram aceitos; aninhamento
excessivo saía como `RecursionError` e nome com surrogate não
pareado era aceito.

Correção no `SamAlencar/vtx-acompanhamento` PR #22, HEAD do produtor
`4ec164afdbb5882e08a5aebe0292d0638c3acff3` sobre a main `6089eb92`,
CI `preview-and-generator-tests` **success** nessa HEAD exata (run
50066307821), aguardando revisão independente (cadeia:
acompanhamento antes do núcleo):

- `object_pairs_hook` recusa chave JSON duplicada em qualquer nível,
  já decodificada (forma escapada incluída), sem ecoar chave/valor;
  `parse_constant` recusa `NaN`/`Infinity`; profundidade excessiva
  vira erro nomeado; `_texto()` recusa surrogate não pareado.
- Contrato `docs/contrato-conexoes-operacional.md` e evidência com
  declaração de reuso naquele repositório
  (`docs/evidencias/vtx-118-catalogo-json-duplicado-2026-12-17.md`).

## Verificação

- Acompanhamento: `tests/test_conexoes_gerador.py` 10/10 locais (2
  testes novos: 4 casos de duplicada sem eco; constante não-JSON,
  profundidade e surrogate); CI verde na HEAD exata acima.
- Neste repositório: contrato
  `tests/test_vtx118_fonte_operacional.py` estendido (mestre, diário
  uma entrada, evidências e frequência), mestre/diário reconciliados
  mantendo `em andamento`, frequência do produtor registrada (130
  registros, ids únicos). Ruff indisponível no ambiente do produtor
  (declarado); suíte completa no CI deste PR. ROADMAP sem diff
  esperado (status/contagem inalterados); regeneração somente pelo
  gerador oficial, paridade no gate de qualidade.

## Revisão independente (cadeia completa)

Revisor independente reconferiu o PR #22 aberto/não mesclado, HEAD
despachada exata e ausência de comentários/reviews antes de agir, e
revisou contra o aceite e a evidência, não só o CI verde. Sondagem
adversarial só com sintético reproduziu escape da mesma classe no
mesmo módulo: inteiro JSON com mais de 4300 dígitos no catálogo
escapava como `ValueError` (traceback na CLI), e no manifesto YAML
inteiro gigante e aninhamento excessivo escapavam idem. O revisor
corrigiu no próprio PR #22 (ambos os loaders convertem para o erro
nomeado, sem mascarar a recusa de chave duplicada; regressões,
contrato e evidência daquele repositório atualizados), reexecutou
os testes do gerador localmente (11/11), aprovou como parcial
nomeada na HEAD final exata
`837e0e9b30e163b6f04e63d47f1c2ff09f948ae3` com CI 2/2 verde
(veredito comentário 7808162263) e mesclou (merge `bcc4db8d`,
merged=true confirmado, state closed) antes desta reconciliação.
Frequência do revisor registrada neste repositório (131 registros,
ids únicos); ruff indisponível localmente também para o revisor
(declarado), suíte completa no CI.

## Declaração de reuso

Reuso: fonte operacional e recusa de chave YAML duplicada do PR #18
do acompanhamento, `object_pairs_hook`/`parse_constant` da
biblioteca padrão `json`, contrato VTX-115, unittest e os workflows
CI existentes. Nenhuma dependência, biblioteca, skill ou ferramenta
externa nova; nenhum manifesto real lido ou versionado.

## Limites e pendências nomeadas

VTX-118 segue parcial nomeada, `em andamento`: alimentar a fonte com
os manifestos reais atrás do Access e a publicação
protegida/teste negativo sem login são da VTX-096 (dono Samuel). Até
lá a prévia pública mostra somente a fixture sintética e o estado
exibido é declarativo, não medição de saúde.
