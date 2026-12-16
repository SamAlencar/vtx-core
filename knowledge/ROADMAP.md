# Roadmap da Base de Conhecimento

Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).
Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.
Ao concluir um documento, adicioná-lo ao `INDEX.md`. Tamanho entre parênteses (P, M ou G; VTX-248).

## Previsão de conclusão (base 15/12/2026)

Método: [estimativas](gestao/estimativas.md) (VTX-030), calculado por `scripts/previsao_backlog.py`. Janela de 28 dias: 12 dias ativos (43%), throughput por dia ativo P50 8,5 e P15 5,9 tarefas. As contagens distinguem tarefas distintas de unidades estimadas de esforço: P/M valem 1 unidade e G vale 2 (será quebrada antes de executar). Dia ativo é o diário com ao menos uma tarefa em andamento ou concluída; dias ativos sem nova conclusão entram com throughput zero. Cada tarefa concluída conta uma única vez, na primeira data; a previsão aproxima G como duas tarefas equivalentes até sua decomposição. Otimista usa o P50; realista usa o P15 e a cadeia de dependências (uma onda de revisão por dia ativo). Tarefas aguardando (A2, Samuel, dependência externa ou condição de demanda real) não têm data: a coluna mostra a duração depois da liberação.

| Fase | Executáveis (tarefas; unidades) | Otimista | Realista | Aguardando (tarefas; unidades) | Após liberação | G a refinar |
|---|---|---|---|---|---|---|
| F14 — Primeiros clientes | 6 (6) | 19/12/2026 | 22/12/2026 | 1 (1) | 3 dias | — |
| F1 — Processo e operação de agentes | 5 (5) | 22/12/2026 | 25/12/2026 | 2 (2) | 3 dias | — |
| F3 — Segurança e operação | 8 (9) | 04/01/2027 | 13/01/2027 | — | — | 1 |
| F12 — Catálogo de ferramentas | 3 (3) | 23/12/2026 | 27/12/2026 | — | — | — |
| F5 — Gestão e conformidade | 0 (0) | — | — | 1 (1) | 3 dias | — |
| F7 — Diretrizes por papel | 0 (0) | — | — | 1 (1) | 3 dias | — |
| F9 — Integração com Cursor e VS Code e operação | 5 (6) | 25/12/2026 | 29/12/2026 | 4 (4) | 3 dias | 1 |
| F11 — Plataforma de acompanhamento (projeto interno) | 11 (11) | 03/01/2027 | 10/01/2027 | — | — | — |
| F13 — Capacidades para o piloto plataforma-projetos | 18 (21) | 02/01/2027 | 10/01/2027 | 5 (5) | 3 a 10 dias | 3 |
| F8 — Consolidação e validação | 6 (7) | 03/01/2027 | 11/01/2027 | 2 (3) | 3 a 12 dias | 2 |
| F10 — Arsenal de scripts e papéis administrativos | 4 (4) | 04/01/2027 | 12/01/2027 | 2 (2) | 3 a 7 dias | — |

- **Geral, só executáveis (66 tarefas; 72 unidades de esforço):** otimista 04/01/2027, realista 13/01/2027.
- **Fora dos pilotos (F11/F13), só executáveis (37 tarefas; 40 unidades de esforço):** otimista 26/12/2026, realista 31/12/2026. Os pilotos seguem nas linhas por fase e no geral acima.
- **Backlog inteiro (84 tarefas; 91 unidades de esforço), se todas as liberações viessem na data-base:** otimista 09/01/2027, realista 20/01/2027. Cada semana de espera por liberação empurra essas datas.
- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).

## F14 — Primeiros clientes

1. **VTX-204** (M) Build técnico do site da VTX → `projects/site-vtx/README.md`

## F11 — Plataforma de acompanhamento (projeto interno)

2. **VTX-249** (M) Painel-central: monitoramento de atualização e alerta de parada → `scripts/verificar_painel.py + workflow agendado no painel-central`

## F14 — Primeiros clientes

3. **VTX-200** (M) Módulos reutilizáveis extraídos do med-hub → `templates/web-next/modulos/`

## F1 — Processo e operação de agentes

4. **VTX-010** (M) Fluxo de trabalho entre agentes (SOP) → `knowledge/processos/fluxo-entre-agentes.md`

## F14 — Primeiros clientes

5. **VTX-203** (M) Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F9 — Integração com Cursor e VS Code e operação

6. **VTX-250** (P) Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F14 — Primeiros clientes

7. **VTX-245** (M) med-hub HU-01: cadastro, login e recuperação de senha → `projects/med-hub/README.md`

## F3 — Segurança e operação

