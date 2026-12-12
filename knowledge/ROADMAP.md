# Roadmap da Base de Conhecimento

Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).
Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.
Ao concluir um documento, adicioná-lo ao `INDEX.md`. Tamanho entre parênteses (P, M ou G; VTX-248).

## Previsão de conclusão (base 12/12/2026)

Método: [estimativas](gestao/estimativas.md) (VTX-030), calculado por `scripts/previsao_backlog.py`. Janela de 28 dias: 1 dias ativos (4%), throughput por dia ativo P50 11,0 e P15 11,0 tarefas. A unidade é a tarefa nos dois lados: o throughput conta tarefas concluídas (o histórico já mistura P e M), então P e M valem 1 tarefa e G vale 2 (será quebrada no refinamento antes de executar). Otimista usa o P50; realista usa o P15 e a cadeia de dependências (uma onda de revisão por dia ativo). Tarefas aguardando (A2, Samuel, dependência externa ou condição de demanda real) não têm data: a coluna mostra a duração depois da liberação.

| Fase | Executáveis (tarefas) | Otimista | Realista | Aguardando (tarefas) | Após liberação | G a refinar |
|---|---|---|---|---|---|---|
| F14 — Primeiros clientes | 13 (13) | 14/08/2027 | 14/08/2027 | 1 (1) | 28 dias | — |
| F1 — Processo e operação de agentes | 25 (25) | 01/08/2027 | 01/08/2027 | 1 (1) | 28 dias | — |
| F2 — Engenharia de software | 6 (6) | 22/03/2027 | 03/04/2027 | — | — | — |
| F3 — Segurança e operação | 14 (15) | 01/09/2027 | 01/09/2027 | — | — | 1 |
| F4 — Tecnologia e plataformas | 5 (5) | 29/04/2027 | 01/05/2027 | — | — | — |
| F12 — Catálogo de ferramentas | 7 (7) | 09/07/2027 | 09/07/2027 | — | — | — |
| F5 — Gestão e conformidade | 3 (3) | 14/07/2027 | 14/07/2027 | — | — | — |
| F6 — Templates de artefatos | 3 (3) | 30/07/2027 | 30/07/2027 | — | — | — |
| F7 — Diretrizes por papel | 0 (0) | — | — | 1 (1) | 28 dias | — |
| F9 — Integração com Cursor e VS Code e operação | 15 (16) | 08/09/2027 | 08/09/2027 | 2 (2) | 28 a 84 dias | 1 |
| F11 — Plataforma de acompanhamento (projeto interno) | 1 (1) | 09/01/2027 | 09/01/2027 | 16 (16) | 41 a 336 dias | — |
| F13 — Capacidades para o piloto plataforma-projetos | 13 (15) | 11/10/2027 | 11/10/2027 | 12 (13) | 34 a 224 dias | 3 |
| F8 — Consolidação e validação | 7 (8) | 22/07/2027 | 22/07/2027 | 3 (4) | 28 a 252 dias | 2 |
| F10 — Arsenal de scripts e papéis administrativos | 4 (4) | 16/10/2027 | 16/10/2027 | 4 (4) | 28 a 84 dias | — |

- **Geral, só executáveis (121 tarefas):** otimista 16/10/2027, realista 16/10/2027.
- **Backlog inteiro (163 tarefas), se todas as liberações viessem na data-base:** otimista 31/01/2028, realista 31/01/2028. Cada semana de espera por liberação empurra essas datas.
- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).

## F14 — Primeiros clientes

1. **VTX-204** (M) Build técnico do site da VTX → `projects/site-vtx/README.md`

## F11 — Plataforma de acompanhamento (projeto interno)

2. **VTX-249** (M) Painel-central: monitoramento de atualização e alerta de parada → `scripts/verificar_painel.py + workflow agendado no painel-central`

## F14 — Primeiros clientes

3. **VTX-200** (M) Módulos reutilizáveis extraídos do med-hub → `templates/web-next/modulos/`

## F1 — Processo e operação de agentes

4. **VTX-010** Fluxo de trabalho entre agentes (SOP) → `knowledge/processos/fluxo-entre-agentes.md`

## F14 — Primeiros clientes

5. **VTX-202** Template de API → `templates/api/`

## F1 — Processo e operação de agentes

