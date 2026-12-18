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
