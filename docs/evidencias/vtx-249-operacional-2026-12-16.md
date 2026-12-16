# VTX-249 — evidência operacional pós-merge (2026-12-16)

Coleta somente leitura em 2026-12-16 sobre a `main` `a77b266b` (60 tarefas
pendentes no ROADMAP gerado). Nenhum dispatch de workflow, deploy, token novo,
custo ou alteração em repositório externo.

## Verificador interno agendado (vtx-core)

- Workflow `.github/workflows/vtx-249-verificar-painel.yml` (cron `17,47 * * * *`,
  somente `contents: read`, sem secrets).
- Execução agendada observada: run
  [49632541024](https://github.com/SamAlencar/vtx-core/actions/runs/49632541024),
  evento `schedule`, `2026-12-15T19:52:30Z`, head `72c1e86c`, conclusão
  `success`. É a execução operacional do verificador contra o backlog pós-merge
  que faltava na evidência de 2026-12-14.
- Lacuna nomeada: até a coleta (2026-12-16 ~08:05Z) essa é a única execução
  agendada registrada, embora o cron seja de 30 em 30 minutos. A cadência do
  watchdog ainda não está comprovada; sem dispatch manual nesta coleta, a
  confirmação depende de observar os próximos ciclos agendados.

## Workflow externo do painel-central consultando o vtx-core

- Run agendado [49729066484](https://github.com/SamAlencar/painel-central/actions/runs/49729066484)
  de `Atualizar dados do painel`, evento `schedule`, `2026-12-16T05:45:39Z`,
  conclusão `success` (runs anteriores de 2026-12-15 e 2026-12-14 também
  `success`).
- JSON público `SamAlencar/painel-central/modulos/vtx.json` lido via API:
  `atualizado_em` `2026-12-16T12:00:00-03:00`, `status` `saudavel`, fonte
  declarada "Lido via API em SamAlencar/vtx-core/backlog (projeto.yaml e
  diários)", progresso 199/302 e destaques incluindo VTX-204 e VTX-249. O
  conteúdo reflete o diário de 2026-12-16 do vtx-core, evidência de que o
  workflow externo consulta o vtx-core (a lacuna de 2026-12-14, em que o
  diagnóstico só cobria outro repositório, não se repete neste ciclo).

## Confronto verificador x backlog atual

`scripts/verificar_painel.py --painel <vtx.json> --backlog backlog --json`
localmente sobre os arquivos da `main` `a77b266b`: saída 0, `ok: true`, sem
alertas nem vazamento; um aviso de defasagem dentro do limite de 2 h:

- total: painel 302 x backlog 302;
- último diário: painel 2026-12-16 x backlog 2026-12-16;
- feitos: painel 199 x backlog 209 — o backlog avançou após o ciclo do painel
  das 05:45Z; a convergência deve ser reconferida no próximo ciclo agendado.
- ROADMAP gerado na mesma main: 60 pendentes; paridade do gerador oficial
  `scripts/gerar_roadmap.py` conferida localmente sem divergência.
- Testes locais: `tests/test_verificar_painel.py` e
  `tests/test_vtx249_workflow.py`, 15 testes, OK (ruff/pytest indisponíveis no
  ambiente local; o CI do PR é a verificação definitiva).

## Conclusão

As duas evidências que faltavam existem agora em forma reproduzível: execução
agendada do verificador interno com sucesso e ciclo externo do painel-central
refletindo o backlog do vtx-core. VTX-249 permanece **em andamento** por duas
pendências nomeadas: (1) cadência do watchdog interno ainda não comprovada
(1 run em ~12 h contra cron de 30 min) — dono: operação VTX/Devi, observando os
próximos ciclos sem dispatch; (2) reconferir a convergência de feitos
(199 x 209) após o próximo ciclo do painel — dono: produtor da VTX-249.
