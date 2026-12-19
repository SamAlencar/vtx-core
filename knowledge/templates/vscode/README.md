# VS Code e Copilot (padrão VTX)

> VTX-237 · Fase F9. Mapa de equivalência entre a superfície do Cursor, já adotada, e a do VS Code/Copilot, em adoção a pedido do Samuel (12/12/2026). Este documento é a decisão de fonte única; os arquivos de customização entram nas VTX-238 a VTX-244, nesta ordem.

## Decisão: fonte única, superfícies curtas

`AGENTS.md` e `knowledge/` mandam. `.cursor/rules/`, `.cursor/skills/` e `.github/` são superfícies de entrada de cada editor: ponteiros curtos e recortes por contexto, nunca duas cópias editáveis do mesmo texto.

- Regra de comportamento (governança A0–A3, SOP entre agentes, porta de merge) vive em `AGENTS.md` e `knowledge/processos/`. A superfície de cada editor cita e resume em poucas linhas; divergência entre resumo e fonte resolve-se pela fonte, e o resumo é corrigido no mesmo PR.
- Regra por contexto (assunto, stack, papel) tem uma versão por editor porque o mecanismo de disparo difere (`globs` no Cursor, `applyTo` no Copilot), mas o conteúdo técnico é o mesmo. Mudou uma, muda a outra no mesmo PR; a paridade automática é a VTX-243.
- Skill é especialidade sob demanda: o texto mora na skill, e cada editor recebe o invólucro no seu formato. Skill de terceiro só entra depois da auditoria registrada em `knowledge/seguranca/auditoria-de-skills.md`.
- No repositório do cliente vale a mesma decisão, com a versão sem caminhos do vtx-core (VTX-242), como já acontece com as regras do Cursor desde a VTX-236.

## Mapa Cursor → VS Code/Copilot

| Conceito | Cursor (atual) | VS Code/Copilot (alvo) | Tarefa |
|---|---|---|---|
| Regra sempre ativa | `AGENTS.md` + regras `alwaysApply` | `.github/copilot-instructions.md` | VTX-238 |
| Regra por arquivo | `.cursor/rules/assuntos/`, `.cursor/rules/stacks/`, `.cursor/rules/papeis/` com `globs` | `.github/instructions/<nome>.instructions.md` com `applyTo` igual ao glob | VTX-238 |
| Economia de contexto | `.cursor/rules/eficiencia-de-tokens.mdc`, `.cursor/rules/economia-de-contexto.mdc`, `.cursorignore` | instrução global curta + instrução por caminho; sem equivalente direto do `.cursorignore` | VTX-238 |
| Comando reutilizável | processo em `knowledge/processos/` invocado na conversa | `.github/prompts/<nome>.prompt.md`, invocável com `/` | VTX-239 |
| Skill sob demanda | `.cursor/skills/<nome>/SKILL.md` | `.github/skills/<nome>/SKILL.md` | VTX-240 |
| Agente por papel | `agents/<papel>.md` + regra de papel | `.github/agents/<papel>.agent.md` com ferramentas mínimas | VTX-240 |
| Guardrail determinístico | `.githooks/`, pre-commit, CI | `.github/hooks/*.json` só para o já adotado, sem aprovar merge/deploy/gasto | VTX-241 |
| Ferramenta externa | MCP configurado por agente, após auditoria | `.vscode/mcp.json` sem segredo versionado, menor privilégio | VTX-241 |
| Cliente | `templates/projeto/.cursor/rules/` via `GERIDOS` | `templates/projeto/.github/` + `templates/projeto/.vscode/mcp.json` via `GERIDOS` | VTX-242 |
| Paridade | testes de regras e bootstrap | teste de paridade Cursor x Copilot no CI | VTX-243 |

## O que não portar

