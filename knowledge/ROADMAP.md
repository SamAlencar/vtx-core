# Roadmap da Base de Conhecimento

Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).
Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.
Ao concluir um documento, adicioná-lo ao `INDEX.md`.

## F14 — Primeiros clientes

1. **VTX-204** Build técnico do site da VTX → `projects/site-vtx/README.md`

## F11 — Plataforma de acompanhamento (projeto interno)

2. **VTX-249** Painel-central: monitoramento de atualização e alerta de parada → `scripts/verificar_painel.py + workflow agendado no painel-central`

## F14 — Primeiros clientes

3. **VTX-200** Módulos reutilizáveis extraídos do med-hub → `templates/web-next/modulos/`

## F1 — Processo e operação de agentes

4. **VTX-010** Fluxo de trabalho entre agentes (SOP) → `knowledge/processos/fluxo-entre-agentes.md`

## F14 — Primeiros clientes

5. **VTX-202** Template de API → `templates/api/`

## F1 — Processo e operação de agentes

6. **VTX-066** Guia de classificação e triagem de projetos (inclui híbridos) → `knowledge/processos/fluxos/triagem.md`

## F14 — Primeiros clientes

7. **VTX-203** Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F1 — Processo e operação de agentes

8. **VTX-067** Fluxo de projeto: sistema web / plataforma SaaS → `knowledge/processos/fluxos/sistema-web-saas.md`

## F9 — Integração com Cursor e VS Code e operação

9. **VTX-250** Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F14 — Primeiros clientes

10. **VTX-245** med-hub HU-01: cadastro, login e recuperação de senha → `projects/med-hub/README.md`

## F3 — Segurança e operação

