# VTX-097 — identidade unicode e referência exata no catálogo

Data: 2026-12-18
Base `vtx-core` ao despachar: `e7442da77c26510785c4f0ab4fa1aef4e4e47fc5`
Base `vtx-core` da reconciliação: `d3b58b81795f24abf4a660f88fc1b4c67a11e30e`
Base `vtx-acompanhamento`: `175ad37f6d18cc4893e0062f88ee41782bbcc2f5`

## Reverificação

Na `main` ao despachar, a VTX-097 está `em andamento`, entregável
`vtx-acompanhamento/gerador/`, depende da VTX-094, uma entrada no
mestre, diário de 2026-12-17 com uma entrada `em andamento` e
ROADMAP listando a tarefa entre as pendentes. Sem PR aberto da
VTX-097 nos dois repositórios ao despachar. A inclusão operacional
de clientes segue bloqueada pela VTX-094 (semana de uso real e
decisão continuar/pivotar, dono Samuel). VTX-097 segue parcial
nomeada, não concluída; ROADMAP sem diff (status e dependência não
mudam, paridade no gate qualidade).

## Restante executável entregue

Sondagem adversarial só com sintético reproduziu variantes do mesmo
mecanismo de identidade fora da HEAD mesclada do
`vtx-acompanhamento` PR #27: apelido aceitava domínio com ponto
unicode ou fullwidth (`cliente。exemplo。com`,
`cliente．exemplo．com`, `cliente․exemplo․com`,
`www。exemplo。com`) e contato com arroba fullwidth de rótulo único;
apelido fullwidth (`Ａurora`) coexistia com o comum (`Aurora`); id
de tarefa/fase/dependência/diário fullwidth ou com homóglifo
cirílico escapava da duplicidade sem caixa, da auto-dependência e do
id duplicado do diário; entrada de diário com id em caixa divergente
ou desconhecido era ignorada em silêncio pela consolidação
canônica; status em NFD seria coagido para `a fazer` pela
biblioteca canônica, mascarando `concluído`; e `depende_de`
inexistente ou em caixa divergente passava como elo quebrado.

Correção no mesmo `gerador/gerar.py` do `vtx-acompanhamento` PR #28
(branch `vtx-097-identidade-unicode-catalogo`, HEAD
`436c0aa881813435f98e41f1da77235958ddf83f` sobre a main `175ad37f`
daquele repositório, CI 2/2 verde nessa HEAD exata incluindo
`preview-and-generator-tests`, aguardando revisão independente):
apelido conferido em cópia de detecção NFKC com ponto
ideográfico/meio-largo convertido em ponto comum, duplicidade de
apelido em NFKC, id canônico ASCII, status na grafia canônica,
diário citando id do mestre na grafia exata e `depende_de` do
snapshot existente na grafia exata — sem sobrebloquear apelido com
versão (`Aurora 2.0`) nem dependência/status legítimos. HEAD inicial
`6ed6a228` ficou vermelha em `preview-and-generator-tests` porque a
exigência de `depende_de` existente também valia para o documento
base, cuja fixture admite dependência externa ao recorte; correção
do produtor restringiu a exigência ao snapshot do catálogo e a HEAD
acima ficou verde. Regra em `gerador/README.md` e evidência completa
naquele repositório em
`docs/evidencias/vtx-097-identidade-unicode-catalogo-2026-12-18.md`.

## Testes

- Uma regressão sintética nova em `tests/test_gerador_projetos.py`
  do `vtx-acompanhamento`.
- Local: suíte `test_gerador_projetos` verde (25 testes) com a
  biblioteca canônica; as tarefas e fases reais da `main` passam na
  sanitização estrita e o snapshot parcial real (mestre e diários de
  2026-12-17/18) passa na validação nova, sem sobrebloqueio.
- Ruff indisponível local (declarado); o CI dos PRs é a evidência
  integral na HEAD exata.

