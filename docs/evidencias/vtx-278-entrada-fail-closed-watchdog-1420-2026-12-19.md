# VTX-278 — entrada do roteador fail-closed: parcial nomeada

Data: 19/12/2026 (produtor Devi nos bastidores, watchdog das
14:20, America/Sao_Paulo, regra da vaga do orquestrador de
Samuel das 11:00 refinada às 11:08, 11:18 e 11:19). Pacote
pronto para a vaga, sem PR aberto pelo produtor, sobre a
`main` `474f9ecf215f8d6278031da05254eb6a84dbebdb` (merge do
#839 VTX-250 parcial nomeada), fila reconfirmada pela API
antes de produzir (0 PRs abertos; pacotes VTX-076, VTX-300
lote 77 e VTX-154 aguardando atrás, área disjunta desta).

## Aceite conferido

Mestre: VTX-278 "Roteador de papel por intenção", `em
andamento`, entregável `knowledge/processos/roteador-de-papel.md`
+ script. Aceite: dado o pedido em linguagem natural, indicar
papel, prompt e pacote de contexto; validar os dois adaptadores
e registrar a limitação do teste automatizado. A sessão
interativa real segue no piloto VTX-279 (dono Samuel), por isso
parcial nomeada, não concluída.

## Lacunas sondadas só com sintético e fechadas

Sondagem sobre a `main` reproduziu, no mesmo roteador:

- o pedido era ecoado verbatim no JSON de saída (`pedido`),
  inclusive um token sintético colado no texto — a saída costuma
  ir para log/transcrição;
- pedido gigante (80.000 caracteres) era aceito sem teto;
- caractere de controle, NUL e bidi/invisível eram aceitos e
  ecoados;
- `--tarefa` fora do formato (inteiro, minúscula, com quebra de
  linha) caía no `SystemExit` do gerador de pacote ecoando a
  entrada (injeção de linha falsa em log), e tarefa inexistente
  também saía como `SystemExit`, não erro estruturado;
- pedido vazio no CLI terminava em traceback.

Correção fail-closed em `scripts/roteador_papel.py`, sem mudar
a decisão de roteamento: pedido de uma linha até 2.000
caracteres, sem controle/invisível (categorias Cc/Cf/Cs), saída
só com `pedido_caracteres` (sem eco), `--tarefa` só no formato
`VTX-NNN` validado antes de qualquer leitura, recusa do pacote
convertida em `ValueError` sem ecoar entrada além do ID
validado e CLI com erro limpo e código 2. Controles sem
sobrebloqueio: pedido normal nos dois editores, pedido só de
pontuação seguindo para o fallback do orquestrador e pedido
exatamente no limite aceitos.

## Verificação

- Regressões novas em `tests/test_roteador_papel.py`: 7 testes
  novos (sem eco, gigante, no limite, controle/invisível,
  tarefa fora do formato sem eco, tarefa inexistente
  estruturada, CLI sem traceback); suíte do arquivo 16/16 local.
- `validar_backlog.py` e `validar_index.py` ok; ruff
  indisponível local declarado, lint no CI da HEAD final exata
  na revisão independente.
- Documento, INDEX, mestre só na nota da VTX-278, diário com
  uma entrada `em andamento` e frequência em união reconciliados;
  ROADMAP fora do diff, status inalterado.

Pendência nomeada inalterada, dono Samuel: sessão interativa
real no Cursor e no VS Code dele (VTX-279) para fechar a
VTX-278. Sem A2, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio pacote; o orquestrador abre pela
vaga sincronizando em união se a `main` avançar.

Declaração de reuso: reaproveitados o roteador e a suíte da
VTX-278, o registro lexical da VTX-265 via `validar_index`, o
gerador de pacote da VTX-264 e o padrão de reconciliação de
mestre, diário, INDEX e frequência dos pacotes anteriores;
consultados a skill `github_official_change`, o conector GitHub
VTX (somente leitura nesta sondagem) e o arquivo de estado das
frentes. Lacuna: nenhum validador de entrada reutilizável entre
scripts do núcleo — a validação ficou local ao roteador; ruff
local não encontrado.
