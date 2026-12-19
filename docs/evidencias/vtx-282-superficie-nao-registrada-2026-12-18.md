# VTX-282 — superfície MCP não registrada e leitura estrita (parcial nomeada)

Data: 18/12/2026, rodada watchdog das 23:50.

## Aceite e estado conferidos

Mestre na main `bd5bb816`: VTX-282 `aguardando`, entregável
`.vscode/mcp.json`. A decisão A2-2026-002 de Samuel (2026-12-14)
mantém o MCP vazio; adotar servidor somente-leitura concreto segue
decisão nova dele, não trabalho executável sem A2. Nenhuma das 38
pendentes do ROADMAP fecha integral agora sem decisão ou evidência de
Samuel, coleta da VTX-076, validação comercial ou concepção aprovada,
então esta rodada executa o passo nomeado executável da VTX-282:
fechar, no mesmo validador fail-closed, os escapes que a sondagem só
com sintético reproduziu. Fila conferida antes de produzir: 2 PRs
abertos (#813 VTX-161 e #812 VTX-285, áreas disjuntas e não tocadas),
abaixo do teto de 4.

## Defeitos reproduzidos só com sintético

O validador anterior lia apenas as quatro superfícies conhecidas e
usava a leitura JSON comum. Em árvore temporária sintética, tudo isto
passava verde:

- `.cursor/mcp.json` novo (superfície do Cursor) com servidor
  declarado, e `.mcp.json` novo na raiz com servidor declarado —
  adoção de servidor sem passar pelo portão A2, porque a superfície
  nem era lida.
- `.cursor/environment.json` novo, de template futuro, sem
  `disableAllMcpServers` — ambiente de nuvem liberado sem registro.
- Chave JSON duplicada escondendo o valor perigoso atrás do último:
  servidor declarado antes de `servers` vazio no `mcp.json`, e
  liberação antes do `disableAllMcpServers: true` no ambiente.
- Constante não JSON (`NaN`/`Infinity`) aceita na superfície.
- Link simbólico na superfície apontando para fora da raiz, lendo
  conteúdo não versionado como se fosse o arquivo aprovado.

## Correção no mesmo contrato

- `scripts/validar_mcp.py` (modo executável preservado) varre a árvore
  inteira, fora de `.git`, `node_modules`, `__pycache__` e ambientes
  virtuais: qualquer arquivo de configuração MCP (`mcp.json`,
  `.mcp.json`, `claude_desktop_config.json`, inclusive variante de
  caixa) fora das duas superfícies aprovadas reprova como superfície
  não registrada, mesmo vazio; diretório `.cursor`/`.vscode` como link
  simbólico também reprova. Todo `.cursor/environment.json` novo
  precisa manter `disableAllMcpServers: true`, então template novo
  desligado continua legítimo.
- Leitura estrita das superfícies: chave duplicada e constante não
  JSON reprovam sem ecoar conteúdo, teto de 64 KiB, arquivo regular
  obrigatório e link simbólico em qualquer trecho do caminho da
  superfície reprova, mesmo apontando para dentro da raiz.
- `tests/test_vtx282_mcp_vazio.py`: 2 regressões novas cobrindo as
  cinco superfícies novas, o ambiente novo sem desligamento, os cinco
  casos de JSON não estrito/teto e os dois links, com controles
  legítimos que não podem sobrebloquear (ambiente novo desligado,
  `environment.json` fora de `.cursor`, arquivo `.bak`). Suíte do
  arquivo 8/8 local em árvore simulada.
- `knowledge/templates/vscode/README.md`, seção "MCP vazio na
  VTX-282": varredura, leitura estrita e a regra de exemplo de
  documentação usar outro nome de arquivo registradas no mapa.

## Reconciliação

Status `aguardando` preservado no mestre (só a nota da VTX-282
estendida) e uma entrada `aguardando` no diário de 2026-12-18;
evidência indexada em `knowledge/INDEX.md`; frequência do produtor em
união de ids únicos; ROADMAP fora do diff, porque status, título e
entregável não mudaram (paridade conferida pelo gate de qualidade do
CI). Ruff indisponível no ambiente local do produtor, declarado; o
lint do CI confere. A suíte completa roda no CI do PR; localmente
rodaram a suíte do arquivo, a compilação do validador e o validador
sobre a árvore simulada.

## Declaração de reuso

Reaproveitados, sem duplicar: o validador e os testes da própria
VTX-282 (mesmo contrato, sem mecanismo paralelo); o padrão de leitura
JSON estrita com teto de 64 KiB do endurecimento da VTX-062; o padrão
de arquivo extra fora do índice reprovar, da VTX-081/VTX-083; o mapa
do VS Code da VTX-241/VTX-282 como registro do portão; e o
instrumento de frequência da VTX-076 para o registro do produtor.
Lacuna procurada e não encontrada: inventário versionado de nomes de
arquivo de configuração MCP por editor — a lista de nomes ficou no
próprio validador, nomeada na evidência para o revisor sondar
variantes do mesmo mecanismo. Nenhum servidor, catálogo ou credencial
foi criado; o catálogo da VTX-300 não foi tocado.

## Revisão independente (PR #814)

Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD do produtor passando verdes: nomes de
configuração MCP de outros clientes (`mcp_config.json` do Windsurf,
`mcp-config.json` do Copilot CLI, `mcp_settings.json` do Roo/Kilo,
`cline_mcp_settings.json` do Cline, `mcp-servers.json` e arquivo em
`.continue/mcpServers/`), servidor declarado dentro de arquivo de
ajustes (`.vscode/settings.json` com `mcp.servers`/`mcp.servers`,
inclusive chave duplicada escondendo atrás do último valor,
`.gemini/settings.json` com `mcpServers`, `.zed/settings.json` com
`context_servers`, `opencode.json`/`opencode.jsonc` com `mcp`,
`.codex/config.toml` com `[mcp_servers.x]` e `.continue/config.yaml`
com `mcpServers`), link de diretório genérico apontando para fora da
raiz com `.cursor/mcp.json` no alvo (a varredura não desce em link),
diretório com nome de superfície (`.cursor/mcp.json/`) e nome com
ponto/espaço final (`mcp.json.`, que o Windows apaga no checkout).

Correção do revisor no mesmo validador, sem ampliar escopo: lista de
nomes completada; declaração inline conferida por conteúdo nos arquivos
de ajustes conhecidos (leitura estrita quando é JSON puro, reserva por
padrão quando é JSONC ou chave duplicada, teto de 1 MiB e link
recusado), sem reprovar ajuste legítimo sem servidor, com comentário,
servidores vazios ou `mcpServers: []`; link de diretório só reprova se
o alvo guarda superfície MCP ou não dá para conferir (link para
documentação sem superfície passa); nome normalizado sem caixa nem
ponto/espaço final. Regressão nova
`test_revisao_814_nomes_restantes_e_declaracao_inline` com 17 recusados,
10 controles legítimos, diretório-superfície e os dois links; suíte do
arquivo 9/9 local em árvore simulada, `py_compile`/YAML/JSONL
conferidos, ruff indisponível local declarado (lint no CI), modo
100755 do validador conferido na árvore da branch. Fora do fechamento,
nomeado: superfície dentro de `node_modules`/ambiente virtual (diretório
de dependência, não superfície versionada; varrer geraria falso
positivo de pacote), arquivo `.bak` e exemplo com outro nome
(`docs/exemplo-mcp.json`), controles legítimos do produtor preservados.

Declaração de reuso do revisor: reaproveitados o validador, os testes e
o mapa da própria VTX-282 e o instrumento de frequência da VTX-076;
nenhum mecanismo paralelo criado. Lacuna: inventário versionado de
superfícies MCP por cliente continua sem existir fora do validador —
a lista de nomes e de arquivos de ajustes ficou nele, nomeada aqui.

Reconciliação do watchdog das 00:35 de 2026-12-19 (revisor anterior
encerrou por timeout após empurrar a HEAD sincronizada, sem
veredito/merge; CI integral verde nela): sondagem limitada de variantes
do mesmo mecanismo, só com sintético, reproduziu escapes restantes —
chave TOML entre aspas ou com espaços (`[ "mcp_servers" . x ]`,
`'mcp_servers'.x.command`), chave YAML entre aspas no Continue, chave
JSONC com escape unicode (`mcp\u0053ervers`, `mcp\u002eservers`),
declaração inline em `crush.json`, `.amp/settings.json` e
`.claude/settings.json`/`settings.local.json`, e link de diretório de
configuração de outro cliente (`.codex`, `.gemini`, `.zed`, `.continue`,
`.continue/mcpServers`) escondendo a superfície fora do versionado.
Fechado no mesmo validador, sem sobrebloquear comentário TOML de
exemplo, `mcpServers: []` entre aspas nem ajuste legítimo dos clientes
novos; regressão nova `test_revisao_814_0035_grafias_e_links_restantes`
(10 recusados, 6 controles, 4 links), suíte do arquivo 10/10 local em
árvore simulada, `py_compile` ok, ruff indisponível local declarado
(lint no CI), modo 100755 do validador conferido na árvore da branch.
Declaração de reuso desta reconciliação: reaproveitados o validador, os
testes, o mapa e a evidência da própria VTX-282 e o instrumento de
frequência da VTX-076; nenhum mecanismo paralelo. Lacuna inalterada:
inventário versionado de superfícies MCP por cliente fora do validador
não existe — a lista segue nele, nomeada aqui.

Reconciliação do watchdog das 01:05 de 2026-12-19 (revisores anteriores
expiraram por timeout após empurrar correções até a HEAD sincronizada
sobre a main pós-#815, sem veredito/merge; etiqueta e 0 comentários
reconfirmados): sondagem limitada de variantes do mesmo mecanismo, só
com sintético, reproduziu escapes restantes — comentário JSONC entre a
chave e o objeto da declaração (`"mcpServers": /* nota */ {"x": ...}`,
inclusive dentro do objeto `mcp` do VS Code), declaração no
`.continue/config.json` (objeto ou lista) e no `.crush.json`,
comentário YAML entre a chave `mcpServers:` e a lista do Continue, e
link de diretório genérico escondendo arquivo de ajustes
(`opencode.json`, `.crush.json`, `.continue/config.json`) ou subpasta
com superfície (`sub/.cursor/mcp.json`), porque a conferência do link
só olhava o primeiro nível. Fechado no mesmo validador, sem
sobrebloquear declaração vazia com comentário, `mcpServers: []`,
ajuste legítimo dos clientes novos, chave YAML seguida de outra chave
nem link para documentação sem superfície; a conferência do link
desce em subpastas com teto de profundidade/entradas e corte de ciclo,
e alvo grande demais para conferir reprova (fail-closed nomeado).
Regressão nova `test_revisao_814_0105_comentarios_e_ajustes_restantes`
(8 recusados, 5 controles, 4 links e 1 link legítimo), suíte do
arquivo 11/11 local em árvore simulada, `py_compile` ok, ruff
indisponível local declarado (lint no CI), modo 100755 do validador a
conferir na árvore da branch. Declaração de reuso desta reconciliação:
reaproveitados o validador, os testes, o mapa e a evidência da própria
VTX-282 e o instrumento de frequência da VTX-076; nenhum mecanismo
paralelo. Lacuna inalterada: inventário versionado de superfícies MCP
por cliente fora do validador não existe — a lista segue nele, nomeada
aqui.

## Pendência nomeada

Dono: Samuel. Decidir adotar um servidor MCP somente-leitura concreto
(A2, com pin exato, riscos, remoção e credencial se houver, seguindo o
portão registrado no mapa do VS Code) ou encerrar o aceite mantendo o
MCP vazio em definitivo. Sem essa decisão a VTX-282 não fecha. Sem
A2 executada, custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa; só sintético.