11. **VTX-251** Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho`

## F1 — Processo e operação de agentes

12. **VTX-069** Fluxo de projeto: API e integrações → `knowledge/processos/fluxos/api-integracoes.md`

## F14 — Primeiros clientes

13. **VTX-246** med-hub HU-04: aceite de termos com versão, data e hora → `projects/med-hub/README.md`

## F3 — Segurança e operação

14. **VTX-252** Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

15. **VTX-247** med-hub HU-02: perfil do médico e CRM pelo chat com confirmação → `projects/med-hub/README.md`

## F1 — Processo e operação de agentes

16. **VTX-253** Schema de handoff entre agentes validável → `knowledge/processos/handoff.md + validador`
17. **VTX-071** Fluxo de projeto: manutenção e evolução de sistema existente → `knowledge/processos/fluxos/manutencao-evolucao.md`
18. **VTX-084** Fluxo de entrevista com o cliente (descoberta) → `knowledge/processos/fluxos/entrevista-cliente.md`
19. **VTX-130** Pesquisa de domínio e base de conhecimento do projeto do cliente → `knowledge/processos/pesquisa-de-dominio.md`

## F8 — Consolidação e validação

20. **VTX-254** Evals da operação de agentes → `knowledge/processos/evals-agentes.md + registro por PR`

## F1 — Processo e operação de agentes

21. **VTX-072** Fluxo de projeto: MVP / prova de conceito → `knowledge/processos/fluxos/mvp-poc.md`

## F9 — Integração com Cursor e VS Code e operação

22. **VTX-255** Alerta de cliente defasado na ressincronização → `scripts/sincronizar_regras.py`

## F1 — Processo e operação de agentes

23. **VTX-011** Engenharia de requisitos → `knowledge/processos/engenharia-de-requisitos.md`

## F14 — Primeiros clientes

24. **VTX-256** Ciclo de vida do cliente: suporte, manutenção e offboarding → `templates/projeto/docs/suporte.md + checklist de encerramento`

## F1 — Processo e operação de agentes

25. **VTX-012** Scrum e Kanban adaptados a agentes → `knowledge/processos/scrum-kanban-agentes.md`
26. **VTX-257** Registro único de decisões A2 → `backlog/decisoes.yaml + validador`
27. **VTX-013** Operação de agentes: prompts, contexto e memória → `knowledge/processos/operacao-de-agentes.md`

## F3 — Segurança e operação

28. **VTX-258** Runbook de incidentes do núcleo e do painel → `knowledge/operacao/incidentes.md`

## F1 — Processo e operação de agentes

29. **VTX-014** Governança e aprovações (humano no circuito) → `knowledge/processos/governanca-e-aprovacoes.md`

## F2 — Engenharia de software

30. **VTX-259** Atualização automática de dependências → `.github/dependabot.yml`
31. **VTX-015** Arquitetura de software (estilos, C4, ADRs) → `knowledge/engenharia/arquitetura-de-software.md`

## F8 — Consolidação e validação

32. **VTX-260** Auditoria periódica do repositório com geração de tarefas → `knowledge/processos/auditoria-periodica.md`

## F2 — Engenharia de software

33. **VTX-016** Padrões de projeto e DDD → `knowledge/engenharia/padroes-de-projeto-ddd.md`

## F14 — Primeiros clientes

34. **VTX-261** Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F2 — Engenharia de software

35. **VTX-017** Padrões de código, Clean Code e code review → `knowledge/engenharia/padroes-de-codigo.md`

## F6 — Templates de artefatos

36. **VTX-262** Versionamento e changelog dos templates → `templates/CHANGELOG.md`

## F2 — Engenharia de software

37. **VTX-018** Estratégia de testes e qualidade → `knowledge/engenharia/testes-e-qualidade.md`

## F1 — Processo e operação de agentes

38. **VTX-263** Cartão de partida do agente em até 2 mil tokens → `knowledge/processos/cartao-de-partida.md`

## F2 — Engenharia de software

39. **VTX-019** Git e CI/CD → `knowledge/engenharia/git-e-ci-cd.md`

## F10 — Arsenal de scripts e papéis administrativos

40. **VTX-264** Gerador de pacote de contexto por tarefa → `scripts/pacote_contexto.py`

## F1 — Processo e operação de agentes

41. **VTX-265** INDEX da knowledge roteável por intenção → `knowledge/INDEX.md`

## F12 — Catálogo de ferramentas

42. **VTX-266** Catálogo coringa auditável de repositórios e recursos → `knowledge/ferramentas/recursos.yaml`

## F1 — Processo e operação de agentes

43. **VTX-267** Protocolo search-first de repositórios e prompt de busca → `knowledge/processos/busca-de-repositorios.md + .github/prompts/buscar-repositorio.prompt.md`

## F8 — Consolidação e validação

44. **VTX-268** Golden paths anotados para padrões recorrentes → `knowledge/exemplos/`

## F4 — Tecnologia e plataformas

45. **VTX-024** Design de APIs → `knowledge/tecnologia/design-de-apis.md`

## F10 — Arsenal de scripts e papéis administrativos

46. **VTX-269** Verificação rápida por área com resumo estruturado → `scripts/verificar.py`

## F4 — Tecnologia e plataformas

47. **VTX-025** Modelagem de dados e bancos de dados → `knowledge/tecnologia/modelagem-de-dados.md`

## F9 — Integração com Cursor e VS Code e operação

48. **VTX-270** Doctor de ambiente e toolchain reproduzível → `scripts/doctor.py`

## F4 — Tecnologia e plataformas

49. **VTX-026** Desenvolvimento frontend web → `knowledge/tecnologia/frontend-web.md`

## F1 — Processo e operação de agentes

50. **VTX-271** Matriz de capacidade, contexto e escalação por tarefa → `knowledge/processos/capacidade-e-escalacao.md`

## F4 — Tecnologia e plataformas

51. **VTX-027** Desenvolvimento mobile → `knowledge/tecnologia/mobile.md`

## F1 — Processo e operação de agentes

52. **VTX-272** Memória de projeto com frescor, compactação e checkpoint → `knowledge/templates/memoria-projeto/`

## F4 — Tecnologia e plataformas

53. **VTX-028** UX/UI e acessibilidade → `knowledge/tecnologia/ux-ui-acessibilidade.md`

## F3 — Segurança e operação

54. **VTX-273** Supply chain de dependências: SBOM, NOTICE e scanners no CI → `knowledge/seguranca/ + validações no CI`

## F12 — Catálogo de ferramentas

55. **VTX-274** Catálogo coringa de auth, pagamentos BR, IFC e diagramas → `knowledge/ferramentas/recursos.yaml + receitas por domínio`
56. **VTX-099** Ferramenta: Vercel → `knowledge/ferramentas/hospedagem/vercel.md`

## F8 — Consolidação e validação

57. **VTX-275** Evals de ambiente com agente e contexto limitados → `knowledge/processos/evals-ambiente-agente.md`

## F12 — Catálogo de ferramentas

58. **VTX-100** Ferramenta: Supabase (banco, auth, storage) → `knowledge/ferramentas/backend/supabase.md`
59. **VTX-276** Versões e documentação oficial pinadas por stack → `knowledge/ferramentas/versoes-e-fontes.md`
60. **VTX-101** Ferramenta: GitHub e GitHub Actions → `knowledge/ferramentas/ci-cd/github-actions.md`

## F1 — Processo e operação de agentes

61. **VTX-172** Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`
62. **VTX-174** Human-in-the-loop verificável (evidência de aprovação A2) → `backlog/SCHEMA.md + scripts/validar_backlog.py`

## F12 — Catálogo de ferramentas

