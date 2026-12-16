# Mapa de classificação do repositório — operação e desenvolvimento

- **Snapshot auditado:** `main` em `0d5d987f5513c33dcaebf0d40209b03121bfa114` (14/12/2026).
- **Método:** árvore Git recursiva consultada pela API, sem checkout; contagem de blobs versionados.
- **Total:** **881 arquivos versionados**. Contagem de fotografia desta HEAD-base, anterior aos arquivos deste PR.
- **Objetivo:** evitar que agentes confundam contexto operacional com artefatos de desenvolvimento/manutenção do próprio `vtx-core`.

## 1. Contagem por diretório de primeiro nível

Cada blob foi contado uma vez. “Raiz” contém arquivos sem diretório; subdiretórios já estão incluídos no total do pai.

| Diretório | Arquivos | Finalidade |
|---|---:|---|
| raiz | 10 | Entradas humanas/agentes e configuração geral |
| `.cursor/` | 47 | Regras e skills específicas do Cursor |
| `.githooks/` | 1 | Hook Git local |
| `.github/` | 35 | Adaptadores Copilot, instruções, prompts, skills, hooks, ruleset e CI |
| `.vscode/` | 1 | Configuração MCP do VS Code |
| `agents/` | 10 | Papéis funcionais canônicos |
| `backlog/` | 37 | Backlog mestre, diários, decisões e schema do próprio núcleo |
| `core/` | 9 | Código Python compartilhado e recursos IFC |
| `docs/` | 139 | Instruções, planos, auditorias, decisões e evidências de engenharia |
| `knowledge/` | 116 | Processos, governança, engenharia, segurança e roteamento |
| `projects/` | 43 | Documentação/ponteiros de pilotos, sandboxes e projetos internos |
| `registro/` | 1 | Registro de aprovações do próprio repositório |
| `scripts/` | 34 | Bootstrap, contexto, roteamento, validação e manutenção do núcleo |
| `templates/` | 299 | Modelos para gerar outros repositórios e artefatos |
| `tests/` | 99 | Testes e fixtures do próprio repositório |
| **Total** | **881** | |

As quatro contagens de referência foram confirmadas: `templates/` 299, `docs/` 139, `knowledge/` 116 e `tests/` 99.

## 2. Mapa de finalidade, público e política de carga

“Carga” significa incluir conteúdo no contexto de um agente, não leitura normal por Python, GitHub Actions ou editor. “Nunca automática” significa abrir apenas quando a tarefa exigir, sem varrer o diretório inteiro.

| Caminho | Natureza | Público | Finalidade | Política de carga |
|---|---|---|---|---|
| `AGENTS.md` | Operação do núcleo | Todo agente | Entrada, limites, governança e ponteiros | **Sempre** no início da tarefa |
| `README.md`, `docs/instrucoes-de-uso.md` | Operação do núcleo | Humano/onboarding | Explicar o repositório e a sequência de partida | Sob demanda; README para orientação humana |
| `agents/` | Operação do núcleo | Agente designado/orquestrador | Papéis canônicos e limites | Sob demanda: papel designado e índice |
| `backlog/` | Operação do núcleo | Orquestrador/produtor/revisor | Tarefas, status, decisões e histórico | Sob demanda: mestre + diário relevante; nunca todos os diários |
| `knowledge/` | Operação do núcleo | Agentes por intenção | Processos, padrões, governança e conhecimento técnico | Sob demanda: INDEX/roteador para descobrir; abrir só documentos pertinentes |
| `core/` | Desenvolvimento do próprio núcleo | Dev/QA | Implementação Python compartilhada e recursos IFC | Nunca automática no prompt; abrir módulos necessários |
| `scripts/` | Desenvolvimento/operação técnica do próprio repo | Dev/QA/orquestrador | Comandos de partida, automação e validadores | Nunca automática; ler o script específico antes de executar |
| `tests/` | Desenvolvimento do próprio repo | QA/dev/CI | Regressão, contratos e fixtures do núcleo | Nunca automática; selecionar testes ligados ao diff |
| `templates/` | Desenvolvimento do próprio repo para repositórios derivados | Dev de template/bootstrap | Modelos de projeto, API, site e web-next | **Nunca automática**; abrir somente o template/perfil escolhido; não é runtime de cliente |
| `docs/` | Engenharia e memória do próprio repo | Humano, auditor, revisor | Planos, ADRs, auditorias, instruções e evidências | Nunca automática em bloco; abrir documento/trecho citado |
| `projects/` | Pilotos/experimentos internos | Equipe do projeto selecionado | Documentação/ponteiros de med-hub, plataforma-projetos, site, acompanhamento e sandboxes | Nunca automática; somente pasta explicitamente designada; sem dados/segredos reais de clientes |
| `registro/` | Governança do próprio repo | Samuel/revisor autorizado | Registro de aprovações | Nunca automática; consultar quando a tarefa exigir prova |
| `.cursor/rules/` | Configuração de desenvolvimento | Cursor | Regras por glob, assunto e papel | Condicional ao editor/glob; não carregar todas como contexto universal |
| `.cursor/skills/` | Ferramentas de desenvolvimento | Cursor/agente selecionado | Procedimentos especializados e recursos | Nunca automática; selecionar skill pertinente e aprovada |
| `.github/copilot-instructions.md` | Configuração de desenvolvimento | GitHub Copilot | Instruções gerais do adaptador | Automática somente no runtime Copilot que reconhece o arquivo |
| `.github/agents/` | Configuração de desenvolvimento | GitHub Copilot | Perfis/adaptadores de agentes | Sob demanda: agente explicitamente selecionado |
| `.github/instructions/` | Configuração de desenvolvimento | Copilot/VS Code | Instruções condicionais por caminho/stack | Condicional a `applyTo`/arquivo em edição |
| `.github/prompts/`, `.github/skills/` | Ferramentas de desenvolvimento | Copilot/agente | Prompts e skills reutilizáveis | Nunca automática; invocar somente o recurso necessário |
| `.github/workflows/` | Automação do próprio repo | GitHub Actions/mantenedor | CI e automações versionadas | Nunca carregar como contexto geral; GitHub executa conforme gatilhos |
| `.github/hooks/`, `.githooks/` | Guardrails do próprio repo | Hook GitHub/Git local | Controles acionados por evento | Nunca automática no contexto; executados somente no evento/runtime configurado |
| `.github/rulesets/` | Governança do próprio repo | Mantenedor/revisor | Política versionada de branch | Sob demanda para auditoria; não alterar sem autorização administrativa |
| `.vscode/` | Configuração de desenvolvimento | VS Code | Configuração do editor/MCP | Consumida pelo VS Code quando aplicável; não é instrução geral |
| `.env.example`, `pyproject.toml`, `uv.lock` e configs da raiz | Desenvolvimento do próprio repo | Dev/ambiente/CI | Dependências, ferramentas e exemplos sem segredos | Sob demanda para configurar/depurar; exemplo nunca é credencial |

