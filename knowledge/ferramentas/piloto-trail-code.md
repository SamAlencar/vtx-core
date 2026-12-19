# Piloto local do Trail-code (graft map)

> Ferramentas · Adotado com restrições · Revisado em 2026-12-16
> VTX-135 (piloto) e VTX-186 (A/B e decisão sobre o MCP). Pin [trailhq/Trail-Code@b1211ef](https://github.com/trailhq/Trail-Code/tree/b1211ef), licença MIT.
> Sandbox: [projects/sandbox-trail-code/](../../projects/sandbox-trail-code/).

## 1. O que foi testado

Mapa de código local do Trail-code (árvore tree-sitter, sem rede e sem modelo) como ferramenta do [mapa de codebase](../engenharia/mapa-de-codebase.md). Instalação só no sandbox, sem `-g` e sem tocar na raiz do vtx-core. No pin o pacote npm é `@nanonets/graft@0.23.1` e o binário é `graft`, não `trail`.

Comandos permitidos: `graft build` (sem `--deep`), `ask`, `skeleton` e `check`. Proibidos: `graft init` (lê transcrições e PRs e envia à Anthropic), `build --deep` (LLM pago), conectar Trail workspace e ligar o MCP no vtx-core.

## 2. Como rodou

Em 24/11/2026, o script [`projects/sandbox-trail-code/scripts/rodar-piloto.sh`](../../projects/sandbox-trail-code/scripts/rodar-piloto.sh):

- exportou `DO_NOT_TRACK=1` antes do `npm install` e isolou `HOME` e o cache npm em `.home/` e `.npm-cache/` (gitignorados);
- instalou a árvore do `package-lock.json` com `npm ci --ignore-scripts` (o postinstall não roda, qualquer que seja a versão do npm);
- rodou `graft telemetry disable` e conferiu o status;
- copiou o vtx-core para `tmp-repo/` (gitignorado) e rodou o mapa contra essa cópia, não contra o worktree de trabalho;
- não criou `.trail/` (init não rodou).

Repetir: `projects/sandbox-trail-code/scripts/rodar-piloto.sh`. Não rodar `graft upgrade`.

## 3. Resultados (medidos)

| Medida | Valor |
|---|---|
| Versão | 0.23.1 |
| `graft build` (sem `--deep`) | ~1 s (`exemplos/tempo-build.txt` e `exemplos/build-resumo.txt`) |
| Grafo | 21 arquivos Python, 130 nós, 249 arestas (wiring), no commit `3327caa`; ver `exemplos/build-resumo.txt` |
| `skeleton` de `scripts/backlog_lib.py` | 107 tokens aproximados vs 391 do arquivo (~27%) |
| `graft ask "como o backlog escolhe a próxima tarefa"` | busca lexical, sem LLM: acertou `proxima_tarefa.py`, `backlog_lib.py` / `carregar`, `validar_backlog.py` (amostra em `exemplos/ask-proxima-tarefa-amostra.txt`) |
| `graft check` | wiring OK; o CLI sugere `--deep` — não foi rodado |
| `graft stats` | no pin o comando é `stats` (não `status`) |
| `.trail/` | não apareceu |

O build desta corrida (commit `3327caa`, rebaseado sobre a `main` com os PRs #21 e #22) indexou 21 de 26 arquivos Python versionados; os 5 que faltam estão em `.cursor/skills/ifc-python/`, que o graft não indexa. Markdown, YAML e shell também ficaram de fora do grafo. A evidência versionada está em `exemplos/build-resumo.txt`, com o SHA da corrida. Os números mudam quando o repositório ganha ou perde `.py` — por isso o resumo registra o commit, e o teste não trava a contagem. Na época não houve A/B de chamadas ou tokens; ele foi medido depois, na VTX-186 (§3.1). O número do autor (−46% chamadas, −42% tokens) não foi reproduzido neste protocolo.

A saída da ferramenta no `skeleton` chegou a citar economia maior; o que entra no registro é a medição acima (caracteres / 4).

### 3.1 A/B com e sem o mapa (VTX-186, 2026-12-16)

Medição real e reproduzível com o script [`projects/sandbox-trail-code/scripts/medir_ab.py`](../../projects/sandbox-trail-code/scripts/medir_ab.py), sobre o corpus `scripts/**/*.py` da main `9fa1aacb` (44 arquivos Python; o corpus não mudou na main `1247db4f`, base deste relato). Instalação pelo procedimento do piloto (`npm ci --ignore-scripts` da árvore travada, `DO_NOT_TRACK=1`, `HOME` isolado, telemetria desligada e conferida), graft `0.23.1`, sem `init`, sem `--deep`, sem rede de modelo e sem `.trail/`. Saída bruta em [`projects/sandbox-trail-code/exemplos/ab-medida-2026-12-16.json`](../../projects/sandbox-trail-code/exemplos/ab-medida-2026-12-16.json); evidência completa em [`docs/evidencias/vtx-186-ab-trail-code-2026-12-16.md`](../../docs/evidencias/vtx-186-ab-trail-code-2026-12-16.md).

Protocolo fixo, mesmo ponto de chegada nos dois braços (localizar a definição do símbolo-alvo e obter contexto para usá-la), 8 perguntas:

- **Sem mapa:** 1 busca textual pelo símbolo (a saída conta como tokens) + leitura integral do arquivo esperado entre os candidatos cuja linha de definição aparece na busca.
- **Com mapa:** 1 `graft ask` com a pergunta em linguagem natural + 1 `graft skeleton` do arquivo esperado entre os citados; se o `ask` não citasse o esperado, o braço pagaria o fallback completo sem mapa (não aconteceu: 0 fallbacks, 8/8 citados).
- A seleção do alvo entre candidatos usa o gabarito nos dois braços, para não penalizar um braço pela ambiguidade do símbolo. Tokens aproximados = caracteres / 4 do que volta ao contexto (só stdout), como no piloto. O `graft build` inicial é 1 chamada amortizada à parte: 1,48 s, 321 nós, 872 arestas, 44/44 arquivos.

| Alvo | Chamadas sem mapa | Tokens sem mapa | Chamadas com mapa | Tokens com mapa |
|---|---:|---:|---:|---:|
| `carregar` em `scripts/backlog_lib.py` | 2 | 1.240 | 2 | 428 |
| `validar` em `scripts/validar_backlog.py` | 2 | 5.668 | 2 | 512 |
| `gerar_conteudo` em `scripts/gerar_roadmap.py` | 2 | 591 | 2 | 343 |
| `verificar` em `scripts/verificar_painel.py` | 2 | 4.056 | 2 | 579 |
| `executar` em `scripts/sandbox_codigo.py` | 2 | 2.408 | 2 | 457 |
| `prever` no antigo gerador de previsão (removido em 2026-12-19 por decisão de Samuel; linha é medição histórica; pergunta substituída em `medir_ab.py` por `montar_evento`, nova corrida não é comparável linha a linha) | 2 | 2.975 | 2 | 562 |
| `validar_documentos` em `scripts/validar_catalogo.py` | 2 | 2.554 | 2 | 352 |
| `_deps_ok` em `scripts/proxima_tarefa.py` | 2 | 433 | 2 | 330 |
| **Total (8 perguntas)** | **16** | **19.925** | **16** | **3.563** |

Resultado medido: **chamadas iguais** (16 × 16, mais a chamada única do `build`) e **tokens de contexto −82,1%** com o mapa (19.925 → 3.563). No agregado do corpus, o `skeleton` dos 44 arquivos soma 9.674 tokens contra 81.692 dos arquivos completos (**11,8%**; mediana por arquivo 13,6%), com o mesmo número de chamadas (44 × 44).

Limites, sem maquiagem: não é um agente de LLM real, é o custo de contexto de um protocolo determinístico; as 8 perguntas foram escolhidas por quem mediu; o corpus é só Python de `scripts/` (Markdown, YAML e shell seguem fora do grafo); `skeleton` entrega assinaturas e intervalos de linha, não o corpo — para editar, o agente ainda lê o trecho ou o arquivo; e o ganho de chamadas do autor (−46%) **não** se reproduziu aqui. O que a medição sustenta é economia de tokens de contexto na localização, não menos chamadas nem qualidade de resposta.

## 4. Decisão

**Adotado com restrições**, só como ferramenta local do mapa de codebase:

- Pode: `graft build` / `ask` / `skeleton` / `check` no sandbox, com `DO_NOT_TRACK=1`, `HOME` isolado e pin `0.23.1`.
- Não pode: `init`, `build --deep`, Trail workspace, `graft upgrade` para fora do pin, instalar na raiz do vtx-core ou com `-g`, versionar o grafo gerado (`tmp-repo/graft/` continua gitignorado). O Markdown do mapa de codebase continua sendo a fonte que se commita.
- O MCP do Trail-code **não** entra no vtx-core nesta etapa. Reavaliado na VTX-186 à luz do A/B: **manter as restrições** (não ampliar, não descartar). O ganho medido é de tokens de contexto via CLI local no sandbox; ele não mede nem justifica ligar o MCP no Cursor, que adicionaria superfície e configuração sem medição própria. A decisão registrada de Samuel é MCP vazio por enquanto (A2-2026-002, 2026-12-14; `.vscode/mcp.json` segue `{"servers":{}}`), e a escolha de um servidor MCP é a VTX-282, aguardando decisão dele — esta tarefa não executa A2 nem cria servidor ou credencial.
- O modelo decisão / preferência / guardrail em `.trail/` não foi exercitado (depende de `init`) e segue como insumo da VTX-132, se um dia for extraído sem `init`.

## 5. Checklist (agente)

- [ ] Instalar só em `projects/sandbox-trail-code/`, com `DO_NOT_TRACK=1` antes do npm.
- [ ] Usar o binário `graft` do pin `0.23.1`. Não rodar `init`, `build --deep`, `upgrade` nem conectar workspace.
- [ ] Não ligar o MCP no Cursor deste repositório.
- [ ] Instalar com `npm ci --ignore-scripts` a partir do `package-lock.json` versionado.
- [ ] Não commitar `node_modules/`, `.home/`, `.npm-cache/`, `.trail/`, `tmp-repo/` nem a saída bruta.

## Fontes

- Repositório e pin: [trailhq/Trail-Code@b1211ef](https://github.com/trailhq/Trail-Code/tree/b1211ef), MIT, consultados para o piloto em 24/11/2026.
- Medidas: `projects/sandbox-trail-code/exemplos/`.
- Registro: [`recursos.yaml`](recursos.yaml) (`id: trail-code`) e [bibliotecas-e-recursos.md](bibliotecas-e-recursos.md).
