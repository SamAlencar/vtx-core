# VTX-159 — Quantitativos e memoriais a partir do IFC (evidência, 2026-12-16)

Aceite do mestre: extrair quantidades (`IfcElementQuantity`) para XLSX e
montar memoriais descritivos com revisão do projetista, sem copiar texto
de norma; skill com teste em modelo de exemplo.

## Entrega

- Skill `.cursor/skills/ifc-quantitativos/SKILL.md`: uso, regras para
  agentes (somente leitura, nunca inventar quantidade ausente, erro
  nomeado, conferir unidade, memorial como rascunho) e checklist.
- Extrator `core/vtx_ifc/quantitativos.py`, só biblioteca padrão e
  somente leitura: lê o STEP, liga `IfcElementQuantity` ao elemento por
  `IfcRelDefinesByProperties` e ao tipo por `IfcRelDefinesByType`
  (origem marcada), aceita comprimento/área/volume/contagem/massa/tempo
  com a unidade declarada (sem unidade, a linha diz
  `(tipo, unidade do projeto)` em vez de presumir metro), totaliza por
  quantidade e unidade, gera XLSX (detalhe por elemento + totais) e o
  rascunho de memorial em Markdown com checklist de revisão do
  projetista. CLI: `python -m vtx_ifc.quantitativos modelo.ifc --xlsx
  quantitativos.xlsx --memorial memorial.md`.
- Fail-closed: referência quebrada, id duplicado, valor não numérico,
  negativo ou não finito e quantidade duplicada no elemento são erro
  nomeado. Conjunto sem elemento ligado e elemento sem quantidades
  (inclusive o contido na estrutura espacial sem nenhuma relação de
  propriedades) aparecem como aviso/faltante explícito; quantidade
  ausente nunca é estimada a partir da geometria.

## Teste em modelo de exemplo

`tests/test_ifc_quantitativos.py` (9 testes, verdes localmente; suíte e
ruff pelo CI) com modelo sintético de duas paredes, uma laje, uma porta
sem quantidades e um conjunto órfão:

- 8 linhas extraídas; parede externa com `Length` 5,0 (unidade do
  projeto), `GrossSideArea` 15,0 m² e `GrossVolume` 3,0 m³.
- Totais: `GrossSideArea` 23,4 m² em 2 elementos, `GrossVolume` 7,0 m³
  em 2, `GrossArea` 20,0 m², `Length` 8,0 em 2, `Count` 1.
- Porta listada sem quantidades; `Qto_Orfao` como aviso; XLSX lido de
  volta (abas de detalhe e totais) e memorial com rascunho, revisão do
  projetista e declaração de ausência de texto de norma.
- Quantidade do tipo não duplica a do elemento (a do elemento prevalece, com aviso). Recusas testadas: valor negativo, referência quebrada (inclusive em contenção espacial e nos conjuntos do tipo), duplicidade e
  arquivo que não é IFC. Conferência adicional do produtor sobre a
  fixture existente `.cursor/skills/ifc-web/fixtures/parede-ifc4.ifc`:
  as duas paredes, sem `IfcElementQuantity`, saem como faltantes.

## Limites nomeados

- Modelo real de cliente, memorial revisado/assinado e responsabilidade
  técnica são do projeto concreto e do projetista; nenhum arquivo de
  cliente foi usado e nenhum texto de norma foi copiado.
- Quantidade que o modelo não declara não é calculada da geometria;
  completar no modelo (skill `ifc-python`, VTX-145) ou justificar.
- Dependência VTX-145 com skill/receitas já na main (fechamento formal
  no PR #522); decisão `A2-2026-002` já registrada libera a base
  técnica F13. Sem A2 novo, custo, conta, segredo, dado pessoal ou
  publicação. ROADMAP somente pelo gerador oficial
  `scripts/gerar_roadmap.py` (revisor regenera no mesmo diff se a
  paridade divergir). Produtor não mescla o próprio PR.
- Correção do revisor independente na ressincronização com a main
  `571778bf`: lint-python vermelho na HEAD inicial `0a679338`
  (RUF059 variável não usada e E741 nome ambíguo no teste) corrigido e
  gate `mypy core/vtx_ifc` destravado com anotações `list[list]` em
  `gerar_xlsx` (2 erros que o ruff vermelho escondia); ruff e mypy
  conferidos localmente pelo revisor, 9 testes OK.

Ressincronização da cadeia sequencial com a main `b72a0b53` (pós-#543): ROADMAP pelo gerador oficial (64 → 63 pendentes), diário/mestre sem reverter entradas da main.
