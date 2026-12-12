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
4. **VTX-203** Template de app Expo (só quando houver cliente de app) → `templates/app-expo/`

## F9 — Integração com Cursor e VS Code e operação

5. **VTX-250** Proteção de branch e portões do GitHub verificados → `knowledge/processos/pontos-de-aprovacao.md`

## F14 — Primeiros clientes

6. **VTX-245** med-hub HU-01: cadastro, login e recuperação de senha → `projects/med-hub/README.md`

## F3 — Segurança e operação

7. **VTX-251** Backup e restauração testada do núcleo e dos clientes → `knowledge/operacao/backup-e-restauracao.md + script de espelho`

## F14 — Primeiros clientes

8. **VTX-246** med-hub HU-04: aceite de termos com versão, data e hora → `projects/med-hub/README.md`

## F3 — Segurança e operação

9. **VTX-252** Varredura de segredos no histórico completo → `relatório de varredura + rotação do que aparecer`

## F14 — Primeiros clientes

10. **VTX-247** med-hub HU-02: perfil do médico e CRM pelo chat com confirmação → `projects/med-hub/README.md`

## F1 — Processo e operação de agentes

11. **VTX-253** Schema de handoff entre agentes validável → `knowledge/processos/handoff.md + validador`

## F8 — Consolidação e validação

12. **VTX-254** Evals da operação de agentes → `knowledge/processos/evals-agentes.md + registro por PR`

## F9 — Integração com Cursor e VS Code e operação

13. **VTX-255** Alerta de cliente defasado na ressincronização → `scripts/sincronizar_regras.py`

## F14 — Primeiros clientes

14. **VTX-256** Ciclo de vida do cliente: suporte, manutenção e offboarding → `templates/projeto/docs/suporte.md + checklist de encerramento`

## F1 — Processo e operação de agentes

15. **VTX-257** Registro único de decisões A2 → `backlog/decisoes.yaml + validador`

## F3 — Segurança e operação

16. **VTX-258** Runbook de incidentes do núcleo e do painel → `knowledge/operacao/incidentes.md`

## F2 — Engenharia de software

17. **VTX-259** Atualização automática de dependências → `.github/dependabot.yml`

## F8 — Consolidação e validação

18. **VTX-260** Auditoria periódica do repositório com geração de tarefas → `knowledge/processos/auditoria-periodica.md`

## F14 — Primeiros clientes

19. **VTX-261** Template de estimativa e escopo técnico para proposta → `templates/proposta-tecnica.md`

## F6 — Templates de artefatos

20. **VTX-262** Versionamento e changelog dos templates → `templates/CHANGELOG.md`

## F1 — Processo e operação de agentes

21. **VTX-263** Cartão de partida do agente em até 2 mil tokens → `knowledge/processos/cartao-de-partida.md`

## F10 — Arsenal de scripts e papéis administrativos

22. **VTX-264** Gerador de pacote de contexto por tarefa → `scripts/pacote_contexto.py`

## F1 — Processo e operação de agentes

23. **VTX-265** INDEX da knowledge roteável por intenção → `knowledge/INDEX.md`

## F12 — Catálogo de ferramentas

24. **VTX-266** Catálogo coringa auditável de repositórios e recursos → `knowledge/ferramentas/recursos.yaml`

## F1 — Processo e operação de agentes

25. **VTX-267** Protocolo search-first de repositórios e prompt de busca → `knowledge/processos/busca-de-repositorios.md + .github/prompts/buscar-repositorio.prompt.md`

## F8 — Consolidação e validação

26. **VTX-268** Golden paths anotados para padrões recorrentes → `knowledge/exemplos/`

## F10 — Arsenal de scripts e papéis administrativos

27. **VTX-269** Verificação rápida por área com resumo estruturado → `scripts/verificar.py`

## F9 — Integração com Cursor e VS Code e operação

28. **VTX-270** Doctor de ambiente e toolchain reproduzível → `scripts/doctor.py`

## F1 — Processo e operação de agentes

29. **VTX-271** Matriz de capacidade, contexto e escalação por tarefa → `knowledge/processos/capacidade-e-escalacao.md`
30. **VTX-272** Memória de projeto com frescor, compactação e checkpoint → `knowledge/templates/memoria-projeto/`

## F3 — Segurança e operação

31. **VTX-273** Supply chain de dependências: SBOM, NOTICE e scanners no CI → `knowledge/seguranca/ + validações no CI`

## F12 — Catálogo de ferramentas

