# VTX-260 — evidência de fechamento da auditoria periódica

- Data: 2026-12-15
- Base: main `cf434ab22aadb53b3a5fcd386778958a3d175fe4`
- Entregável: `knowledge/processos/auditoria-periodica.md`

## Aceite e evidência

| Critério | Evidência |
|---|---|
| Procedimento somente leitura com cadência, custo zero, escopo mínimo, amostragem e comandos | `knowledge/processos/auditoria-periodica.md` (mensal, sem workflow agendado nem serviço externo; 100% dos alterados e das configurações críticas) |
| Severidade, registro de achado e regra de disposição | Tabela Crítico (P0) a Validar; todo achado confirmado termina em tarefa existente/nova com aceite ou descarte justificado revisado |
| Papéis sem autocertificação | Auditor não corrige o próprio achado nem abre PR; revisor independente verifica; Samuel decide A2; autor da correção não aprova a própria entrega |
| Porta de entrada operacional | `.github/prompts/auditar-repositorio.prompt.md` vinculado ao procedimento, com handoff validável só em transferência real |
| Relatório validável por máquina, fail-closed | `scripts/validar_auditoria_periodica.py`: cabeçalho (data, commit-base, relatório anterior), IDs únicos, vocabulário de severidade/estado, células obrigatórias e disposição em tarefa VTX existente ou descarte justificado; testes em `tests/test_validar_auditoria_periodica.py`, incluindo negativos e o ciclo real contra o backlog |
| Ciclos executados com achados dispositionados | Primeiro ciclo `docs/auditorias/auditoria-maturidade-vtx-core-2026-12-13.md` (A-01 a A-11 vinculados ao backlog); ciclos parciais de 2026-12-14 (A-12 → VTX-250); ciclo de 2026-12-15 em `docs/auditorias/auditoria-vtx-core-2026-12-15.md` (A-013 a A-016, todos com disposição, validado pelo validador novo) |
| Testes do contrato documental | `tests/test_auditoria_periodica.py` cobre cadência, escopo, comandos, severidade, disposição, vínculo prompt/procedimento e primeiro ciclo |

## Limites nomeados (não bloqueiam esta tarefa)

A auditoria é diagnóstico, não certificação. Pendências registradas em ciclos anteriores pertencem às tarefas donas e não ao procedimento: piloto em editor real (VTX-279), restauração de backup ensaiada (VTX-251), curadoria do catálogo/INDEX (VTX-300) e reconciliação do ruleset versionado (VTX-250, achado A-015). Série longitudinal de CI e integrações externas seguem como observação de cada ciclo, sem presumir funcionamento a partir de configuração. Sem A2, custo, publicação, deploy, segredo, dado pessoal ou mudança administrativa. O produtor não mescla o próprio PR.
