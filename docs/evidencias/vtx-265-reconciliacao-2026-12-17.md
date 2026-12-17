# Evidência — VTX-265 reconciliação formal do fechamento (2026-12-17)

## O que faltava

O aceite já estava entregue e mesclado: o PR #180 (merge `bfeadc45`,
`merged=true` reverificado pela API em 2026-12-17, HEAD final
`c5867e0d`) entregou o INDEX roteável por intenção e o PR #181 (merge
`92e142ea`, `merged=true` reverificado pela API, HEAD final `2eec62b6`)
fechou os três bloqueios da revisão independente — inventário de todos
os Markdown em `knowledge/`, intenção por documento roteável ou
justificativa explícita de exclusão e os seis destinos transversais. O
diário de 2026-12-13 já registrava `concluído` com CI e revisão
independente aprovados na HEAD final, o status efetivo (mestre +
diários, `scripts/backlog_lib.py`) já era `concluído` e a VTX-265 não
entrava no ROADMAP de pendentes (34 tarefas), mas o mestre
`backlog/projeto.yaml` seguia defasado em `em andamento`, com a nota
condicionando o fechamento à aprovação já ocorrida — o mesmo padrão
das reconciliações VTX-031, VTX-253 e VTX-255.

## Reverificação do aceite na main atual

Sobre a main `988c462c` (CI 22/22 verde nessa HEAD), o registro
`knowledge/roteamento.json` classifica integralmente os 145 Markdown
de `knowledge/`: 33 roteáveis com metadados e 112 excluídos com motivo
explícito, sem sobreposição nem documento sem classificação; as 33
intenções cobrem exatamente os 33 roteáveis e cada destino esperado
aparece no top 3 da busca lexical de `scripts/validar_index.py`. O
crescimento desde o fechamento (109 arquivos em 2026-12-13) entrou
classificado, como o validador exige de documento novo.

## Reconciliação nesta entrega

- Mestre: VTX-265 `em andamento` para `concluído`, nota de
  reconciliação acrescentada sem apagar o critério de aceite nem o
  histórico dos PRs #180 e #181.
- Diário de 2026-12-17: uma entrada VTX-265 `concluído`.
- Teste de contrato `tests/test_vtx265_reconciliacao.py`: mestre e
  status efetivo `concluído`; uma entrada `concluído` em cada diário
  de 2026-12-13 e 2026-12-17; classificação integral do inventário de
  `knowledge/` (roteável com intenção ou excluído com motivo, sem
  sobreposição), intenções cobrindo exatamente os roteáveis e destino
  no top 3; ausência da VTX-265 no ROADMAP de pendentes.
- ROADMAP somente pelo gerador oficial: sem diff esperado, porque o
  status efetivo, o título e o entregável não mudam (paridade
  conferida no gate de qualidade do CI).
- Frequência de acesso do produtor registrada, com a lacuna de
  mestre defasado declarada.

## Declaração de reuso

Reusados sem duplicar: `knowledge/INDEX.md`,
`knowledge/roteamento.json`, `scripts/validar_index.py` (busca lexical
do teste de contrato) e `tests/test_validar_index.py` já na main (o
teste novo cobre só a reconciliação de status e o vínculo
aceite–inventário, sem repetir as recusas do validador);
`scripts/backlog_lib.py` para o status efetivo; padrão de
reconciliação formal das VTX-031/VTX-253/VTX-255 (diário concluído
com mestre defasado); formato de evidência e de frequência das
entregas de 2026-12-17. Nenhum documento de conhecimento novo foi
criado e o registro de roteamento não mudou.

## Limites

Manutenção do roteamento segue rotina: documento novo em `knowledge/`
precisa nascer classificado, como o validador já impõe no CI; o
roteador de papel é a VTX-278 e maturidade/proprietário documental é
a VTX-300, que esta entrega não toca. Sem A2 executada, custo,
publicação, segredo, dado real/pessoal ou mudança administrativa.
Produtor não mescla nem revisa o próprio PR; fechamento sujeito a CI
verde e veredito independente na HEAD final exata.
