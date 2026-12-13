# Roadmap da Base de Conhecimento

Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).
Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.
Ao concluir um documento, adicioná-lo ao `INDEX.md`. Tamanho entre parênteses (P, M ou G; VTX-248).

## Previsão de conclusão (base 13/12/2026)

Método: [estimativas](gestao/estimativas.md) (VTX-030), calculado por `scripts/previsao_backlog.py`. Janela de 28 dias: 9 dias ativos (32%), throughput por dia ativo P50 8,0 e P15 4,6 tarefas. A unidade é a tarefa nos dois lados: o throughput conta tarefas concluídas (o histórico já mistura P e M), então P e M valem 1 tarefa e G vale 2 (será quebrada no refinamento antes de executar). Otimista usa o P50; realista usa o P15 e a cadeia de dependências (uma onda de revisão por dia ativo). Tarefas aguardando (A2, Samuel, dependência externa ou condição de demanda real) não têm data: a coluna mostra a duração depois da liberação.

| Fase | Executáveis (tarefas) | Otimista | Realista | Aguardando (tarefas) | Após liberação | G a refinar |
|---|---|---|---|---|---|---|
| F14 — Primeiros clientes | 6 (6) | 30/12/2026 | 11/01/2027 | 3 (3) | 4 dias | — |
| F1 — Processo e operação de agentes | 13 (13) | 06/01/2027 | 24/01/2027 | 2 (2) | 4 dias | — |
| F2 — Engenharia de software | 1 (1) | 19/12/2026 | 23/12/2026 | — | — | — |
| F3 — Segurança e operação | 11 (12) | 05/01/2027 | 21/01/2027 | — | — | 1 |
| F12 — Catálogo de ferramentas | 4 (4) | 03/01/2027 | 18/01/2027 | — | — | — |
| F5 — Gestão e conformidade | 0 (0) | — | — | 1 (1) | 4 dias | — |
| F6 — Templates de artefatos | 2 (2) | 03/01/2027 | 19/01/2027 | — | — | — |
| F7 — Diretrizes por papel | 0 (0) | — | — | 1 (1) | 4 dias | — |
| F9 — Integração com Cursor e VS Code e operação | 8 (9) | 06/01/2027 | 23/01/2027 | 4 (4) | 4 dias | 1 |
| F11 — Plataforma de acompanhamento (projeto interno) | 1 (1) | 17/12/2026 | 17/12/2026 | 16 (16) | 7 a 38 dias | — |
| F13 — Capacidades para o piloto plataforma-projetos | 4 (6) | 09/01/2027 | 28/01/2027 | 13 (14) | 6 a 10 dias | 3 |
| F8 — Consolidação e validação | 12 (13) | 09/01/2027 | 29/01/2027 | 2 (3) | 4 a 10 dias | 2 |
| F10 — Arsenal de scripts e papéis administrativos | 2 (2) | 23/12/2026 | 30/12/2026 | 6 (6) | 4 a 10 dias | — |

- **Geral, só executáveis (69 tarefas):** otimista 09/01/2027, realista 29/01/2027.
- **Backlog inteiro (119 tarefas), se todas as liberações viessem na data-base:** otimista 29/01/2027, realista 04/03/2027. Cada semana de espera por liberação empurra essas datas.
- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).

## F14 — Primeiros clientes

1. **VTX-204** (M) Build técnico do site da VTX → `projects/site-vtx/README.md`

## F11 — Plataforma de acompanhamento (projeto interno)

2. **VTX-249** (M) Painel-central: monitoramento de atualização e alerta de parada → `scripts/verificar_painel.py + workflow agendado no painel-central`

## F14 — Primeiros clientes

3. **VTX-200** (M) Módulos reutilizáveis extraídos do med-hub → `templates/web-next/modulos/`
4. **VTX-203** (M) Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F9 — Integração com Cursor e VS Code e operação

5. **VTX-250** (P) Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F14 — Primeiros clientes

6. **VTX-245** (M) med-hub HU-01: cadastro, login e recuperação de senha → `projects/med-hub/README.md`

## F3 — Segurança e operação

