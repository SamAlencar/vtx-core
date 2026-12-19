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

## Revisão corretora independente (PR #831)

Revisor conferiu a decisão A2-2026-015 registrada em
`backlog/decisoes.yaml` e a evidência de fechamento: `.vscode/mcp.json`
só com `servers` vazio na main, validador e suíte VTX-282 como
declarado. CI vermelho da HEAD despachada corrigido no mesmo PR: o
registro de frequência do produtor trazia `sucesso_fluxo` booleano,
fora do esquema (1 registro inválido nos testes de frequência);
corrigido para o objeto do esquema, sem apagar o registro.
Sincronização em união sem reversão com a main pós-#828 (diário,
mestre, INDEX e frequência de ids únicos, evidência da VTX-252
preservada). VTX-091/VTX-118 seguem parciais nomeadas aguardando
autorização futura de Samuel para dado real atrás do Access, sem
cobrança repetida; nenhum desenho de tela aprovado por esta decisão.

Declaração de reuso do revisor: reaproveitados
`scripts/validar_mcp.py`, `tests/test_vtx282_mcp_vazio.py`, esta
evidência e `registro/frequencia-acesso/esquema.json` (úteis);
consultados `backlog/decisoes.yaml`, `backlog/projeto.yaml`, diário de
2026-12-19 e `knowledge/INDEX.md`. Lacuna: registro de frequência do
produtor fora do esquema, corrigido acima. Sem A2 nova, custo,
publicação, segredo, dado real ou mudança administrativa.

## Continuação da revisão (watchdog 07:50)

Revisor corretor independente escalado após o revisor do ChatGPT
encerrar sem veredito no PR. Reconciliação pela API: HEAD
`4cd6400681ce8443563214322a90fe65da906a71`, CI 22/22 verde, sem
comentários nem etiqueta, atrás da main `559d6c7351e68ed3f5ea82587d5873002d1b3ccc`
(merge do PR #829) e ressincronizado com a main
`a1b3ef32881d837accfe95f954b1883c78bd02de` (merge do PR #819, parcial
VTX-160 preservada) após CI 22/22 verde na HEAD anterior. Sincronização em união sem reversão: decisão
A2-2026-014 da VTX-251 e sua evidência preservadas, frase de
numeração da A2-2026-015 corrigida (013 segue reservada ao PR #830),
diário/mestre/INDEX/frequência em união e ROADMAP regenerado pelo
gerador. Fechamento integral reconferido: `.vscode/mcp.json` só com
`servers` vazio, validador e suíte VTX-282 verdes na árvore
sincronizada; VTX-091/VTX-118 seguem parciais nomeadas aguardando
autorização futura de Samuel, sem cobrança repetida.

Declaração de reuso desta continuação: reaproveitados
`scripts/validar_mcp.py`, `tests/test_vtx282_mcp_vazio.py`,
`scripts/gerar_roadmap.py`, `scripts/validar_backlog.py` e esta
evidência (úteis); consultados `backlog/decisoes.yaml`,
`backlog/projeto.yaml`, diário de 2026-12-19 e `knowledge/INDEX.md`.
Lacuna: nenhuma nova. Sem A2 nova, custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa.
