# VTX-186 — A/B do mapa Trail-code e decisão sobre o MCP (2026-12-16)

Base: main `1247db4f` (50 pendentes); corpus medido `scripts/**/*.py`
da main `9fa1aacb`, inalterado entre as duas. Dependência VTX-135
concluída. Entregável: `knowledge/ferramentas/piloto-trail-code.md`
(§3.1 e decisão) + `knowledge/ferramentas/recursos.yaml`
(`id: trail-code`).

## Aceite, item a item

| Item do aceite | Evidência |
|---|---|
| Números medidos de chamadas/tokens com e sem o mapa, sem inventar A/B | Protocolo determinístico em `projects/sandbox-trail-code/scripts/medir_ab.py`, executado com o graft real do pin `0.23.1` sobre 44 arquivos Python; saída bruta em `projects/sandbox-trail-code/exemplos/ab-medida-2026-12-16.json`. Totais: sem mapa 16 chamadas / 19.925 tokens; com mapa 16 chamadas / 3.563 tokens (−82,1% de tokens, chamadas iguais, mais 1 chamada única de `build`). |
| Decisão (manter restrições, ampliar ou descartar) registrada no relato | **Manter as restrições**, registrado na §4 de `piloto-trail-code.md` e no `recursos.yaml`: o ganho medido é de tokens de contexto via CLI local; não mede nem justifica ampliar para o MCP. |
| Decisão sobre o MCP sem executar A2 | MCP do Trail-code não entra no Cursor/vtx-core. Decisão registrada de Samuel: MCP vazio por enquanto (A2-2026-002, 2026-12-14); `.vscode/mcp.json` conferido `{"servers":{}}`. Escolha de servidor MCP segue na VTX-282, aguardando Samuel. Nenhum servidor ou credencial criado. |

## Como a medição rodou

- Instalação pelo procedimento do piloto VTX-135: `npm ci
  --ignore-scripts` da árvore travada do sandbox, `DO_NOT_TRACK=1`
  antes do npm, `HOME` e cache isolados, `graft telemetry disable`
  com status conferido (`telemetry: off`). Sem `-g`, sem tocar na
  raiz do vtx-core, sem `init`, sem `build --deep`, sem workspace,
  sem upgrade para fora do pin e sem `.trail/` ao final.
- Corpus: cópia dos 44 arquivos `scripts/**/*.py` da main
  `9fa1aacb` obtida pela API, em diretório temporário com git
  próprio, como no script do piloto. `graft build`: 1,48 s, 321 nós,
  872 arestas, 44/44 arquivos parseados.
- Protocolo (8 perguntas de localização, mesmo ponto de chegada):
  sem mapa = 1 busca textual pelo símbolo + leitura integral do
  arquivo esperado entre os candidatos com linha de definição na
  busca; com mapa = 1 `graft ask` em linguagem natural + 1
  `graft skeleton` do esperado entre os citados, com fallback
  completo sem mapa se o `ask` errasse (0 fallbacks; 8/8 citados).
  Seleção do alvo pelo gabarito nos dois braços. Tokens aproximados
  = caracteres / 4 do stdout devolvido ao contexto.
- Agregado do corpus: `skeleton` dos 44 arquivos = 9.674 tokens
  contra 81.692 dos arquivos completos (11,8%; mediana por arquivo
  13,6%), 44 chamadas em cada braço.
- Reproduzir: instalar o sandbox como no piloto e rodar
  `python3 projects/sandbox-trail-code/scripts/medir_ab.py --graft
  projects/sandbox-trail-code/node_modules/.bin/graft --corpus
  <cópia com scripts/*.py>`. Os totais de chamadas/tokens são
  determinísticos para o mesmo corpus e pin; o tempo de `build`
  varia. Teste do protocolo com graft falso em
  `tests/test_medir_ab_trail_code.py` (não exige o binário no CI).

## Limites

- Não é um agente de LLM real: é o custo de contexto de um
  protocolo fixo. Qualidade de resposta, raciocínio e edição não
  foram medidos.
- As 8 perguntas foram escolhidas por quem mediu, sobre símbolos de
  `scripts/`; corpus só Python (Markdown, YAML e shell fora do
  grafo, como no piloto).
- `skeleton` entrega assinaturas e intervalos, não o corpo: para
  editar, o agente ainda lê o trecho ou o arquivo. O ganho de
  chamadas do autor (−46%) não se reproduziu neste protocolo
  (16 × 16); o de tokens (−42%) foi maior aqui (−82,1%), em
  protocolo diferente — os dois números não são comparáveis ao do
  autor sem o método dele.
- Nada aqui autoriza `init`, `--deep`, workspace, instalação fora
  do sandbox ou MCP; as proibições do piloto seguem valendo.

Sem custo, publicação, deploy, segredo, dado pessoal ou A2
executado. ROADMAP somente pelo gerador oficial
`scripts/gerar_roadmap.py`. Produtor não mescla.
