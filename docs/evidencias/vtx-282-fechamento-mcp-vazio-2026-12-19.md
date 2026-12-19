# VTX-282 — fechamento: MCP vazio confirmado

Data: 2026-12-19. Decisão: A2-2026-015.

Samuel confirmou em 2026-12-19 06:53 (America/Sao_Paulo) manter o MCP
vazio e fechar a VTX-282, encerrando o aceite pela via prevista na nota
da tarefa: em vez de adotar um servidor somente-leitura concreto, o
estado vazio fica definitivo até decisão nova dele. Nenhuma frente está
bloqueada por falta de MCP; servidor futuro exige A2 novo, com pin
exato, somente-leitura demonstrado, riscos, remoção e credencial
tratada como segredo fora do chat.

Evidência conferida na main `ef0bcd42` antes da escrita:

- `.vscode/mcp.json` contém somente `{"servers":{}}`.
- `python3 scripts/validar_mcp.py` saiu com código 0: "MCP vazio
  íntegro: nenhum servidor adotado (A2-2026-002)".
- `python3 -m unittest tests.test_vtx282_mcp_vazio`: 11 testes, OK.
  O validador é fail-closed sobre as superfícies aprovadas e reprova
  configuração MCP fora da lista, mesmo vazia (evidências de
  2026-12-17 e 2026-12-18).

## Decisão 7 registrada no mesmo pacote

Samuel decidiu em 2026-12-19 06:52 (America/Sao_Paulo) manter a
plataforma de acompanhamento só com dado sintético por enquanto.
VTX-091 e VTX-118 seguem parciais nomeadas aguardando autorização
futura dele para alimentar dado real atrás do Access, sem cobrança
repetida; a decisão não aprova desenho de tela nenhum.

## Declaração de reuso

Reaproveitados: `scripts/validar_mcp.py` e
`tests/test_vtx282_mcp_vazio.py` (úteis, executados como evidência),
evidências anteriores da VTX-282 e o gerador
`scripts/gerar_roadmap.py`. Lacuna: nenhuma; nenhum servidor, custo,
credencial, dado pessoal ou mudança administrativa.