7. **VTX-251** (M) Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho + registro de ensaio`

## F14 — Primeiros clientes

8. **VTX-246** (P) med-hub HU-04: aceite de termos com versão, data e hora → `projects/med-hub/README.md`

## F3 — Segurança e operação

9. **VTX-252** (P) Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

10. **VTX-247** (M) med-hub HU-02: perfil do médico e CRM pelo chat com confirmação → `projects/med-hub/README.md`

## F1 — Processo e operação de agentes

11. **VTX-253** (M) Schema de handoff entre agentes validável → `knowledge/processos/handoff.md + validador`

## F8 — Consolidação e validação

12. **VTX-254** (M) Evals da operação de agentes → `knowledge/processos/evals-agentes.md + registro de evals por PR`

## F9 — Integração com Cursor e VS Code e operação

13. **VTX-255** (P) Alerta de cliente defasado na ressincronização → `scripts/sincronizar_regras.py`

## F14 — Primeiros clientes

14. **VTX-256** (P) Ciclo de vida do cliente: suporte, manutenção e offboarding → `templates/projeto/docs/suporte.md + checklist de encerramento`

## F1 — Processo e operação de agentes

15. **VTX-257** (M) Registro único de decisões A2 → `backlog/decisoes.yaml + validador`

## F3 — Segurança e operação

16. **VTX-258** (P) Runbook de incidentes do núcleo e do painel → `knowledge/operacao/incidentes.md + modelo de registro de incidente`

## F2 — Engenharia de software

17. **VTX-259** (P) Atualização automática de dependências → `.github/dependabot.yml`

## F8 — Consolidação e validação

18. **VTX-260** (P) Auditoria periódica do repositório com geração de tarefas → `knowledge/processos/auditoria-periodica.md`

## F14 — Primeiros clientes

19. **VTX-261** (P) Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F6 — Templates de artefatos

20. **VTX-262** (P) Versionamento e changelog dos templates → `templates/CHANGELOG.md`

## F1 — Processo e operação de agentes

21. **VTX-263** (P) Cartão de partida do agente em até 2 mil tokens → `knowledge/processos/cartao-de-partida.md`

## F10 — Arsenal de scripts e papéis administrativos

22. **VTX-264** (M) Gerador de pacote de contexto por tarefa → `scripts/pacote_contexto.py`

## F1 — Processo e operação de agentes

23. **VTX-265** (M) INDEX da knowledge roteável por intenção → `knowledge/INDEX.md`

## F12 — Catálogo de ferramentas

24. **VTX-266** (M) Catálogo coringa auditável de repositórios e recursos → `knowledge/ferramentas/recursos.yaml`

## F1 — Processo e operação de agentes

25. **VTX-267** (P) Protocolo search-first de repositórios e prompt de busca → `knowledge/processos/busca-de-repositorios.md + .github/prompts/buscar-repositorio.prompt.md`

## F8 — Consolidação e validação

26. **VTX-268** (G) Golden paths anotados para padrões recorrentes → `knowledge/exemplos/`

## F10 — Arsenal de scripts e papéis administrativos

27. **VTX-269** (M) Verificação rápida por área com resumo estruturado → `scripts/verificar.py`

## F9 — Integração com Cursor e VS Code e operação

28. **VTX-270** (M) Doctor de ambiente e toolchain reproduzível → `scripts/doctor.py`

## F1 — Processo e operação de agentes

29. **VTX-271** (P) Matriz de capacidade, contexto e escalação por tarefa → `knowledge/processos/capacidade-e-escalacao.md`
30. **VTX-272** (M) Memória de projeto com frescor, compactação e checkpoint → `knowledge/templates/memoria-projeto/`

## F3 — Segurança e operação

31. **VTX-273** (G) Supply chain de dependências: SBOM, NOTICE e scanners no CI → `knowledge/seguranca/ + validações no CI`

## F12 — Catálogo de ferramentas

32. **VTX-274** (M) Catálogo coringa de auth, pagamentos BR, IFC e diagramas → `knowledge/ferramentas/recursos.yaml + receitas por domínio`

## F8 — Consolidação e validação

33. **VTX-275** (M) Evals de ambiente com agente e contexto limitados → `knowledge/processos/evals-ambiente-agente.md`

## F12 — Catálogo de ferramentas

34. **VTX-276** (P) Versões e documentação oficial pinadas por stack → `knowledge/ferramentas/versoes-pinadas.md`

## F9 — Integração com Cursor e VS Code e operação

35. **VTX-277** (M) Comando único de partida plug and play → `scripts/partida.py + doctor na abertura`

## F1 — Processo e operação de agentes

36. **VTX-278** (M) Roteador de papel por intenção → `knowledge/processos/roteador-de-papel.md + script`

## F9 — Integração com Cursor e VS Code e operação

37. **VTX-279** (M) Piloto real no Cursor e no VS Code do Samuel → `knowledge/templates/vscode/README.md`

## F1 — Processo e operação de agentes

38. **VTX-280** (M) README fiel à estrutura e à visibilidade atuais → `README.md`

## F3 — Segurança e operação

39. **VTX-281** (M) Mapa de contas e acessos externos → `knowledge/operacao/contas-e-acessos.md`

## F9 — Integração com Cursor e VS Code e operação

40. **VTX-282** (M) MCP mínimo somente-leitura aprovado → `.vscode/mcp.json`

## F1 — Processo e operação de agentes

41. **VTX-283** (M) Onboarding de agente novo em 10 minutos → `docs/instrucoes-de-uso.md`

## F9 — Integração com Cursor e VS Code e operação

42. **VTX-284** (M) Health check de abertura do editor → `scripts/doctor.py (extensão da VTX-270)`

## F8 — Consolidação e validação

43. **VTX-285** (M) Exemplo ponta a ponta plug and play → `knowledge/engenharia/golden-paths.md`

## F1 — Processo e operação de agentes

44. **VTX-286** (M) Redução de aprovações repetidas → `knowledge/processos/governanca-e-aprovacoes.md`

## F14 — Primeiros clientes

45. **VTX-287** (M) Cliente nasce com instruções próprias → `templates/projeto/docs/instrucoes-de-uso.md`

## F8 — Consolidação e validação

46. **VTX-288** (M) Métricas operacionais da software house → `knowledge/processos/metricas-software-house.md`

## F3 — Segurança e operação

47. **VTX-289** (M) Cofre de segredos para agentes → `knowledge/seguranca/cofre-de-segredos.md`
48. **VTX-290** (M) Rotação e revogação de segredos ensaiada → `knowledge/seguranca/rotacao-de-segredos.md`
49. **VTX-291** (M) Dado pessoal e LGPD por projeto → `knowledge/seguranca/lgpd-por-projeto.md`
50. **VTX-292** (M) Login em ferramenta externa por conta de serviço → `knowledge/operacao/contas-de-servico.md`
51. **VTX-293** (M) Auditoria de uso de acessos → `knowledge/seguranca/auditoria-de-acessos.md`

## F1 — Processo e operação de agentes

52. **VTX-172** (P) Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`

