# VTX-285 — contagem de aprovações por ato válido (parcial nomeada)

Data: 2026-12-17. Base: main `52e0de70`. Status: **parcial nomeada, não
concluída** — `em andamento` no mestre e no diário.

## Lacuna reproduzida (só sintético)

A frente do ChatGPT sondou e esta produção reverificou na main atual:
o exemplo sintético de
`docs/evidencias/vtx-285-exemplo-ponta-a-ponta-2026-12-17.md` listava
`merge confirmado merged=true` como ato de aprovação nos dois editores
sintéticos, contradizendo a regra do próprio golden-paths ("merge
isolado e silêncio não contam"). E
`tests/test_vtx285_exemplo_ponta_a_ponta.py` só contava linhas
`      - ` (2 por bloco): qualquer texto — silêncio, comentário do
autor, merge — contaria, sem validar tipo, identidade nem instante.

## Correção no mesmo contrato

- Ato de aprovação válido exige quatro campos: `tipo` em
  `cartao_aprovado`/`veredito_revisao`/`decisao_registrada`, `quem`
  (identidade no formato fechado), `o_que` não vazio e `quando` em
  ISO 8601 UTC, em ordem cronológica.
- No `veredito_revisao`, `quem` é diferente do produtor/autor.
- Merge (inclusive `merged=true`), CI verde, comentário do autor e
  silêncio não são tipos permitidos: resultado ou ausência de ato
  nunca vira aprovação contada.
- Exemplo sintético reescrito com atos estruturados e
  `aprovacoes_contadas` conferido contra os atos válidos; golden-paths
  alinhado na mesma regra.
- Regressões sintéticas no mesmo teste: 14 mutações recusadas (tipos
  merge/merged_true/ci_verde/comentario_do_autor/silencio, veredito do
  produtor, identidade vazia/fora do formato, `o_que` vazio, instante
  inválido/sem fuso/fora de UTC, campo faltando e campo extra), lista
  vazia e atos fora de ordem.

Ruff indisponível nesta máquina e suíte completa só no CI, declarados;
o gate é o CI na HEAD exata do PR, com revisão independente. Produtor
não revisa nem mescla o próprio PR.

## O que falta, com dono

Nada muda na pendência: dono Samuel, piloto VTX-279 — executar o
walkthrough real no Cursor e no VS Code dele registrando editor e
versão, o que carregou/não carregou, os quatro tempos separados e os
atos de aprovação neste formato; depois, revisão independente do
aceite completo. Sem os dois registros reais, a VTX-285 não fecha e
nenhum agente deve fabricá-los.

## Declaração de reuso

Reaproveitados: `knowledge/engenharia/golden-paths.md` (regra de
contagem e walkthrough já existentes),
`docs/evidencias/vtx-285-exemplo-ponta-a-ponta-2026-12-17.md`
(exemplo sintético corrigido no lugar),
`tests/test_vtx285_exemplo_ponta_a_ponta.py` (contrato ampliado),
`backlog/projeto.yaml`, `backlog/2026-12-17.yaml`, `knowledge/INDEX.md`
e o registro de frequência. Nada foi copiado de fora do repositório;
nenhum segredo, dado real/pessoal, custo, publicação ou decisão A2
neste pacote.