## Frequência de acesso e reuso

Uma linha do produtor acrescentada a
`registro/frequencia-acesso/2026-12.jsonl` neste PR (276 registros,
ids únicos).
**Reuso:** biblioteca canônica `backlog_lib.carregar()`/`ler_yaml()`,
allowlist e sanitização existentes do gerador, fixture sintética
`demo-org/*`, testes `unittest` e workflows existentes. Skills,
bibliotecas, dependências e serviços novos: nenhum.

## Parcial nomeada

**VTX-094 — uso real por uma semana e decisão continuar/pivotar.**
Dono: Samuel. Sem A2 executada, custo, publicação, segredo, dado
real ou pessoal de cliente, ou mudança administrativa; só sintético.
Produtor não revisa nem mescla o próprio PR.

## Correção do revisor independente (PRs #28 e #757)

Sondagem do revisor só com sintético na HEAD despachada do PR #28 do
`vtx-acompanhamento` (`436c0aa881813435f98e41f1da77235958ddf83f`, CI
2/2 verde) reproduziu variantes do mesmo mecanismo: domínio com ponto
médio/grego/katakana/bullet entre letras, contato ofuscado de rótulo
único (`[at]`/`(at)`/`arroba`), documento em dígito
circulado/sobrescrito, esquema com uma barra/contrabarra ou
protocol-relative, apelido com homóglifo cirílico duplicando o comum,
`fase` de tarefa do snapshot em grafia divergente/inexistente e
arquivo de backlog em grafia divergente (`.yml`, caixa, dígitos
fullwidth) ignorado em silêncio. Fechadas no mesmo gerador sem
sobre-bloquear separador espaçado (`Aurora · Sul`), apelido com versão
nem fase exata; regressão sintética nova do revisor, suíte local
26/26 com a biblioteca canônica, ruff indisponível local declarado.
HEAD final do PR #28 `de6f61c0ff0248735f2f6638da3bd3bf9f305895`, CI
integral 2/2 verde nessa HEAD exata, veredito citando a HEAD e merge
confirmado (`478850424a83e7fcbf337ec081505a0ce6b3b73b`). Este PR
sincronizado em união sem reversão sobre a main
`5497da9786eec1424d5cffffa85ef08f44321c64`, preservando VTX-172 e
VTX-227 (mestre, diário, INDEX e frequência em união, ids únicos).
Reuso: mesmo gerador, fixture sintética, biblioteca canônica
`backlog_lib` e workflows existentes; nenhum serviço, dependência ou
dado novo. Pendência nomeada inalterada, dono Samuel: VTX-094,
semana de uso real e decisão continuar/pivotar antes de
cliente/repositório real. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal, ou mudança administrativa; só
sintético.

## Revisão do PR #757 e follow-up nomeado (2026-12-18)

Revisor corretor independente na HEAD
`ce5c644407ce65caad2162c4a7827640e56423d1` sobre a main `5497da97`:
sem comentários nem reviews prévios neste PR, diff só nos 5 arquivos
do escopo, coerente com o PR #28 do `vtx-acompanhamento` já mesclado
(HEAD `de6f61c0`, merge `47885042`, CI 2/2 verde), parcial nomeada
`em andamento` preservada e pendência VTX-094 com Samuel. CI nesta
HEAD 20/22, vermelho só `qualidade`/`ci-required` (gitleaks
cross-branch, diagnosticador dedicado; gitleaks não enfraquecido) —
sem veredito nem merge enquanto esse vermelho externo persistir.

