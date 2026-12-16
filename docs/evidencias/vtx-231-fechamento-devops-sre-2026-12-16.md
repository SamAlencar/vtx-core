# VTX-231 — fechamento: rollback do devops-sre.md no padrão Cloudflare

Data: 2026-12-16. Base: `main` `5378c95b730e58a27ed5031ec4efaf63cfbb85c5`
(65 tarefas pendentes no ROADMAP; ressincronizado pelo revisor na cadeia sequencial após o merge do PR #547/VTX-149 e os
merges da VTX-146, do PR #553/VTX-297, do PR #555/VTX-062 parcial,
do PR #511/VTX-183, do PR #551/VTX-268 e do PR #556/VTX-227 parcial,
pacote original sobre `c2ec7e59`/71).

## Aceite da tarefa

Follow-up da revisão do Tzu no PR #45 (VTX-199): `knowledge/operacao/devops-sre.md`
ainda citava rollback na Vercel, enquanto o runbook do template e o
`suporte-e-sla.md` adotam Cloudflare Pages como padrão. Aceite: o documento não
apresenta a Vercel como caminho padrão de rollback; o padrão Cloudflare Pages
(e a ressalva do Hobby) fica explícito; links relativos e o INDEX continuam
válidos.

## O que já estava na main

- O alinhamento de conteúdo foi entregue e mesclado no PR #75 em 2026-12-06
  (diário `backlog/2026-12-06.yaml`: VTX-231 `concluído`, squash `cd8d731`,
  veredito aprovado na HEAD `ffffc44`, CI 22/22). Por isso a tarefa já estava
  fora do ROADMAP pelo status efetivo do diário.
- Na main atual o documento declara: hospedagem padrão **Cloudflare** (plano
  Free, uso comercial permitido), ambientes de homologação/produção em
  Cloudflare preview/production, fluxo de incidente com "rollback na Cloudflare
  para o deploy anterior", fontes de rollback da Cloudflare (Pages e Workers)
  e **Vercel** só com plano Pro aprovado (A2), com a ressalva de que o Hobby é
  para uso pessoal não comercial.

## Lacuna fechada neste pacote

- O mestre `backlog/projeto.yaml` seguia com a VTX-231 `a fazer`, defasado em
  relação ao diário; reconciliado para `concluído` sem mudar o status efetivo
  nem a contagem do ROADMAP.
- Não havia teste que travasse o aceite. Novo `tests/test_devops_sre.py`
  (5 testes de contrato): padrão Cloudflare explícito, rollback na Cloudflare
  com fontes Pages/Workers, Vercel nunca como padrão e sempre com a ressalva
  Pro/A2 + Hobby, links relativos resolvendo e INDEX apontando para o
  documento.

## Evidência executada

- `python3 -m unittest tests.test_devops_sre -v`: 5 testes, OK (rodados pelo
  produtor sobre os arquivos obtidos pela API; suíte completa e ruff pelo CI).
- Alvos dos links relativos conferidos existentes na árvore da main
  (`agents/devops-sre.md`, `knowledge/engenharia/git-e-ci-cd.md`,
  `knowledge/seguranca/desenvolvimento-seguro.md`,
  `knowledge/operacao/observabilidade.md`,
  `knowledge/operacao/suporte-e-sla.md`,
  `knowledge/processos/governanca-e-aprovacoes.md`) e INDEX item 25 apontando
  para `operacao/devops-sre.md`.

## Limites

- Fechamento formal e trava de contrato de conclusão já mesclada em
  2026-12-06; não é alinhamento novo nem reduz os 68 pendentes.
- Nenhum deploy, rollback real, conta ou plano foi criado ou alterado; a
  escolha de hospedagem de um projeto concreto e qualquer passagem a plano
  pago seguem decisão A2 do Samuel.
- Sem A2 novo, custo, conta, segredo, dado pessoal ou publicação. Produtor não
  mescla o próprio PR.
