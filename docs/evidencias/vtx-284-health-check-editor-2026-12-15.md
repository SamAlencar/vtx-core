# VTX-284 — Health check de abertura do editor

Data: 2026-12-15  
Base: `main` em `86993f22a3e94ec093390fe731666e563dbee10d`.

## Incremento implementado

A extensão permanece no comando `python scripts/doctor.py` e na função
`diagnosticar` existente da VTX-270. O Doctor agora verifica:

- Hooks: `.githooks/pre-push`, instalador, `.github/hooks/guardrails.json`,
  estrutura mínima de `preToolUse` e existência do script referenciado.
- Regras: ao menos um `.mdc` não vazio em `.cursor/rules/`.
- Prompts: ao menos um `.prompt.md` não vazio em `.github/prompts/`.
- Agentes: ao menos um `.agent.md` em `.github/agents/` e um `.md` em
  `agents/`.
- MCP: JSON legível em `.vscode/mcp.json`, raiz objeto e `servers` objeto;
  `{"servers": {}}` é configuração válida sem servidor habilitado.

Cada ausência ou configuração inválida gera mensagem com caminho e ação
corretiva específica. O diagnóstico apenas lê arquivos: não executa hooks,
não inicia servidores MCP, não instala extensões e não altera configurações.

## Testes adicionados

`TestDoctorEditor` cobre configuração válida, ausência de cada categoria,
JSON MCP inválido/schema inválido e referência de hook sem script.

## Limites e verificação

- O escopo não valida disponibilidade externa de servidores MCP nem se o
  editor realmente carregou regras/agentes; isso exigiria abrir o editor e
  evidência operacional.
- Revisão independente: corrigido o import `json` ausente nos testes (causa
  do CI vermelho), exigida permissão de execução de hook/instalador com
  correção `chmod +x` exata, validados todos os eventos de
  `guardrails.json` e cada servidor MCP (`command` ou `url`); 13 testes de
  `tests/test_doctor.py` OK localmente e CI verde na HEAD final exata é o
  gate do veredito.
- Não houve custo, instalação, credenciais, alteração global, publicação,
  deploy, dado pessoal ou decisão A2.
- Produtor não mescla; auto-merge permanece proibido.
