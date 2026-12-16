# VTX-174 — Fechamento: evidência verificável de aprovação A2

Data: 2026-12-16. Base: `main` `d9f7a08b0c0e870f52532a290169635ab4ecb480`
(74 tarefas pendentes no ROADMAP gerado da base).

## Aceite (mestre)

Human-in-the-loop verificável: campo `aprovacao` (`pedido_em`,
`respondido_em`, `evidencia`) no backlog e o validador recusando
`concluído` em tarefa A2 sem evidência. Entregável declarado:
`backlog/SCHEMA.md` + `scripts/validar_backlog.py`. Dependência VTX-167
(status `aguardando`) já concluída.

## O que já estava na main

- `backlog/SCHEMA.md` documenta o bloco `aprovacao` (privado, mestre ou
  diário, mesclado campo a campo) e a regra de conclusão.
- `scripts/validar_backlog.py` (`_erros_aprovacao`) recusa `concluído`
  sem `respondido_em`/`evidencia`, chave desconhecida, data fora de
  AAAA-MM-DD, resposta antes do pedido e evidência que não seja link
  http(s), PR `#n` (n ≥ 1) ou caminho de arquivo existente.
- `tests/test_aprovacao_a2.py` cobre mescla mestre → diário, evidência
  vaga/`sim/ok`/`#0`/diretório/caminho inexistente, datas com e sem
  aspas, backlog real válido e o bloco fora do JSON do painel.
- Plano e decisão de desenho (presença do bloco marca a tarefa como A2)
  em `docs/planos/2026-12-05-vtx-174.md`.

A tarefa seguia `a fazer` no mestre, sem fechamento formal.

## Lacuna fechada neste pacote

`aprovacao.evidencia` não passava pelos padrões de dado sensível que o
registro central de decisões A2 (VTX-257, `backlog/decisoes.yaml`) já
aplica, e um link com credencial embutida (`https://usuario:senha@host`)
era aceito como evidência publicável — num repositório que está público
temporariamente, isso republicaria o segredo no próprio backlog.

- `scripts/validar_backlog.py`: `_erros_aprovacao` recusa evidência com
  padrão sensível (token, e-mail, CPF/CNPJ, chave privada — reusando
  `PADROES_SENSIVEIS_EVIDENCIA`) ou credencial embutida em link
  (`RE_EVIDENCIA_CREDENCIAL`), sem ecoar o valor recusado no erro.
- `tests/test_aprovacao_a2.py`: dois testes fail-closed novos (token em
  query de link e e-mail na evidência; link com credencial embutida),
  com valores montados em tempo de execução e conferência de que o
  valor não aparece na mensagem de erro.
- `backlog/SCHEMA.md`: regra registrada junto do bloco `aprovacao`.

## Verificação

- Conferência textual e sintática dos arquivos preparados (produtor só
  pela API, sem executar clone local); suíte, ruff e paridade do ROADMAP
  pelo CI do PR na HEAD exata.
- ROADMAP conferido pelo revisor somente pelo gerador oficial
  `scripts/gerar_roadmap.py`, a partir de arquivos obtidos pela API:
  saída idêntica à versionada (74 pendentes; a VTX-174 já estava fora
  pelo status efetivo do diário de 2026-12-05, PR #61 — este pacote
  reconcilia o mestre defasado, sem reduzir a contagem); nenhuma
  edição manual.

## Limites nomeados (fora do aceite)

- Tarefa A2 sem o bloco `aprovacao` continua não detectada pelo
  validador (decisão de desenho registrada no SCHEMA; revisão quinzenal
  da governança cobre o caso). O registro central da VTX-257 consolida a
  decisão respondida, sem substituir o bloco na tarefa.
- `#n` é conferido só no formato (validador offline, sem consultar o
  GitHub) e caminho com âncora é recusado, como já documentado.
- Fila de aprovações é a VTX-088/VTX-092, fora desta tarefa.

Sem A2 novo, custo, conta, segredo, dado pessoal ou publicação.
Produtor não mescla o próprio PR; merge sequencial após revisão
independente e CI verde na HEAD final exata.
