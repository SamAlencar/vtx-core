# Evidência VTX-152 — endurecimento da ida e volta da camada de objetos (2026-12-17)

VTX-152 segue **em andamento (parcial nomeada)**: esta entrega fecha o
restante executável sem Docker nem modelo real que a auditoria encontrou
nas partes 1 e 2, não o aceite. Base: main `fc6818bb`, nenhum PR aberto ao
despachar. Tudo sintético e nomeado como tal; nenhum número é de modelo
real do tek-catalog/tek-model.

## Divisão nomeada da tarefa (tamanho G)

- **Parte 1/3 (concluída antes):** camada de objetos sobre o IFC em
  Postgres `jsonb`, ida e volta, IDS de exemplo e medição sintética
  (`projects/plataforma-projetos/docs/poc/objetos-ifc.md` §§1–5).
- **Parte 2/3 (concluída antes):** diff semântico entre versões por
  GlobalId, volta ao IFC só com alterados e contrato de destaque (§6).
- **Parte 3/3, lado That Open (concluída antes):** fluidez 3D e diff
  visual em navegador real, escala sintética de 2.000/10.000 paredes (§8).
- **Endurecimento da ida e volta (esta):** remoção explícita e snapshot
  tipado fail-closed, só com sintético.
- **Parte 3/3, restante (falta, donos nomeados):** Speckle hospedado por
  nós em ambiente Docker com imagens aprovadas/pinadas por digest (dono:
  Samuel aprova ambiente/imagens; sem custo nem publicação) e a
  comparação That Open × visualizador do Speckle; repetição com modelos
  reais do Eng (TM-261/TM-264) e validador do tek-catalog (TK-032);
  decisão final viável/não viável do aceite. Sem isso, fechar o aceite
  seria fabricar evidência.

## O que a auditoria reproduziu (antes da correção)

Sondagem adversarial sobre `core/vtx_ifc/diff_objetos.py` e
`core/vtx_ifc/objetos.py` da main, só com snapshots sintéticos:

- `andar: null`, `tipo: null` e Pset inteiro ausente do snapshot novo:
  o diff apontava `alterados`, `aplicar_diferenca` enviava o objeto e
  reportava sucesso, mas `aplicar` ignorava a remoção (só tratava
  referência não nula e iterava os Psets presentes) — o IFC seguia como
  estava e a próxima extração divergia do snapshot aprovado.
- Troca/remoção de tipo com material herdado era recusada como
  `campo_somente_leitura`, porque `materiais` do snapshot novo (a
  consequência da herança) diferia do atual.
- Valor fora do tipo do snapshot passava como "alterado": `psets` em
  texto, `nome` numérico/booleano, `classe` nula ou sem prefixo `Ifc`,
  `materiais` em objeto, `andar` em texto ou com chave extra, `tipo`
  numérico, `qtos` em lista, `grupos` em objeto ou com grupo repetido,
  valor de propriedade aninhado, NaN/Infinity (JSON inválido no
  `jsonb`), propriedade `id` (que `extrair` esconde) e GlobalId com
  espaço.
- Referência com `nome` divergente do IFC base era aplicada só pelo
  GlobalId, ignorando o nome em silêncio.
- `1`, `1.0` e `true` em propriedade eram iguais pelo `==` do Python:
  a edição de tipo sumia do diff.

## O que foi entregue

- `core/vtx_ifc/diff_objetos.py`: validação de tipo de cada campo como
  `objetos.extrair` o produz (`valor_invalido`/`referencia_duplicada`,
  sem diff parcial), GlobalId restrito ao alfabeto IFC, valor de
  propriedade só escalar JSON finito ou lista de escalares, propriedade
  `id` recusada e comparação sensível ao tipo JSON (`igual_valor`).
- `core/vtx_ifc/objetos.py`: remoção explícita — `andar: null`
  desvincula o contêiner (`unassign_container`), `tipo: null` desvincula
  o tipo (`unassign_type`), Pset ausente do objeto completo é removido
  (`remove_pset`); campo ausente em lote parcial segue "não mexer".
  `materiais` pode variar como consequência da troca de tipo, mas a
  aplicação agora confere o valor efetivo após a mutação; se o IFC não
  produzir o material declarado pelo snapshot, a transação é revertida
  em vez de reportar sucesso silencioso. No ensaio sintético, o
  IfcOpenShell preserva a associação material da ocorrência ao remover
  o tipo, portanto o snapshot correto mantém esses materiais. Referência exige `{globalid, nome}` com nome
  conferindo com o IFC base; valor de Pset inválido recusa o lote sem
  mutar (validação antes da transação, como já era).
- `projects/plataforma-projetos/docs/poc/objetos-ifc.md` §9: método,
  limites e restante da parte 3 com donos.

## Testes

- `tests/test_diff_objetos_ifc.py`: 3 testes novos (18 casos de valor
  fora do tipo recusados sem diff parcial; `1`/`1.0`/`true` distintos
  no diff; valores válidos da extração sem erro) — executados
  localmente, arquivo inteiro 9/9 OK com Python 3.12.
- `tests/test_objetos_ifc.py`: 6 testes novos de integração (remover
  Pset inteiro + andar + grupos com ida e volta igual ao snapshot;
  remover tipo preservando o material que o IFC mantém na ocorrência;
  snapshot com material incompatível após a remoção recusa e faz rollback;
  lote parcial sem andar/tipo preserva relações; referência com nome
  divergente recusa sem mutar; valor de Pset aninhado/NaN/Infinity recusa
  sem mutar).
  IfcOpenShell não está instalado nesta máquina: esses rodam no CI,
  junto da suíte inteira — não afirmo execução local deles.
- `py_compile` dos 4 arquivos Python alterados: OK. Ruff não está
  instalado nesta máquina; o gate de lint é o CI (`lint-python`), e o
  ROADMAP não muda (status, título e entregável inalterados; paridade
  do gerador no gate `qualidade`).

## Declaração de reuso

Reaproveitado sem reescrever: contrato de snapshot e destaque da parte 2
(`diff_objetos.py`), validação de lote/transação/rollback já existentes
em `objetos.aplicar`, fixture sintética dos testes da parte 1
(`receitas.criar_modelo`/`criar_parede`) e as funções de desvinculação da
própria API do IfcOpenShell (`remove_pset`, `unassign_container`,
`unassign_type`), simétricas às de vinculação já usadas. Novo só a
validação de tipos, a comparação sensível ao tipo e os ramos de remoção.
Nenhuma dependência nova, nenhum download em runtime.

## Limites

Nenhum Speckle, nenhuma comparação entre visualizadores, nenhum modelo
real, nenhum validador do tek-catalog e nenhuma decisão final nesta
entrega — restante nomeado acima com donos. Sem custo, publicação/deploy,
segredo, dado real ou pessoal, mudança administrativa ou A2 novo.
Produtor não mescla nem revisa o próprio PR.