## 3. Regras práticas de separação

1. **Contexto operacional mínimo:** `AGENTS.md`, papel designado, cartão de partida e pacote da tarefa. Não ler todos os diretórios para “se situar”.
2. **Conhecimento operacional:** `knowledge/INDEX.md` e roteamento são mecanismos de descoberta; conteúdo é carregado por intenção, não em bloco.
3. **Desenvolvimento do próprio repositório:** `tests/`, `scripts/`, `.github/`, `.cursor/`, `.vscode/`, `.githooks/` e configs da raiz mantêm o ambiente e os adaptadores. Não são, por si, procedimentos de operação de cliente.
4. **Artefatos de geração:** `templates/` são insumos de bootstrap; abrir somente após escolher o tipo de projeto. Template não significa projeto ativo neste repositório.
5. **Projetos internos:** `projects/` contém documentação/experimentos nomeados; não é local de operação de clientes nem armazenamento de dados/credenciais reais.
6. **Histórico e governança:** backlog, diários, decisões, registros e auditorias são consultados seletivamente; não injetar histórico inteiro no prompt.

## 4. Decisões sobre entrypoints, ignore e validação

- README, `AGENTS.md` e instruções de uso apontam para este mapa, sem torná-lo leitura obrigatória para toda tarefa.
- **`.cursorignore` preservado:** não há evidência para excluir `templates/`, `tests/`, `docs/` ou outros diretórios inteiros. Eles precisam continuar acessíveis quando selecionados; carga sob demanda não é ocultação/indexação.
- **`.gitignore` preservado:** os artefatos de desenvolvimento são versionados intencionalmente.
- **Nenhum validador novo:** números são snapshot, não taxonomia imutável; outro validador duplicaria a classificação e exigiria sincronização.
- Sem movimentação em massa, renomeação ou quebra intencional de links. Mudança aditiva.

## 5. Checklist e limites

- [x] Árvore recursiva consultada pela API na HEAD-base.
- [x] Total de 881 blobs e contagens de templates/docs/knowledge/tests confirmados.
- [x] Diretórios classificados por finalidade, público e política de carga.
- [x] Operação do núcleo separada do desenvolvimento do próprio repositório e dos templates derivados.
- [x] Entrypoints apontam para o mapa.
- [x] Ignore e validador preservados com justificativa.
- [ ] Revisão independente do mapa e do critério de carga.
- [ ] Atualização do snapshot quando a estrutura mudar.

**Status:** evidência estrutural parcial para VTX-302. O mapa não substitui o inventário de superfícies públicas, a classificação de todos os tipos de informação, nem revisão independente/decisões A2. Nenhuma visibilidade, permissão, publicação, deploy, configuração administrativa ou arquivo de cliente foi alterado.
