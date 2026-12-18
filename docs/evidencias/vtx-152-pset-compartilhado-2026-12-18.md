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

## Limites

Nenhum Speckle, nenhuma comparação entre visualizadores, nenhum modelo
real, nenhum validador do tek-catalog e nenhuma decisão final nesta
entrega — restante nomeado acima com donos. Sem custo, publicação/deploy,
segredo, dado real ou pessoal, mudança administrativa ou A2 novo.
Produtor não mescla nem revisa o próprio PR.
