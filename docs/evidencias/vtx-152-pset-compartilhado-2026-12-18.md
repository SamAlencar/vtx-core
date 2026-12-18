# Evidência VTX-152 — Pset compartilhado e erro sem eco (2026-12-18)

VTX-152 segue **em andamento (parcial nomeada)**: esta entrega fecha o
restante executável sem Docker nem modelo real que a auditoria encontrou
nas partes 1 e 2 depois da pós-condição completa, não o aceite. Base:
main `0808ffa4`. Tudo sintético e nomeado como tal; nenhum número é de
modelo real do tek-catalog/tek-model.

## Divisão nomeada da tarefa (tamanho G)

- **Partes 1 e 2 (concluídas antes):** camada de objetos, diff semântico
  e volta ao IFC só com alterados (`objetos-ifc.md` §§1–6).
- **Parte 3, lado That Open (concluída antes):** fluidez 3D e diff visual
  em navegador real, escala sintética (§8).
- **Endurecimentos da ida e volta (antes e esta):** remoção explícita,
  snapshot tipado, pós-condição completa e, agora, Pset compartilhado e
  erro sem eco (§§9–11), só com sintético.
- **Parte 3, restante (falta, donos nomeados):** Speckle hospedado por
  nós em ambiente Docker com imagens aprovadas/pinadas por Samuel e a
  comparação That Open × visualizador do Speckle; repetição com modelos
  reais do Eng (TM-261/TM-264) e validador do tek-catalog (TK-032);
  decisão final viável/não viável do aceite. Sem isso, fechar o aceite
  seria fabricar evidência.

## O que a auditoria reproduziu (antes da correção)

Sondagem adversarial sobre `core/vtx_ifc/objetos.py` e
`core/vtx_ifc/diff_objetos.py` da main, só com sintético:

- Um mesmo `IfcPropertySet` pode definir vários elementos
  (`IfcRelDefinesByProperties` com vários `RelatedObjects`, comum em
  exportação de ferramenta BIM). `aplicar` editava/removia esse Pset
  pela ocorrência de um elemento (`edit_pset`/`remove_pset` sobre a
  entidade compartilhada): os outros elementos mudavam em silêncio, fora
  do lote e fora da pós-condição, que só confere os objetos pedidos. A
  próxima versão nasceria com edição que ninguém aprovou.
- Erro ecoava entrada inválida: GlobalId com surrogate isolado voltava
  no campo `globalid` do erro e nome de campo desconhecido com
  surrogate voltava na mensagem. O erro também é gravado na camada
  (`jsonb`/log), onde esse texto não é armazenável — a recusa quebrava
  ao ser registrada.

## O que foi entregue

- `core/vtx_ifc/objetos.py`: `_descompartilhar_pset` — antes de editar
  um Pset compartilhado, o elemento sai da relação compartilhada e
  ganha Pset próprio com os valores pedidos; antes de remover, só ele
  sai da relação e os outros mantêm o Pset intacto. Pset não
  compartilhado segue `edit_pset`/`remove_pset` como antes.
- `core/vtx_ifc/objetos.py` e `core/vtx_ifc/diff_objetos.py`: erro não
  ecoa GlobalId inválido não armazenável ou gigante (vira `null`) nem
  nome de campo desconhecido (vira contagem).

## Testes

- `tests/test_diff_objetos_ifc.py`: 1 teste novo (erro sem eco de
  surrogate/campo desconhecido/GlobalId gigante inválido, erro
  serializável em UTF-8) — arquivo inteiro 12/12 OK localmente com
  Python 3.12.
- `tests/test_objetos_ifc.py`: 2 testes novos de integração (editar
  Pset compartilhado não muta o outro elemento; remover Pset
  compartilhado não muta o outro elemento). IfcOpenShell não está
  instalado nesta máquina: esses rodam no CI, junto da suíte inteira —
  não afirmo execução local deles.
- `py_compile` dos arquivos Python alterados: OK. Ruff não está
  instalado nesta máquina; o gate de lint é o CI (`lint-python`), e o
  ROADMAP não muda (status, título e entregável inalterados; paridade
  do gerador no gate `qualidade`).

## Declaração de reuso