6. **VTX-066** Guia de classificação e triagem de projetos (inclui híbridos) → `knowledge/processos/fluxos/triagem.md`

## F14 — Primeiros clientes

7. **VTX-203** (M) Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F1 — Processo e operação de agentes

8. **VTX-067** Fluxo de projeto: sistema web / plataforma SaaS → `knowledge/processos/fluxos/sistema-web-saas.md`

## F9 — Integração com Cursor e VS Code e operação

9. **VTX-250** (P) Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F5 — Gestão e conformidade

10. **VTX-248** (P) Previsão de conclusão por fase e geral no ROADMAP (otimista e realista) → `knowledge/ROADMAP.md + scripts/previsao_backlog.py`

## F14 — Primeiros clientes

11. **VTX-245** (M) med-hub HU-01: cadastro, login e recuperação de senha → `projects/med-hub/README.md`

## F3 — Segurança e operação

12. **VTX-251** (M) Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho`

## F1 — Processo e operação de agentes

13. **VTX-069** Fluxo de projeto: API e integrações → `knowledge/processos/fluxos/api-integracoes.md`

## F14 — Primeiros clientes

14. **VTX-246** (P) med-hub HU-04: aceite de termos com versão, data e hora → `projects/med-hub/README.md`

## F3 — Segurança e operação

15. **VTX-252** (P) Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

16. **VTX-247** (M) med-hub HU-02: perfil do médico e CRM pelo chat com confirmação → `projects/med-hub/README.md`

## F1 — Processo e operação de agentes

17. **VTX-253** (M) Schema de handoff entre agentes validável → `knowledge/processos/handoff.md + validador`
18. **VTX-071** Fluxo de projeto: manutenção e evolução de sistema existente → `knowledge/processos/fluxos/manutencao-evolucao.md`
19. **VTX-084** Fluxo de entrevista com o cliente (descoberta) → `knowledge/processos/fluxos/entrevista-cliente.md`
20. **VTX-130** Pesquisa de domínio e base de conhecimento do projeto do cliente → `knowledge/processos/pesquisa-de-dominio.md`

## F8 — Consolidação e validação

21. **VTX-254** (M) Evals da operação de agentes → `knowledge/processos/evals-agentes.md + registro por PR`

## F1 — Processo e operação de agentes

22. **VTX-072** Fluxo de projeto: MVP / prova de conceito → `knowledge/processos/fluxos/mvp-poc.md`

## F9 — Integração com Cursor e VS Code e operação

23. **VTX-255** (P) Alerta de cliente defasado na ressincronização → `scripts/sincronizar_regras.py`

## F1 — Processo e operação de agentes

24. **VTX-011** Engenharia de requisitos → `knowledge/processos/engenharia-de-requisitos.md`

## F14 — Primeiros clientes

25. **VTX-256** (P) Ciclo de vida do cliente: suporte, manutenção e offboarding → `templates/projeto/docs/suporte.md + checklist de encerramento`

## F1 — Processo e operação de agentes

26. **VTX-012** Scrum e Kanban adaptados a agentes → `knowledge/processos/scrum-kanban-agentes.md`
27. **VTX-257** (M) Registro único de decisões A2 → `backlog/decisoes.yaml + validador`
28. **VTX-013** Operação de agentes: prompts, contexto e memória → `knowledge/processos/operacao-de-agentes.md`

## F3 — Segurança e operação

29. **VTX-258** (P) Runbook de incidentes do núcleo e do painel → `knowledge/operacao/incidentes.md`

## F1 — Processo e operação de agentes

30. **VTX-014** Governança e aprovações (humano no circuito) → `knowledge/processos/governanca-e-aprovacoes.md`

## F2 — Engenharia de software

31. **VTX-259** (P) Atualização automática de dependências → `.github/dependabot.yml`
32. **VTX-015** Arquitetura de software (estilos, C4, ADRs) → `knowledge/engenharia/arquitetura-de-software.md`

## F8 — Consolidação e validação

33. **VTX-260** (P) Auditoria periódica do repositório com geração de tarefas → `knowledge/processos/auditoria-periodica.md`

## F2 — Engenharia de software

34. **VTX-016** Padrões de projeto e DDD → `knowledge/engenharia/padroes-de-projeto-ddd.md`

## F14 — Primeiros clientes

35. **VTX-261** (P) Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F2 — Engenharia de software

36. **VTX-017** Padrões de código, Clean Code e code review → `knowledge/engenharia/padroes-de-codigo.md`

## F6 — Templates de artefatos

37. **VTX-262** (P) Versionamento e changelog dos templates → `templates/CHANGELOG.md`

## F2 — Engenharia de software

38. **VTX-018** Estratégia de testes e qualidade → `knowledge/engenharia/testes-e-qualidade.md`

## F1 — Processo e operação de agentes

39. **VTX-263** (P) Cartão de partida do agente em até 2 mil tokens → `knowledge/processos/cartao-de-partida.md`

## F2 — Engenharia de software

40. **VTX-019** Git e CI/CD → `knowledge/engenharia/git-e-ci-cd.md`

## F10 — Arsenal de scripts e papéis administrativos

41. **VTX-264** (M) Gerador de pacote de contexto por tarefa → `scripts/pacote_contexto.py`

## F1 — Processo e operação de agentes

42. **VTX-265** (M) INDEX da knowledge roteável por intenção → `knowledge/INDEX.md`

## F12 — Catálogo de ferramentas

43. **VTX-266** (M) Catálogo coringa auditável de repositórios e recursos → `knowledge/ferramentas/recursos.yaml`

## F1 — Processo e operação de agentes

44. **VTX-267** (P) Protocolo search-first de repositórios e prompt de busca → `knowledge/processos/busca-de-repositorios.md + .github/prompts/buscar-repositorio.prompt.md`

## F8 — Consolidação e validação

45. **VTX-268** (G) Golden paths anotados para padrões recorrentes → `knowledge/exemplos/`

## F4 — Tecnologia e plataformas

46. **VTX-024** Design de APIs → `knowledge/tecnologia/design-de-apis.md`

## F10 — Arsenal de scripts e papéis administrativos

47. **VTX-269** (M) Verificação rápida por área com resumo estruturado → `scripts/verificar.py`

## F4 — Tecnologia e plataformas

48. **VTX-025** Modelagem de dados e bancos de dados → `knowledge/tecnologia/modelagem-de-dados.md`

## F9 — Integração com Cursor e VS Code e operação

49. **VTX-270** (M) Doctor de ambiente e toolchain reproduzível → `scripts/doctor.py`

## F4 — Tecnologia e plataformas

50. **VTX-026** Desenvolvimento frontend web → `knowledge/tecnologia/frontend-web.md`

## F1 — Processo e operação de agentes

51. **VTX-271** (P) Matriz de capacidade, contexto e escalação por tarefa → `knowledge/processos/capacidade-e-escalacao.md`

## F4 — Tecnologia e plataformas

52. **VTX-027** Desenvolvimento mobile → `knowledge/tecnologia/mobile.md`

## F1 — Processo e operação de agentes

53. **VTX-272** (M) Memória de projeto com frescor, compactação e checkpoint → `knowledge/templates/memoria-projeto/`

## F4 — Tecnologia e plataformas

54. **VTX-028** UX/UI e acessibilidade → `knowledge/tecnologia/ux-ui-acessibilidade.md`

## F3 — Segurança e operação

55. **VTX-273** (G) Supply chain de dependências: SBOM, NOTICE e scanners no CI → `knowledge/seguranca/ + validações no CI`

## F12 — Catálogo de ferramentas

56. **VTX-274** (M) Catálogo coringa de auth, pagamentos BR, IFC e diagramas → `knowledge/ferramentas/recursos.yaml + receitas por domínio`
57. **VTX-099** Ferramenta: Vercel → `knowledge/ferramentas/hospedagem/vercel.md`

## F8 — Consolidação e validação

58. **VTX-275** (M) Evals de ambiente com agente e contexto limitados → `knowledge/processos/evals-ambiente-agente.md`

## F12 — Catálogo de ferramentas

59. **VTX-100** Ferramenta: Supabase (banco, auth, storage) → `knowledge/ferramentas/backend/supabase.md`
60. **VTX-276** (P) Versões e documentação oficial pinadas por stack → `knowledge/ferramentas/versoes-e-fontes.md`
61. **VTX-101** Ferramenta: GitHub e GitHub Actions → `knowledge/ferramentas/ci-cd/github-actions.md`

## F9 — Integração com Cursor e VS Code e operação

62. **VTX-277** Comando único de partida plug and play → `scripts/partida.py + doctor na abertura`

## F1 — Processo e operação de agentes

63. **VTX-278** Roteador de papel por intenção → `knowledge/processos/roteador-de-papel.md + script`

## F9 — Integração com Cursor e VS Code e operação

64. **VTX-279** Piloto real no Cursor e no VS Code do Samuel → `knowledge/templates/vscode/README.md`

## F1 — Processo e operação de agentes

65. **VTX-280** README fiel à estrutura e à visibilidade atuais → `README.md`

## F3 — Segurança e operação

66. **VTX-281** Mapa de contas e acessos externos → `knowledge/operacao/contas-e-acessos.md`

## F9 — Integração com Cursor e VS Code e operação

67. **VTX-282** MCP mínimo somente-leitura aprovado → `.vscode/mcp.json`

## F1 — Processo e operação de agentes

68. **VTX-283** Onboarding de agente novo em 10 minutos → `docs/instrucoes-de-uso.md`

## F9 — Integração com Cursor e VS Code e operação

69. **VTX-284** Health check de abertura do editor → `scripts/doctor.py`

## F8 — Consolidação e validação

70. **VTX-285** Exemplo ponta a ponta plug and play → `knowledge/engenharia/golden-paths.md`

## F1 — Processo e operação de agentes

71. **VTX-286** Redução de aprovações repetidas → `knowledge/processos/governanca-e-aprovacoes.md`

## F14 — Primeiros clientes

72. **VTX-287** Cliente nasce com instruções próprias → `templates/projeto/docs/instrucoes-de-uso.md`

## F8 — Consolidação e validação

73. **VTX-288** Métricas da software house → `knowledge/processos/evals-agentes.md`

## F3 — Segurança e operação

74. **VTX-289** Cofre de segredos para agentes → `knowledge/seguranca/cofre-de-segredos.md`
75. **VTX-290** Rotação e revogação de segredos ensaiada → `knowledge/seguranca/rotacao-de-segredos.md`
76. **VTX-291** Dado pessoal e LGPD por projeto → `knowledge/seguranca/lgpd-por-projeto.md`
77. **VTX-292** Login em ferramenta externa por conta de serviço → `knowledge/operacao/contas-de-servico.md`
78. **VTX-293** Auditoria de uso de acessos → `knowledge/seguranca/auditoria-de-acessos.md`

## F1 — Processo e operação de agentes

79. **VTX-172** (P) Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`

