# Roadmap da Base de Conhecimento

Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).
Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.
Ao concluir um documento, adicioná-lo ao `INDEX.md`. Tamanho entre parênteses (P, M ou G; VTX-248).

## Previsão de conclusão (base 19/12/2026)

Método: [estimativas](gestao/estimativas.md) (VTX-030), calculado por `scripts/previsao_backlog.py`. Janela de 28 dias: 16 dias ativos (57%), throughput por dia ativo P50 8,0 e P15 2,5 tarefas. As contagens distinguem tarefas distintas de unidades estimadas de esforço: P/M valem 1 unidade e G vale 2 (será quebrada antes de executar). Dia ativo é o diário com ao menos uma tarefa em andamento ou concluída; dias ativos sem nova conclusão entram com throughput zero. Cada tarefa concluída conta uma única vez, na primeira data; a previsão aproxima G como duas tarefas equivalentes até sua decomposição. Otimista usa o P50; realista usa o P15 e a cadeia de dependências (uma onda de revisão por dia ativo). Tarefas aguardando (A2, Samuel, dependência externa ou condição de demanda real) não têm data: a coluna mostra a duração depois da liberação.

| Fase | Executáveis (tarefas; unidades) | Otimista | Realista | Aguardando (tarefas; unidades) | Após liberação | G a refinar |
|---|---|---|---|---|---|---|
| F14 — Primeiros clientes | 2 (2) | 21/12/2026 | 23/12/2026 | — | — | — |
| F1 — Processo e operação de agentes | 2 (2) | 22/12/2026 | 28/12/2026 | 1 (1) | 2 dias | — |
| F3 — Segurança e operação | 4 (4) | 26/12/2026 | 08/01/2027 | — | — | — |
| F5 — Gestão e conformidade | 0 (0) | — | — | 1 (1) | 2 dias | — |
| F9 — Integração com Cursor e VS Code e operação | 4 (5) | 26/12/2026 | 09/01/2027 | 1 (1) | 2 dias | 1 |
| F11 — Plataforma de acompanhamento (projeto interno) | 4 (4) | 24/12/2026 | 03/01/2027 | 4 (5) | 2 a 6 dias | 1 |
| F13 — Capacidades para o piloto plataforma-projetos | 3 (4) | 23/12/2026 | 31/12/2026 | 4 (4) | 2 a 4 dias | 1 |
| F8 — Consolidação e validação | 3 (4) | 25/12/2026 | 05/01/2027 | — | — | 1 |
| F10 — Arsenal de scripts e papéis administrativos | 4 (4) | 25/12/2026 | 07/01/2027 | 2 (2) | 2 a 6 dias | — |

- **Geral, só executáveis (26 tarefas; 29 unidades de esforço):** otimista 26/12/2026, realista 09/01/2027.
- **Fora dos pilotos (F11/F13), só executáveis (19 tarefas; 21 unidades de esforço):** otimista 24/12/2026, realista 03/01/2027. Os pilotos seguem nas linhas por fase e no geral acima.
- **Backlog inteiro (39 tarefas; 43 unidades de esforço), se todas as liberações viessem na data-base:** otimista 29/12/2026, realista 19/01/2027. Cada semana de espera por liberação empurra essas datas.
- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).

## F14 — Primeiros clientes

1. **VTX-203** (M) Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F9 — Integração com Cursor e VS Code e operação

2. **VTX-250** (P) Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F3 — Segurança e operação

3. **VTX-251** (M) Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho + registro de ensaio`
4. **VTX-252** (P) Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

5. **VTX-261** (P) Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F1 — Processo e operação de agentes

6. **VTX-278** (M) Roteador de papel por intenção → `knowledge/processos/roteador-de-papel.md + script`

## F9 — Integração com Cursor e VS Code e operação

7. **VTX-279** (M) Piloto real no Cursor e no VS Code do Samuel → `knowledge/templates/vscode/README.md`
8. **VTX-309** (G) Fluxo padrão no editor — pedido curto, aviso de aprovação e entrada nos projetos → `knowledge/processos/fluxo-padrao-editor.md + entrada no vtx-acompanhamento`

## F8 — Consolidação e validação

9. **VTX-285** (M) Exemplo ponta a ponta plug and play → `knowledge/engenharia/golden-paths.md`

## F3 — Segurança e operação

10. **VTX-292** (M) Login em ferramenta externa por conta de serviço → `knowledge/operacao/contas-de-servico.md`

## F1 — Processo e operação de agentes

11. **VTX-172** (P) Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`

## F8 — Consolidação e validação

12. **VTX-300** (M) Metadados de maturidade e descoberta da base de conhecimento → `knowledge/INDEX.md + scripts/validar_catalogo.py + tests/test_catalogo_coringa.py`

## F5 — Gestão e conformidade

13. **VTX-030** (P) Estimativas e planejamento → `knowledge/gestao/estimativas.md`

## F1 — Processo e operação de agentes

14. **VTX-227** (M) Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F9 — Integração com Cursor e VS Code e operação

15. **VTX-062** (P) Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F13 — Capacidades para o piloto plataforma-projetos

16. **VTX-147** (M) Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`
17. **VTX-152** (G) Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`
18. **VTX-154** (P) Armazenamento de arquivos grandes com custo zero inicial → `docs/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

19. **VTX-091** (M) Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

20. **VTX-158** (M) Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

21. **VTX-118** (M) Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

22. **VTX-160** (M) Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`
23. **VTX-161** (P) Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
24. **VTX-162** (M) Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

25. **VTX-094** (P) Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`
26. **VTX-097** (M) Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F8 — Consolidação e validação

27. **VTX-051** (G) Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

28. **VTX-076** (P) Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
29. **VTX-078** (M) Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
30. **VTX-079** (M) Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
31. **VTX-080** (M) Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
32. **VTX-081** (P) Skills: receitas curtas que usam o arsenal de scripts → `skills/`
33. **VTX-083** (P) Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`

## F3 — Segurança e operação

34. **VTX-302** (M) Auditoria de exposição pública e classificação de informações internas → `docs/auditorias/exposicao-publica-classificacao.md`

## F11 — Plataforma de acompanhamento (projeto interno)

35. **VTX-305** (M) Canal de decisões — função de servidor validando Access e abrindo PR → `vtx-acompanhamento/functions + docs/evidencias`
36. **VTX-306** (M) Canal de decisões — cartão de decisão na plataforma → `vtx-acompanhamento/web + docs/evidencias`
37. **VTX-308** (M) Canal de decisões — ensaio ponta a ponta e runbook de rotação → `docs/evidencias/vtx-308-ensaio-e-rotacao-2026-12-17.md + docs/runbooks/rotacao-token-canal-decisoes.md`

## F9 — Integração com Cursor e VS Code e operação

38. **VTX-310** (M) Automações de agente no VS Code e no Cursor — quadro do dia, manutenção da base e retrospectiva → `.github/automations + .cursor/automations no core e no template de projeto`

## F11 — Plataforma de acompanhamento (projeto interno)

39. **VTX-311** (G) Plataforma de acompanhamento — incorporar peças dos repositórios de referência → `vtx-acompanhamento/web + docs/evidencias`
