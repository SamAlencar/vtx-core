# VTX-081 — follow-up de superfícies de destino

Data: 2026-12-18. Escopo exclusivo: VTX-081. Base do produtor:
main `c73e69ee980ff939655751236f98eaf789fcec2f`, que incorpora o
PR #751. Revisão independente sobre a main atual, com
sincronização em união sem reversão.

## Inspeção estática do produtor

A base já continha no contrato `_LINK_HTML` e em
`tests/test_vtx081_skills_arsenal.py` as famílias que motivaram
os PRs #744/#751: funções CSS de destino em atributos de
apresentação SVG e em atributos CSS genéricos; SMIL com atributo
de destino alternativo e funções de destino nos valores;
`xml:base`; `src()`; meta de imagem/URL nas duas ordens;
`handler` com namespace; e `xml-stylesheet`. O produtor registrou
uma matriz adicional de sondagens sintéticas como não executada,
sem declarar vulnerabilidade confirmada, porque o conector
GitHub não executa Ruff nem a suíte de testes.

## Matriz executada pelo revisor independente

O revisor executou a matriz registrada, só com dados sintéticos,
contra o contrato da main atual:

1. Comentários CSS entre os tokens do destino — **passava** e foi
   fechado neste PR: `url/**/(`, `u/**/rl(`, `@/**/import`,
   `image/**/set(`, `src/**/ (`, comentário em valores SMIL e
   comentário não fechado (`url/*(`). A forma decodificada agora
   remove comentários CSS antes de procurar o destino; a forma
   original segue conferida, então remover comentário só
   acrescenta detecção, nunca apaga destino já visível.
2. Escapes CSS em nome de função e de propriedade, inclusive
   escape hexadecimal com terminador — já falhava fechado.
3. Entidades HTML numéricas/hexadecimais em nome de atributo,
   delimitador, meta, SMIL, `handler` e `xml:base` — já falhava
   fechado.
4. Caixa, espaços, tabulação e quebra entre nome e `=` — já
   falhava fechado.
5. Instrução `xml-stylesheet` com espaços, aspas alternativas,
   quebra de linha e caixa alta — já falhava fechado.
6. SMIL com lista de valores separada, função de destino nos
   valores e `attributeName` de destino — já falhava fechado.
7. Meta com `itemprop`, nomes compostos e as duas ordens de
   `content` — já falhava fechado.
8. Controles de não sobrebloqueio preservados: apresentação
   `none`, `<style>` sem destino (inclusive com comentário),
   citação em `title`/`data-`/`aria-` (inclusive com comentário),
   SMIL de opacidade/transform, `xml:lang` e meta de
   descrição/título seguem permitidos.

Regressões sintéticas dos itens fechados e dos controles foram
acrescentadas ao mesmo contrato. Contrato 8/8 local em árvore
simulada com os arquivos reais da main; Ruff indisponível no
ambiente local do revisor, declarado — o lint roda no CI.

## Correção do CI vermelho

O `unittest` da HEAD do produtor falhava com um registro de
frequência inválido: o segmento
`registro/frequencia-acesso/2026-12-vtx-081.jsonl` trazia valores
fora dos enums do validador (`resultado`, tipo de lacuna, `ci` e
`uso`). O registro do produtor foi corrigido para os enums
vigentes e unido ao arquivo mensal, junto com o registro do
revisor; o segmento foi removido. Nenhum registro histórico foi
reescrito.

## Reconciliação e pendência

- VTX-081 permanece `aguardando`/parcial nomeada; nenhuma
  conclusão foi inferida.
- Pendência intacta: receitas das VTX-078, VTX-079 e VTX-080
  somente depois da coleta da VTX-076, até 2027-01-13; VTX-077
  cancelada não gera receita.
- ROADMAP não foi editado manualmente; status, título e
  entregável inalterados, paridade conferida pelo gate de
  qualidade do CI.
- Mestre e diário reconciliados em união sobre a main atual, sem
  apagar histórico e sem reverter a main.
