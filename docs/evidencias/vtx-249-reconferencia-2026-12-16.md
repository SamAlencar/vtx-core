# VTX-249 — reconferência operacional (2026-12-16, tarde)

Coleta somente leitura em 2026-12-16 ~17:58Z sobre a `main`
`645423cccf50f9fbe6e24c26e3e56c6b61d42006` (43 tarefas pendentes no ROADMAP
gerado). Nenhum dispatch de workflow, deploy, token novo, custo ou alteração
em repositório externo. Reconferência das duas pendências nomeadas na
evidência da manhã (`docs/evidencias/vtx-249-operacional-2026-12-16.md`).

## 1. Convergência de feitos — resolvida como defasagem normal de ciclo

- Run agendado externo do painel-central
  [49852281471](https://github.com/SamAlencar/painel-central/actions/runs/49852281471)
  (`Atualizar dados do painel`, `schedule`, 2026-12-16T16:55:16Z, `success`)
  publicou `modulos/vtx.json` com `atualizado_em`
  `2026-12-16T12:00:00-03:00`, `status` `saudavel`, fonte declarada na API de
  `SamAlencar/vtx-core/backlog`, progresso **225/302** (de manhã: 199/302).
- Verificador independente do painel-central
  [49852630346](https://github.com/SamAlencar/painel-central/actions/runs/49852630346)
  (`Verificar painel VTX`, gatilho `workflow_run` após a atualização,
  2026-12-16T16:56:55Z, `success`) executou `scripts/verificar_painel.py`
  clonando o vtx-core público, sem token.
- Verificador local contra o backlog da main acima: saída 0, `ok: true`, sem
  alertas nem vazamento; total 302 x 302, último diário 2026-12-16 x
  2026-12-16, feitos painel 225 x backlog 226 — diferença de 1 tarefa
  concluída após o ciclo das 16:55Z, dentro do limite de 2 h. A defasagem de
  10 da manhã (199 x 209) convergiu; o resíduo é o lag normal entre ciclos.
  Ressalva de método: os YAML locais foram baixados na coleta, então o campo
  "horas desde a mudança pendente" (0,0 h) reflete o download, não o commit;
  o commit de dados do painel tinha 1,1 h na coleta.
- Testes locais `tests/test_verificar_painel.py` (14) e
  `tests/test_vtx249_workflow.py` (1): OK. Ruff/pytest indisponíveis no
  ambiente local; o CI do PR é a verificação definitiva.

## 2. Cadência do watchdog — NÃO comprovada; é a pendência que resta

- Workflow interno `.github/workflows/vtx-249-verificar-painel.yml` (cron
  `17,47 * * * *`, de 30 em 30 min): só **2 execuções agendadas no total** —
  [49632541024](https://github.com/SamAlencar/vtx-core/actions/runs/49632541024)
  (2026-12-15T19:52:30Z, `success`) e
  [49761345362](https://github.com/SamAlencar/vtx-core/actions/runs/49761345362)
  (2026-12-16T09:12:58Z, head `4d35d61d`, `success`). Nenhuma execução nas
  ~8,8 h seguintes até a coleta, contra ~17 ciclos esperados pelo cron.
- O mesmo padrão atinge o painel-central: `atualizar.yml` tem cron `*/30`,
  mas os ciclos agendados observados foram 2026-12-16T05:45:39Z e
  2026-12-16T16:55:16Z (~11 h de intervalo), e o histórico mostra intervalos
  de ~12 h. Ou seja: o agendador do GitHub está entregando os crons com
  atraso/descarte pesado nos dois repositórios; o mecanismo funciona quando
  roda, mas a cadência real é de poucas execuções por dia, não de 30 min.
- Consequência prática: uma parada do painel pode levar muitas horas até o
  próximo ciclo agendado detectar, acima do limite de 2 h que o verificador
  usa para alertar. Não é defeito do verificador (testes e ciclos reais OK);
  é a entrega do `schedule` do GitHub.

## Conclusão

VTX-249 permanece **em andamento** (parcial nomeada). A pendência de
convergência fechou como lag normal de ciclo. Resta uma pendência, com dono:

1. **Cadência real do watchdog muito abaixo do cron** (interno: 2 runs em
   ~22 h; painel: intervalos de ~11–12 h contra cron de 30 min). Dono:
   operação VTX/Devi, com decisão de Samuel se a saída exigir mudança de
   gatilho fora do `schedule` do GitHub (ex.: disparo externo) ou aceitação
   explícita da cadência real com ajuste do limite de alerta. Sem dispatch
   manual nesta coleta, por escopo.

Limitação já registrada e inalterada: se o vtx-core voltar a privado, o
verificador do painel-central (clone público sem token) falha de forma
visível até migrar para token somente-leitura — decisão de Samuel quando a
visibilidade mudar; não bloqueia o estado atual.
