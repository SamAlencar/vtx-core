# Evidência VTX-152 — inteiro seguro JSON e erro sem Cn/Co (watchdog 15:47, 2026-12-19)

VTX-152 segue **em andamento (parcial nomeada)**: este pacote fecha um
passo executável sem Docker nem modelo real, não o aceite. Base: main
`c4a764b3`. Tudo sintético e nomeado como tal; nenhum número é de
modelo real do tek-catalog/tek-model. Produzido nos bastidores pela
regra da vaga do orquestrador, sem abrir PR.

## O que a sondagem reproduziu (antes da correção)

Sondagem só com sintético sobre `core/vtx_ifc/diff_objetos.py` da main:

- Inteiro de propriedade fora da faixa segura do JSON
  (`2**53`, `-2**53`, `10**400`, inclusive dentro de lista) era
  aceito por `valor_json_valido` e aparecia como `alterado` no diff.
  O visualizador lê o snapshot com `JSON.parse`, onde esse inteiro
  perde precisão em silêncio: dois valores distintos viram o mesmo
  número, o diff visual não destaca a edição real e a volta ao IFC
  (`objetos.aplicar`, que reusa o mesmo validador) receberia um valor
  diferente do aprovado no snapshot.
- Erro ecoava caractere não atribuído (Cn, ex.: U+0378, U+D7FF,
  U+10FFFF) e de uso privado (Co, ex.: U+E000, U+F8FF, U+F0000) no
  campo `globalid` e na mensagem. É glifo sem significado
  compartilhado gravado na camada/log: esconde o que entrou no erro
  do mesmo jeito que o invisível já neutralizado.

## O que foi entregue

- `core/vtx_ifc/diff_objetos.py`: `valor_json_valido` recusa inteiro
  além de ±(2**53-1) (inclusive em lista de escalares), fail-closed
  no diff e, pelo reuso, no lote de `objetos.aplicar`; o limite exato
  e inteiro comum seguem válidos. `_sanitizar_erro` neutraliza também
  as categorias Cn e Co, sem sobrebloquear acento combinante legítimo
  nem texto comum.
- `tests/test_diff_objetos_ifc.py`: 2 testes novos de regressão
  (inteiro fora da faixa recusado sem diff parcial, com controles no
  limite exato; erro sem eco de Cn/Co).

## Testes

- `tests/test_diff_objetos_ifc.py`: 17/17 OK localmente (Python 3.12,
  contrato puro, sem IfcOpenShell).
- `py_compile` dos arquivos Python alterados: OK. Ruff indisponível
  local, declarado; o gate de lint é o CI (`lint-python`) na revisão
  independente da HEAD exata. `validar_backlog.py`/`validar_index.py`
  conferidos localmente; ROADMAP fora do diff (status, título e
  entregável inalterados; paridade do gerador no gate `qualidade`).

## Declaração de reuso

Reaproveitado sem reescrever: contrato de snapshot/diff, validação
fail-closed de valores, sanitização de erro e comparação sensível ao
tipo dos endurecimentos anteriores (`diff_objetos.py`), o reuso do
validador por `objetos.aplicar` e a fixture sintética `objeto()` dos
testes da parte 2. Novo só o teto de inteiro seguro e o crivo Cn/Co
no sanitizador. Nenhuma dependência nova. Lacuna procurada e não
encontrada: constante/helper de faixa segura JSON já existente na
base — o teto ficou local ao validador que já recusa NaN/Infinity.

## Limites e pendência nomeada

Nenhum Speckle, nenhuma comparação entre visualizadores, nenhum
modelo real, nenhum validador do tek-catalog e nenhuma decisão final
nesta entrega. Pendência nomeada inalterada, donos Samuel/Eng:
Speckle hospedado em ambiente Docker com imagens aprovadas/pinadas
por Samuel e comparação That Open × Speckle; modelos reais do Eng
(TM-261/TM-264) e validador do tek-catalog (TK-032); decisão final
viável/não viável do aceite. Sem custo, publicação/deploy, segredo,
dado real ou pessoal, mudança administrativa ou A2 novo. Produtor
não revisa nem mescla o próprio pacote; orquestrador abre pela vaga
sincronizando em união sem reversão se a main avançar.