32. **VTX-274** Catálogo coringa de auth, pagamentos BR, IFC e diagramas → `knowledge/ferramentas/recursos.yaml + receitas por domínio`

## F8 — Consolidação e validação

33. **VTX-275** Evals de ambiente com agente e contexto limitados → `knowledge/processos/evals-ambiente-agente.md`

## F12 — Catálogo de ferramentas

34. **VTX-276** Versões e documentação oficial pinadas por stack → `knowledge/ferramentas/versoes-e-fontes.md`

## F1 — Processo e operação de agentes

35. **VTX-172** Revisão obrigatória antes do merge (auditoria P0 item 6) → `.github/pull_request_template.md + .github/CODEOWNERS + knowledge/processos/governanca-e-aprovacoes.md`

## F12 — Catálogo de ferramentas

36. **VTX-186** A/B do mapa Trail-code e decisão sobre o MCP → `knowledge/ferramentas/piloto-trail-code.md`

## F5 — Gestão e conformidade

37. **VTX-030** Estimativas e planejamento → `knowledge/gestao/estimativas.md`

## F8 — Consolidação e validação

38. **VTX-183** Exemplo ponta a ponta de agente rodando (onboarding) → `projects/exemplo-agente/`

## F1 — Processo e operação de agentes

39. **VTX-227** Separar a identidade do revisor de IA no portão de merge → `scripts/mesclar_pr.sh`

## F9 — Integração com Cursor e VS Code e operação

40. **VTX-206** Enriquecer AGENTS.md e regras por papel só quando o uso real mostrar lacuna → `AGENTS.md + .cursor/rules/papeis/`

## F7 — Diretrizes por papel