Reaproveitado sem reescrever: contrato de snapshot/diff e comparação
sensível ao tipo da parte 2, validação de lote/transação/rollback,
pós-condição completa e texto armazenável dos endurecimentos anteriores
(`diff_objetos.py`/`objetos.py`), fixture sintética dos testes da parte
1 (`receitas.criar_modelo`/`criar_parede`) e o Pset da parede de teste
para montar o compartilhamento. Novo só o descompartilhamento e o erro
sem eco. Nenhuma dependência nova, nenhum download em runtime. Lacuna
procurada e não encontrada: helper existente de descompartilhar Pset na
base — a relação é manipulada direto, no mesmo módulo.

## Correção do revisor corretor (PR #762, 2026-12-18)

CI da HEAD do produtor vermelha em `unittest` além de `qualidade`
(gitleaks cross-branch, diagnosticador dedicado, sem enfraquecer):
o produtor reconciliou a identidade do `objetos-ifc.md` no manifesto
VTX-187, mas não na allowlist exata de `tests/test_vtx187_migracao.py`
— allowlist atualizada para a mesma identidade (14879 bytes). Variantes
do mesmo mecanismo sondadas só com sintético e fechadas neste PR:
Pset compartilhado também definido por relação solo para o mesmo
elemento (sair só da compartilhada manteria o Pset velho definindo o
elemento ao lado do novo, ou após a remoção — agora sai de todas as
relações daquele Pset) e mensagem de erro ecoando exceção/lista de ids
gigante ou não armazenável (mensagem sanitizada e limitada nos dois
`_erro`; `aplicar_diferenca` traz contagem, ids seguem no destaque).
Testes: diff 13/13 locais; integração ganha editar/remover com relação
solo (IfcOpenShell/ruff indisponíveis local, declarados; gate é o CI
integral na HEAD final exata). Frequência do revisor registrada.

## Limites

Nenhum Speckle, nenhuma comparação entre visualizadores, nenhum modelo
real, nenhum validador do tek-catalog e nenhuma decisão final nesta
entrega — restante nomeado acima com donos. Sem custo, publicação/deploy,
segredo, dado real ou pessoal, mudança administrativa ou A2 novo.
Produtor não mescla nem revisa o próprio PR.

## Continuação do revisor corretor (PR #762, sincronização pós-#759)

