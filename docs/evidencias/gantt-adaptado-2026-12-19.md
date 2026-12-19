# Gantt adaptado — modelo de dados e regra (2026-12-19)

Decisão de Samuel: kanban será utilizado; Gantt adaptado exibido e controlado
pelo orquestrador, registrando executado e previsto, para visualizar fluxos
paralelos e prever alocação de recursos.

Auditoria: fluxo/etapa e evento JSON existiam, mas sem janela prevista,
recurso alocado nem regra de executado derivado — a plataforma inventaria
barras. Delta: `plano` (previsto em faixa inicio/fim min/max, recurso slug,
gatilho) em etapa/tarefa do mestre e no evento JSON (só orquestrador),
validação fail-closed em validar_backlog e no aplicador, executado derivado
de diários/eventos, aguardando sem previsto. Sem redesenho, sem dado real.

Refinamento de Samuel (2026-12-19 11:56): a visualização do planejado
passado no Gantt é opcional — interruptor mostrar/ocultar o previsto já
passado, executado sempre visível, preferência salva com as personalizações
atrás do login. Registrado no SCHEMA (core+template) e no checklist do
Orquestrador; sem redesenho sem aprovação do desenho.

Limites: conflito de alocação é leitura visual (mesmo recurso, janelas
sobrepostas), não bloqueio automático; status efetivo aguardando vindo só de
diário posterior ao plano é pego na próxima validação do mestre pelo status
base/evento — plataforma deve tratar aguardando como marco aberto sempre.