41. **VTX-207** Detalhar agents/*.md quando um projeto real mostrar a lacuna → `agents/`

## F9 — Integração com Cursor e VS Code e operação

42. **VTX-139** Hooks do Cursor como guardrails locais (adaptados do ECC) → `.cursor/hooks.json e scripts/hooks/ (padrão TT-060)`
43. **VTX-062** Ambiente dos agentes de nuvem (environment.json, segredos, permissões) → `.cursor/environment.json`

## F3 — Segurança e operação

44. **VTX-187** Migrar a documentação de med-hub e plataforma-projetos para os repositórios dos produtos → `projects/med-hub/README.md + projects/plataforma-projetos/README.md`

## F9 — Integração com Cursor e VS Code e operação

45. **VTX-063** Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto → `knowledge/processos/orquestracao-cursor.md`
46. **VTX-064** Pontos de aprovação do Samuel (branch protegida, revisões, release) → `knowledge/processos/pontos-de-aprovacao.md`

## F11 — Plataforma de acompanhamento (projeto interno)

47. **VTX-086** Plataforma: PRD do MVP, hipóteses e critérios de sucesso → `vtx-acompanhamento/docs/prd-mvp.md`
48. **VTX-087** Formatos de registro: eventos, handoffs, decisões e custos → `registro/ + backlog/SCHEMA.md`
49. **VTX-088** Formato da fila de aprovações do Samuel → `registro/aprovacoes.yaml + backlog/SCHEMA.md`
50. **VTX-115** Esquema do manifesto de conexões por projeto → `projects/CONEXOES.md + projects/<p>/conexoes.yaml`
51. **VTX-089** Gerador de dados da plataforma (JSON privado único) → `vtx-acompanhamento/gerador/`
52. **VTX-116** Verificador de status das conexões (somente leitura) → `vtx-acompanhamento/verificador/`
53. **VTX-090** Painel Markdown (semana 1): portfólio, fases e progresso → `vtx-acompanhamento/painel/`

## F13 — Capacidades para o piloto plataforma-projetos

54. **VTX-147** Execução isolada de código gerado por IA (sandbox) → `knowledge/seguranca/sandbox-codigo-ia.md`

## F11 — Plataforma de acompanhamento (projeto interno)

55. **VTX-117** Painel Markdown: conexões por projeto e alertas de conexão → `vtx-acompanhamento/painel/conexoes.md`

## F13 — Capacidades para o piloto plataforma-projetos

56. **VTX-149** Medição de tokens, franquia com pausa e chave própria (BYOK) → `knowledge/engenharia/ia/medicao-tokens-byok.md`
57. **VTX-150** Privacidade em IA: retenção zero, não treino e LGPD nos prompts → `knowledge/conformidade/ia-privacidade.md`

## F11 — Plataforma de acompanhamento (projeto interno)

58. **VTX-095** Plataforma: ADR da interface web com acesso restrito → `vtx-acompanhamento/docs/adr/`

## F13 — Capacidades para o piloto plataforma-projetos

59. **VTX-152** Prova de conceito: banco de objetos como camada de trabalho, diff visual e desempenho 3D → `projects/plataforma-projetos/docs/poc/`

## F11 — Plataforma de acompanhamento (projeto interno)

60. **VTX-096** Interface web: estrutura, login restrito e portfólio → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

61. **VTX-153** Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX → `knowledge/engenharia/importacao-arquivos.md`
62. **VTX-154** Armazenamento de arquivos grandes com custo zero inicial → `knowledge/operacao/armazenamento-arquivos-grandes.md`

## F11 — Plataforma de acompanhamento (projeto interno)

63. **VTX-091** Interface web: atividade dos agentes e handoffs → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

64. **VTX-155** Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks → `knowledge/engenharia/assinaturas-saas-br.md`
65. **VTX-156** SaaS multi-inquilino: login Google, papéis por disciplina e convites → `knowledge/engenharia/saas-multitenant-auth.md`

## F11 — Plataforma de acompanhamento (projeto interno)

66. **VTX-092** Interface web: fila de aprovações e registro de decisões → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

67. **VTX-157** Comentários no modelo 3D (BCF) e notificações de andamento → `knowledge/engenharia/bim/comentarios-notificacoes.md`
68. **VTX-158** Páginas públicas de portfólio com SEO → `knowledge/engenharia/paginas-publicas-seo.md`

## F11 — Plataforma de acompanhamento (projeto interno)

69. **VTX-118** Interface web: ferramentas e conexões por projeto → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

70. **VTX-159** Quantitativos e memoriais gerados a partir do IFC → `.cursor/skills/ifc-quantitativos/`
71. **VTX-160** Termos de uso, política de privacidade e mapa de dados do piloto → `projects/plataforma-projetos/docs/juridico/`

## F11 — Plataforma de acompanhamento (projeto interno)

72. **VTX-093** Interface web: métricas, custos e alertas → `vtx-acompanhamento/web/`

## F13 — Capacidades para o piloto plataforma-projetos

73. **VTX-161** Programa alpha com 5 a 10 projetistas → `knowledge/processos/programa-alpha.md`
74. **VTX-162** Captura de dados para fine-tuning futuro (pedido → ação no IFC) → `knowledge/engenharia/ia/dataset-fine-tuning.md`

## F11 — Plataforma de acompanhamento (projeto interno)

75. **VTX-094** Plataforma: uso real por uma semana e decisão continuar ou pivotar → `vtx-acompanhamento/docs/relatorio-mvp.md`

## F13 — Capacidades para o piloto plataforma-projetos

76. **VTX-163** Avaliação de qualidade da IA (evals de modelagem IFC) → `knowledge/engenharia/ia/evals.md`
77. **VTX-164** Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model) → `projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`

## F11 — Plataforma de acompanhamento (projeto interno)

78. **VTX-097** Plataforma: incluir projetos de cliente e outros repositórios → `vtx-acompanhamento/gerador/`

## F13 — Capacidades para o piloto plataforma-projetos

79. **VTX-165** Métricas de produto SaaS (pagantes, churn, custo de IA por projeto) → `knowledge/operacao/metricas-produto-saas.md`

## F8 — Consolidação e validação

80. **VTX-050** Projeto piloto: definição, triagem do tipo e PRD → `projects/plataforma-projetos/`
81. **VTX-051** Projeto piloto: execução do fluxo completo → `projects/plataforma-projetos/`
82. **VTX-052** Projeto piloto: retrospectiva e ajustes na base → `projects/plataforma-projetos/`

## F10 — Arsenal de scripts e papéis administrativos

83. **VTX-076** Inventário de tarefas recorrentes de desenvolvimento para o arsenal de scripts → `scripts/arsenal/INVENTARIO.md`
84. **VTX-078** Script de checklist automatizado de revisão de código e qualidade → `scripts/arsenal/revisao.py`
85. **VTX-079** Script de verificações de segurança (dependências e segredos) → `scripts/arsenal/seguranca.py`
86. **VTX-080** Script de verificação de prontidão para deploy → `scripts/arsenal/prontidao_deploy.py`
87. **VTX-081** Skills: receitas curtas que usam o arsenal de scripts → `skills/`
88. **VTX-083** Papéis administrativos para software house (comercial, financeiro, jurídico e LGPD) → `knowledge/papeis/administrativos/`