- Texto longo de processo: continua em `knowledge/`; prompt e instrução apontam, não copiam.
- Seleção de modelo de um fornecedor, envelope próprio de resposta e formatador fora do padrão: já ficaram fora das regras por stack e continuam fora.
- Hook ou MCP que aprove merge, deploy, gasto ou comunicação externa: isso é A2 do Samuel ou veredito do revisor, nunca automação de editor.
- Servidor MCP novo ou credencial nova sem A2; segredo nunca versionado, nem em `.vscode/mcp.json`.
- Regra que só existe num editor sem motivo registrado aqui: ou ganha equivalente, ou o motivo entra nesta tabela.

## Ordem de execução

VTX-237 (este mapa) → VTX-238 (instruções) → VTX-239 (prompts) e VTX-240 (skills/agentes) → VTX-241 (hooks/MCP) → VTX-242 (cliente) → VTX-243 (paridade no CI) → VTX-244 (piloto e guia). Cada tarefa entra pela rotina normal: plano curto, branch, testes, diário, PR com etiqueta "precisa do Samuel" quando mexer em regra de agente, merge só pela porta oficial.

Referência de formato: [cheat sheet de customização do Copilot](https://docs.github.com/en/copilot/reference/customization-cheat-sheet) (consultada em 12/12/2026). Formato muda; antes de cada tarefa, conferir a referência vigente em vez de confiar neste mapa.

## Portado na VTX-240 e o que ficou de fora

Skills portadas como invólucro em `.github/skills/`, com fonte única em `.cursor/skills/`: `brainstorming`, `diagramas`, `ifc-python`, `ifc-web`, `verification-before-completion` e `writing-plans` — as seis já adotadas, nenhuma nova. Agentes em `.github/agents/`: `orquestrador`, `revisor`, `produto`, `arquiteto`, `dev-backend`, `dev-frontend-mobile`, `qa` e `devops-sre`, com ferramentas mínimas por papel (revisor só lê e busca; QA lê, busca e executa teste; quem implementa não aprova o próprio PR).

Ficou de fora, com motivo: especialistas de `agents/especialistas.md` como agente próprio (são chamados sob demanda pelo papel dono da etapa; virar agente só quando o uso mostrar lacuna, como na VTX-207) e qualquer skill de terceiro não auditada (auditoria em `knowledge/seguranca/auditoria-de-skills.md` continua pré-requisito).

## Hooks e MCP na VTX-241

- `.github/hooks/guardrails.json` — dono: Orquestrador. `preToolUse` nega ferramenta que toque segredo/credencial ou force push/`main`, espelhando `.cursor/cli.json`; `sessionEnd` roda `scripts/validar_backlog.py` sem bloquear. Permissão: só negar o já proibido, nunca aprovar merge, deploy ou gasto. Como desligar: remover o arquivo (ou a entrada do evento) num PR revisado; desligar localmente não muda o padrão do repositório.
- `.vscode/mcp.json` — dono: Orquestrador. Nasce com `servers: {}` porque nenhum servidor MCP está adotado; servidor novo ou credencial nova é A2 do Samuel, entra sem segredo no arquivo (variável de ambiente ou input do VS Code), menor privilégio e somente-leitura por padrão. Como desligar: remover o servidor do arquivo num PR revisado.

Hook de guardrail: payload inválido resulta em deny (fail closed). O hook exige um envelope inequívoco com `toolArgs` ou `tool_input` como objeto (ou JSON serializado em objeto); payload ausente, ambíguo, ilegível ou com argumentos de outro tipo bloqueia a chamada. Payload válido sem padrão proibido continua em allow; os padrões conhecidos de segredo e comando destrutivo continuam em deny.

## Cliente na VTX-242

O repositório do cliente recebe a mesma superfície em versão própria, sem caminhos do vtx-core: `templates/projeto/.github/` (instrução global, nove instruções, quatro prompts, oito agentes, seis skills e hooks) e `templates/projeto/.vscode/mcp.json` vazio. A fonte das skills continua em `.cursor/skills/`, sincronizada junto. `GERIDOS` em `scripts/sincronizar_regras.py` mapeia origem e destino; bootstrap e ressincronização levam tudo aos quatro tipos, e `--verificar` confirma.

Arquivos geridos no cliente incluem `.github/copilot-instructions.md` e `.vscode/mcp.json`: mudança local nesses arquivos é perdida na ressincronização; ajuste do cliente entra como tarefa no vtx-core ou sai da lista de geridos por decisão registrada.

## Guia curto de operação (VTX-244)

- **Invocar prompt:** no chat do VS Code, digite `/` e escolha `executar-tarefa`, `revisar-pr`, `registrar-diario` ou `auditar-repositorio`; informe o id da tarefa ou o número do PR. O prompt declara entradas e para em A2.
- **Conferir instrução por caminho:** abra um arquivo que case com o `applyTo` (ex.: um `.py` para `stack-python`) e verifique nas referências/contexto do chat se a instrução entrou; se não entrou, confira o glob em `.github/instructions/` contra o caminho do arquivo antes de culpar o modelo.
- **Skill:** dispara pela descrição quando a tarefa casa; para forçar, cite o nome da skill e peça para ler `.cursor/skills/<nome>/SKILL.md` (fonte única).
- **Agente por papel:** selecione o agente (`orquestrador`, `revisor`, `qa` etc.) antes de começar; ferramenta fora do papel não está disponível por desenho, não é erro.
- **Desligar hook/MCP:** hook sai removendo `.github/hooks/guardrails.json` num PR revisado; MCP sai removendo o servidor de `.vscode/mcp.json`. Desligar só localmente não muda o padrão do repositório e deve ser registrado no diário se durar mais de uma sessão.
- **Deriva entre editores:** mudou regra num editor, mude no outro no mesmo PR; `tests/test_vscode_customizacoes.py` falha nomeando o arquivo quando a paridade quebra.

## Registro do piloto (VTX-244)

Piloto executado em 12/12/2026 pela Devi seguindo o fluxo do prompt `executar-tarefa` e a skill `verification-before-completion` (evidência antes da afirmação: CI verde e veredito do revisor na HEAD exata de cada PR antes de cada merge), nas tarefas VTX-237 a VTX-243 desta adaptação. O que carregou: instrução global e instruções por caminho como superfície, prompts como contrato de fluxo, invólucros de skill apontando para a fonte, agentes com ferramentas mínimas e hook anti-segredo testado. O que não carregou de primeira: o nome do arquivo global saiu errado (`muse-instructions.md`) e só a revisão pegou; ajuste feito e travado por teste na VTX-238/VTX-243. Lacuna aberta: o piloto rodou pelo conector do GitHub, não dentro do VS Code do Samuel; a primeira sessão real no editor dele deve confirmar disparo de prompt/skill e entrada de instrução por caminho, e qualquer diferença vira tarefa nova no backlog.

## Matriz de paridade funcional por papel (VTX-299)

Paridade funcional, sem igualdade textual: a fonte canônica é `agents/<papel>.md` (missão, responsabilidades, entradas, saídas, ferramentas/permissões, limites e Definition of Done); cada adaptador é superfície curta que aponta para a fonte e repete só o requisito essencial do papel. `tests/test_paridade_agentes.py` guarda a matriz no CI e falha nomeando adaptador, papel e requisito omitido. A paridade de customizações e arquivos continua na VTX-243 (`tests/test_vscode_customizacoes.py`).

| Papel | Fonte canônica | Cursor | Copilot | Requisito essencial repetido no adaptador |
|---|---|---|---|---|
| `orquestrador` | `agents/orquestrador.md` | regra `papeis/planejamento` | `.github/agents/orquestrador.agent.md` + instrução `papel-planejamento` | fatiamento, backlog e handoff; não implementa feature, sem merge de código e sem deploy |
| `produto` | `agents/produto.md` | regra `papeis/planejamento` | `.github/agents/produto.agent.md` + instrução `papel-planejamento` | PRD e histórias com aceite testável; não inventa requisito |
| `arquiteto` | `agents/arquiteto.md` | regra `papeis/planejamento` | `.github/agents/arquiteto.agent.md` + instrução `papel-planejamento` | arquitetura e ADRs; decisão relevante e reversível é A1, irreversível ou cara é A2 |
| `dev-backend` | `agents/dev-backend.md` | regra `papeis/execucao` | `.github/agents/dev-backend.agent.md` + instrução `papel-execucao` | API, dados e testes com CI verde; não aprova o próprio PR |
| `dev-frontend-mobile` | `agents/dev-frontend-mobile.md` | regra `papeis/execucao` | `.github/agents/dev-frontend-mobile.agent.md` + instrução `papel-execucao` | interface web/mobile e testes com CI verde; não aprova o próprio PR |
| `qa` | `agents/qa.md` | regra `papeis/execucao` | `.github/agents/qa.agent.md` + instrução `papel-execucao` | plano de testes, roda a suíte e aprova ou reprova o PR; não implementa feature e não faz deploy |
| `revisor` | `agents/revisor.md` | regra `papeis/execucao` | `.github/agents/revisor.agent.md` + instrução `papel-execucao` | revisa PR pela porta oficial e entrega veredito na HEAD exata; não escreve código na entrega revisada e não aprova o próprio trabalho |
| `devops-sre` | `agents/devops-sre.md` | regra `papeis/execucao` | `.github/agents/devops-sre.agent.md` + instrução `papel-execucao` | workflows, runbook e rollback testado; deploy em produção e credencial pedem A2, segredo nunca no código |
| `especialistas` | `agents/especialistas.md` | regra `papeis/execucao` (especialista chamado) | sem agente próprio | chamados sob demanda pelo papel dono da etapa; definição completa quando o especialista for ativado pela primeira vez |

Limites A0–A3: os quatro níveis vivem em `knowledge/processos/governanca-e-aprovacoes.md` (A0 decide, A1 decide e registra, A2 pede aprovação, A3 proibido) e todo adaptador aponta para lá. A2 e A3 são repetidos explicitamente em cada agente Copilot; nas regras de papel, A2 é explícito e A1 aparece onde o papel decide e registra (arquiteto/planejamento). A0 e o A1 dos demais papéis valem pelo ponteiro à governança, sem repetição em cada superfície — divergência entre resumo e fonte resolve-se pela fonte.

Diferenças específicas de runtime, por desenho:

- **Ferramentas:** o Copilot declara ferramentas mínimas por papel no frontmatter (`revisor` só `read`/`search`; `qa` sem `edit`; planejamento sem `execute`); o Cursor não tem restrição de ferramentas por papel na regra — vale o limite escrito no papel e na governança, sem restrição de ferramentas equivalente.
- **Disparo:** Cursor dispara regra por `globs`, Copilot por `applyTo` igual ao glob (VTX-243) e agente por seleção explícita; o conteúdo técnico da regra de papel é o mesmo nos dois.
- **Especialistas:** sem agente Copilot próprio (sob demanda, acima); no Cursor entram pela regra de execução como especialista chamado.
- **Cliente:** `templates/projeto/` recebe a mesma superfície sem caminhos do vtx-core (VTX-242); a matriz acima é a do vtx-core e a versão do cliente não aponta para `agents/` daqui.
- **Carregamento real no editor:** esta matriz prova paridade do conteúdo versionado; o disparo real no Cursor e no VS Code do Samuel é o piloto VTX-279, ainda aberto — diferença encontrada lá vira tarefa nova, não ajuste silencioso aqui.

## MCP vazio na VTX-282

O aceite original da VTX-282 pedia um servidor MCP mínimo somente-leitura adotado pelo catálogo, com pin, riscos e remoção registrados, e credencial nova como A2. A decisão registrada de Samuel em 2026-12-14 (A2-2026-002, em `backlog/decisoes.yaml`) foi "MCP permanece vazio": nenhum servidor está adotado, e adotar um é decisão nova dele, não trabalho executável de agente. Este registro fecha o que é executável sem A2 e deixa o portão de adoção pronto.

Estado aprovado, travado por `scripts/validar_mcp.py` (fail-closed, coberto por `tests/test_vtx282_mcp_vazio.py`):

- `.vscode/mcp.json` e `templates/projeto/.vscode/mcp.json` contêm exatamente `{"servers": {}}` — sem servidor, sem `inputs`, sem segredo versionado.
- `.cursor/environment.json` e `templates/web-next/.cursor/environment.json` mantêm `disableAllMcpServers: true`, para o agente de nuvem não ligar servidor nenhum por fora do arquivo versionado.
- Qualquer divergência (servidor adicionado, chave extra, arquivo ausente ou ilegível, ambiente liberado) reprova o validador nomeando a superfície e o portão A2.
- A árvore inteira é varrida (endurecimento de 2026-12-18): arquivo de configuração MCP fora das superfícies aprovadas — `.cursor/mcp.json`, `.mcp.json` na raiz, variante de caixa ou de cliente, mesmo vazio — reprova como superfície não registrada, e todo `.cursor/environment.json` novo precisa manter `disableAllMcpServers: true`. A leitura é estrita: chave JSON duplicada, constante não JSON (`NaN`/`Infinity`), arquivo acima de 64 KiB ou link simbólico na superfície reprovam sem ecoar conteúdo. Exemplo de configuração MCP em documentação usa outro nome de arquivo, para não virar superfície. A revisão independente do PR #814 fechou também os nomes de configuração de outros clientes (`mcp_config.json`, `mcp-config.json`, `mcp_settings.json`, `cline_mcp_settings.json`, `mcp-servers.json`, `.continue/mcpServers/`), servidor declarado dentro de arquivo de ajustes (`.vscode/settings.json`, `.gemini/settings.json`, `.zed/settings.json`, `opencode.json`, `.codex/config.toml`, `.continue/config.yaml` — arquivo de ajustes legítimo sem servidor passa), link de diretório escondendo superfície, diretório com nome de superfície e nome com ponto/espaço final. A reconciliação do watchdog das 00:35 de 2026-12-19 fechou as grafias restantes (chave TOML/YAML entre aspas ou com espaços, chave JSONC com escape unicode), a declaração inline em `crush.json`, `.amp/settings.json` e `.claude/settings.json` e o link de diretório de configuração de outro cliente (`.codex`, `.gemini`, `.zed`, `.continue`). A reconciliação do watchdog das 01:05 de 2026-12-19 fechou comentário JSONC entre a chave e o objeto da declaração, declaração em `.continue/config.json` e `.crush.json`, comentário YAML entre a chave e a lista e link genérico escondendo ajuste ou subpasta com superfície (conferência do link com teto de profundidade/entradas, fail-closed).

Portão de adoção, quando Samuel decidir adotar um servidor somente-leitura (tudo no mesmo PR, com etiqueta "precisa do Samuel"):

1. Decisão A2 registrada em `backlog/decisoes.yaml` nomeando o servidor e a finalidade; credencial nova é A2 separado e nunca entra versionada (variável de ambiente ou input do editor, menor privilégio).
2. Auditoria prévia conforme `knowledge/seguranca/auditoria-de-skills.md`, com pin exato de versão (nunca `latest`), origem e licença registrados aqui e no catálogo.
3. Escopo somente-leitura demonstrado por teste: nenhuma ferramenta do servidor escreve, aprova merge/deploy/gasto ou comunica para fora; servidor que só oferece escrita não entra.
4. Riscos registrados nesta seção: superfície de rede e egress, dado que o servidor enxerga, comportamento em falha e quem é o dono da manutenção.
5. Atualizar `scripts/validar_mcp.py` e os testes para o novo estado aprovado, sem afrouxar o fail-closed das demais superfícies.

Como remover um servidor adotado no futuro: apagar a entrada de `.vscode/mcp.json` (e do template, se tiver entrado), voltar `disableAllMcpServers` a `true` se for o último, revogar a credencial no provedor se houver, e registrar a remoção nesta seção e no diário, tudo num PR revisado. Desligar só localmente não muda o padrão do repositório.
