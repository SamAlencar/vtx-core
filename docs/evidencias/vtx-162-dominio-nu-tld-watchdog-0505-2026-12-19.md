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

## Reconciliação da revisão (PR #825, watchdog 05:35)

Revisor anterior interrompido por timeout após empurrar a correção
acima, sem veredito/merge; reconciliado sem duplicar. Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escape real da HEAD despachada: enumerar TLD não fecha
a classe — TLD real fora da lista (abc, ads, africa, amazon,
android, apple, arte, aws, azure, band, casa, data, docs, dot,
drive, free, gift, globo, here, hot, ice, inc, ing, ltda, med,
meet, meme, office, open, orange, pay, pin, prime, quest, rest,
rio, room, safe, search, sky, smart, song, sony, spot, star,
talk, target, tickets, total, viva, vivo, wales, you, zero e
centenas de outros) passava verde com ponto colado, além de
colchete colado, símbolo e ponto espaçado com esses TLDs, leet
(`c0m`), acento/homóglifo no TLD e letra separada (`c o m`,
`c-o-m`, `c_o_m`). Correção no mesmo contrato fail-closed, sem
segundo parser: com separador de ponto (colado, espaçado ou entre
colchetes), símbolo que não é prosa nem atribuição (`*`, `#`,
`@`, bullet e afins) ou TLD entre colchetes colados, o rótulo
final genérico com duas ou mais letras recusa sem depender da
lista de TLDs; extensão de arquivo do fluxo (ifc, rvt, py, md,
json, zip, mov, dwg, dxf, pdf, csv, png, xlsx, skp, blend, js,
ts, css, html, xml, yaml, tar, gz, docx, java, map e afins, sem
intersectar a lista de TLDs bloqueados) segue aceita, assim como
versão, medida, abreviatura com ponto+espaço, frase seguinte,
barra/hífen/underline de prosa, placeholder e atribuição. Barra,
hífen, underline e ponto+espaço são prosa legítima
(`pedido/ação`, `parede-alta`, `codigo_parede`, frase seguinte):
neles só TLD conhecido ou que não é palavra recusa (lista de
não-palavras ampliada: abc, ads, aws, bbc, ceo, cpa, gmail,
hsbc, ibm, inc, ing, llc, ltda, med, mit, nba, nec, ngo, nyc,
ong, onl, ott, ovh, pid, pnc, pwc, ren, rsvp, sap, sas, tab,
tvs, ubs, uol, ups, vig, xin, yun e afins), e TLD palavra nesses
separadores, ditado sem colchetes e pontuação de frase seguem
ambíguos para a revisão humana amostral. Regressão nova
`test_revisao_825_watchdog_0535_rotulo_final_generico` (373
mutações sintéticas recusadas, 34 controles aceitos); suíte do
arquivo 39/39 verde local em árvore simulada,
`py_compile`/YAML/JSONL ok, `ruff` indisponível local declarado
(lint pelo CI na HEAD final exata; o CI apontou RUF003 por
homóglifo literal em comentário do validador, corrigido no mesmo
PR trocando o exemplo por descrição sem o glifo). Declaração de reuso da
reconciliação: skill `github_official_change` e conector
`custom.github-vtx` úteis; knowledge §4, esta evidência, INDEX,
mestre e diário reaproveitados; validador e suíte canônicos
corrigidos sem segundo parser; nenhum template se aplicava;
lacuna: catálogo canônico de TLDs segue inexistente na knowledge
e a correção genérica dispensa depender dele no separador de
ponto, `ruff` local indisponível.

## Revisão corretora independente (PR #825, watchdog 06:05)

