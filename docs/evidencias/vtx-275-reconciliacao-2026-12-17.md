# Evidência — VTX-275 reconciliação formal do fechamento (2026-12-17)

## O que faltava

O aceite já estava entregue e mesclado em 2026-12-15: critérios
definidos, linha de base registrada e remoção decidida pela medição,
em `knowledge/processos/evals-ambiente-agente.md` e
`knowledge/processos/evals-ambiente-registro.json` (cenários VTX-263,
VTX-264 e VTX-271; sem artefatos 224.612 bytes contra teto de 7.634
de cartão+pacote, cobertura 5/5 dos sinais de aceite, papel,
verificação, A2 e revisão independente), harness somente leitura
`scripts/evals_ambiente.py`, testes `tests/test_evals_ambiente.py`,
regra aplicada no cartão de partida (`knowledge/processos/
cartao-de-partida.md`: INDEX inteiro e golden paths inteiro fora do
contexto inicial padrão, só trecho roteado sob demanda) e evidência
`docs/evidencias/vtx-275-evals-ambiente-2026-12-15.md`. O diário de
2026-12-15 já registrava `concluído`, o status efetivo (mestre +
diários, `scripts/backlog_lib.py`) já era `concluído` e a VTX-275 já
não entrava no ROADMAP de pendentes (34 tarefas na `main`
`988c462c`, CI verde nessa HEAD), mas o mestre
`backlog/projeto.yaml` seguia defasado em `a fazer` — o mesmo padrão
das reconciliações VTX-253, VTX-255 e VTX-031. As dependências
VTX-254, VTX-264 e VTX-268 estão concluídas no mestre.

## Reconciliação nesta entrega

- Mestre: VTX-275 `a fazer` para `concluído`, nota de fechamento e
  reconciliação acrescentada sem apagar o critério de aceite nem o
  histórico.
- Diário de 2026-12-17: uma entrada VTX-275 `concluído`.
- Teste de contrato `tests/test_vtx275_reconciliacao.py`: mestre e
  status efetivo `concluído`; dependências concluídas; uma entrada
  `concluído` em cada diário de 2026-12-15 e 2026-12-17; linha de
  base coerente (sem artefatos = AGENTS + backlog, teto de
  cartão+pacote dentro do orçamento), critérios completos, decisão
  de remoção no registro e no cartão de partida; ausência da
  VTX-275 no ROADMAP de pendentes.
- ROADMAP somente pelo gerador oficial: sem diff esperado, porque o
  status efetivo, o título e o entregável não mudam (paridade
  conferida no gate de qualidade do CI).
- Frequência de acesso do produtor registrada, com a lacuna de
  mestre defasado declarada.

## Declaração de reuso

Reusados sem duplicar: documento canônico, registro da linha de
base, cartão de partida e `tests/test_evals_ambiente.py` já na main
(o teste novo cobre só a reconciliação de status, as dependências e
o vínculo aceite–decisão, sem repetir a ablação);
`scripts/backlog_lib.py` para o status efetivo; padrão de
reconciliação formal das VTX-253/VTX-255/VTX-031 (diário concluído
com mestre defasado); formato de evidência e de frequência das
entregas de 2026-12-17. Nenhum documento de conhecimento novo foi
criado e a linha de base de 2026-12-15 não foi reescrita.

## Limites

Sucesso real de agente, tokens reais, efeito dos artefatos sobre
retrabalho (o registro da VTX-254 não separa por condição de
contexto) e violações de governança ocorridas seguem não medidos,
declarados no documento e no registro; nenhum resultado foi
inventado e repetir a ablação é medição futura, não pendência do
aceite fechado. O catálogo da VTX-300 não foi tocado. Sem A2
executada, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa. Produtor não mescla nem revisa o próprio PR;
fechamento sujeito a CI verde e veredito independente na HEAD final
exata.