## F3 — Segurança e operação

80. **VTX-294** Varredura completa do histórico e rotação → `relatório de varredura`

## F1 — Processo e operação de agentes

81. **VTX-174** Human-in-the-loop verificável (evidência de aprovação A2) → `backlog/SCHEMA.md + scripts/validar_backlog.py`

## F12 — Catálogo de ferramentas

82. **VTX-186** (P) A/B do mapa Trail-code e decisão sobre o MCP → `knowledge/ferramentas/piloto-trail-code.md`

## F5 — Gestão e conformidade

83. **VTX-030** (P) Estimativas e planejamento → `knowledge/gestao/estimativas.md`
84. **VTX-031** LGPD e compliance → `knowledge/seguranca/lgpd-compliance.md`

## F6 — Templates de artefatos

85. **VTX-034** Template de história de usuário e critérios de aceite → `knowledge/templates/historia-de-usuario.md`

## F3 — Segurança e operação

86. **VTX-190** Levar o pre-commit com gitleaks ao template de projeto → `scripts/bootstrap_projeto.sh`

## F8 — Consolidação e validação

87. **VTX-183** (M) Exemplo ponta a ponta de agente rodando (onboarding) → `projects/exemplo-agente/`

## F3 — Segurança e operação

88. **VTX-191** Validar o hook pre-commit de gitleaks no CI → `.github/workflows/testes.yml`