8. **VTX-251** (M) Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho + registro de ensaio`

## F14 — Primeiros clientes

9. **VTX-246** (P) med-hub HU-04: aceite de termos com versão, data e hora → `projects/med-hub/README.md`

## F3 — Segurança e operação

10. **VTX-252** (P) Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

11. **VTX-247** (M) med-hub HU-02: perfil do médico e CRM pelo chat com confirmação → `projects/med-hub/README.md`

## F1 — Processo e operação de agentes

12. **VTX-011** (M) Engenharia de requisitos → `knowledge/processos/engenharia-de-requisitos.md`
13. **VTX-012** (M) Scrum e Kanban adaptados a agentes → `knowledge/processos/scrum-kanban-agentes.md`
14. **VTX-013** (M) Operação de agentes: prompts, contexto e memória → `knowledge/processos/operacao-de-agentes.md`

## F14 — Primeiros clientes

15. **VTX-261** (P) Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F12 — Catálogo de ferramentas

16. **VTX-266** (M) Catálogo coringa auditável de repositórios e recursos → `knowledge/ferramentas/recursos.yaml`

## F8 — Consolidação e validação

17. **VTX-268** (G) Golden paths anotados para padrões recorrentes → `knowledge/exemplos/`

## F3 — Segurança e operação

18. **VTX-273** (G) Supply chain de dependências: SBOM, NOTICE e scanners no CI → `knowledge/seguranca/ + validações no CI`

## F12 — Catálogo de ferramentas

19. **VTX-274** (M) Catálogo coringa de auth, pagamentos BR, IFC e diagramas → `knowledge/ferramentas/recursos.yaml + receitas por domínio`

## F9 — Integração com Cursor e VS Code e operação

20. **VTX-277** (M) Comando único de partida plug and play → `scripts/partida.py + doctor na abertura`
21. **VTX-279** (M) Piloto real no Cursor e no VS Code do Samuel → `knowledge/templates/vscode/README.md`

## F3 — Segurança e operação

22. **VTX-281** (M) Mapa de contas e acessos externos → `knowledge/operacao/contas-e-acessos.md`

## F9 — Integração com Cursor e VS Code e operação

23. **VTX-282** (M) MCP mínimo somente-leitura aprovado → `.vscode/mcp.json`

## F1 — Processo e operação de agentes

24. **VTX-283** (M) Onboarding de agente novo em 10 minutos → `docs/instrucoes-de-uso.md`

## F8 — Consolidação e validação

25. **VTX-285** (M) Exemplo ponta a ponta plug and play → `knowledge/engenharia/golden-paths.md`

## F3 — Segurança e operação

26. **VTX-291** (M) Dado pessoal e LGPD por projeto → `knowledge/seguranca/lgpd-por-projeto.md`
27. **VTX-292** (M) Login em ferramenta externa por conta de serviço → `knowledge/operacao/contas-de-servico.md`

## F1 — Processo e operação de agentes

28. **VTX-172** (P) Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`

## F8 — Consolidação e validação

29. **VTX-295** (M) Testes de integração ponta a ponta da operação reproduzível → `tests/integration/ + knowledge/engenharia/testes-ponta-a-ponta.md`
30. **VTX-300** (M) Metadados de maturidade e descoberta da base de conhecimento → `knowledge/INDEX.md + scripts/validar_catalogo.py + tests/test_catalogo_coringa.py`

## F12 — Catálogo de ferramentas

31. **VTX-186** (P) A/B do mapa Trail-code e decisão sobre o MCP → `knowledge/ferramentas/piloto-trail-code.md`

## F5 — Gestão e conformidade

32. **VTX-030** (P) Estimativas e planejamento → `knowledge/gestao/estimativas.md`

## F8 — Consolidação e validação

33. **VTX-183** (M) Exemplo ponta a ponta de agente rodando (onboarding) → `projects/exemplo-agente/`

## F1 — Processo e operação de agentes

34. **VTX-227** (M) Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F9 — Integração com Cursor e VS Code e operação

35. **VTX-206** (P) Enriquecer AGENTS.md e regras por papel só quando o uso real mostrar lacuna → `AGENTS.md + .cursor/rules/papeis/`

## F7 — Diretrizes por papel

