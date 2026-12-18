# Evidência — VTX-081: links sem resolver antes de conferir (parcial)

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
`skills/`. Base: main `01c66b97`. Sem A2 executado, custo,
publicação, segredo ou dado real ou pessoal; só sintético.
Produtor não mescla nem revisa o próprio PR. Classe de risco:
sensível (skill de ferramenta de agente) — PR com etiqueta
"precisa do Samuel", CI verde e revisão independente na HEAD
exata, conforme a porta para produção.

## Aceite e reverificação

Backlog mestre (`backlog/projeto.yaml`): VTX-081, "Skills: receitas
curtas que usam o arsenal de scripts", status `aguardando`,
entregável `skills/`, dependências VTX-077 (cancelada), VTX-078,
VTX-079 e VTX-080 — os três últimos dependem da coleta da VTX-076
até 2027-01-13, que não foi antecipada. Diário de 2026-12-17: uma
entrada `aguardando`. ROADMAP lista a VTX-081 (item 32). As quatro
receitas dos scripts existentes e os dois endurecimentos do
contrato já estão mesclados; nenhuma receita nova pode fechar
nesta rodada sem documentar comando de script inexistente.

## Lacuna reproduzida (sintético)

A frente do ChatGPT sondou e o produtor reverificou na main atual,
só com sintético: `_validar_links`, em
`tests/test_vtx081_skills_arsenal.py`, fazia
`(base / alvo).resolve()` antes de conferir os componentes do
caminho. Resolver primeiro apaga o link simbólico interno — o que
aponta para dentro do próprio repositório — e a checagem de
componentes sobre o caminho já resolvido nunca o vê. Réplica
isolada do padrão vigente, em árvore sintética, aceitou os três
casos: link por diretório simbólico interno
(`atalho/alvo.md`), link para arquivo simbólico interno
(`atalho.md`) e link que atravessa o atalho e volta com `..`
(`atalho/../docs/alvo.md`). Link simbólico para fora já falhava,
porque o caminho resolvido saía do repositório; o interno, não.

## Correção

- `_validar_links` caminha os componentes como escritos, sem
  `resolve()` antes: pilha lexical a partir da base (também
  conferida segmento a segmento), `..` só sobe dentro da pilha e
  qualquer segmento link simbólico — diretório, arquivo final ou
  antes de um `..` — falha fechado, no mesmo padrão que
  `_validar_comando` já usava para o caminho do script.
- Variantes do mesmo mecanismo fechadas junto: alvo
  percent-encoded (`%2e%2e/...`, que o renderizador decodifica),
  fragmento ou consulta (`arquivo.md#secao`, `arquivo.md?x=1`),
  segmento vazio (`a//b.md`) e arquivo final com mais de um nome
  (hardlink, `st_nlink > 1`), que apontaria para conteúdo fora do
  caminho conferido sem ser link simbólico.
- Regressões sintéticas no próprio contrato (árvore temporária
  com atalho interno de diretório e de arquivo, volta com `..`,
  subida e reentrada pelo atalho, percent-encoded, fragmento,
  consulta e hardlink), mantendo aceito o link relativo real.
- Regra registrada em `skills/README.md`; mestre e diário de
  2026-12-17 reconciliados (uma entrada, `aguardando` preservado);
  registro de frequência do produtor.

## Evidência executada

