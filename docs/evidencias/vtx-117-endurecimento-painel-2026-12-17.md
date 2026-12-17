# VTX-117 — endurecimento fail-closed do painel Markdown (2026-12-17)

Reconciliação no `vtx-core` do endurecimento entregue no
`SamAlencar/vtx-acompanhamento` PR #26 (HEAD do produtor
`2a5f57984b494cd7a7268e44c76c1fe1fd842187`), revisado e mesclado
antes do núcleo: HEAD final `21988fd8d23bbb2797eb638505260611c2fcc42f` sobre a
main `d7ae877e04127d72c11c25413043069e23f25cc9`, merge
`844741fd3037f6920668af26c0c4eb35c9364c23`, CI 2/2 verde na HEAD final,
veredito do revisor independente comentário 7814341601. A VTX-117 já estava `concluído` com evidência de
fechamento de 2026-12-16 (acompanhamento PRs #4/#5/#7); esta rodada
não reabre nem conclui de novo — métrica: 1 incluída, 0 concluídas
novas, 1 endurecimento fail-closed.

## Fail-open reproduzido (só sintético)

O caminho do relatório `conexoes.md` (`gerador/painel.py` do
acompanhamento) conferia só que os campos do manifesto eram texto,
distinto da fonte web endurecida na VTX-118: `id` com padrão de
token, e-mail em `ferramenta_id` e quebra de linha/Markdown em
`status` eram emitidos no relatório privado; enum fora do contrato
VTX-115, id duplicado, `projeto_id` divergente do diretório, campo
extra `token`, `segredo_ref` fora do formato, 60 conexões (teto do
schema: 50), chave YAML duplicada escondendo a lista e
`schema_version: true`/`1.0` eram aceitos. No metadado temporal:
`source` com credencial/URL/e-mail, ids livres, timestamp não
canônico e check de conexão não declarada com `resultado: falha`
ignorado sem alerta.

## Declaração de reuso

- `read_manifests` reusa `carregar_manifesto` de
  `gerador/conexoes.py` do acompanhamento (VTX-118, já mesclado):
  campos exatos, enums/ids/teto do schema VTX-115
  (`projects/CONEXOES.schema.json` daqui), chave YAML duplicada,
  leitura limitada, `segredo_ref` validado e descartado; erro
  nomeado sem ecoar o valor; `projeto_id` igual ao diretório
  declarado.
- `gerador/temporal.py` endurecido no mesmo padrão: schema inteiro
  exato, chaves exatas, teto de 100 checks, ids VTX-115, `source`
  só identificador curto, timestamp canônico com fuso, `resultado`
  textual; check órfão recusa a fonte inteira; CLI com JSON estrito
  (chave duplicada/constante recusadas), padrão já usado em
  `gerador/conexoes.py`.
- Contrato `docs/contrato-temporal-vtx-117.md`, README do painel e
  evidência `docs/evidencias/vtx-117-endurecimento-painel-2026-12-17.md`
  daquele repositório atualizados; 7 regressões sintéticas novas em
  `tests/test_temporal.py`/`tests/test_temporal_panel.py`.
- Correção do revisor (variantes do mesmo mecanismo, só sintético):
  id/ferramenta/escopo com padrão de token que o formato de id aceita
  (`sk-…`/`xoxb-…`) emitido no relatório, âncora/alias YAML aninhado
  expandindo exponencialmente na leitura, `source` temporal com
  padrão de credencial/documento, timestamp `-00:00`/deslocamento
  implausível e leitura JSON da CLI sem teto — fechados nos mesmos
  módulos, com regressões e registro na evidência daquele
  repositório; 33/33 locais dos três arquivos do painel após a
  correção.
- Aqui: mestre (nota, status segue `concluído`), diário 2026-12-17
  uma entrada `concluído`, esta evidência, contrato
  `tests/test_vtx117_endurecimento_painel.py` e frequência do
  produtor e do revisor (163 registros, ids únicos). ROADMAP sem diff: status
  não muda e a tarefa não consta nele; paridade pelo gerador no
  gate `qualidade`.

## Evidência e limites

- Local no acompanhamento: `python3 -m unittest tests.test_painel
  tests.test_temporal tests.test_temporal_panel` — 29/29 verdes na
  HEAD do produtor e 33/33 após a correção do revisor.
  Ruff indisponível localmente (declarado); suíte completa e lint
  no CI dos dois PRs, na HEAD final exata conferida pelo revisor.
- Manifestos reais vazios (`conexoes: []`); só sintético. Sem A2
  executada, custo, publicação, segredo, dado real ou pessoal ou
  mudança administrativa. Status/timestamp seguem declarativos,
  sem prova de conectividade ou saúde.
- Limite inalterado, fora do aceite: fonte de observação real ou
  credencial exigiria A2 próprio de Samuel.