Revisor anterior cancelado/expirado após avançar a HEAD até
`d9ce37b8` (sincronização em união pós-#826), sem veredito/merge;
reconciliado sem duplicar. O CI dessa HEAD ficou vermelho em
`unittest`/`ci-required`: a entrada de frequência do produtor
estava inválida no esquema (sem `sucesso_fluxo`, lacunas em texto
livre) — corrigida no mesmo PR para o formato estruturado, sem
alterar o conteúdo declarado, e conferida local com o validador
do registro (599 ids únicos, 0 inválidos). Sondagem limitada de variantes do
mesmo mecanismo, só com sintético, reproduziu escapes da HEAD
despachada: TLD soletrado letra a letra com separador colado ou
ponto espaçado (`exemplo.c.o.m`, `.x.y.z`, `c .o .m`, `c. o. m`,
`. c . o . m`, `c/o/m`, `c|o|m`, `c\o\m`, `[c][o][m]`,
`(c)(o)(m)`, `[c.o.m]`, `|c|o|m`, `~c~o~m`, `^c^o^m`, `c&o&m`,
`c+o+m`) e separador misto colado que não é prosa nem atribuição
(`exemplo.-africa`, `._africa`, `_-africa`, `-_africa`,
`.|africa`, `|.africa`, `.\africa`, `\.africa`, `.[africa]`,
`.[.]africa`, `..[africa]`) passavam verdes com rótulo final
genérico. Correção no mesmo contrato fail-closed, sem segundo
parser: separador misto colado recusa com o rótulo final
genérico, e soletrado exige rótulo inicial com duas ou mais
letras e duas ou mais letras soltas separadas por símbolo colado
ou ponto espaçado, sem sobrebloquear abreviatura de uma letra
(`e.g.`, `i.e.`), seção `a.b.c`, arquivo do fluxo, versão,
atribuição, placeholder nem prosa. Regressão nova
`test_revisao_825_watchdog_0605_soletrado_e_misto` (33 mutações
sintéticas recusadas, 18 controles aceitos); suíte do arquivo
40/40 verde local em árvore simulada, `py_compile`/YAML/JSONL ok,
`ruff` indisponível local declarado (lint pelo CI na HEAD final
exata). Declaração de reuso da revisão: skill
`github_official_change` e conector `custom.github-vtx` úteis;
knowledge §4, esta evidência, INDEX, mestre e diário
reaproveitados; validador e suíte canônicos corrigidos sem
segundo parser; nenhum template se aplicava; lacuna: catálogo
canônico de TLDs segue inexistente na knowledge e a correção
genérica dispensa depender dele, `ruff` local indisponível.
Limite nomeado: símbolo único/duplo de prosa, atribuição ou
código (`|`, `=`, `+`, `~`, `^`, `!`, `?`, `$`, `%`, `\`, `&`,
`/`, `,`, `;`, `:`, aspas e duplos) com TLD palavra, pontuação
soletrada (`,;:=`), rótulo final começando com dígito, ditado
sem colchetes e barra/hífen/underline/ponto+espaço com TLD
palavra seguem ambíguos com prosa/código e cobertos pela revisão
humana amostral.

## Revisão corretora independente (PR #825, watchdog 06:35)

Revisor anterior interrompido por timeout após avançar a HEAD até
`4ddbe8f0` (correção de lint-markdown MD052 sobre a revisão
06:05, CI 22/22 verde nessa HEAD), sem veredito/merge;
reconciliado sem duplicar, com sincronização em união pós-#827
sem reversão (diário, mestre, INDEX e frequência em união) e
ressincronização em união pós-#828, que mesclou antes do
veredito (merge sequencial, sem reversão).
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada: separador
misto com ponto/símbolo dos dois lados (`exemplo.-.africa`,
`.-_africa`, `|.|africa`, `~.~africa`), misto colado em
colchete (`.-[africa]`, `|.[africa]`, `exemplo .[africa]`,
`. .[africa]`, `exemplo . .[africa]`), colchete envolvendo
ponto+rótulo (`(.africa)`, `[.africa]`, `{.africa}`,
`<.africa>`, `( .africa )`, `.[.africa]`, `[(.africa)]`),
colchete duplo após ponto (`. ((africa))`) e TLD soletrado
após ponto+espaço (`. c o m`, `. x y z`, `. c  o  m`) passavam
verdes com rótulo final genérico. Correção no mesmo contrato
fail-closed, sem segundo parser: separador misto estendido,
colchete com ponto+rótulo (aninhado inclusive) e soletrado
após ponto+espaço recusam, sem sobrebloquear parênteses de
prosa (`aula (online)`, `nota [verificar]`), valor `(.5)`,
arquivo entre parênteses (`(.py)`, `(.ifc)`), frase seguinte
(`parede. (Com cota)`, `parede. Com cota`) nem placeholder.
Regressão nova `test_revisao_825_watchdog_0635_misto_e_colchete`
(20 mutações sintéticas recusadas, 12 controles aceitos);
suíte do arquivo 41/41 verde local em árvore simulada,
`py_compile`/YAML/JSONL ok, `ruff` indisponível local declarado (lint
pelo CI na HEAD final exata; o CI da primeira HEAD desta
revisão ficou vermelho em `lint-markdown` MD038 por espaço no
início de trecho de código da evidência, corrigido no mesmo
PR). Declaração de reuso da revisão:
skill `github_official_change` e conector `custom.github-vtx`
úteis; knowledge §4, esta evidência, INDEX, mestre e diário
reaproveitados; validador e suíte canônicos corrigidos sem
segundo parser; nenhum template se aplicava; lacuna: catálogo
canônico de TLDs segue inexistente na knowledge e a correção
genérica dispensa depender dele, `ruff` local indisponível.
Limite nomeado: ponto+espaço+colchete simples (`. (rótulo)`,
nota de rodapé), símbolo único/duplo de prosa, atribuição ou
código com TLD palavra, pontuação soletrada, ditado sem
colchetes e barra/hífen/underline/ponto+espaço com TLD palavra
seguem ambíguos com prosa/código e cobertos pela revisão
humana amostral.

## Revisão corretora independente (PR #825, watchdog 07:05)

Revisores anteriores interrompidos por timeout após avançar a
HEAD, sem veredito/merge; reconciliado sem duplicar. A HEAD
despachada `9699640fdb4f6bf65ee1aa888a37a8e0f743d45a` já estava
sincronizada em união pós-#828 sobre a main
`dc100006010facc03ace2b1758be6c5fc05e9a93` (atrás 0, etiqueta
`precisa do Samuel`, 0 comentários, CI sem vermelho com
`unittest` em execução ao despacho), fila acima do teto WIP de
4 de Samuel, drenando sem follow-up parcial novo, com
ressincronização em união pós-#829 sem reversão (o #829
mesclou antes do veredito; merge sequencial). Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD despachada: ponto+símbolo e
símbolo+ponto colados com símbolo que não é prosa (`.=`, `=.`,
`.+`, `+.`, `.!`, `!.`, `.?`, `?.`, `.$`, `$.`, `.%`, `%.`,
`.&`, `&.`), colchete colado com espaço interno
(`exemplo[ africa ]`, `.[ africa ]`, `( africa )`) e símbolo
não-prosa colado em colchete (`|[africa]`, `/[africa]`,
`~[africa]`, `^[africa]`) passavam verdes com rótulo final
genérico, apesar de o contrato documentar ponto+símbolo
genérico. Correção no mesmo contrato fail-closed, sem segundo
parser, sem sobrebloquear nota com espaço antes do colchete,
ponto+espaço+colchete simples, atribuição, soma, percentual,
lista, seção, arquivo nem placeholder. Regressão nova
`test_revisao_825_watchdog_0705_ponto_simbolo_e_colchete_espacado`
(21 mutações sintéticas recusadas, 14 controles aceitos);
suíte do arquivo 42/42 verde local em árvore simulada,
`py_compile`/YAML/JSONL ok, `ruff` indisponível local declarado
(lint pelo CI na HEAD final exata). Declaração de reuso da
revisão: skill `github_official_change` e conector
`custom.github-vtx` úteis; knowledge §4, esta evidência, INDEX,
mestre e diário reaproveitados; validador e suíte canônicos
corrigidos sem segundo parser; nenhum template se aplicava;
lacuna: catálogo canônico de TLDs segue inexistente na knowledge
e a correção genérica dispensa depender dele no separador de
ponto, `ruff` local indisponível. Limite nomeado: barra,
vírgula, ponto e vírgula e dois-pontos com ponto, símbolo
único/duplo de prosa, atribuição ou código com TLD palavra,
ponto+espaço+colchete simples, pontuação soletrada, ditado sem
colchetes e barra/hífen/underline/ponto+espaço com TLD palavra
seguem ambíguos com prosa/código e cobertos pela revisão
humana amostral.

## Revisão corretora independente (PR #825, watchdog 07:50)

Revisor anterior interrompido por timeout após ressincronizar em
união pós-#829, sem veredito/merge; reconciliado sem duplicar.
A HEAD despachada `9d9d511ecb362f0ec7e00feea3c8f6d8a8aa53fc`
estava atrás 0 sobre a main
`559d6c7351e68ed3f5ea82587d5873002d1b3ccc` (etiqueta
`precisa do Samuel`, 0 comentários, CI sem vermelho com
`unittest` em execução ao despacho), fila de 6 PRs acima do
teto WIP de 4 de Samuel, drenando sem follow-up parcial novo.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada: colchete de
abertura colado sem fechamento (`exemplo[africa`, `(africa`,
`{africa`, `[ africa`, `[[africa`, `[.africa`, `[.[africa`),
colchete duplo fechado (`[[africa]]`, `((africa))`), sufixo
colado após o fechamento (`[africa]extra`, `(africa)extra`,
`<africa>extra`, `[africa]2`) e ditado dentro do colchete
(`[dot africa]`, `(dot africa)`, `[ponto africa]`) passavam
verdes com rótulo final genérico, apesar de o colchete colado
fechado já recusar. Correção no mesmo contrato fail-closed,
sem segundo parser, sem sobrebloquear nota com espaço antes do
colchete, lista espaçada, comparação colada, arquivo nem
placeholder. Regressão nova
`test_revisao_825_watchdog_0750_colchete_sem_fecho` (21
mutações sintéticas recusadas, 12 controles aceitos); suíte do
arquivo 43/43 verde local em árvore simulada,
`py_compile`/YAML/JSONL ok, `ruff` indisponível local
declarado (lint pelo CI na HEAD final exata). Declaração de
reuso da revisão: skill `github_official_change` e conector
`custom.github-vtx` úteis; knowledge §4, esta evidência,
INDEX, mestre e diário reaproveitados; validador e suíte
canônicos corrigidos sem segundo parser; nenhum template se
aplicava; lacuna: catálogo canônico de TLDs segue inexistente
na knowledge e a correção genérica dispensa depender dele,
`ruff` local indisponível. Limite nomeado: símbolo único/duplo
de prosa, atribuição ou código com TLD palavra, barra/vírgula/
ponto e vírgula/dois-pontos com ponto, ponto+espaço+colchete
simples, pontuação soletrada, ditado sem colchetes e
barra/hífen/underline/ponto+espaço com TLD palavra seguem
ambíguos com prosa/código e cobertos pela revisão humana
amostral. Ressincronização em união sem reversão após o
merge do PR 819 (mesclou antes do merge deste PR; veredito
anterior na HEAD pré-sincronização substituído por veredito na
HEAD final sincronizada, merge sequencial).

Ressincronização em união sem reversão após o merge do PR 831
na revisão watchdog 08:20 de 2026-12-19: diário uma entrada
`aguardando`, frequência do revisor em união, mestre só nota
VTX-162 e INDEX em união; declaração de reuso da revisão:
skill `github_official_change` e conector `custom.github-vtx`
úteis, evidência/diário/mestre/INDEX reaproveitados, nenhum
template se aplicava, lacuna nenhuma nova além dos limites
nomeados abaixo. Veredito novo na HEAD final exata com CI
integral verde, sem duplicar o veredito pré-sincronização.

Ressincronização em união sem reversão após o merge do PR 832
na mesma revisão (a main avançou durante o CI da HEAD
anterior); arquivos migrados/removidos da main preservados,
diário uma entrada `aguardando`, frequência em união, mestre
só nota VTX-162, INDEX em união.

## Parcial nomeada e limites de Samuel

VTX-162 continua **aguardando** (parcial nomeada, não concluída).
Pendências inalteradas, com donos: Samuel (lançamento, validação
comercial até 3 clientes pagantes, decisão de ativar captura e
provedor/custo), advogado + VTX-160 e encarregado VTX-083
(consentimento final/governança), produto (captura só após opt-in,
anonimizador na origem, vínculo fora do dataset, opt-out, expurgo,
acesso restrito) e qualidade/VTX-163 (lote real validado e evals).
Limite nomeado fora desta HEAD: domínio ditado sem colchetes,
barra/hífen/underline/ponto+espaço com TLD palavra, símbolo
único/duplo de prosa, atribuição ou código com TLD palavra,
barra/vírgula/ponto e vírgula/dois-pontos com ponto,
ponto+espaço+colchete simples (. (rótulo), nota de rodapé),
pontuação soletrada, rótulo final começando com dígito e
pontuação de frase ambíguos com prosa/código, cobertos pela
revisão humana amostral. Esta
rodada não executou A2, captura, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio PR; correção, veredito e merge são do
revisor independente corretor, na HEAD final exata com CI integral
verde.