63. **VTX-186** A/B do mapa Trail-code e decisão sobre o MCP → `knowledge/ferramentas/piloto-trail-code.md`

## F5 — Gestão e conformidade

64. **VTX-030** Estimativas e planejamento → `knowledge/gestao/estimativas.md`
65. **VTX-031** LGPD e compliance → `knowledge/seguranca/lgpd-compliance.md`

## F6 — Templates de artefatos

66. **VTX-034** Template de história de usuário e critérios de aceite → `knowledge/templates/historia-de-usuario.md`

## F3 — Segurança e operação

67. **VTX-190** Levar o pre-commit com gitleaks ao template de projeto → `scripts/bootstrap_projeto.sh`

## F8 — Consolidação e validação

68. **VTX-183** Exemplo ponta a ponta de agente rodando (onboarding) → `projects/exemplo-agente/`

## F3 — Segurança e operação

69. **VTX-191** Validar o hook pre-commit de gitleaks no CI → `.github/workflows/testes.yml`

## F13 — Capacidades para o piloto plataforma-projetos

70. **VTX-226** Autenticação e limite de taxa na rota de agentes → `templates/web-next/app/api/agentes/[agente]/route.ts`

## F6 — Templates de artefatos

71. **VTX-038** Template de relatório diário e de sprint → `knowledge/templates/relatorios.md`

## F1 — Processo e operação de agentes

72. **VTX-227** Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F14 — Primeiros clientes

73. **VTX-231** Alinhar o rollback do devops-sre.md ao padrão Cloudflare Pages → `knowledge/operacao/devops-sre.md`
74. **VTX-232** Rota GET /api/health no template web-next → `templates/web-next/app/api/health/route.ts`

## F13 — Capacidades para o piloto plataforma-projetos

75. **VTX-235** Recuperar jobs de agente presos em processando → `templates/web-next/supabase/migrations/`

## F14 — Primeiros clientes

76. **VTX-233** Monitor de disponibilidade gratuito configurado no template web → `templates/web-next/docs/runbook.md`
77. **VTX-234** Essencial e Evolução com SLA de 1ª resposta igual → `knowledge/operacao/suporte-e-sla.md`

## F9 — Integração com Cursor e VS Code e operação

78. **VTX-206** Enriquecer AGENTS.md e regras por papel só quando o uso real mostrar lacuna → `AGENTS.md + .cursor/rules/papeis/`

## F7 — Diretrizes por papel