## F8 — Consolidação e validação

53. **VTX-295** (M) Testes de integração ponta a ponta da operação reproduzível → `tests/integration/ + knowledge/engenharia/testes-ponta-a-ponta.md`

## F1 — Processo e operação de agentes

54. **VTX-297** (M) Política de concorrência, filas e bloqueios entre tarefas → `knowledge/processos/concorrencia-e-filas.md + tests/test_concorrencia_tarefas.py`

## F8 — Consolidação e validação

55. **VTX-299** (M) Validar paridade funcional dos agentes entre runtimes → `tests/test_paridade_agentes.py + knowledge/templates/vscode/README.md`
56. **VTX-300** (M) Metadados de maturidade e descoberta da base de conhecimento → `knowledge/INDEX.md + scripts/validar_catalogo.py + tests/test_catalogo_coringa.py`

## F12 — Catálogo de ferramentas

57. **VTX-186** (P) A/B do mapa Trail-code e decisão sobre o MCP → `knowledge/ferramentas/piloto-trail-code.md`

## F6 — Templates de artefatos

58. **VTX-301** (M) Contratos condicionais e gates dos templates de projeto → `templates/projeto/docs/ + scripts/validar_templates.py + tests/test_validar_templates.py`

## F5 — Gestão e conformidade

59. **VTX-030** (P) Estimativas e planejamento → `knowledge/gestao/estimativas.md`

## F8 — Consolidação e validação

60. **VTX-183** (M) Exemplo ponta a ponta de agente rodando (onboarding) → `projects/exemplo-agente/`

## F1 — Processo e operação de agentes

61. **VTX-227** (M) Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F9 — Integração com Cursor e VS Code e operação

62. **VTX-206** (P) Enriquecer AGENTS.md e regras por papel só quando o uso real mostrar lacuna → `AGENTS.md + .cursor/rules/papeis/`

## F7 — Diretrizes por papel

