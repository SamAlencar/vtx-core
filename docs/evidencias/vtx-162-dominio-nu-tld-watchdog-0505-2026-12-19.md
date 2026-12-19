# VTX-162 — domínio nu com TLD restante (watchdog 05:05, 2026-12-19)

Parcial nomeada (não concluída), status `aguardando` preservado.
Produtor Devi, rodada watchdog das 05:05 America/Sao_Paulo, sobre a
main `fa792bb8dc2d5c8a94dc225d6712b0376aa3d3c3`, fila reconfirmada
pela API antes de produzir: 3 PRs abertos no `vtx-core` (#824
VTX-094, #821 VTX-292, #819 VTX-160, com revisores em curso),
abaixo do teto WIP de 4 de Samuel (2026-12-18 14:49), 0 nos demais
repositórios da operação, área disjunta das três. Nenhuma das 38
pendentes do ROADMAP fecha integral agora sem decisão/evidência de
Samuel, coleta VTX-076, validação comercial ou concepção aprovada;
passo nomeado executável sem A2 executado abaixo.

## Sondagem e correção

Sondagem só com valores sintéticos contra
`scripts/validar_dataset_fine_tuning.py` na main reproduziu o mesmo
mecanismo de classe estreita já corrigido em rodadas anteriores,
agora no domínio nu: a lista fechada de 15 TLDs
(`com|net|org|io|dev|app|br|gov|edu|info|site|online|tech|ai|co|test`)
deixava passar verde domínio nu com TLD genérico, setorial ou de
país fora dela — `exemplo.xyz`, `.store`, `.cloud`, `.blog`, `.me`,
`.tv`, `.cc`, `.us`, `.uk`, `.email`, `.name`, `.pro`, `.biz`,
`.mobi`, subdomínio (`sub.exemplo.xyz`) e caixa alta
(`exemplo.XYZ`) —, além do separador ofuscado do mesmo mecanismo
(`exemplo[.]xyz`, `exemplo(dot)store`, `exemplo (ponto) cloud`,
`exemplo . xyz`, `exemplo . com`), que também passava.

Correção fail-closed no mesmo validador, sem segundo parser:
lista ampla de TLDs genéricos, setoriais e de país (ordenada por
comprimento na alternância) mais `xn--` (punycode) e nomes internos
(`local`, `internal`, `localhost`, `invalid`, `example`, `onion`
e afins), e separador de domínio nu com colchetes/parênteses
(`[.]`, `(dot)`, `(ponto)`) ou ponto espaçado dos dois lados.
Extensão de arquivo legítima do fluxo (`ifc`, `rvt`, `py`, `md`,
`rs`, `sh`, `pl`, `json`) não entra na lista: arquivo, versão,
dimensão, medida e prosa com "ponto com" não sobrebloqueiam.
Ditado sem colchetes (`exemplo ponto com`) é ambíguo com prosa
legítima ("marcar ponto com a parede") e segue nomeado para a
revisão humana amostral da seção 4 do documento, sem esconder o
limite. Regra espelhada na seção 4 de
`knowledge/engenharia/ia/dataset-fine-tuning.md`.

## Evidência

- Regressão nova `test_produtor_watchdog_0505_dominio_nu_tld_restante`
  em `tests/test_vtx162_dataset_fine_tuning.py`: 27 mutações
  sintéticas recusadas, 8 controles aceitos.
- Suíte do arquivo 37/37 verde local em árvore simulada com os
  arquivos que o teste lê; `py_compile`/YAML/JSONL ok; `ruff`
  indisponível local, declarado (lint pelo CI).
- ROADMAP fora do diff: status, título e entregável sem mudança;
  paridade pelo gerador no gate qualidade/CI.

## Declaração de reuso

Skills consultadas: `github_official_change` (produtor disjunto,
teto WIP, aceite completo, parcial nomeada) e o conector
`custom.github-vtx` (API sem card) — úteis. Knowledge reutilizada:
`knowledge/engenharia/ia/dataset-fine-tuning.md` (§4, anonimização
e revisão humana), evidência anterior
`docs/evidencias/vtx-162-cpf-separadores-4plus-2026-12-18.md`
(mecanismo de classe estreita e pendências) e INDEX. Scripts
reutilizados: `scripts/validar_dataset_fine_tuning.py` como fonte
canônica corrigida (mesma varredura, sem segundo validador) e o
helper do conector para ler/escrever pela API. Testes reutilizados:
`tests/test_vtx162_dataset_fine_tuning.py` como suíte canônica das
regressões sintéticas. Templates: nenhum template do repositório se
aplicava a esta correção; nenhum foi criado. Lacunas procuradas e
não encontradas: catálogo canônico de TLDs na knowledge (lista
construída no próprio validador, agrupada e comentada, sem copiar
código externo) e `ruff` local indisponível (declarado; lint pelo
CI). Nenhuma dependência, ferramenta, fixture real ou segundo
validador foi criado.

## Revisão corretora independente (PR #825, watchdog 05:05)

CI da HEAD do produtor vermelho em `lint-python` (EXE001: o
validador perdeu o bit de execução na escrita) — corrigido no
mesmo PR restaurando o modo executável do arquivo, sem tocar
conteúdo por esse motivo. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes da HEAD do
produtor e fechou no mesmo contrato fail-closed: TLD
genérico/setorial restante (`guru`, `expert`, `works`, `host`,
`page`, `wiki`, `guide`, `help`, `support`, `care`, `foo`, `new`,
`day`, `one`, `now`, `run`, `win`, `best`, `glass`, `furniture`,
`lighting`, `plumbing`, `repair`, `tools`, `equipment`,
`contractors` e afins) e de país (`am`, `do`, `to` e reservados),
espaço só antes do ponto (`exemplo .xyz`), ponto repetido
espaçado (`exemplo . . xyz`, `exemplo.. xyz`), TLD entre
colchetes colados (`exemplo[xyz]`, `exemplo{online}`) e
ponto+espaço com TLD que não é palavra (`exemplo. xyz`), sem
sobre bloquear arquivo do fluxo (`zip`, `mov`, `py`, `md`, `ifc`),
frase seguinte começando com palavra TLD (`parede. Com cota`,
`parede. Online depois`), parêntese espaçado (`aula (online)`),
versão nem medida. Regressão nova
`test_revisao_825_watchdog_0505_variantes_restantes` (41 mutações
recusadas, 8 controles aceitos); suíte do arquivo e
`py_compile`/YAML/JSONL conferidos local em árvore simulada,
`ruff` indisponível local declarado (lint pelo CI na HEAD final
exata). Declaração de reuso da revisão: skill
`github_official_change` e conector `custom.github-vtx` úteis;
knowledge §4, esta evidência, INDEX, mestre e diário reaproveitados;
validador e suíte canônicos corrigidos sem segundo parser;
nenhum template se aplicava; lacuna: catálogo canônico de TLDs
segue inexistente na knowledge (lista no próprio validador) e
`ruff` local indisponível. Limite nomeado: ditado sem colchetes,
ponto+espaço com TLD palavra e pontuação de frase seguem
ambíguos com prosa e cobertos pela revisão humana amostral.

## Parcial nomeada e limites de Samuel

VTX-162 continua **aguardando** (parcial nomeada, não concluída).
Pendências inalteradas, com donos: Samuel (lançamento, validação
comercial até 3 clientes pagantes, decisão de ativar captura e
provedor/custo), advogado + VTX-160 e encarregado VTX-083
(consentimento final/governança), produto (captura só após opt-in,
anonimizador na origem, vínculo fora do dataset, opt-out, expurgo,
acesso restrito) e qualidade/VTX-163 (lote real validado e evals).
Limite nomeado fora desta HEAD: domínio ditado sem colchetes,
ponto+espaço com TLD palavra e pontuação de frase ambíguos com
prosa, cobertos pela revisão humana amostral. Esta
rodada não executou A2, captura, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio PR; correção, veredito e merge são do
revisor independente corretor, na HEAD final exata com CI integral
verde.
