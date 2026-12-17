# VTX-249 — fechamento com limitação aceita (2026-12-16)

Decisão: **A2-2026-010**. Em 2026-12-16 20:55 (America/Sao_Paulo), Samuel
aceitou a cadência real do monitoramento do painel-central (~11–12 h entre
ciclos, apesar do cron de 30 min) como limitação registrada, sem gatilho
externo, serviço ou credencial novos e sem custo.

Base revalidada: `main` `070913a1d7c08f2d62a76e38684a7e85f479c6ea`
(40 tarefas pendentes antes deste fechamento). Coleta somente leitura pela
API; nenhum dispatch, deploy, token novo ou alteração externa.

## Aceite, item a item

- **Verificador funcionando**: `scripts/verificar_painel.py` com testes
  (`tests/test_verificar_painel.py`, `tests/test_vtx249_workflow.py`) e
  ciclos reais agendados nos dois repositórios. Ciclos `schedule` mais
  recentes conferidos na coleta:
  - interno `vtx-249-verificar-painel`: 49632541024
    (2026-12-15T19:52:30Z, success), 49761345362
    (2026-12-16T09:12:58Z, success) e 49884869516
    (2026-12-16T19:28:53Z, success) — intervalos de ~13,3 h e ~10,3 h
    contra cron de 30 min;
  - painel-central `Atualizar dados do painel`: 49729066484
    (2026-12-16T05:45:39Z, success), 49852281471
    (2026-12-16T16:55:16Z, success) e 49930760124
    (2026-12-16T23:22:08Z, success) — intervalos de ~11,2 h e ~6,4 h
    contra cron de 30 min.
- **Verificação independente no painel-central**: workflow mesclado no
  PR #1 daquele repositório (merge `ad430de51acaca4f067adf4f20cdca03d4625455`),
  somente leitura, sem token, disparado após cada atualização e também
  agendado; run independente 49852630346 (2026-12-16T16:56:55Z, success).
- **Convergência com o backlog**: comprovada na reconferência da tarde
  (`docs/evidencias/vtx-249-reconferencia-2026-12-16.md`, PR #591, merge
  `1839fcf8653ba74176158b33acb873487206db4b`): painel publicou 225/302 com
  fonte na API do `vtx-core/backlog`, verificador local ok sem
  alerta/vazamento (225 x 226, resíduo de lag normal de ciclo).
- **Alerta de parada**: o verificador alerta (saída 1, job vermelho) quando
  mudança do backlog fica sem reflexo além do limite de 2 h, e falha
  fechado sem histórico confiável; simulação de parada e silêncio com
  painel atualizado cobertos pelos testes desde a evidência de 2026-12-14.

## Limitação aceita (A2-2026-010)

A entrega do `schedule` do GitHub está muito abaixo do cron nos dois
repositórios. Consequências aceitas explicitamente:

- o painel público sanitizado pode ficar defasado por muitas horas entre
  ciclos;
- uma parada real pode levar muitas horas até o próximo ciclo agendado
  detectar, acima do limite de alerta de 2 h;
- o limite de 2 h permanece como limiar de detecção de defasagem, então
  alertas podem sinalizar lag normal entre ciclos, não só parada;
- nenhum gatilho externo, serviço ou credencial novo será criado para
  forçar os 30 min; revisitar exige nova decisão A2.

Limitação pré-existente mantida: se o `vtx-core` voltar a privado, o
verificador externo precisará de token somente-leitura (decisão de Samuel
na mudança de visibilidade).

## Conclusão

Com a limitação aceita por Samuel, o aceite da VTX-249 está atendido:
**concluída com evidência**. A VTX-258, que dependia dela, já estava
concluída no status efetivo (diário de 2026-12-15).