63. **VTX-207** (P) Detalhar agents/*.md quando um projeto real mostrar a lacuna → `agents/`

## F9 — Integração com Cursor e VS Code e operação

64. **VTX-139** (P) Hooks do Cursor como guardrails locais (adaptados do ECC) → `.cursor/hooks.json e scripts/hooks/ (padrão TT-060)`
65. **VTX-062** (P) Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F3 — Segurança e operação

66. **VTX-187** (M) Migrar a documentação de med-hub e plataforma-projetos para os repositórios dos produtos → `projects/med-hub/README.md + projects/plataforma-projetos/README.md`

## F9 — Integração com Cursor e VS Code e operação

67. **VTX-063** (G) Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto → `knowledge/processos/orquestracao-cursor.md`
68. **VTX-064** (P) Pontos de aprovação do Samuel (branch protegida, revisões, release) → `knowledge/processos/pontos-de-aprovacao.md`

## F11 — Plataforma de acompanhamento (projeto interno)

69. **VTX-086** (M) Plataforma: PRD do MVP, hipóteses e critérios de sucesso → `vtx-acompanhamento/docs/prd-mvp.md`
70. **VTX-087** (P) Formatos de registro: eventos, handoffs, decisões e custos → `registro/ + backlog/SCHEMA.md`
71. **VTX-088** (P) Formato da fila de aprovações do Samuel → `registro/aprovacoes.yaml + backlog/SCHEMA.md`

## F1 — Processo e operação de agentes

72. **VTX-294** (M) Máquina de estados do ciclo de vida de tarefas entre agentes → `knowledge/processos/contrato-execucao-agentes.md + tests/test_ciclo_vida_agentes.py`

## F11 — Plataforma de acompanhamento (projeto interno)

73. **VTX-115** (P) Esquema do manifesto de conexões por projeto → `projects/CONEXOES.md + projects/<p>/conexoes.yaml`

## F8 — Consolidação e validação

74. **VTX-296** (M) Propagação de correlação do agente ao handoff e ao PR → `knowledge/operacao/observabilidade.md + tests/test_correlacao_handoff_pr.py`

## F11 — Plataforma de acompanhamento (projeto interno)

75. **VTX-089** (M) Gerador de dados da plataforma (JSON privado único) → `vtx-acompanhamento/gerador/`
76. **VTX-116** (M) Verificador de status das conexões (somente leitura) → `vtx-acompanhamento/verificador/`
77. **VTX-090** (M) Painel Markdown (semana 1): portfólio, fases e progresso → `vtx-acompanhamento/painel/`

## F13 — Capacidades para o piloto plataforma-projetos

78. **VTX-147** (M) Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`

## F11 — Plataforma de acompanhamento (projeto interno)

79. **VTX-117** (P) Painel Markdown: conexões por projeto e alertas de conexão → `vtx-acompanhamento/painel/conexoes.md`

## F13 — Capacidades para o piloto plataforma-projetos

80. **VTX-149** (M) Medição de tokens, franquia com pausa e chave própria (BYOK) → `knowledge/engenharia/ia/medicao-tokens-byok.md`
81. **VTX-150** (M) Privacidade em IA: retenção zero, não treino e LGPD nos prompts → `knowledge/conformidade/ia-privacidade.md`

## F11 — Plataforma de acompanhamento (projeto interno)

82. **VTX-095** (P) Plataforma: ADR da interface web com acesso restrito → `vtx-acompanhamento/docs/adr/`

## F13 — Capacidades para o piloto plataforma-projetos

83. **VTX-152** (G) Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`

## F11 — Plataforma de acompanhamento (projeto interno)

84. **VTX-096** (M) Interface web: estrutura, login restrito e portfólio → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

85. **VTX-153** (M) Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX → `knowledge/engenharia/importacao-arquivos.md`
86. **VTX-154** (P) Armazenamento de arquivos grandes com custo zero inicial → `knowledge/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

87. **VTX-091** (M) Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

88. **VTX-155** (G) Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks → `knowledge/engenharia/assinaturas-saas-br.md`
89. **VTX-156** (G) SaaS multi-inquilino: login Google, papéis por disciplina e convites → `knowledge/engenharia/saas-multitenant-auth.md`

## F11 — Plataforma de acompanhamento (projeto interno)

90. **VTX-092** (M) Interface web: fila de aprovações e registro de decisões → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

91. **VTX-157** (M) Comentários no modelo 3D (BCF) e notificações de andamento → `knowledge/engenharia/bim/comentarios-notificacoes.md`
92. **VTX-158** (M) Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

93. **VTX-118** (M) Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

94. **VTX-159** (M) Quantitativos e memoriais gerados a partir do IFC → `.cursor/skills/ifc-quantitativos/`
95. **VTX-160** (M) Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`

## F11 — Plataforma de acompanhamento (projeto interno)

96. **VTX-093** (M) Interface web: métricas, custos e alertas → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

97. **VTX-161** (P) Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
98. **VTX-162** (M) Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

99. **VTX-094** (P) Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`

## F13 — Capacidades para o piloto plataforma-projetos

100. **VTX-163** (M) Avaliação de qualidade da IA (evals de modelagem IFC) → `knowledge/engenharia/ia/evals.md`
101. **VTX-164** (P) Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model) → `projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`

## F11 — Plataforma de acompanhamento (projeto interno)

102. **VTX-097** (M) Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

103. **VTX-165** (P) Métricas de produto SaaS (pagantes, churn, custo de IA por projeto) → `knowledge/operacao/metricas-produto-saas.md`

## F8 — Consolidação e validação

104. **VTX-050** (M) Projeto piloto: definição, triagem do tipo e PRD → `projects/plataforma-projetos/`
105. **VTX-051** (G) Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`
106. **VTX-052** (P) Projeto piloto: retrospectiva e ajustes na base → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

107. **VTX-076** (P) Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
108. **VTX-078** (M) Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
109. **VTX-079** (M) Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
110. **VTX-080** (M) Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
111. **VTX-081** (P) Skills: receitas curtas que usam o arsenal de scripts → `skills/`
112. **VTX-083** (P) Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`