79. **VTX-207** Detalhar agents/*.md quando um projeto real mostrar a lacuna → `agents/`

## F9 — Integração com Cursor e VS Code e operação

80. **VTX-057** Regras por assunto com globs: testes e APIs → `.cursor/rules/assuntos/testes-api.mdc`
81. **VTX-058** Regras por assunto com globs: frontend/mobile e segurança → `.cursor/rules/assuntos/frontend-seguranca.mdc`
82. **VTX-138** Regras comuns e por stack em .cursor/rules a partir do ECC → `.cursor/rules/stacks/ (comum, typescript, react, react-native, python) e knowledge/templates/cursor/`
83. **VTX-139** Hooks do Cursor como guardrails locais (adaptados do ECC) → `.cursor/hooks.json e scripts/hooks/ (padrão TT-060)`
84. **VTX-060** Template de repositório de projeto → `templates/projeto/`
85. **VTX-061** Sincronização de regras e script de bootstrap de projetos → `scripts/bootstrap_projeto.sh`
86. **VTX-062** Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F3 — Segurança e operação

87. **VTX-187** Migrar a documentação de med-hub e plataforma-projetos para os repositórios dos produtos → `projects/med-hub/README.md + projects/plataforma-projetos/README.md`

## F9 — Integração com Cursor e VS Code e operação

88. **VTX-063** Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto → `knowledge/processos/orquestracao-cursor.md`
89. **VTX-064** Pontos de aprovação do Samuel (branch protegida, revisões, release) → `knowledge/processos/pontos-de-aprovacao.md`

## F11 — Plataforma de acompanhamento (projeto interno)

90. **VTX-086** Plataforma: PRD do MVP, hipóteses e critérios de sucesso → `vtx-acompanhamento/docs/prd-mvp.md`
91. **VTX-087** Formatos de registro: eventos, handoffs, decisões e custos → `registro/ + backlog/SCHEMA.md`
92. **VTX-088** Formato da fila de aprovações do Samuel → `registro/aprovacoes.yaml + backlog/SCHEMA.md`
93. **VTX-115** Esquema do manifesto de conexões por projeto → `projects/CONEXOES.md + projects/<p>/conexoes.yaml`
94. **VTX-089** Gerador de dados da plataforma (JSON privado único) → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

95. **VTX-143** Conhecimento de domínio BIM/IFC (IFC4/IFC4x3, IDS, openBIM) → `projects/plataforma-projetos/conhecimento/bim-ifc.md`
96. **VTX-144** Skill IFC no navegador (That Open Components e web-ifc) → `.cursor/skills/ifc-web/`

## F11 — Plataforma de acompanhamento (projeto interno)

97. **VTX-116** Verificador de status das conexões (somente leitura) → `vtx-acompanhamento/verificador/`

## F13 — Capacidades para o piloto plataforma-projetos

98. **VTX-145** Skill IFC no backend (IfcOpenShell 0.9, validação e IDS) → `.cursor/skills/ifc-python/`
99. **VTX-146** Padrão de biblioteca de funções de domínio para tool-calling da IA → `knowledge/engenharia/ia/funcoes-de-dominio.md`

## F9 — Integração com Cursor e VS Code e operação

100. **VTX-244** VS Code: piloto de uso real e guia curto de operação → `knowledge/templates/vscode/README.md`

## F11 — Plataforma de acompanhamento (projeto interno)

101. **VTX-090** Painel Markdown (semana 1): portfólio, fases e progresso → `vtx-acompanhamento/painel/`

## F13 — Capacidades para o piloto plataforma-projetos

102. **VTX-147** Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`
103. **VTX-148** Orquestração de LLM: roteamento por modelo, streaming e fallback → `knowledge/engenharia/ia/orquestracao-llm.md`

## F11 — Plataforma de acompanhamento (projeto interno)

104. **VTX-117** Painel Markdown: conexões por projeto e alertas de conexão → `vtx-acompanhamento/painel/conexoes.md`

## F13 — Capacidades para o piloto plataforma-projetos

105. **VTX-149** Medição de tokens, franquia com pausa e chave própria (BYOK) → `knowledge/engenharia/ia/medicao-tokens-byok.md`
106. **VTX-150** Privacidade em IA: retenção zero, não treino e LGPD nos prompts → `knowledge/conformidade/ia-privacidade.md`

## F11 — Plataforma de acompanhamento (projeto interno)

107. **VTX-095** Plataforma: ADR da interface web com acesso restrito → `vtx-acompanhamento/docs/adr/`

## F13 — Capacidades para o piloto plataforma-projetos

108. **VTX-151** Versionamento de modelos IFC: versões, branches, diff e merge → `knowledge/engenharia/bim/versionamento-ifc.md`
109. **VTX-152** Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`

## F11 — Plataforma de acompanhamento (projeto interno)

110. **VTX-096** Interface web: estrutura, login restrito e portfólio → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

111. **VTX-153** Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX → `knowledge/engenharia/importacao-arquivos.md`
112. **VTX-154** Armazenamento de arquivos grandes com custo zero inicial → `knowledge/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

113. **VTX-091** Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

114. **VTX-155** Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks → `knowledge/engenharia/assinaturas-saas-br.md`
115. **VTX-156** SaaS multi-inquilino: login Google, papéis por disciplina e convites → `knowledge/engenharia/saas-multitenant-auth.md`

## F11 — Plataforma de acompanhamento (projeto interno)

116. **VTX-092** Interface web: fila de aprovações e registro de decisões → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

117. **VTX-157** Comentários no modelo 3D (BCF) e notificações de andamento → `knowledge/engenharia/bim/comentarios-notificacoes.md`
118. **VTX-158** Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

119. **VTX-118** Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

120. **VTX-159** Quantitativos e memoriais gerados a partir do IFC → `.cursor/skills/ifc-quantitativos/`
121. **VTX-160** Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`

## F11 — Plataforma de acompanhamento (projeto interno)

122. **VTX-093** Interface web: métricas, custos e alertas → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

123. **VTX-161** Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
124. **VTX-162** Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

125. **VTX-094** Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`

## F13 — Capacidades para o piloto plataforma-projetos

126. **VTX-163** Avaliação de qualidade da IA (evals de modelagem IFC) → `knowledge/engenharia/ia/evals.md`
127. **VTX-164** Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model) → `projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`

## F11 — Plataforma de acompanhamento (projeto interno)

128. **VTX-097** Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

129. **VTX-165** Métricas de produto SaaS (pagantes, churn, custo de IA por projeto) → `knowledge/operacao/metricas-produto-saas.md`

## F8 — Consolidação e validação

130. **VTX-050** Projeto piloto: definição, triagem do tipo e PRD → `projects/plataforma-projetos/`
131. **VTX-051** Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`
132. **VTX-052** Projeto piloto: retrospectiva e ajustes na base → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

133. **VTX-076** Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
134. **VTX-078** Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
135. **VTX-079** Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
136. **VTX-080** Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
137. **VTX-081** Skills: receitas curtas que usam o arsenal de scripts → `skills/`
138. **VTX-083** Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`