## F13 — Capacidades para o piloto plataforma-projetos

89. **VTX-226** Autenticação e limite de taxa na rota de agentes → `templates/web-next/app/api/agentes/[agente]/route.ts`

## F6 — Templates de artefatos

90. **VTX-038** Template de relatório diário e de sprint → `knowledge/templates/relatorios.md`

## F1 — Processo e operação de agentes

91. **VTX-227** (M) Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F14 — Primeiros clientes

92. **VTX-231** Alinhar o rollback do devops-sre.md ao padrão Cloudflare Pages → `knowledge/operacao/devops-sre.md`
93. **VTX-232** Rota GET /api/health no template web-next → `templates/web-next/app/api/health/route.ts`

## F13 — Capacidades para o piloto plataforma-projetos

94. **VTX-235** Recuperar jobs de agente presos em processando → `templates/web-next/supabase/migrations/`

## F14 — Primeiros clientes

95. **VTX-233** Monitor de disponibilidade gratuito configurado no template web → `templates/web-next/docs/runbook.md`
96. **VTX-234** Essencial e Evolução com SLA de 1ª resposta igual → `knowledge/operacao/suporte-e-sla.md`

## F9 — Integração com Cursor e VS Code e operação

97. **VTX-206** (P) Enriquecer AGENTS.md e regras por papel só quando o uso real mostrar lacuna → `AGENTS.md + .cursor/rules/papeis/`