Sincronização em união sem reversão sobre a main atual (merges dos
PRs #765, #758, #759, #760 e #753): mestre, diário e frequência em união
(296 registros, ids únicos) e arquivos da main trazidos sem reversão.
Identidade do `objetos-ifc.md` reconciliada contra a main pós-#759:
a versão deste PR (14879 bytes) é a nova e entra no manifesto
VTX-187 e na allowlist exata de `tests/test_vtx187_migracao.py` sobre
o teste já endurecido na main, sem mudar classificação
(`interno-aguardando-destino-privado`) nem copiar/remover/publicar
documento algum.

Variantes do mesmo mecanismo sondadas só com sintético e fechadas
neste PR: dois `IfcPropertySet` de mesmo nome definindo o elemento
(o `get_psets` colapsa por nome e devolve um id só; editar/remover
só esse manteria o outro definindo o elemento com valores velhos —
agora todos os de mesmo nome são tratados, compartilhado segue
valendo para os outros); `RelatedObjects` só com o próprio elemento
duplicado (não é compartilhamento; tratar como tal deixaria relação
vazia órfã — compartilhado agora é definir outro elemento); e
controle/ANSI/quebra de linha/bidi ecoados no erro (forja linha de
log e inverte a leitura; sanitização única nos dois `_erro`, texto
comum intacto). Testes: diff 14/14 locais em árvore simulada;
integração ganha editar/remover Pset duplicado de mesmo nome e
remover com elemento duplicado sem relação vazia (IfcOpenShell e
ruff indisponíveis local, declarados; gate é o CI integral na HEAD
final exata). Declaração de reuso: mesmo contrato, fixture e
descompartilhamento deste PR; novo só o tratamento de mesmo nome,
a detecção por outro elemento e a sanitização de controle, sem
dependência nova. Pendência nomeada inalterada, com donos acima.

## Continuação do revisor corretor (PR #762, sincronização pós-#751)

Sincronização em união sem reversão sobre a main do merge do PR #751
(VTX-081): mestre só com as linhas VTX-081 da main e VTX-152 deste PR,
diário de 2026-12-17 da main, diário de 2026-12-18 com a entrada
VTX-152 e frequência em união (300 registros, ids únicos, incluindo o
deste revisor). Identidade do `objetos-ifc.md` (15307 bytes)
reconciliada no manifesto VTX-187 e na allowlist exata de
`tests/test_vtx187_migracao.py`, sem mudar classificação
(`interno-aguardando-destino-privado`) nem copiar, remover ou publicar
documento algum. ROADMAP fora do diff (status, título e entregável
inalterados; paridade no gate `qualidade`).

Variantes do mesmo mecanismo sondadas só com sintético na HEAD
despachada e fechadas neste PR: Pset dentro de conjunto de definições
(`IfcPropertySetDefinitionSet`, tupla em
`RelatingPropertyDefinition`) compartilhado com outro elemento —
`_psets_mesmo_nome` ignorava o conjunto (e quebraria na tupla) e o
descompartilhamento não casava a relação, então editar/remover
mutaria o outro elemento ou levaria as demais definições do conjunto
junto; agora o conjunto é aberto, o elemento sai preservando as
demais definições para si e para os outros. E controle C1 (NEL/CSI) e
invisível (zero-width, marca bidi, word joiner, BOM, soft hyphen,
seletor de variação, tag, filler hangul/braille) ecoados no erro —
forjam linha/ANSI e escondem o eco; sanitização estendida, texto
comum com acento e pontuação intacto. Testes: diff 15/15 locais em
árvore simulada; integração ganha editar/remover Pset em conjunto
compartilhado preservando as demais definições (IfcOpenShell e ruff
indisponíveis local, declarados; gate é o CI integral na HEAD final
exata). Declaração de reuso: mesmo contrato, fixture e
descompartilhamento deste PR; novo só abrir o conjunto de definições
e estender a sanitização, sem dependência nova. Pendência nomeada
inalterada, com donos acima; parcial nomeada preservada.

## Continuação do revisor corretor (PR #762, sincronização pós-#764)

CI da HEAD anterior vermelha só em `unittest`/`ci-required` (3 testes,
achado bloqueante do revisor do ChatGPT no comentário 7833522345,
reconciliado): o conjunto de definições era montado com tupla em
`RelatingPropertyDefinition`, que o setter do IfcOpenShell recusa
(`Attribute not set`, também com lista), e remover Pset com o próprio
elemento duplicado em `RelatedObjects` revertia na pós-condição,
porque o `remove_pset` tira uma ocorrência só e o Pset seguia
definindo o elemento. Correções neste PR: a fixture válida do
conjunto (`IfcPropertySetDefinitionSet`) é montada no STEP e relida,
como um arquivo de ferramenta BIM chega, e o descompartilhamento
desfaz o conjunto em relações de definição única (o setter não aceita
atribuir o conjunto de volta); elemento duplicado sem outro elemento
nem conjunto é normalizado (deduplicado) e segue o caminho normal de
editar/remover, sem relação vazia órfã. Variantes do mesmo mecanismo fechadas: editar com elemento
duplicado, conjunto com três definições (restam duas ao sair, nos
caminhos compartilhado e solo) e invisível de formato restante no erro
(U+034F, U+17B4/17B5, U+180B–180D, U+206A–206F, U+FFF9–FFFB, U+FFFC)
sem sobrebloquear acento combinante legítimo. Sincronização em união
sem reversão sobre a main do merge do PR #764 (VTX-250): mestre e
diário com as entradas VTX-250 da main e VTX-152 deste PR, frequência
em união (310 registros, ids únicos, incluindo o deste revisor) e
arquivos da main trazidos sem reversão. Identidade do
`objetos-ifc.md` reconciliada no manifesto VTX-187 e na allowlist
exata, sem mudar classificação nem copiar, remover ou publicar
documento algum. ROADMAP fora do diff (status, título e entregável
inalterados; paridade no gate `qualidade`). Testes: diff 15/15 locais
em árvore simulada; integração ganha editar com duplicado e conjunto
solo e passa a três definições (IfcOpenShell e ruff indisponíveis
local, declarados; gate é o CI integral na HEAD final exata).
Declaração de reuso: mesmo contrato, fixture e descompartilhamento
deste PR; novo só o tratamento do duplicado, o desfazimento do
conjunto e os invisíveis restantes, sem dependência nova. Pendência nomeada
inalterada, com donos acima; parcial nomeada preservada.

## Continuação do revisor corretor (PR #762, rodada das 04:35)

CI da HEAD despachada vermelha em `unittest` (3 erros) e
`lint-python` (PLW2901), achado do revisor dedicado do ChatGPT no
comentários 7833522345 e 7834545156 reconciliados sem duplicar: a fixture do
conjunto de definições gravava o conjunto sem o invólucro do tipo
definido — `IfcPropertySetDefinitionSet` exige
`IFCPROPERTYSETDEFINITIONSET((#a,#b))` no STEP; sem ele o atributo
relê como tupla crua e até o `get_psets` do IfcOpenShell quebra
(`'tuple' object has no attribute 'is_a'`). Correções neste PR:
fixture válida com o invólucro; `_definicoes()` desempacota
`wrappedValue` (como o `get_psets`) e a extração abre as
definições uma a uma quando o atributo relê como tupla crua sem
invólucro, em vez de delegar ao `get_psets` que quebra; e, sondando com IfcOpenShell local só com sintético, o
desfazimento do conjunto compartilhado tirava o Pset dos outros
elementos (a relação original ficava com a primeira definição
restante) — agora ela fica com os outros e o próprio Pset, e as
demais definições ganham relação própria para os outros e para o
elemento. Variantes do mesmo mecanismo sondadas e fechadas sem
sobrebloquear: conjunto unitário solo/compartilhado (editar e
remover), remover definição do meio do conjunto, elemento
duplicado na relação do conjunto e lote editando os dois elementos
definidos pelo conjunto. Testes locais com IfcOpenShell:
`tests/test_objetos_ifc.py` 36 testes OK (1 skip local do
tekto-model), incluindo remover em conjunto solo e lote com os
dois elementos; ruff local limpo nos arquivos tocados. Identidade
do `objetos-ifc.md` reconciliada no manifesto e na allowlist
VTX-187 sem mudar classificação. ROADMAP fora do diff (status,
título e entregável inalterados; paridade no gate `qualidade`).
Declaração de reuso: mesmo contrato, fixture e
descompartilhamento deste PR e `get_psets` do IfcOpenShell como
referência do desempacotamento; novo só o invólucro válido, o
`wrappedValue` e a preservação do Pset dos outros, sem
dependência nova. Pendência nomeada inalterada, com donos acima;
parcial nomeada preservada.
Sincronização em união sem reversão sobre a main avançada durante
a revisão (mestre só com a linha VTX-152 sobre a main nova, diário
com uma entrada VTX-152, frequência em união com 318 registros de
ids únicos e arquivos da main trazidos sem reversão).

## Continuação do revisor corretor (PR #762, rodada das 05:20)

HEAD despachada `80d65b4a` sobre a main `78fc93c0`, CI integral
22/22 verde reconferido (PLW2901 e testes IFC do achado do revisor
dedicado, comentário 7834545156 na HEAD antiga `0d861230`, já
corrigidos; sem duplicar veredito). Sondagem limitada de variantes
do mesmo mecanismo, só com sintético, reproduziu e fechou neste PR:
formato Unicode restante ecoado no erro (categoria Cf inteira —
árabe, siríaco, egípcio, shorthand, musical — além de especiais
U+FFF0–U+FFF8 e não-caracteres U+FFFE/U+FFFF; varredura local de
todos os Cf sem vazamento e acento combinante legítimo intacto) e
o mesmo Pset repetido dentro de conjunto de definições solo, que
era tratado como conjunto e seguia definindo o elemento após
editar/remover — agora conjunto exige definição distinta e a
repetição é normalizada para definição única, com regressões
sintéticas de editar/remover. Testes locais: diff 15/15 OK e
py_compile dos arquivos tocados; IfcOpenShell e ruff indisponíveis
local, declarados — gate é o CI integral na HEAD final exata.
Declaração de reuso: mesmo contrato, fixture e descompartilhamento
deste PR; novo só o crivo Cf e a definição distinta, sem
dependência nova. Pendência nomeada inalterada, com donos acima;
parcial nomeada preservada.
