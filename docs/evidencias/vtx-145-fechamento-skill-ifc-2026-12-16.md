# VTX-145 — fechamento da skill IFC no backend (16/12/2026)

## Aceite

Skill IFC no backend (IfcOpenShell 0.9, validação e IDS): receitas de
leitura, criação e validação com testes. A skill
`.cursor/skills/ifc-python/`, as receitas `core/vtx_ifc/receitas.py`
(leitura, criação, Psets, IDS/XSD local, diff por GlobalId) e os pins
`ifcopenshell==0.9.0.post1`/`ifctester==0.9.0` já estavam na `main`
(evidência anterior: `docs/evidencias/vtx-145-aceite-2026-12-14.md`),
mas a tarefa seguia `a fazer` no mestre e havia lacunas reais entre o
que a skill promete e o que as receitas garantiam. Este pacote fecha
essas lacunas e reconcilia o backlog.

## Lacunas fechadas

1. **Dimensão não finita**: `criar_parede` guardava só `v <= 0`; NaN
   atravessava a guarda (comparação falsa) e infinito passava. Agora
   comprimento, espessura e altura precisam ser número finito > 0
   (`math.isfinite`, `bool` recusado), com o campo nomeado no erro e
   nenhuma entidade criada.
2. **Esquema divergente da skill**: a skill mandava usar
   `"IFC4X3_ADD2"` para infraestrutura, mas `criar_modelo` só declarava
   `"IFC4X3"` e não validava o esquema em tempo de execução. Agora
   `ESQUEMAS_SUPORTADOS = ("IFC2X3", "IFC4", "IFC4X3", "IFC4X3_ADD2")`
   é conferido antes de criar o arquivo, com erro em pt-BR listando os
   válidos.
3. **Nome vazio**: nome vazio ou só espaços passava em modelo e parede.
   Agora é recusado antes de qualquer criação; nome válido é gravado
   sem espaços das bordas.
4. **Parede sem pavimento**: `f.by_type("IfcBuildingStorey")[0]` falhava
   com `IndexError` críptico e depois de a parede já ter sido criada.
   Pavimento e contexto Body são conferidos antes de criar qualquer
   entidade, com mensagem clara apontando `criar_modelo()`.
5. **Diff não determinístico**: adicionados/removidos/alterados saíam
   em ordem de conjunto. As três listas agora saem ordenadas por
   GlobalId.

## Testes

Seis testes novos em `tests/test_ifc_python.py` (16 no arquivo, além
dos 10 existentes de criação/leitura/reabertura IFC4 e IFC2X3, Psets,
IDS aprovado/reprovado, XSD local e diff):

- dimensão NaN, +infinito e −infinito em cada campo, sem criar parede;
- nome vazio/só espaços recusado em `criar_modelo` e `criar_parede`,
  sem efeito colateral;
- esquema não suportado (`IFC5`) recusado;
- `criar_modelo(schema="IFC4X3_ADD2")` cria modelo IFC4X3 com pavimento;
- parede em modelo sem pavimento falha com mensagem clara, sem criar
  entidade;
- diff com três adicionados sai ordenado por GlobalId, e o diff inverso
  devolve os mesmos IDs como removidos, também ordenados.

A mensagem de dimensão mudou para "deve ser número finito > 0" e o
teste existente foi atualizado para o novo texto. IfcOpenShell não está
instalado no ambiente do produtor; a suíte roda no CI do PR
(`unittest`/`lint-python`), e o fechamento só vale com CI verde e
veredito independente na HEAD final exata.

## Limites nomeados (fora do aceite)

- IDS ou modelo de cliente real: nenhum arquivo de cliente foi usado;
  o checklist da skill mantém esse item aberto para o projeto real.
- Cada alteração real de modelo gerar novo arquivo com validação IDS e
  `ifcopenshell.validate` é regra operacional da skill, não receita
  automatizada desta tarefa.
- Dependência VTX-143: documento de domínio já na `main`, fechamento
  formal no PR #513; este pacote não altera o status dela.
- Funções de domínio para tool-calling são a VTX-146 (PR #515), camada
  de objetos é a VTX-152 e versionamento é a VTX-151 (PR #519).

## Governança

`A2-2026-002` já registrada libera a base técnica F13; nenhuma A2 nova,
custo, conta, segredo, dado pessoal, publicação ou deploy. VTX-145
`concluído` no mestre e no diário `backlog/2026-12-16.yaml` (uma
entrada); ROADMAP regenerado somente pelo gerador oficial
`scripts/gerar_roadmap.py`. Produtor não mescla o próprio PR.