Sondagem de variantes só com sintético contra o gerador mesclado
achou variantes do mesmo mecanismo fora da HEAD mesclada do PR #28:
domínio com operador bullet (U+2219), vírgula ideográfica
(U+3001)/fullwidth e elipse entre letras, contato ofuscado
`{at}`/`<at>`/`[a t]`/`℀` (U+2100) de rótulo único e apelido em
small caps duplicando o comum. Follow-up nomeado aberto para revisão
independente no `vtx-acompanhamento` PR #29 (branch
`vtx-097-followup-separador-small-caps`, HEAD
`71ce162c28f00c79d9e8ef0f47b74837de09cbe6` sobre a main `47885042`,
diff só 4 arquivos do escopo, CI 2/2 verde nessa HEAD exata
incluindo `preview-and-generator-tests`; suíte local 27/27 com a
biblioteca canônica, ruff indisponível local declarado), fechando as
variantes no mesmo gerador sem sobrebloquear vírgula espaçada,
apelido com versão nem `Projeto Arroba`. Produtor do follow-up não
revisa nem mescla o próprio PR. Reuso: mesmo gerador, fixture
sintética, biblioteca canônica `backlog_lib`, evidência/INDEX e
workflows existentes; nenhum serviço, dependência ou dado novo.
Pendência nomeada inalterada, dono Samuel: VTX-094, semana de uso
real e decisão continuar/pivotar. Sem A2 executada, custo,
publicação, segredo, dado real ou pessoal, ou mudança
administrativa; só sintético.

## Revisão corretora de continuação do PR #757 (2026-12-18)

Revisor corretor independente na HEAD
`ba88924fe6c4ba002a1f9c14981ba055979c6c0d` sobre a main `5497da97`:
0 comentários e 0 reviews prévios (sem veredito para duplicar),
diff só nos 5 arquivos do escopo, parcial nomeada `em andamento`
preservada e CI 20/22 nessa HEAD, vermelho só
`qualidade`/`ci-required` no gitleaks cross-branch já destravado
na main pelo PR #765 (fingerprints exatos, sem afrouxar regra).

O follow-up nomeado do `vtx-acompanhamento` PR #29 já foi revisado
e mesclado por revisor independente: HEAD final
`1a20a97726955a6062b4344af249a52dfd903a5c`, CI integral 2/2 verde
nessa HEAD exata (`Cloudflare Pages` +
`preview-and-generator-tests`), merge
`5f432bea4e5b8d9067b5b605eae1eb52b10d58f9`, `merged=true`
confirmado. Além das variantes do follow-up (operador bullet,
vírgula ideográfica/fullwidth, elipse, contato
`{at}`/`<at>`/`[a t]`/`℀` de rótulo único e small caps duplicando
apelido), o revisor do PR #29 fechou variantes adicionais do mesmo
mecanismo só com sintético: domínio com vírgula árabe (U+060C),
baixa (U+201A), armênia (U+055D), invertida (U+2E41/U+2E32) e
ponto acima (U+02D9) entre letras; contato ofuscado `at`/`a t`/
`-at-`/`_at_`/`℁` (U+2101) e `[at]` em colchetes `【】`/`⟦⟧`/`«»`/
`‹›` de rótulo único; e apelido em small caps X (U+AB53)
duplicando o comum — sem sobrebloquear vírgula espaçada
(`Aurora, Sul`), apelido com versão nem `Projeto Arroba`.