36. **VTX-207** (P) Detalhar agents/*.md quando um projeto real mostrar a lacuna → `agents/`

## F9 — Integração com Cursor e VS Code e operação

37. **VTX-139** (P) Hooks do Cursor como guardrails locais (adaptados do ECC) → `.cursor/hooks.json e scripts/hooks/ (padrão TT-060)`
38. **VTX-062** (P) Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F3 — Segurança e operação

39. **VTX-187** (M) Migrar a documentação de med-hub e plataforma-projetos para os repositórios dos produtos → `projects/med-hub/README.md + projects/plataforma-projetos/README.md`

## F9 — Integração com Cursor e VS Code e operação

40. **VTX-063** (G) Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto → `knowledge/processos/orquestracao-cursor.md`
41. **VTX-064** (P) Pontos de aprovação do Samuel (branch protegida, revisões, release) → `knowledge/processos/pontos-de-aprovacao.md`

## F13 — Capacidades para o piloto plataforma-projetos

42. **VTX-143** (M) Conhecimento de domínio BIM/IFC (IFC4/IFC4x3, IDS, openBIM) → `projects/plataforma-projetos/conhecimento/bim-ifc.md`
43. **VTX-144** (M) Skill IFC no navegador (That Open Components e web-ifc) → `.cursor/skills/ifc-web/`
44. **VTX-145** (M) Skill IFC no backend (IfcOpenShell 0.9, validação e IDS) → `.cursor/skills/ifc-python/`
45. **VTX-146** (M) Padrão de biblioteca de funções de domínio para tool-calling da IA → `knowledge/engenharia/ia/funcoes-de-dominio.md`

## F11 — Plataforma de acompanhamento (projeto interno)

46. **VTX-090** (M) Painel Markdown (semana 1): portfólio, fases e progresso → `vtx-acompanhamento/painel/`

## F13 — Capacidades para o piloto plataforma-projetos

47. **VTX-147** (M) Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`
48. **VTX-148** (M) Orquestração de LLM: roteamento por modelo, streaming e fallback → `knowledge/engenharia/ia/orquestracao-llm.md`

## F11 — Plataforma de acompanhamento (projeto interno)

49. **VTX-117** (P) Painel Markdown: conexões por projeto e alertas de conexão → `vtx-acompanhamento/painel/conexoes.md`

## F13 — Capacidades para o piloto plataforma-projetos

50. **VTX-149** (M) Medição de tokens, franquia com pausa e chave própria (BYOK) → `knowledge/engenharia/ia/medicao-tokens-byok.md`
51. **VTX-150** (M) Privacidade em IA: retenção zero, não treino e LGPD nos prompts → `knowledge/conformidade/ia-privacidade.md`

## F11 — Plataforma de acompanhamento (projeto interno)

52. **VTX-095** (P) Plataforma: ADR da interface web com acesso restrito → `vtx-acompanhamento/docs/adr/`

## F13 — Capacidades para o piloto plataforma-projetos

53. **VTX-151** (M) Versionamento de modelos IFC: versões, branches, diff e merge → `knowledge/engenharia/bim/versionamento-ifc.md`
54. **VTX-152** (G) Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`

## F11 — Plataforma de acompanhamento (projeto interno)

55. **VTX-096** (M) Interface web: estrutura, login restrito e portfólio → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

56. **VTX-153** (M) Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX → `knowledge/engenharia/importacao-arquivos.md`
57. **VTX-154** (P) Armazenamento de arquivos grandes com custo zero inicial → `docs/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

58. **VTX-091** (M) Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

59. **VTX-155** (G) Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks → `knowledge/engenharia/assinaturas-saas-br.md`
60. **VTX-156** (G) SaaS multi-inquilino: login Google, papéis por disciplina e convites → `knowledge/engenharia/saas-multitenant-auth.md`

## F11 — Plataforma de acompanhamento (projeto interno)

61. **VTX-092** (M) Interface web: fila de aprovações e registro de decisões → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

62. **VTX-157** (M) Comentários no modelo 3D (BCF) e notificações de andamento → `knowledge/engenharia/bim/comentarios-notificacoes.md`
63. **VTX-158** (M) Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

64. **VTX-118** (M) Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

65. **VTX-159** (M) Quantitativos e memoriais gerados a partir do IFC → `.cursor/skills/ifc-quantitativos/`
66. **VTX-160** (M) Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`

## F11 — Plataforma de acompanhamento (projeto interno)

67. **VTX-093** (M) Interface web: métricas, custos e alertas → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

68. **VTX-161** (P) Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
69. **VTX-162** (M) Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

70. **VTX-094** (P) Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`

## F13 — Capacidades para o piloto plataforma-projetos

71. **VTX-163** (M) Avaliação de qualidade da IA (evals de modelagem IFC) → `knowledge/engenharia/ia/evals.md`
72. **VTX-164** (P) Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model) → `projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`

## F11 — Plataforma de acompanhamento (projeto interno)

73. **VTX-097** (M) Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

74. **VTX-165** (P) Métricas de produto SaaS (pagantes, churn, custo de IA por projeto) → `knowledge/operacao/metricas-produto-saas.md`

## F8 — Consolidação e validação

75. **VTX-050** (M) Projeto piloto: definição, triagem do tipo e PRD → `projects/plataforma-projetos/`
76. **VTX-051** (G) Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`
77. **VTX-052** (P) Projeto piloto: retrospectiva e ajustes na base → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

78. **VTX-076** (P) Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
79. **VTX-078** (M) Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
80. **VTX-079** (M) Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
81. **VTX-080** (M) Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
82. **VTX-081** (P) Skills: receitas curtas que usam o arsenal de scripts → `skills/`
83. **VTX-083** (P) Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`

## F3 — Segurança e operação

84. **VTX-302** (M) Auditoria de exposição pública e classificação de informações internas → `docs/auditorias/exposicao-publica-classificacao.md`