## F7 — Diretrizes por papel

98. **VTX-207** (P) Detalhar agents/*.md quando um projeto real mostrar a lacuna → `agents/`

## F9 — Integração com Cursor e VS Code e operação

99. **VTX-057** Regras por assunto com globs: testes e APIs → `.cursor/rules/assuntos/testes-api.mdc`
100. **VTX-058** Regras por assunto com globs: frontend/mobile e segurança → `.cursor/rules/assuntos/frontend-seguranca.mdc`
101. **VTX-138** Regras comuns e por stack em .cursor/rules a partir do ECC → `.cursor/rules/stacks/ (comum, typescript, react, react-native, python) e knowledge/templates/cursor/`
102. **VTX-139** (P) Hooks do Cursor como guardrails locais (adaptados do ECC) → `.cursor/hooks.json e scripts/hooks/ (padrão TT-060)`
103. **VTX-060** Template de repositório de projeto → `templates/projeto/`
104. **VTX-061** Sincronização de regras e script de bootstrap de projetos → `scripts/bootstrap_projeto.sh`
105. **VTX-062** (P) Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F3 — Segurança e operação

106. **VTX-187** (M) Migrar a documentação de med-hub e plataforma-projetos para os repositórios dos produtos → `projects/med-hub/README.md + projects/plataforma-projetos/README.md`

## F9 — Integração com Cursor e VS Code e operação

107. **VTX-063** (G) Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto → `knowledge/processos/orquestracao-cursor.md`
108. **VTX-064** (P) Pontos de aprovação do Samuel (branch protegida, revisões, release) → `knowledge/processos/pontos-de-aprovacao.md`

## F11 — Plataforma de acompanhamento (projeto interno)

109. **VTX-086** (M) Plataforma: PRD do MVP, hipóteses e critérios de sucesso → `vtx-acompanhamento/docs/prd-mvp.md`
110. **VTX-087** (P) Formatos de registro: eventos, handoffs, decisões e custos → `registro/ + backlog/SCHEMA.md`
111. **VTX-088** (P) Formato da fila de aprovações do Samuel → `registro/aprovacoes.yaml + backlog/SCHEMA.md`
112. **VTX-115** (P) Esquema do manifesto de conexões por projeto → `projects/CONEXOES.md + projects/<p>/conexoes.yaml`
113. **VTX-089** (M) Gerador de dados da plataforma (JSON privado único) → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

114. **VTX-143** Conhecimento de domínio BIM/IFC (IFC4/IFC4x3, IDS, openBIM) → `projects/plataforma-projetos/conhecimento/bim-ifc.md`
115. **VTX-144** Skill IFC no navegador (That Open Components e web-ifc) → `.cursor/skills/ifc-web/`

## F11 — Plataforma de acompanhamento (projeto interno)

116. **VTX-116** (M) Verificador de status das conexões (somente leitura) → `vtx-acompanhamento/verificador/`

## F13 — Capacidades para o piloto plataforma-projetos

117. **VTX-145** Skill IFC no backend (IfcOpenShell 0.9, validação e IDS) → `.cursor/skills/ifc-python/`
118. **VTX-146** Padrão de biblioteca de funções de domínio para tool-calling da IA → `knowledge/engenharia/ia/funcoes-de-dominio.md`

## F11 — Plataforma de acompanhamento (projeto interno)

119. **VTX-090** (M) Painel Markdown (semana 1): portfólio, fases e progresso → `vtx-acompanhamento/painel/`

## F13 — Capacidades para o piloto plataforma-projetos

120. **VTX-147** (M) Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`
121. **VTX-148** Orquestração de LLM: roteamento por modelo, streaming e fallback → `knowledge/engenharia/ia/orquestracao-llm.md`

## F11 — Plataforma de acompanhamento (projeto interno)

122. **VTX-117** (P) Painel Markdown: conexões por projeto e alertas de conexão → `vtx-acompanhamento/painel/conexoes.md`

## F13 — Capacidades para o piloto plataforma-projetos

123. **VTX-149** (M) Medição de tokens, franquia com pausa e chave própria (BYOK) → `knowledge/engenharia/ia/medicao-tokens-byok.md`
124. **VTX-150** (M) Privacidade em IA: retenção zero, não treino e LGPD nos prompts → `knowledge/conformidade/ia-privacidade.md`

## F11 — Plataforma de acompanhamento (projeto interno)

125. **VTX-095** (P) Plataforma: ADR da interface web com acesso restrito → `vtx-acompanhamento/docs/adr/`

## F13 — Capacidades para o piloto plataforma-projetos

126. **VTX-151** Versionamento de modelos IFC: versões, branches, diff e merge → `knowledge/engenharia/bim/versionamento-ifc.md`
127. **VTX-152** (G) Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`

## F11 — Plataforma de acompanhamento (projeto interno)

128. **VTX-096** (M) Interface web: estrutura, login restrito e portfólio → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

129. **VTX-153** (M) Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX → `knowledge/engenharia/importacao-arquivos.md`
130. **VTX-154** (P) Armazenamento de arquivos grandes com custo zero inicial → `knowledge/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

131. **VTX-091** (M) Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

132. **VTX-155** (G) Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks → `knowledge/engenharia/assinaturas-saas-br.md`
133. **VTX-156** (G) SaaS multi-inquilino: login Google, papéis por disciplina e convites → `knowledge/engenharia/saas-multitenant-auth.md`

## F11 — Plataforma de acompanhamento (projeto interno)

134. **VTX-092** (M) Interface web: fila de aprovações e registro de decisões → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

135. **VTX-157** (M) Comentários no modelo 3D (BCF) e notificações de andamento → `knowledge/engenharia/bim/comentarios-notificacoes.md`
136. **VTX-158** (M) Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

137. **VTX-118** (M) Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

138. **VTX-159** (M) Quantitativos e memoriais gerados a partir do IFC → `.cursor/skills/ifc-quantitativos/`
139. **VTX-160** (M) Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`

## F11 — Plataforma de acompanhamento (projeto interno)

140. **VTX-093** (M) Interface web: métricas, custos e alertas → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

141. **VTX-161** (P) Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
142. **VTX-162** (M) Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

143. **VTX-094** (P) Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`

## F13 — Capacidades para o piloto plataforma-projetos

144. **VTX-163** (M) Avaliação de qualidade da IA (evals de modelagem IFC) → `knowledge/engenharia/ia/evals.md`
145. **VTX-164** (P) Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model) → `projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`

## F11 — Plataforma de acompanhamento (projeto interno)

146. **VTX-097** (M) Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

147. **VTX-165** (P) Métricas de produto SaaS (pagantes, churn, custo de IA por projeto) → `knowledge/operacao/metricas-produto-saas.md`

## F8 — Consolidação e validação

148. **VTX-050** (M) Projeto piloto: definição, triagem do tipo e PRD → `projects/plataforma-projetos/`
149. **VTX-051** (G) Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`
150. **VTX-052** (P) Projeto piloto: retrospectiva e ajustes na base → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

151. **VTX-076** (P) Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
152. **VTX-078** (M) Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
153. **VTX-079** (M) Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
154. **VTX-080** (M) Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
155. **VTX-081** (P) Skills: receitas curtas que usam o arsenal de scripts → `skills/`
156. **VTX-083** (P) Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`