Este PR sincronizado em união sem reversão sobre a main
`5f3edd313dcf6c7cf03308efa6d045ca17d009c9` (merges dos
PRs #765, #758, #759, #760 e #753): mestre, diário, INDEX e frequência em união
(297 registros, ids únicos), sem reverter VTX-162,
VTX-187 nem VTX-302; ROADMAP fora do diff (status e dependência
não mudam, paridade no gate qualidade). Reuso: mesmo gerador do
`vtx-acompanhamento`, fixture sintética, biblioteca canônica
`backlog_lib`, evidência/INDEX e workflows existentes; nenhum
serviço, dependência ou dado novo. Ruff indisponível local
declarado; o CI integral na HEAD final exata é a evidência.
Pendência nomeada inalterada, dono Samuel: VTX-094, semana de uso
real e decisão continuar/pivotar antes de cliente ou repositório
real. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal, ou mudança administrativa; só sintético.

## Revisão corretora pós-PR #29 e follow-up PR #30

Sondagem só com sintético sobre a `main` do `vtx-acompanhamento`
pós-PR #29 (`5f432bea4e5b8d9067b5b605eae1eb52b10d58f9`) reproduziu
variantes do mesmo mecanismo fora da HEAD mesclada: domínio com
ponto final de outro alfabeto entre letras (siríaco U+0701/U+0702,
hebraico U+05C3, armênio U+0589, birmanês U+104B, etíope U+1362,
mongol U+1803, ponto elevado U+2E33, separador decimal árabe
U+066B, ponto final árabe U+06D4, vai U+A60E, ponto médio de
separação U+2E31), contato com a circulado (U+24D0)/parentesado
(U+249C) de rótulo único e apelido com homóglifo cherokee
(U+13AA)/grego upsilon (U+03C5) duplicando o comum. Fechadas no
mesmo gerador sem sobrebloquear vírgula espaçada (`Aurora, Sul`),
apelido com versão, `Projeto Arroba` nem enumeração
`Projeto (a) Sul`, em follow-up nomeado no `vtx-acompanhamento`
PR #30, HEAD `4c8f132dedafc3db16bc54fff4a91512957563d4`, CI 2/2
verde nessa HEAD exata, aguardando revisão independente (produtor
do follow-up não revisa nem mescla o próprio PR).

Este PR sincronizado em união sem reversão sobre a main
`c73e69ee980ff939655751236f98eaf789fcec2f` (merge do PR #751):
mestre só a nota da VTX-097 sobre a main nova, diário uma entrada
`em andamento`, frequência em união (301 registros, ids únicos,
incluindo registro deste revisor) e arquivos da main pós-#751 sem
reversão; ROADMAP fora do diff (status e dependência não mudam,
paridade no gate qualidade). Reuso: mesmo gerador do
`vtx-acompanhamento`, fixture sintética, biblioteca canônica
`backlog_lib`, evidência/INDEX e workflows existentes; nenhum
serviço, dependência ou dado novo. Ruff indisponível local
declarado; o CI integral na HEAD final exata é a evidência.
Pendência nomeada inalterada, dono Samuel: VTX-094, semana de uso
real e decisão continuar/pivotar antes de cliente ou repositório
real. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal, ou mudança administrativa; só sintético.

## Revisão corretora final do PR #757 (2026-12-18)

Revisor corretor independente na HEAD
`3b1c3761a195814c247f59cb058cc2dc6f8b1426` sobre a main antiga
`c73e69ee980ff939655751236f98eaf789fcec2f`: CI integral 22/22 verde
nessa HEAD exata, 0 comentários e 0 reviews (sem veredito prévio
para duplicar), etiqueta `precisa do Samuel` presente e parcial
nomeada `em andamento` preservada. O acompanhamento PR #29 já está
mesclado e o follow-up nomeado PR #30 daquele repositório segue
aguardando revisão independente de outro revisor, sem toque neste
PR.

Sincronização em união sem reversão sobre a main atual
`0f72302e63d652527e9a1fc08fb3ffa131bbf3d2` (merges dos PRs #764
e #755; a main avançou durante o CI da sincronização anterior,
que ficou 22/22 verde na HEAD `14aa7f1a`):
mestre só a nota da VTX-097 sobre a main nova (nota da VTX-250 da
main preservada), diário uma entrada `em andamento` da VTX-097 ao
lado da entrada da VTX-250, frequência em união com ids únicos
(incluindo registro deste revisor) e arquivos da main pós-#764/#755 sem
reversão; ROADMAP fora do diff (status e dependência não mudam,
paridade no gate qualidade). Aguardando CI integral verde na HEAD
final exata, veredito citando a HEAD e merge com `merged=true`, sem
auto-merge nem bypass. Reuso: mesmo gerador do
`vtx-acompanhamento`, fixture sintética, biblioteca canônica
`backlog_lib`, evidência/INDEX e workflows existentes; nenhum
serviço, dependência ou dado novo. Ruff indisponível local
declarado; o CI integral na HEAD final exata é a evidência.
Pendência nomeada inalterada, dono Samuel: VTX-094, semana de uso
real e decisão continuar/pivotar antes de cliente ou repositório
real. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal, ou mudança administrativa; só sintético.

## Reconciliação da rodada watchdog das 04:35 (2026-12-18)

Revisor corretor independente na HEAD despachada
`5b87dfe46e608db0c8c049b38fe8dfc1fb6defd3` sobre a main
`0f72302e63d652527e9a1fc08fb3ffa131bbf3d2` (atrás 0, mergeável
limpo, etiqueta `precisa do Samuel`, CI integral 22/22 verde nessa
HEAD exata, incluindo `unittest`, `lint-python`, `lint-markdown`,
`qualidade` e `ci-required`; 0 reviews). Os 2 comentários do
revisor dedicado do ChatGPT (7833464044 e 7833469143) cobrem HEADs
antigas (`3b1c3761` e `cb088d15`), sem achado bloqueante — o
segundo só condicionava o veredito ao CI então em andamento; não
há veredito na HEAD despachada para duplicar.

Coerência reconciliada sem duplicar: o `vtx-acompanhamento` PR #29
está mesclado (HEAD final `1a20a97726955a6062b4344af249a52dfd903a5c`,
CI 2/2 verde, merge `5f432bea4e5b8d9067b5b605eae1eb52b10d58f9`) e
o PR #30 também (HEAD final
`3dcb4ba6aebd76683050053f549d4dcad3c48e7b`, CI 2/2 verde, merge
`3ea31d5dc064d0b37616180e03da17df11a8ca19`, main atual daquele
repositório, sem PR aberto ao conferir); as menções anteriores a
follow-up aguardando revisão ficam supersedidas por esta seção.
A frequência de acesso canônica é a deste repositório
(`registro/frequencia-acesso/2026-12.jsonl`): o acompanhamento
referencia este registro e não mantém arquivo próprio, e nenhum
registro foi fabricado lá; aqui, frequência em união com ids
únicos, incluindo o registro deste revisor. Mestre e diário com
uma entrada `em andamento` cada, ROADMAP fora do diff (status e
dependência não mudam, paridade no gate qualidade), modos 100644
conferidos. Reuso: mesmo gerador do `vtx-acompanhamento`, fixture
sintética, biblioteca canônica `backlog_lib`, evidência/INDEX e
workflows existentes; nenhum serviço, dependência ou dado novo.
Ruff indisponível local declarado; YAML válido local e o CI
integral na HEAD final exata são a evidência. Variante fora da
HEAD final vira follow-up nomeado, sem reabrir o mecanismo neste
PR documental. Pendência nomeada inalterada, dono Samuel:
VTX-094, semana de uso real e decisão continuar/pivotar antes de
cliente ou repositório real. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal, ou mudança administrativa; só
sintético. Parcial nomeada preservada, não concluída.

Ressincronização em união sem reversão sobre a main
`c0fd82dc6cf87f61bf67a778de994a360c962e08` (merge do PR #767
VTX-081) em 2026-12-18: o comentário 7834543426 do revisor
dedicado do ChatGPT sobre a HEAD `6841a7e1` bloqueava só pelo CI
então em andamento, que fechou integral 22/22 verde nessa HEAD;
sem achado funcional. Mestre só a nota da VTX-097 sobre a main
nova, diário uma entrada `em andamento` ao lado da VTX-081,
frequência em união com ids únicos e arquivos da main pós-#767
sem reversão; ROADMAP fora do diff/paridade no gate qualidade.
Aguardando CI integral verde na nova HEAD final exata, veredito
citando a HEAD e merge com `merged=true`. Reuso e pendência
VTX-094 (Samuel) inalterados; só sintético, parcial preservada.

## Ressincronização pós-PR #768 (rodada das 05:20)

Revisor corretor independente na HEAD despachada
`270f593a283f5f46789b81b663c2c3c8303429ef` sobre a main antiga
`c0fd82dc6cf87f61bf67a778de994a360c962e08`: CI integral 22/22
verde nessa HEAD exata, etiqueta `precisa do Samuel`, parcial
nomeada `em andamento` preservada e 0 reviews. Os 3 comentários
do revisor dedicado do ChatGPT (7833464044, 7833469143 e
7834543426) cobrem HEADs antigas e não trazem achado funcional:
os dois primeiros só condicionavam o veredito ao CI então em
andamento e o terceiro bloqueava só pelo CI em execução na HEAD
`6841a7e1`, que depois fechou integral verde; sem veredito na
HEAD despachada para duplicar. Conferência em profundidade:
mestre e diário com uma entrada `em andamento` cada,
`depende_de` só VTX-094, INDEX apontando para esta evidência e
frequência com ids únicos dentro do esquema.

A main avançou para
`78fc93c01f72d161b3c360f7e704241ddb957d06` (merge do PR #768
VTX-147) e a branch ficou atrás, com mergeabilidade suja.
Ressincronização em união sem reversão sobre essa main: mestre
só a nota da VTX-097 sobre a main nova (nota da VTX-147
preservada), diário uma entrada `em andamento` ao lado da
VTX-147, INDEX com as duas evidências, frequência em união
(320 registros, ids únicos, linhas originais preservadas,
incluindo registro deste revisor) e arquivos da main pós-#768
sem reversão; ROADMAP fora do diff (status e dependência não
mudam, paridade no gate qualidade), modos 100644. Este PR é
documental/de reconciliação: o gerador vive no
`vtx-acompanhamento` (PRs #28, #29 e #30 mesclados) e não é
tocado aqui; variante fora da HEAD final vira follow-up
nomeado naquele repositório. Reuso: mesmo gerador do
`vtx-acompanhamento`, fixture sintética, biblioteca canônica
`backlog_lib`, evidência/INDEX e workflows existentes; nenhum
serviço, dependência ou dado novo. Ruff indisponível local
declarado (nenhum Python alterado neste PR); YAML válido local
e o CI integral na HEAD final exata são a evidência.
Aguardando CI integral verde na nova HEAD final exata,
veredito citando a HEAD e merge com `merged=true`, sem
auto-merge nem bypass. Pendência nomeada inalterada, dono
Samuel: VTX-094, semana de uso real e decisão
continuar/pivotar antes de cliente ou repositório real. Sem
A2 executada, custo, publicação, segredo, dado real ou
pessoal, ou mudança administrativa; só sintético. Parcial
nomeada preservada, não concluída.

A main avançou de novo durante o veredito da HEAD
`e899815edb53599ed4f1267775a025248ba55ee3` (CI integral 22/22
verde nessa HEAD; comentário 7835359076 do revisor dedicado era
só triagem aguardando esse CI): merge do PR #762 (VTX-152)
levou a main a `1855947f47317d4145220477b2f956ea22c420f8` e o
merge guardado foi recusado por conflito (405), sem merge
duplicado e sem bypass; o veredito anterior fica supersedido.
Ressincronização em união sem reversão sobre a main pós-#762:
mestre só a nota da VTX-097 sobre a main nova, diário uma
entrada `em andamento` ao lado da VTX-152, INDEX inalterado
pelo #762, frequência em união (327 registros, ids únicos,
linhas da main preservadas) e arquivos da main pós-#762 sem
reversão; ROADMAP fora do diff/paridade no gate qualidade.
Aguardando CI integral verde na nova HEAD final exata,
veredito citando a HEAD e merge com `merged=true`. Reuso e
pendência VTX-094 (Samuel) inalterados; só sintético, parcial
nomeada preservada, não concluída.

A main avançou outra vez durante o CI da HEAD
`2e7e6d340a4cbb8f350c1298cccd895d0572ab05` (CI integral 22/22
verde nessa HEAD): merge do PR #769 (VTX-162) levou a main a
`fe294d3cd425bef1d7147e614de50677c8e1f910`.
Ressincronização em união sem reversão sobre a main pós-#769:
mestre só a nota da VTX-097 sobre a main nova, diário uma
entrada `em andamento`, INDEX inalterado pelo #769, frequência
em união com ids únicos e arquivos da main pós-#769 sem
reversão (modo 100755 de `scripts/validar_dataset_fine_tuning.py`
preservado); ROADMAP fora do diff/paridade no gate qualidade.
Aguardando CI integral verde na nova HEAD final exata,
veredito citando a HEAD e merge com `merged=true`. Reuso e
pendência VTX-094 (Samuel) inalterados; só sintético, parcial
nomeada preservada, não concluída.

A main avançou outra vez durante o CI da HEAD
`7e0ffe3cd2c4197e5a3a5fb85471eb7ea74bdc6a` (CI integral 22/22
verde nessa HEAD): merge do PR #754 (VTX-292) levou a main a
`9df34f40851fa248125a49afbc233c5bc16e7cd3`.
Ressincronização em união sem reversão sobre a main pós-#754:
mestre só a nota da VTX-097 sobre a main nova, diário uma
entrada `em andamento`, INDEX inalterado pelo #754, frequência
em união com ids únicos e arquivos da main pós-#754 sem
reversão; ROADMAP fora do diff/paridade no gate qualidade.
Aguardando CI integral verde na nova HEAD final exata,
veredito citando a HEAD e merge com `merged=true`. Reuso e
pendência VTX-094 (Samuel) inalterados; só sintético, parcial
nomeada preservada, não concluída.

A main avançou outra vez (merge do PR #761 VTX-172 levou a
main a `594b7e08c2c425355432b4d7587732fdff7f2a58`; HEAD
anterior `62cb784fa59bc64dc0e39a067edee14847f9b735` com CI
integral 22/22 verde nessa HEAD exata). O comentário
7836385252 do revisor dedicado do ChatGPT aprovou essa HEAD
como parcial nomeada sem achado bloqueante, apontando só a
divergência com a main — reconciliado sem duplicar veredito
(0 reviews formais). Ressincronização em união sem reversão
sobre a main pós-#761 nesta revisão (rodada watchdog das
06:05 de 2026-12-18): mestre só a nota da VTX-097 sobre a
main nova (nota da VTX-172 preservada), diário uma entrada
`em andamento` ao lado da VTX-172, INDEX com a evidência da
VTX-097, frequência em união com ids únicos e linhas
originais preservadas (incluindo registro deste revisor) e
arquivos da main pós-#761 sem reversão; ROADMAP fora do
diff/paridade no gate qualidade. Declaração de reuso desta
revisão: backlog mestre/diário, evidência e INDEX da
VTX-097, registro canônico de frequência e comentários de
revisão anteriores, todos úteis para conferir status
parcial, dependência VTX-094 e trilha; lacuna: o gerador
vive no `vtx-acompanhamento` (PRs #28, #29 e #30 mesclados)
e não foi tocado aqui — variante fora da HEAD final vira
follow-up nomeado naquele repositório. Aguardando CI
integral verde na nova HEAD final exata, veredito citando a
HEAD e merge com `merged=true`, sem auto-merge nem bypass.
Pendência nomeada inalterada, dono Samuel: VTX-094, semana
de uso real e decisão continuar/pivotar antes de cliente ou
repositório real. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal, ou mudança administrativa;
só sintético. Parcial nomeada preservada, não concluída.
