# Evidência VTX-152 parte 2/3 — diff semântico e volta ao IFC só com alterados (2026-12-16)

VTX-152 segue **em andamento (parcial nomeada)**: esta parte fecha um item
inteiro do pacote, não o aceite. Dependências VTX-144 e VTX-151 concluídas
na main. Modelo **sintético nomeado como tal** em tudo abaixo; nenhum número
é de modelo real do tek-catalog/tek-model.

## Divisão nomeada da tarefa (tamanho G)

- **Parte 1/3 (concluída antes):** camada de objetos sobre o IFC em Postgres
  `jsonb`, ida e volta, IDS de exemplo e medição sintética
  (`projects/plataforma-projetos/docs/poc/objetos-ifc.md` §§1–5).
- **Parte 2/3 (esta):** diff semântico entre versões por GlobalId e volta ao
  IFC só com os objetos alterados, com contrato de destaque para o
  visualizador.
- **Parte 3/3 (falta, donos nomeados):** Speckle hospedado por nós em
  ambiente com Docker (dono: ambiente com Docker); fluidez 3D e diff visual
  That Open × Speckle em navegador real; repetição com modelos reais do Eng
  (TM-261/TM-264, critério de campos e modelos do tek-catalog/tek-model) e
  validador do tek-catalog (TK-032); decisão final viável/não viável do
  aceite. Sem esses modelos e sem Docker nesta máquina, fechar o aceite
  seria fabricar evidência.

## O que foi entregue

- `core/vtx_ifc/diff_objetos.py`: contrato puro (sem IfcOpenShell)
  `diferenca(antes, depois)` sobre snapshots completos de `objetos.extrair`:
  adicionados, removidos, alterados com campos mudados, inalterados e
  `destaque` por GlobalId. Fail-closed: snapshot malformado devolve erros e
  nenhum diff parcial.
- `core/vtx_ifc/objetos.py`: `aplicar_diferenca(f, antes, depois)` envia a
  `aplicar` só os alterados, reporta `enviados`/`inalterados`/`destaque` e
  recusa adicionado/removido sem mutar
  (`criacao_exclusao_fora_da_camada`); criação segue nas funções de domínio.
- `projects/plataforma-projetos/docs/poc/objetos-ifc.md` §§6–7: parte 2
  registrada e parte 3 nomeada com donos.

## Testes e medição (sintéticos)

- `tests/test_diff_objetos_ifc.py`: 6 testes puros, executados localmente
  com Python 3.12 — 6/6 OK (sem mudança, campos na ordem do contrato,
  adicionado/removido ordenados, campo somente leitura visível no diff,
  snapshot malformado sem diff parcial, códigos de erro).
- `tests/test_objetos_ifc.py`: 3 testes novos de integração
  (`aplicar_diferenca` envia só o alterado e o IFC reflete nome/Pset;
  sem mudança envia 0; adicionado recusa sem mutar). IfcOpenShell não está
  instalado nesta máquina: esses 3 rodam no CI, junto da suíte inteira —
  não afirmo execução local deles.
- Medição local do diff (1% alterado): 2.000 objetos em 7,2 ms (20
  alterados; 5.255 bytes a enviar contra 526.223 do snapshot completo);
  20.000 objetos em 87,1 ms (200 alterados; 52.755 contra 5.282.223 bytes).
- `py_compile` dos 4 arquivos Python alterados/novos: OK. Ruff não está
  instalado nesta máquina; o gate de lint é o CI.

## Limites

Nenhum modelo real, nenhum Speckle, nenhuma medição de fluidez 3D, nenhum
validador do tek-catalog e nenhuma decisão final nesta parte — tudo isso é
a parte 3/3 com os donos acima. Sem custo, publicação/deploy, segredo, dado
pessoal ou A2 novo. Produtor não mescla nem revisa o próprio PR.