- Conferência pela API antes de escrever: main `01c66b97`
  (merge do PR #720/VTX-154), avançando para `52e0de70` com o
  merge do PR #722/VTX-062 durante a produção, sem tocar os
  arquivos deste escopo (shas conferidos idênticos); abertos os
  PRs #721 (VTX-030), #723 (VTX-227) e #724 (VTX-062), áreas
  disjuntas não tocadas; nenhum PR da VTX-081.
- Reprodução sintética do padrão vigente: 3/3 casos de link
  simbólico interno passavam antes da correção.
- Lógica nova executada localmente em harness sintético isolado
  (função extraída do arquivo editado, árvore temporária):
  16/16 casos — links reais aceitos; atalho interno de diretório
  e de arquivo, volta com `..`, saída do repositório,
  percent-encoded, fragmento, consulta, inexistente, diretório,
  vazio, segmento vazio e hardlink recusados.
- YAML do mestre e do diário validados localmente; uma única
  entrada da VTX-081 em cada um, `aguardando`; frequência com
  240 registros e ids únicos.
- Ruff indisponível no ambiente do produtor (declarado) e suíte
  completa não rodada localmente; a CI integral do PR, na HEAD
  exata, é a evidência de lint e suíte, conferida pelo revisor.
- ROADMAP: status (`aguardando`), título e entregável não mudam,
  portanto o gerador oficial produz o mesmo arquivo e o ROADMAP
  fica fora do diff; paridade conferida pelo gate de qualidade,
  sem edição manual do gerado.

## Declaração de reuso

Reaproveita as quatro receitas, o índice e o contrato já mesclados
da VTX-081 (inclusive o padrão de caminhada por componentes de
`_validar_comando`), o padrão de endurecimento fail-closed com
sondagem sintética das entregas recentes da VTX e o formato de
evidência, reconciliação e registro de frequência já adotados.
Nenhuma dependência nova, nenhum script novo, nenhuma receita
nova e nenhum código copiado de fora do repositório.

## Correção da revisão independente (follow-up nomeado)

O PR #726 foi aprovado e mesclado pelo revisor paralelo (Tzu)
na HEAD `59ccfa6f`, CI 22/22 verde, durante a sondagem deste
revisor — nenhuma ação duplicada. As variantes abaixo, fora da
HEAD mesclada, viram este follow-up nomeado, com revisão
independente própria (o produtor do follow-up não revisa nem
mescla). Sondagem sintética do revisor reproduziu grafias do mesmo
mecanismo — link válido para o renderizador, invisível para a
conferência — ainda aceitas na HEAD do produtor: texto com
colchete escapado (`[a\]b](../fora.md)`) ou aninhado
(`[a [b] c](../fora.md)`), definição de referência com tabulação
ou quebra de linha antes do destino, em citação ou em item de
lista, e HTML além de `a`/`img` (`iframe src`, `img srcset`,
`form action`). Correção no mesmo contrato: o destino inline é
conferido onde quer que `](` apareça; definição de referência
falha fechada em qualquer dessas grafias (nota de rodapé
`[^1]:` segue permitida, não é link); qualquer elemento HTML
com atributo de destino (`href`, `src`, `srcset`, `action`,
`formaction`, `poster`, `cite`, `data`, `background`,
`longdesc`) falha. Regressões sintéticas no contrato; link
relativo real, nota de rodapé, checklist e prosa com colchetes
sem link seguem aceitos (sondagem local do revisor: 13 recusas e
5 aceites legítimos; ruff indisponível local, suíte completa e
lint na CI integral da HEAD final exata). Regra espelhada em
`skills/README.md`; mestre/diário reconciliados sem apagar
histórico e registro de frequência do revisor. Pendência nomeada
inalterada abaixo.

### Correção do revisor do follow-up (PR #728)

Sondagem sintética do revisor independente do follow-up
reproduziu variantes do mesmo mecanismo ainda aceitas: `>`
dentro de atributo entre aspas escondia o `href`/`src`
seguinte (`<a title=">" href="../fora.md">`), atributos de
destino menos comuns passavam (`ping`, `codebase`,
`manifest`, `dynsrc` e afins), meta refresh com destino
relativo passava e definição de referência indentada em
continuação de lista ou com tabulação após o marcador de
lista/citação escapava. Correção no mesmo contrato, com
regressões sintéticas de recusa e aceites legítimos
(`details`, título entre aspas sem destino, nota de rodapé,
checklist e prosa com colchetes); regra espelhada em
`skills/README.md`, mestre/diário reconciliados sem apagar
histórico e registro de frequência do revisor. Ruff
indisponível local declarado; suíte completa e lint na CI
integral da HEAD final exata. Pendência nomeada inalterada
abaixo.

### Correção da revisão do follow-up (PR #728 mesclado)

O PR #728 foi aprovado e mesclado pelo revisor paralelo (Tzu)
na HEAD `19ce84ed`, CI 22/22 verde, durante a sondagem deste
revisor — nenhuma sincronização, veredito ou merge duplicado.
As variantes abaixo, fora da HEAD mesclada, viram follow-up
nomeado próprio, com revisão independente (o produtor do
follow-up não revisa nem mescla). Sondagem sintética do
revisor reproduziu grafias do mesmo mecanismo ainda aceitas:
definição de referência após marcadores de bloco combinados
(citação dentro de lista, lista dentro de citação, lista
aninhada, checklist e nota de rodapé com definição no
conteúdo) escapava porque a conferência consumia no máximo
citação seguida de um marcador de lista; destinos HTML/CSS
menos comuns também passavam (`imagesrcset` de preload,
`attributionsrc`, `definitionURL`/`altimg` do MathML,
`<style>` com `@import`/`url()` e atributo `style` com
`url()`/`image-set()`). Correção no mesmo contrato: a
sequência inteira de marcadores de bloco é consumida antes do
rótulo da definição e os destinos acima falham fechado, sem
sobrebloquear `details` (inclusive `style` sem destino), nota
de rodapé comum, checklist, lista aninhada comum, citação
comum nem prosa com colchetes (sondagem local do revisor: 22
recusas, incluindo as grafias anteriores, e 10 aceites
legítimos; ruff indisponível local, suíte completa e lint na
CI integral da HEAD final exata). Regra espelhada em
`skills/README.md`; mestre/diário reconciliados sem apagar
histórico e registro de frequência do revisor. Pendência
nomeada inalterada abaixo.

### Correção do revisor deste follow-up (PR #733)

Sondagem sintética do revisor independente ainda reproduziu
grafias do mesmo mecanismo aceitas: atributo `style` sem
aspas com destino CSS, entidade HTML decodificada pelo
navegador antes do CSS e escape CSS no identificador
escondiam o destino da conferência. Correção no mesmo
contrato, sem ampliar escopo: a conferência procura o destino
também na forma decodificada (entidade HTML e escape CSS) e
aceita a grafia sem aspas do atributo, sem sobrebloquear
`details` com `style` sem destino (com ou sem aspas) nem
entidade comum em atributo (sondagem local do revisor: 8
recusas e 6 aceites legítimos sintéticos, além dos textos
vigentes das receitas; ruff indisponível local, suíte
completa e lint na CI integral da HEAD final exata). Regra
espelhada em `skills/README.md`; mestre/diário reconciliados
sem apagar histórico e registro de frequência do revisor.
Pendência nomeada inalterada abaixo.

### Correção da revisão do follow-up (PR #733 mesclado)

O PR #733 foi aprovado e mesclado pelo revisor paralelo (Tzu)
na HEAD `9dc3fb40`, CI 22/22 verde, durante a sondagem deste
revisor — nenhuma sincronização, veredito ou merge duplicado.
As variantes abaixo, fora da HEAD mesclada, viram follow-up
nomeado próprio, com revisão independente (o produtor do
follow-up não revisa nem mescla). Sondagem sintética do
revisor reproduziu destinos do mesmo mecanismo ainda aceitos:
destino escondido em código (elemento de script com
import/fetch inline e manipulador de evento mudando a
localização), destinos de plugin/applet (`pluginspage`,
`pluginurl`, `object` de applet e `value` de `param`),
animação SMIL (`animate`/`set`) mirando `href` e função CSS
`image()` em elemento/atributo `style`. Correção no mesmo
contrato, sem ampliar escopo: essas grafias falham fechado,
sem sobrebloquear `details` (inclusive `style` sem destino),
título citando manipulador, atributo `data-`, gradiente CSS,
nota de rodapé, checklist nem prosa com colchetes (sondagem
local do revisor: 16 recusas e 8 aceites legítimos
sintéticos; ruff indisponível local, suíte completa e lint
na CI integral da HEAD final exata). Regra espelhada em
`skills/README.md`; mestre/diário reconciliados sem apagar
histórico e registro de frequência do revisor. Pendência
nomeada inalterada abaixo.

### Continuação do produtor (PR #744 mesclado)

O PR #744 foi mesclado (merge `aaacb358`); a main vista ao
despachar era `6319f409` e avançou durante a produção
(`6200ab1b`, depois `c362200b`), sem tocar os arquivos deste
escopo; mestre/diário/frequência em união sem reversão. Mestre e diário
seguem com uma entrada `aguardando` e o ROADMAP lista a
VTX-081 (item 32, 37 pendentes), sem duplicar o #744. Sondagem
sintética do produtor reproduziu variantes do mesmo mecanismo
ainda aceitas: destino CSS fora do `style`, em atributo de
apresentação SVG (`fill`/`stroke`/`filter`/`clip-path`/
`mask`/`marker-end`/`cursor` com `url()`, inclusive com escape
CSS ou entidade HTML); animação SMIL mirando atributo de
destino diferente de `href` (`src`, `poster`) ou com função de
destino nos valores (`fill`/`style` com `url()`); base XML
(`xml:base`) mudando a resolução do relativo; função CSS
`src()` em elemento/atributo `style`; meta de imagem/URL com
`content` (nas duas ordens de atributo); instrução de folha de
estilo XML com `href`; e elemento/atributo `handler`. Correção
no mesmo contrato, sem ampliar escopo: essas grafias falham
fechado, sem sobrebloquear apresentação sem destino (cor,
cursor comum, `filter`/`clip-path`/`mask` com `none`), SMIL de
opacidade/transform, `xml:lang`, meta de descrição/título,
título citando a grafia nem atributo `data-` (sondagem local do
produtor: 23 recusas novas e 10 aceites legítimos novos, além
de amostra das grafias anteriores; ruff indisponível local,
suíte completa e lint na CI integral da HEAD final exata).
Regra espelhada em `skills/README.md`; mestre/diário
reconciliados sem apagar histórico e registro de frequência do
produtor. Pendência nomeada inalterada abaixo.

### Revisão independente (PR #751)

Sondagem sintética do revisor na HEAD do produtor reproduziu
variantes do mesmo mecanismo ainda aceitas: atributo CSS de
destino fora da lista de apresentação (`background-image`,
`border-image-source`, `list-style-image`, `shape-outside`,
`-webkit-mask-image` com `url()`), meta de imagem/URL fora de
og/twitter (`article:image`, `og:image:secure_url`,
`msapplication-TileImage`/`-config`/logo, `thumbnail`, nas duas
ordens de atributo) e `handler` com namespace (`ev:handler`).
Correção no mesmo PR e contrato, sem ampliar escopo: função de
destino CSS em qualquer atributo falha fechado, exceto citação
em `title`/`data-`/`aria-`; meta com namespace ou nome de
imagem/URL/logo/config falha nas duas ordens; `handler` com
namespace falha. Sem sobrebloquear meta de descrição/título ou
`msapplication-TileColor`, apresentação sem destino nem
citação em `title`/`data-`/`aria-` (sondagem local do revisor:
16 recusas e 9 aceites legítimos sintéticos e teste de
regressões sintéticas verde em árvore parcial; ruff
indisponível local, suíte completa e lint na CI integral da
HEAD final exata). Regra espelhada em `skills/README.md`;
mestre/diário reconciliados sem apagar histórico e registro de
frequência do revisor atualizado. Pendência nomeada inalterada
abaixo.

## Limites nomeados (parcial)

- Receita do checklist de revisão: aguarda VTX-078
  (`scripts/arsenal/revisao.py`), após a coleta da VTX-076 até
  2027-01-13 (tempo; dono da coleta: VTX-076).
- Receita das verificações de segurança: aguarda VTX-079
  (`scripts/arsenal/seguranca.py`), mesma coleta.
- Receita da prontidão pré-deploy: aguarda VTX-080
  (`scripts/arsenal/prontidao_deploy.py`), mesma coleta.
- VTX-077 cancelada: nenhuma receita de scaffold.
- A conferência é sobre a árvore no momento do teste; troca do
  arquivo entre a conferência e a leitura (corrida) está fora do
  contrato, como nos demais contratos de caminho do repositório.
- VTX-081 permanece `aguardando`; fecha quando as três receitas
  restantes entrarem com os scripts e o contrato cobrir o conjunto
  inteiro, atualizando lista permitida, índice e pendências no
  mesmo PR.