- Reuso: foram consultados/reaproveitados
  `tests/test_vtx081_skills_arsenal.py`, `skills/README.md`,
  `backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
  `knowledge/ROADMAP.md` e o registro de frequência. Nenhuma
  skill, script ou template novo foi criado; a lacuna registrada
  é a pendência das receitas VTX-078/079/080.
- Frequência de acesso registrada em
  `registro/frequencia-acesso/2026-12.jsonl` (produtor e revisor).
- Somente dados sintéticos; sem custo, publicação externa,
  segredos, dados reais/pessoais ou mudanças administrativas.

## Reconfirmação do revisor da rodada das 04:35

O revisor corretor independente da rodada watchdog das 04:35
reconferiu a HEAD `7923a80806bb5b69daec0ad66f798c46b0c5e341`
sobre a main `0f72302e63d652527e9a1fc08fb3ffa131bbf3d2`
(behind 0, diff só os 5 arquivos do escopo, modos 100644,
etiqueta `precisa do Samuel`). O achado do comentário
7833491156 (registro de frequência fora do esquema e base
atrás da main) está reconciliado: o segmento inválido saiu,
produtor e revisor anterior estão no arquivo mensal com
enums vigentes (307 registros, ids únicos) e a branch foi
ressincronizada em união sobre a main pós-#755, com o CI
integral verde nessa HEAD, inclusive `unittest`.

Varredura limitada de variantes do mesmo mecanismo, só com
sintético, contra o contrato dessa HEAD: comentário duplo
entre letras, comentário com quebra, `@import/**/url(` e
`@import/**/"..."`, `image-/**/set(`, `-webkit-image-set(`,
`cross-/**/fade(url(...))`, escape ou entidade combinados
com comentário, comentário em SMIL `to`/`values`, atributo
sem aspas com comentário e comentário antes de `@import`
já falham fechado. Controles legítimos preservados:
citação em `title`/`data-`/`aria-`, `<style>` só com
comentário sem destino, apresentação `none` e cursor comum.
`cross-fade`/`element`/`paint` com identificador puro não
buscam destino externo (identificador puro é inválido em
`cross-fade`; `element`/`paint` referenciam elemento ou
worklet já registrado por script, que o contrato bloqueia)
e ficam como follow-up nomeado se a superfície mudar.
Sondagem local sintética e `py_compile` ok; Ruff
indisponível no ambiente local, declarado — lint no CI.
Parcial nomeada e pendência inalteradas.

## Follow-up do produtor da rodada das 05:20

Produtor da rodada watchdog das 05:20 de 2026-12-18, sobre a
main `78fc93c01f72d161b3c360f7e704241ddb957d06` (merge do
PR #768, posterior ao #767), sincronizado em união sobre
a main `1855947f47317d4145220477b2f956ea22c420f8` (merge
do PR #762) durante a produção, reavaliou o follow-up nomeado
`cross-fade`/`element`/`paint` com identificador puro, só
com dados sintéticos, contra o contrato dessa main:

1. Identificador puro não busca destino externo e segue
   permitido, sem sobrebloquear: `cross-fade` de gradientes,
   `element(#exemplo)`, `-moz-element(#exemplo)`,
   `paint(exemplo)`, `-webkit-canvas(exemplo)`, apresentação
   SVG `fill="paint(exemplo)"`/`fill="element(#exemplo)"` e
   SMIL com `values="paint(exemplo)"`. Identificador puro é
   inválido em `cross-fade`; `element`/`paint` referenciam
   elemento do documento ou worklet registrado por script,
   que o contrato já bloqueia. `cross-fade(url(...))` já
   falhava fechado.
2. Variantes do mesmo mecanismo que passavam e foram
   fechadas neste PR no mesmo validador fail-closed:
   `attr()` tipado como destino (`attr(data-x url)`,
   `attr(data-x type(<url>))`, `attr(data-x type(<image>))`)
   em atributo `style`, em `<style>`, em apresentação SVG e
   em valores SMIL, inclusive dentro de `cross-fade(...)` e
   `paint(...)` e com comentário/escape entre os tokens
   (`attr(data-x/**/url)`, `a/**/ttr(...)`, `\75rl`);
   `target-counter`/`target-text`/`target-content` de
   impressão com `attr(data-x)`; `expression()` e
   `AlphaImageLoader(src=...)` legados em atributo e em
   `<style>`; atributo `resource` (XForms) e
   `backgroundImage` (SMIL), inclusive SMIL mirando os dois
   em `attributeName`; e DTD/entidade/notação externa
   ancorada (`DOCTYPE`/`ENTITY`/`NOTATION` com
   `SYSTEM`/`PUBLIC` no início, após `>` ou em subconjunto
   interno), que um parser XML buscaria.
3. Controles legítimos preservados: `content:attr(title)`,
   `attr(data-x)` como texto e com reserva entre aspas,
   citação de `attr(data-x url)`/`expression(...)`/doctype
   externo em `title`/`data-` e em código inline,
   `data-resource`, `title="resource=exemplo"`,
   `<!DOCTYPE html>` sem identificador externo, entidade
   interna sem `SYSTEM`, meta `default-style` e referência
   `itemid`/`vocab` sem busca.

Regressões sintéticas dos itens fechados e dos controles
foram acrescentadas ao mesmo contrato. Contrato 8/8 local
em árvore simulada com os arquivos reais da main (receitas,
índice, backlog mestre/diário e arquivos ligados pelas
receitas; scripts citados como presença); Ruff indisponível
no ambiente local do produtor, declarado — o lint e a
suíte completa rodam no CI na HEAD exata. Não rodaram
localmente: Ruff, suíte completa do repositório e gerador
do ROADMAP (status, título e entregável inalterados, sem
edição manual; paridade pelo gate de qualidade do CI).

Reconciliação e reuso: VTX-081 permanece
`aguardando`/parcial nomeada, etiqueta `precisa do Samuel`;
mestre e diário de 2026-12-18 reconciliados com uma entrada
`aguardando`, sem apagar histórico. Pendência intacta:
receitas das VTX-078, VTX-079 e VTX-080 somente depois da
coleta da VTX-076, até 2027-01-13; VTX-077 cancelada não
gera receita. Foram consultados/reaproveitados
`tests/test_vtx081_skills_arsenal.py`,
`docs/evidencias/vtx-081-followup-superficies-2026-12-18.md`,
`skills/README.md` e as quatro receitas, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml`, `backlog/2026-12-17.yaml`,
`scripts/arsenal/INVENTARIO.md`, os documentos ligados pelas
receitas e `registro/frequencia-acesso/2026-12.jsonl` com seu
esquema. Nenhuma skill, script ou template novo foi criado;
a lacuna registrada é a pendência das receitas
VTX-078/079/080. Frequência de acesso do produtor
registrada em `registro/frequencia-acesso/2026-12.jsonl`.
Somente dados sintéticos; sem custo, publicação externa,
segredos, dados reais/pessoais ou mudanças administrativas.
Produtor não revisa nem mescla o próprio PR.

## Revisão independente do PR #771

Revisor corretor independente da rodada watchdog das 05:20 de
2026-12-18 reconfirmou a HEAD despachada
`d86527b5826cf6e5ca5ef31d364835e1eb1da119` sobre a main
`1855947f47317d4145220477b2f956ea22c420f8`, sem comentários
nem reviews (nenhum achado do revisor dedicado do ChatGPT
para reconciliar), e sincronizou em união sem reversão sobre
a main `9df34f40851fa248125a49afbc233c5bc16e7cd3` (merge do
PR #754, após o #769), que avançou durante a revisão
tocando só mestre/diário/frequência compartilhados e
arquivos das VTX-162/292. A sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu passando e fechou no mesmo
validador fail-closed: `attr(data-x <image>)` e
`attr(data-x image)` como tipo de destino (e
`type(<image-set>)`), `target/**/counter`/`target/**/text`/
`target/**/content` com comentário entre os tokens e SMIL
mirando atributo de destino com namespace
(`xf:resource`, `smil:backgroundImage`, `foo:href`).
Sobrebloqueios corrigidos sem afrouxar destino:
`content:attr(data-url)`/`attr(data-image)`/`attr(url)` como
texto (o tipo agora é o token após o nome do atributo), SMIL
mirando `data-resource`/`data-x`/`foo:opacity` (o valor de
`attributeName` é conferido inteiro) e entidade interna com
a palavra `system` ou comentário `system` no subconjunto
interno (o identificador externo agora exige
`SYSTEM`/`PUBLIC` logo após o nome declarado, seguido de
literal). Regressões sintéticas dos itens fechados e dos
controles foram acrescentadas ao mesmo contrato; frequência
do revisor em união com ids únicos; mestre só a linha
VTX-081, diário uma entrada `aguardando`, ROADMAP fora do
diff/paridade no gate qualidade. Ruff indisponível no
ambiente local do revisor, declarado — lint e suíte completa
no CI na HEAD final exata. Parcial nomeada e pendência
inalteradas: receitas VTX-078/079/080 somente após a coleta
da VTX-076, até 2027-01-13. Somente dados sintéticos; sem
A2/custo/publicação/segredo/dado real/mudança administrativa.

## Revisão independente da rodada das 06:05 do PR #771

Revisor corretor independente da rodada watchdog das 06:05 de
2026-12-18 reconfirmou a HEAD `65f8e4a3a152d9b4288fa23739c4d236eb580c04`
com CI integral verde (22/22) e a main
`594b7e08c2c425355432b4d7587732fdff7f2a58` (merge do PR #761),
15 commits à frente da base do PR, com conflito de integração.
O veredito técnico do revisor dedicado do ChatGPT, comentário
7836377744 nessa HEAD exata, foi favorável ao conteúdo como
parcial nomeada e bloqueou só a integração até a sincronização;
foi reconciliado sem duplicar veredito na mesma HEAD (0 reviews
formais). A sondagem limitada de variantes do mesmo mecanismo,
só com sintético, conferiu 24 variantes que devem recusar
(`attr()` tipado em caixa alta, `type( <url> )` espaçado,
`<url>` com fallback, namespace `*|` e `|`, comentário antes de
`type(<url>)`, `attr()` dentro de `image-set`, escape em
`target\-counter`, comentário em `expression`/`AlphaImageLoader`,
`resource`/`backgroundImage` com namespace e entidade,
`SYSTEM` com quebra de linha, `ENTITY`/`NOTATION` `PUBLIC`,
SMIL mirando `resource` espaçado/`backgroundimage` minúsculo e
`style` com `attr()` tipado, `target-counter` sem aspas,
`<image-set>` em `<style>` e dentro de `cross-fade`,
`type(<src>)`) e 12 controles legítimos (fallback textual
`"url"`, `attr()` de comprimento/texto, citação em `title`,
`data-resource`, doctype sem identificador externo, entidade
interna `system`, SMIL mirando `data-resource`/`foo:opacity`,
`paint`/`element` com identificador puro, meta
`default-style`): todas as variantes já falhavam fechadas e os
controles seguem aceitos, sem correção nova de código e sem
sobrebloqueio. Sincronização em união sem reversão sobre a main
`594b7e08`, ressincronizada em união sobre a main
`5b9dd48a0e9ee3dec20007f214d07475d59827f4` que avançou durante
a revisão (arquivos da VTX-097 e `knowledge/INDEX.md` da main
preservados): mestre só a linha VTX-081, diário uma entrada
`aguardando`, frequência em união com ids únicos (349 registros,
incluindo produtor, revisor da rodada das 05:20 e este revisor),
arquivos da VTX-172 da main preservados, ROADMAP fora do diff
(status/título/entregável inalterados; paridade pelo gate de
qualidade, sem edição manual). Declaração de reuso: foram
consultados/reaproveitados `tests/test_vtx081_skills_arsenal.py`,
esta evidência, `backlog/projeto.yaml`, `backlog/2026-12-18.yaml`
e `registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo foi criado; a lacuna
segue sendo as receitas VTX-078/079/080 após a coleta da
VTX-076. Ruff indisponível no ambiente local do revisor,
declarado; `py_compile` do contrato e a sondagem sintética
rodaram localmente, lint e suíte completa no CI na HEAD final
exata. Parcial nomeada e pendência inalteradas: receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13; VTX-077 cancelada sem receita. Somente dados
sintéticos; sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa.

## Follow-up do produtor da rodada das 08:05

Produtor da rodada watchdog das 08:05 de 2026-12-18, sobre a
main `552aa35ef89b7462810114c21637de0fc1dec657` (pacote
anterior PR #771 mesclado, nenhum PR VTX-081 aberto
reconfirmado antes de escrever), sondou variantes restantes
do mesmo mecanismo (destino CSS/`attr()` tipado/meta/PI
fail-closed), só com dados sintéticos, contra o contrato
dessa main. Passavam e foram fechadas neste PR no mesmo
validador, sem sobrebloquear legítimos:

1. `attr()` tipado com nome de atributo fora do padrão
   simples — com namespace (`attr(xlink:href url)`), com
   `--` (`attr(--destino url)`) ou começando por dígito
   (`attr(1destino url)`) — em atributo `style`, em
   `<style>` e em valores SMIL; e tipo `src` sem colchetes
   (`attr(data-x src)`), coerente com `type(<src>)` já
   recusado. O nome do atributo agora aceita essas grafias
   e o tipo é o token seguinte, então `attr(xlink:href)`,
   `attr(--titulo)`, `attr(1titulo)` e `attr(data-src)`
   como texto seguem permitidos.
2. Plural de impressão `target-counters(attr(data-x),page)`
   em atributo `style`, em `<style>` e em valores SMIL (o
   singular já falhava fechado). `leader()`/`string()` e
   fonte local (`src:local(...)`) seguem permitidos.
3. Instrução XML `<?xml-model href="...">` (inclusive com
   `schematypens` antes do `href`), irmã da
   `xml-stylesheet` já recusada.
4. Meta de destino fora da lista curta, nas duas ordens de
   `content`: `downloadUrl`/`installUrl`, `logo`/`photo`/
   `screenshot`, `primaryImageOfPage`, `associatedMedia`,
   `og:logo`, `og:see_also`, `article:author` e
   `msapplication-badge`/`-notification`/`-starturl` (com
   `polling-uri` no `content`). A conferência passou a
   reconhecer a palavra de destino (`image`/`url`/`logo`/
   `media`/`screenshot`) em qualquer posição do nome, sem
   bloquear meta de autor/criador, descrição, título,
   `og:site_name`, `theme-color`, `viewport` nem
   `msapplication-TileColor`/`-navbutton-color`.

Regressões sintéticas dos itens fechados (23 recusadas) e
dos controles (15 aceitos) foram acrescentadas ao mesmo
contrato; sondagem local sintética reproduziu os escapes
antes e a recusa depois, o teste de regressões passou
local em árvore simulada e `py_compile` ok. Ruff
indisponível no ambiente local do produtor, declarado —
lint e suíte completa rodam no CI na HEAD exata. Não
rodaram localmente: Ruff, suíte completa do repositório e
gerador do ROADMAP (status, título e entregável
inalterados, sem edição manual; paridade pelo gate de
qualidade do CI).

Reconciliação e reuso: VTX-081 permanece
`aguardando`/parcial nomeada, etiqueta `precisa do Samuel`;
mestre e diário de 2026-12-18 reconciliados com uma entrada
`aguardando`, sem apagar histórico. Pendência intacta:
receitas das VTX-078, VTX-079 e VTX-080 somente depois da
coleta da VTX-076, até 2027-01-13; VTX-077 cancelada não
gera receita. Foram consultados/reaproveitados
`tests/test_vtx081_skills_arsenal.py`,
`docs/evidencias/vtx-081-followup-superficies-2026-12-18.md`,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema.
Nenhuma skill, script ou template novo foi criado; a
lacuna registrada é a pendência das receitas
VTX-078/079/080. Frequência de acesso do produtor
registrada em `registro/frequencia-acesso/2026-12.jsonl`
em união, ids únicos. Somente dados sintéticos; sem
A2/custo/publicação externa/segredos/dados reais ou
pessoais/mudança administrativa. Produtor não revisa nem
mescla o próprio PR.

## Correção do revisor independente

Revisor corretor independente da rodada das 08:05 (não é o
produtor), sobre a HEAD despachada, sondou variantes
restantes do mesmo mecanismo só com dados sintéticos.
Passavam e foram fechadas neste PR no mesmo validador
fail-closed, sem sobrebloquear legítimos: `attr()` tipado
com nome de hífen simples (`attr(-destino url)`); instrução
de processamento qualquer com destino (`<?qualquer
href="...">`, `<?oxygen RNGSchema="...">`/`SCHSchema=`),
generalizando `xml-stylesheet`/`xml-model`; e meta de
destino `audio`/`video` (nas duas ordens de `content`),
`sameAs`, `mainEntityOfPage`, `significantLink`/`relatedLink`,
`license`, `canonical` e Dublin Core com ponto
(`DC.identifier`, `dcterms.relation`), generalizando a
palavra de destino no nome. Controles aceitos: meta de
descrição/palavras-chave, `og:type`, `<?xml version?>` sem
destino e `attr(data-x, texto)` como texto. Regressões
sintéticas novas (13 recusadas, 4 controles aceitos) no
mesmo contrato; sondagem local sintética reproduziu os
escapes antes e a recusa depois. Foram consultados/
reaproveitados `tests/test_vtx081_skills_arsenal.py`, esta
evidência, `backlog/projeto.yaml`, `backlog/2026-12-18.yaml`
e `registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo. VTX-081 permanece
`aguardando`/parcial nomeada; receitas VTX-078/079/080
somente após a coleta da VTX-076, até 2027-01-13. Somente
dados sintéticos; sem A2/custo/publicação/segredo/dado real
ou pessoal/mudança administrativa.

## Follow-up do produtor da rodada das 09:05

Produtor da rodada watchdog das 09:05 de 2026-12-18, sobre
a main `29a4b981bab19f9d48f86b37564389b77802c99f` (merge
do PR #780 reconfirmado; nenhum PR VTX-081 aberto antes de
produzir), sincronizado em união sem reversão sobre a
main `f74a9775db0e492239ffaa04adaca20398f334ce` (merge
do PR #778) que avançou durante a produção. Sondagem limitada de variantes restantes do
mesmo mecanismo, só com dados sintéticos, reproduziu 32
escapes do validador e os fechou no mesmo
`tests/test_vtx081_skills_arsenal.py` fail-closed, sem
sobreloquear legítimos:

1. Meta de destino de esquema fora da lista anterior, nas
   duas ordens de `content`: `mainEntity`, `subjectOf`,
   `citation`, `isBasedOn`, `archivedAt`,
   `exampleOfWork`, `workExample`, `isPartOf`, `hasPart`,
   `mentions`, `identifier`, `parentItem` (e
   `nextItem`/`previousItem` na mesma palavra de destino),
   além de `msapplication-task` (com `action-uri` no
   `content`) e `apple-itunes-app` (com `app-argument`).
2. Meta com prefixo de destino: `dc:source`,
   `dc:relation`, `dc:identifier`, `music:song`,
   `music:album`, `video:movie` e `video:series`
   (generalizando a palavra de destino após o prefixo,
   como `og:see_also`/`article:author` já recusados).
3. Destino RDFa/microdado fora de `meta`: `property`/
   `itemprop` de destino com `content` em qualquer
   elemento, nas duas ordens, e `<data>` com
   `itemprop`/`property` de destino e `value`, nas duas
   ordens.
4. Instrução de processamento qualquer com atributo de
   destino `url`/`uri`/`location`/`source`, generalizando
   `href`/`src`/`*schema=`.
5. SMIL mirando `ping` ou `handler`, generalizando a
   lista de atributos de destino do `attributeName`.

Controles aceitos: meta de autor/descrição/título/tipo,
`profile:first_name`, `article:section`,
`msapplication-window`, RDFa de título (`og:title`),
microdado de autor, `<data>` comum e com SKU,
`itemprop="name"`, `viewport`, `<?xml version?>` sem
destino e SMIL de opacidade. Regressões sintéticas novas
(32 recusadas, 9 controles novos aceitos; sondagem de 16
controles legítimos aceitos) no mesmo contrato; teste de
regressões passou local em árvore simulada e
`py_compile` ok. Ruff indisponível no ambiente local do
produtor, declarado — lint e suíte completa rodam no CI
na HEAD exata. Não rodaram localmente: Ruff, suíte
completa do repositório e gerador do ROADMAP (status,
título e entregável inalterados, sem edição manual;
paridade pelo gate de qualidade do CI; ROADMAP fora do
diff).

Reconciliação e reuso: VTX-081 permanece
`aguardando`/parcial nomeada, etiqueta `precisa do
Samuel`; mestre só a linha da VTX-081 e diário de
2026-12-18 com uma entrada `aguardando`, sem apagar
histórico. Pendência intacta: receitas das VTX-078,
VTX-079 e VTX-080 somente depois da coleta da VTX-076,
até 2027-01-13; VTX-077 cancelada não gera receita.
Foram consultados/reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema; nenhuma skill, script ou template novo foi
criado, e a lacuna registrada é a pendência das receitas
VTX-078/079/080. Frequência de acesso do produtor
registrada em `registro/frequencia-acesso/2026-12.jsonl`
em união, ids únicos. Somente dados sintéticos; sem
A2/custo/publicação externa/segredos/dados reais ou
pessoais/mudança administrativa. Produtor não revisa nem
mescla o próprio PR.

Revisão corretora independente do PR #788 (rodada watchdog
das 09:50 de 2026-12-18): HEAD despachada
`64c1d5c872a86856f4cb0cc18256067bcc2f7bed` com CI
`qualidade`/`ci-required` vermelhos e demais verdes, 0
comentários e 0 reviews, atrás da main
`52143742a758e62215da86b4c5b40d55e3471b6c` (merges dos
PRs #773/#783/#782/#792/#784/#786/#772/#785/#790, com `.gitleaksignore` para falsos
positivos sintéticos cross-branch). Sincronização em união sem reversão sobre
essa main, preservando arquivos e modos (todos `100644` no
conjunto sincronizado), mestre só a linha VTX-081, diário uma
entrada `aguardando`, frequência em união com ids únicos e
ROADMAP fora do diff, com paridade pelo gate de qualidade.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou no
mesmo validador fail-closed: valor de
`property`/`itemprop`/`name` com vários tokens ou espaço
inicial (`og:title og:image`, `name image`, `author url`,
nas duas ordens e em `<data>`), propriedade de destino
restante (`seeAlso`, `about`, `isDefinedBy`,
`foaf:homepage`/`depiction`/`page`, `dc:coverage`,
`schema:about`), portador de valor de microdado (`time` com
`datetime`, `meter`/`progress`/`input` com `value`, `data`
com prefixo com sublinhado, elemento com sublinhado),
`http-equiv` `Link`/`Content-Location` e instrução de
processamento com `target`/`file`/`path`/`link`, sem
sobreloquear valor multi-token legítimo
(`og:title og:description`, `name description`), data de
publicação, avaliação, `Content-Type`, `foaf:name`, SKU nem
`itemid`/`vocab` (identificadores, controle já estabelecido).
Regressões sintéticas novas (29 recusadas,
9 controles aceitos); teste de regressões local
em árvore simulada e `py_compile`/YAML ok; ruff indisponível
local, declarado — lint e suíte completa no CI na HEAD
final exata.

Declaração de reuso do revisor: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo, e a lacuna segue a
pendência nomeada. VTX-081 permanece `aguardando`/parcial
nomeada, etiqueta `precisa do Samuel`; receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13. Somente sintético; sem A2/custo/publicação/
segredo/dado real ou pessoal/mudança administrativa.

Continuação da revisão corretora independente do PR #788
(rodada watchdog das 11:35 de 2026-12-18): HEAD despachada
`a41acf1330de09f8bf03459c2d19f0df58166a37` sobre a main
`52143742a758e62215da86b4c5b40d55e3471b6c` (merge do
PR #790, atrás 0, diff só os 5 arquivos do escopo, etiqueta
`precisa do Samuel` mantida), CI vermelho só em
`unittest`/`ci-required` (20 verdes) por falha do sandbox
VTX-147 na main (`ponto de montagem ou outro sistema de
arquivos na cópia`, fora deste diff, mesmo flake já
registrado); comentários/reviews anteriores reconciliados
sem duplicar veredito (veredito do revisor anterior na HEAD
`5f38407944ee29180cf00283e8016cd0047cf301`, supersedido
pelas ressincronizações pós-#785/#790, e review pendente de
sincronização do revisor dedicado na HEAD do produtor).

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou
no mesmo validador fail-closed: `location`/`distribution`/
`coverage`/`monetization` de esquema (inclusive
`spatialCoverage`, `schema:location` e `<data>`), recurso
Dublin Core (`dc:hasPart`, `dcterms:replaces`/`requires` e
afins), `foaf:*Homepage` (`workplaceHomepage`), propriedade
com dois-pontos inicial (`:og:image`), `http-equiv` de
política com destino (`Content-Security-Policy` com
`report-uri`, `P3P` com `policyref`, `Report-To`), instrução
de processamento com `systemId`/`publicId`/`base`/`ref`/
`include`/`import`/`document` e SMIL mirando `content`/
`datetime`, sem sobrebloquear nome de entidade
(`provider`/`author`), localidade (`addressLocality`),
`Cache-Control`, `generator`, `Content-Type` nem
`itemid`/`vocab`. Regressões sintéticas novas (23 recusadas,
4 controles aceitos); teste de regressões local em árvore
simulada ok, `py_compile` ok, ruff indisponível local
declarado — lint e suíte completa no CI na HEAD final
exata. ROADMAP fora do diff, paridade pelo gate de
qualidade (status/título/entregável inalterados).

Declaração de reuso desta continuação: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo, e a lacuna segue a
pendência nomeada. Frequência deste revisor registrada em
união, ids únicos. VTX-081 permanece `aguardando`/parcial
nomeada, etiqueta `precisa do Samuel`; receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13. Somente sintético; sem A2/custo/publicação/
segredo/dado real ou pessoal/mudança administrativa.

Redespacho da revisão corretora independente do PR #788
(rodada watchdog das 12:05 de 2026-12-18): HEAD despachada
`8c4602d47b7347e13aa2ec163e6b2b11bdf50c84` sobre a main
`0d93ed63bf34bf7c682987662507b2fdebb7cd93` (merge do
PR #794), CI integral 22/22 verde nessa HEAD, etiqueta
`precisa do Samuel` mantida, 1 comentário e 1 review
anteriores reconciliados sem duplicar veredito (veredito na
HEAD `5f38407944ee29180cf00283e8016cd0047cf301`, supersedido
pelas ressincronizações e pela correção da rodada das 11:35,
e review pendente de sincronização na HEAD do produtor).
A main avançou com o merge do PR #795
(`57c767d69037b43953cd369a0a86d49d6e46835f`); sincronização
em união sem reversão sobre essa main, preservando arquivos
e modos, mestre só a nota da VTX-081, diário uma entrada
`aguardando`, frequência em união com ids únicos e ROADMAP
fora do diff, com paridade pelo gate de qualidade
(status/título/entregável inalterados).

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou no
mesmo validador fail-closed: forma prefixada das palavras de
destino (`schema:mainEntity`/`citation`/`media`/`thumbnail`/
`photo`/`screenshot`/`mentions`/`archivedAt`/`encoding`,
`foaf:thumbnail`/`img`, inclusive em `<data>`), relação de
destino sem prefixo (`partOfSeries`/`memberOf`/`inAlbum`/
`conformsTo`/`replaces`/`requires`/`references`/
`isReplacedBy`), nome de destino (`webhook`/`callback`/
`redirect`/`endpoint`/`destination`), RDFa `rel`/`rev` com
`content`, `http-equiv` `Reporting-Endpoints`, instrução de
processamento com atributo de destino restante
(`destination`/`endpoint`/`resource`/`data`/`action`/
`manifest`/`srcset`/`ping`) e SMIL com namespace
(`svg:animate`, `x:set`) ou mirando `srcset`, sem
sobreloquear `schema:name`/`description`, `dc:title`,
`rel="author"`, SMIL de opacidade com namespace, instrução
de processamento sem destino, `participant` nem
`department`. Regressões sintéticas novas (39
recusadas, 8 controles aceitos); teste de
regressões local em árvore simulada ok, `py_compile`/YAML
ok, ruff indisponível local declarado — lint e suíte
completa no CI na HEAD final exata.

Declaração de reuso deste redespacho: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo, e a lacuna segue a
pendência nomeada. Frequência deste revisor registrada em
união, ids únicos. VTX-081 permanece `aguardando`/parcial
nomeada, etiqueta `precisa do Samuel`; receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13. Somente sintético; sem A2/custo/publicação/
segredo/dado real ou pessoal/mudança administrativa.

Redespacho da revisão corretora independente do PR #788
(rodada watchdog das 12:35 de 2026-12-18): HEAD despachada
`445c8994da9f2a4c5d92d29ae18f93bb8b273545` sobre a main
`a253d10608366eb266bad5460719ccaba9008681` (merge do
PR #789), CI integral 22/22 verde nessa HEAD, etiqueta
`precisa do Samuel` mantida, 1 comentário e 1 review
anteriores reconciliados sem duplicar veredito (veredito na
HEAD `5f38407944ee29180cf00283e8016cd0047cf301`, supersedido
pelas ressincronizações e correções das rodadas seguintes, e
review pendente de sincronização na HEAD do produtor).
A main avançou com o merge do PR #799
(`fe59f4d6ab0248050385d9e7b21074c57b41a85f`); sincronização
em união sem reversão sobre essa main, preservando arquivos
e modos, mestre só a nota da VTX-081, diário uma entrada
`aguardando`, frequência em união com ids únicos e ROADMAP
fora do diff, com paridade pelo gate de qualidade
(status/título/entregável inalterados).

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou no
mesmo validador fail-closed: separador restante entre tokens
de `property`/`itemprop`/`name`/`rel`/`rev`
(`og:title,og:image`, `og:title;og:image`, `name|image`,
`name/image`, prefixo `.og:image`/`/og:image`, nas duas
ordens e em `<data>`), dois-pontos codificado como entidade
no valor (`og&#58;image`, `og&colon;image`,
`og&#x3a;image`), destino restante (`target`/
`potentialAction` inclusive prefixado, `twitter:site`/
`creator`, `al:android:package`), `http-equiv` de
relatório/cookie (`Set-Cookie`, `Expect-CT`,
`Public-Key-Pins`, `NEL`), instrução de processamento com
`catalog`/`stylesheet` e SMIL com elemento hifenizado
(`svg-animate`) ou mirando manipulador de evento
(`attributeName="onclick"`/`onload`), sem sobreloquear
`og:title,og:description`, `name;description`,
`og:site_name`, palavras-chave, SMIL de opacidade
hifenizado nem instrução de processamento sem destino.
Regressões sintéticas novas (26 recusadas, 6 controles
aceitos); teste de regressões local em árvore simulada ok,
`py_compile`/YAML ok, ruff indisponível local declarado —
lint e suíte completa no CI na HEAD final exata.

Declaração de reuso deste redespacho: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema;
nenhuma skill, script ou template novo, e a lacuna segue a
pendência nomeada. Frequência deste revisor registrada em
união, ids únicos. VTX-081 permanece `aguardando`/parcial
nomeada, etiqueta `precisa do Samuel`; receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13. Somente sintético; sem A2/custo/publicação/
segredo/dado real ou pessoal/mudança administrativa.

Ressincronização em união pós-#802 sem reversão: a HEAD
intermediária `73588204b31c7b5d3a58ccd341c1a89b9e9d1c87`
fechou CI integral 22/22 verde antes de a main avançar com
o merge do PR #802 (`26c864ac4e06f547fd979dd8e13a3c9a73f64303`);
arquivos e modos do merge preservados, mestre só a nota da
VTX-081, diário uma entrada `aguardando`, frequência em
união com ids únicos, ROADMAP fora do diff. VTX-081 segue
`aguardando`/parcial nomeada; somente sintético.

CI da HEAD ressincronizada: `qualidade`/`ci-required`
vermelhos só pelo Gitleaks no histórico completo (1 achado),
falso positivo cross-ref do commit do produtor do PR #804
(`2687a27f88cda90485fedf6869a0aa41ad307bff`, SHA público da
main citado na evidência da VTX-187, regra
`sourcegraph-access-token`), que derrubava o gate de todos
os PRs abertos; fingerprint exato adicionado ao
`.gitleaksignore` neste PR, sem afrouxar regra alguma e sem
valor real. Demais checks verdes nessa HEAD.

## Redespacho da revisão corretora — rodada das 13:50

Reconfirmação pela API: HEAD despachada `eed92035` sobre a
main `26c864ac` (merge do PR #802), atrás 0, diff só os 6
arquivos do escopo, etiqueta `precisa do Samuel`, status
`aguardando` preservado; CI com 20 verdes e
`qualidade`/`ci-required` vermelhos só pelo Gitleaks no
histórico completo (1 achado cross-ref, demais jobs do
gate verdes, inclusive ROADMAP por paridade). Comentário
de veredito anterior em HEAD superada e review antiga
reconciliados sem duplicar veredito nem merge.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (44 casos), reproduziu escapes e os fechou no
mesmo validador fail-closed: separador restante entre
tokens de `property`/`itemprop`/`name`/`rel`/`rev`
(`nome+image`, `nome#image`, `nome~image`, `nome*image`,
`nome=image`, `nome@image`, `nome%image`, `nome!image`,
`nome?image`, `nome(image` e prefixo `+og:image`,
`#og:image`, `~og:image`, `*og:image`), `http-equiv` de
origem/serviço alternativo (`Alt-Svc`,
`Access-Control-Allow-Origin`, `Timing-Allow-Origin`,
`Permissions-Policy`), instrução de processamento com
`host`/`origin`/`server`/`feed`/`service`/`remote`/
`proxy`/`mirror`/`upstream`/`address`, relação de esquema
restante (`isRelatedTo`/`isSimilarTo`/`additionalType`/
`parentOrganization`/`subOrganization`/`successorOf`/
`predecessorOf`) e `fb:app_id`/`twitter:domain`, sem
sobreloquear `nome+descricao`, `og:title+og:description`,
`name#description`, `+og:title`, `X-Content-Type-Options`,
`Referrer-Policy`, marca nem `twitter:card`. Regressões
sintéticas novas (37 recusadas, 8 controles aceitos);
teste de regressões local em árvore simulada verde,
`py_compile` ok, ruff indisponível local declarado (lint
no CI). Fingerprint exato do falso positivo cross-ref do
commit de redespacho do PR #804 também registrado no
`.gitleaksignore`, sem afrouxar regra.

Declaração de reuso deste redespacho: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
`registro/frequencia-acesso/2026-12.jsonl` com seu esquema
e `.gitleaksignore`; nenhuma skill, script ou template
novo, e a lacuna segue a pendência nomeada. Frequência
deste revisor registrada em união, ids únicos. VTX-081
permanece `aguardando`/parcial nomeada, etiqueta `precisa
do Samuel`; receitas VTX-078/079/080 somente após a coleta
da VTX-076, até 2027-01-13. Somente sintético; sem
A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Redespacho da revisão corretora — rodada das 14:20

Reconfirmação pela API: HEAD despachada
`5892f61925e7b888f0434dd4ecf5596aa02f60ef` sobre a main
`26c864ac` (merge do PR #802), atrás 0, diff só os 6
arquivos do escopo, etiqueta `precisa do Samuel`, status
`aguardando` preservado; CI com 19 verdes e
`unittest`/`qualidade`/`ci-required` vermelhos —
`unittest` por sandbox/mountinfo fora do escopo VTX-081
(9 falhas de montagem no runner) e `qualidade` só pelo
Gitleaks no histórico completo (1 achado cross-branch,
fora deste diff). Comentário de veredito anterior em HEAD
superada e review antiga reconciliados sem duplicar
veredito nem merge; `.gitleaksignore` não tocado neste
redespacho.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (40 casos), reproduziu escapes e os fechou no
mesmo validador fail-closed: separador restante entre
tokens de `property`/`itemprop`/`name`/`rel`/`rev`
(`nome^image`, `nome&image`, `nome$image` e prefixo
`^og:image`/`$og:image`), `http-equiv` de política/origem
restante (`Document-Policy`, `Clear-Site-Data`,
`Cross-Origin-Opener-Policy`,
`Cross-Origin-Embedder-Policy`,
`Cross-Origin-Resource-Policy`,
`Service-Worker-Allowed`, `Origin-Agent-Cluster`),
instrução de processamento com
`domain`/`site`/`portal`/`gateway`/`notify`/`issuer`/
`audience`/`subscriber`, relação
`translationOfWork`/`workTranslation` e identificador
`fb:pages`/`fb:admins`/`al:ios:app_store_id`, sem
sobreloquear `nome^descricao`,
`og:title^og:description`, `Content-Language`,
`X-UA-Compatible`, avaliação, patrocinador nem
`twitter:card`. Regressões sintéticas novas (25
recusadas, 6 controles aceitos); teste de regressões
local em árvore simulada verde, `py_compile` ok, ruff
indisponível local declarado (lint no CI).

Declaração de reuso deste redespacho: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema; nenhuma skill, script ou template novo, e a
lacuna segue a pendência nomeada. Frequência deste
revisor registrada em união, ids únicos. VTX-081
permanece `aguardando`/parcial nomeada, etiqueta
`precisa do Samuel`; receitas VTX-078/079/080 somente
após a coleta da VTX-076, até 2027-01-13. Somente
sintético; sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Drenagem pós-gitleaks — revisor corretor

Reconfirmação pela API: HEAD `8dc5d17f` sobre a main
`26c864ac`, etiqueta `precisa do Samuel`, status
`aguardando` preservado, 1 veredito anterior em HEAD
superada e 1 review antiga reconciliados sem duplicar.
O PR #805 mesclou o conserto do gitleaks cross-branch
(main `0eee229e`, só os 2 fingerprints exatos dos falsos
positivos sobre SHA público de commit). Sincronização em
união sem reversão sobre essa main: `.gitleaksignore`
igual ao da main (fingerprints obsoletos da branch fora,
os 2 da main mantidos, sem afrouxar regra), evidência e
`knowledge/INDEX.md` da main preservados, frequência em
união ids únicos.

Sondagem limitada de variantes do mesmo mecanismo, só
com sintético (cerca de 40 casos), reproduziu escapes e
os fechou no mesmo validador fail-closed: instrução de
processamento com `return`/`reply`/`recipient` e
identificador `fb:profile_id`/`twitter:site:id`/
`twitter:creator:id`, sem sobrebloquear
`profile:first_name`, `Cache-Control`, `Referrer-Policy`
(controles estabelecidos), `Content-Type` nem
`twitter:card`. Regressões sintéticas novas (6
recusadas; controles já existentes cobrem o
não-sobreloqueio); sondagem direta do validador e
`py_compile`/YAML/JSONL locais, ruff indisponível local
declarado (lint no CI).

Declaração de reuso desta drenagem: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
`.gitleaksignore` da main e
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema; nenhuma skill, script ou template novo, e a
lacuna segue a pendência nomeada. Frequência deste
revisor registrada em união, ids únicos. VTX-081
permanece `aguardando`/parcial nomeada, etiqueta
`precisa do Samuel`; receitas VTX-078/079/080 somente
após a coleta da VTX-076, até 2027-01-13. Somente
sintético; sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Rodada das 15:35 — revisor corretor (drenagem)

Reconfirmação pela API: HEAD `2a5d5572` sobre a main
`9e486510` (merge do PR #793), atrás 0, CI integral
22/22 verde, etiqueta `precisa do Samuel`, status
`aguardando` preservado; veredito anterior em HEAD
superada e review antiga reconciliados sem duplicar.
Entre o veredito nesta HEAD e o merge, a main avançou
com o merge do PR #787 (`bbb5e973`), gerando conflito
só nos arquivos compartilhados. Sincronização em união
sem reversão sobre essa main: diário com as entradas
das duas tarefas, mestre só a nota da VTX-081 (a nota
da VTX-162 da main preservada), frequência em união
ids únicos sem perda, arquivos da VTX-162 da main
preservados com modos (validador `100755`),
`.gitleaksignore` igual ao da main e fora do diff.
Sem correção nova de código nem sondagem reaberta: a
correção do revisor anterior já estava na HEAD
despachada e nenhum achado bloqueante ou vermelho foi
encontrado. Novo veredito na HEAD final exata após CI
integral verde, reconciliando o veredito da HEAD
anterior sem duplicar merge.

Declaração de reuso desta rodada: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema; nenhuma skill, script ou template novo, e a
lacuna segue a pendência nomeada. Frequência deste
revisor registrada em união, ids únicos. VTX-081
permanece `aguardando`/parcial nomeada, etiqueta
`precisa do Samuel`; receitas VTX-078/079/080 somente
após a coleta da VTX-076, até 2027-01-13. Somente
sintético; sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Rodada das 16:35 — revisor corretor (drenagem)

Reconfirmação pela API: HEAD `2d72e870` sobre a main
`32520d2a` (merge do PR #797), atrás 0, CI integral
22/22 verde, etiqueta `precisa do Samuel`, status
`aguardando` preservado; 2 vereditos anteriores em
HEADs superadas e 1 review antiga reconciliados sem
duplicar. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético (cerca de 50 casos),
reproduziu escapes e os fechou no mesmo validador
fail-closed: separador tipográfico/de largura total
entre tokens de `property`/`itemprop`/`name`/`rel`/`rev`
e prefixo (`nome·image`, `nome•image`, `nome—image`,
`nome–image`, `og：image`, `nome／image`, `nome｜image`,
crase, `<`/`>`), `http-equiv` `Onion-Location`/
`Feature-Policy`/`Strict-Transport-Security`/
`X-Frame-Options`/`Access-Control-Allow-*`/
`Origin-Trial`, instrução de processamento com
`route`/`channel`/`queue`/`topic`/`stream`/`socket`/
`connection`/`listener`/`consumer`/`checkout`/
`payment`/`login`/`account` e meta de mapa/reserva/
contato (`hasMap`/`map`/`contactPoint`/`booking`/
`offers`/`breadcrumb`/`webPage`/`containedInPlace`/
`containsPlace`/`venue`/`telephone`/`email`, inclusive
prefixado), sem sobrebloquear `nome·descricao`,
`og:title·og:description`, `default-style` (controle
estabelecido), `Content-Type`/`Content-Language`,
`Cache-Control`, `Referrer-Policy`, avaliação,
patrocinador, provedor, localidade nem autor/descrição.
Regressões sintéticas novas (44 recusadas, 4 controles
novos; sondagem direta 44/44 recusadas e 24/24
controles aceitos); `py_compile`/YAML/JSONL locais,
ruff indisponível local declarado (lint no CI).

Declaração de reuso desta rodada: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema; nenhuma skill, script ou template novo, e a
lacuna segue a pendência nomeada. Frequência deste
revisor registrada em união, ids únicos. VTX-081
permanece `aguardando`/parcial nomeada, etiqueta
`precisa do Samuel`; receitas VTX-078/079/080 somente
após a coleta da VTX-076, até 2027-01-13. Somente
sintético; sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Rodada das 17:05 — revisor corretor (drenagem)

Reconfirmação pela API: HEAD despachada `5ee7be84`
atrás da main `e56e18d7` (merge do PR #798), merge-base
`32520d2a`, etiqueta `precisa do Samuel`, status
`aguardando` preservado; 2 vereditos anteriores em
HEADs superadas e 1 review antiga reconciliados sem
duplicar. CI na HEAD despachada 17/22 verde; vermelhos
`web-gerado`, `lint-markdown` e `npm audit
(scripts/markdownlint)` por falha de conexão do runner
ao clonar (infraestrutura, sem relação com o diff),
`qualidade` pelo Gitleaks de histórico completo
(cross-branch, nenhum valor reproduzido) e
`ci-required` por consequência. Ressincronização em
união sem reversão sobre a main atual: arquivos do
merge #798 preservados, `.gitleaksignore` da main como
está (fingerprints obsoletos da branch fora), mestre
só a nota da VTX-081, diário uma entrada `aguardando`,
frequência em união (480 registros, ids únicos, linhas
em branco da sincronização anterior removidas),
ROADMAP fora do diff, paridade pelo gate de qualidade.

Sondagem limitada de variantes do mesmo mecanismo, só
com sintético (cerca de 50 casos), reproduziu escapes
e os fechou no mesmo validador fail-closed: separador
tipográfico restante entre tokens de
`property`/`itemprop`/`name`/`rel`/`rev` e prefixo
(aspas angulares e tipográficas, reticências, adaga,
seção, parágrafo e largura total restante), `http-equiv`
`X-DNS-Prefetch-Control`/`X-XSS-Protection`/
`X-Permitted-Cross-Domain-Policies`/`X-Robots-Tag`/
`Content-Disposition`/`WWW-Authenticate`/
`Proxy-Authenticate`/`Set-Cookie2`/`Frame-Options`,
instrução de processamento com `form`/`submit`/
`upload`/`download`/`fetch`/`connect`/`subscribe`/
`publish`/`forward`/`relay`/`bridge`/`broker` e meta
de geo/identificador (`geo`/`address`/`openingHours`/
`latitude`/`longitude`/`postalCode`/`streetAddress`/
`hasMenu`/`isbn`/`issn`/`doi`/`gtin`, inclusive
prefixado), sem sobrebloquear `nome«descricao`,
`geography`, `doing`, `addressLocality`,
`X-Content-Type-Options`, `default-style` (controle
estabelecido), avaliação, patrocinador nem
autor/descrição. Regressões sintéticas novas (54
recusadas, 4 controles novos); sondagem direta das
classes escolhidas sem escape restante e controles
aceitos; `py_compile`/YAML/JSONL locais, ruff
indisponível local declarado (lint no CI).

Declaração de reuso desta rodada: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema e `.gitleaksignore` da main; nenhuma skill,
script ou template novo, e a lacuna segue a pendência
nomeada. Frequência deste revisor registrada em união,
ids únicos. VTX-081 permanece `aguardando`/parcial
nomeada, etiqueta `precisa do Samuel`; receitas
VTX-078/079/080 somente após a coleta da VTX-076, até
2027-01-13. Somente sintético; sem
A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa. ROADMAP fora do diff,
paridade pelo gate de qualidade.

## Rodada das 18:20 — revisor corretor (drenagem)

Reconfirmação pela API: HEAD despachada `acf2a922`
sobre a main anterior `e56e18d7`, etiqueta
`precisa do Samuel`, status `aguardando` preservado;
2 vereditos anteriores em HEADs superadas e 1 review
antiga reconciliados sem duplicar. CI na HEAD
despachada 20/22 verde; só `qualidade`/`ci-required`
vermelhos pelo Gitleaks de histórico completo
(cross-branch, nenhum valor reproduzido). A main
atual `38f59bf0` (merge do PR #796) trouxe os 10
fingerprints exatos que desbloqueiam o gate.
Ressincronização em união sem reversão sobre essa
main: arquivos do merge #796 preservados,
`.gitleaksignore` da main como está (fingerprints
obsoletos da branch fora), mestre só a nota da
VTX-081, diário uma entrada `aguardando`, frequência
em união (494 registros, ids únicos), ROADMAP fora
do diff, paridade pelo gate de qualidade.

Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, fechou no mesmo validador
fail-closed: separador tipográfico/largura total
restante entre tokens e prefixo (aspas baixas,
permil, primo, exclamação/interrogação invertidas,
multiplicação, seta e largura total restante),
`http-equiv` de autenticação/proxy/origem restante
(`Authentication-Info`, `Proxy-Authentication-Info`,
`Sec-WebSocket-*`, `Upgrade`, `Via`, `Forwarded`,
`X-Forwarded-*`, `X-Real-IP`, `X-Original-URL`,
`Authorization`, `Cookie`, `Host`, `Origin`,
`Referer`), instrução de processamento com
destino/credencial restante (`canonical`,
`permalink`, `auth`, `token`, `credential`,
`session`, `cookie`, `protocol`, `scheme`, `query`,
`fragment`, `email`, `telephone`, `contact`,
`wallet`) e meta de vínculo/lugar restante
(`alumniOf`, `worksFor`, `affiliation`,
`birthPlace`, `deathPlace`, `place`, inclusive
prefixada), sem sobrebloquear `nome‚descricao`,
`placeholder`, `Vary`, `Retry-After`, avaliação,
patrocinador nem autor/descrição. Regressões
sintéticas novas (51 recusadas, 6 controles);
YAML/JSONL locais, ruff e suíte local não executados
nesta rodada (lint e testes no CI na HEAD exata).

Declaração de reuso desta rodada: reaproveitados
`tests/test_vtx081_skills_arsenal.py`, esta evidência,
`backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
`registro/frequencia-acesso/2026-12.jsonl` com seu
esquema e `.gitleaksignore` da main; nenhuma skill,
script ou template novo, e a lacuna segue a pendência
nomeada. Frequência deste revisor registrada em
união, ids únicos. VTX-081 permanece
`aguardando`/parcial nomeada, etiqueta
`precisa do Samuel`; receitas VTX-078/079/080 somente
após a coleta da VTX-076, até 2027-01-13. Somente
sintético; sem A2/custo/publicação/segredo/dado real
ou pessoal/mudança administrativa. ROADMAP fora do
diff, paridade pelo gate de qualidade.

Ressincronização pós-#806: a main avançou para
`70af4e3a` (merge do PR #806, fingerprints do
Gitleaks cross-branch) entre o veredito na HEAD
`b1ba66a7` (CI integral 22/22 verde) e o merge,
que foi recusado por conflito; a branch foi
ressincronizada em união sem reversão sobre a main
atual (`.gitleaksignore` da main como está, mestre
só a nota da VTX-081, diário uma entrada
`aguardando`, frequência em união ids únicos,
ROADMAP fora do diff), sem correção nova nem
ampliação de escopo, para CI integral verde na HEAD
final exata, novo veredito nessa HEAD e merge como
parcial nomeada.
