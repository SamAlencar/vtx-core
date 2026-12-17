# Evidência VTX-152 parte 3 (lado That Open) — desempenho 3D e diff visual em escala sintética (2026-12-17)

VTX-152 segue **em andamento (parcial nomeada)**: esta entrega fecha a
metade executável da parte 3 (fluidez 3D e diff visual do lado That Open),
não o aceite. Dependências VTX-144 e VTX-151 concluídas na main
`cc2e37de`. Modelo **sintético nomeado como tal** em tudo abaixo; nenhum
número é de modelo real do tek-catalog/tek-model.

## Divisão nomeada da tarefa (tamanho G)

- **Parte 1/3 (concluída antes):** camada de objetos sobre o IFC em
  Postgres `jsonb`, ida e volta, IDS de exemplo e medição sintética
  (`projects/plataforma-projetos/docs/poc/objetos-ifc.md` §§1–5).
- **Parte 2/3 (concluída antes):** diff semântico entre versões por
  GlobalId, volta ao IFC só com alterados e contrato de destaque
  (§6 do mesmo documento).
- **Parte 3/3, lado That Open (esta):** fluidez 3D e diff visual em
  navegador real, em escala sintética de 2.000 e 10.000 paredes.
- **Parte 3/3, restante (falta, donos nomeados):** Speckle hospedado por
  nós em ambiente Docker com imagens aprovadas/pinadas por digest (dono:
  Samuel aprova ambiente/imagens; sem custo nem publicação) e a
  comparação That Open × visualizador do Speckle; repetição com modelos
  reais do Eng (TM-261/TM-264) e validador do tek-catalog (TK-032);
  decisão final viável/não viável do aceite. Sem isso, fechar o aceite
  seria fabricar evidência.

## O que foi entregue

- `.cursor/skills/ifc-web/e2e/gerar-modelo-sintetico.mjs`: gerador puro e
  determinístico de IFC4 sintético (N paredes em grade, forma
  compartilhada no padrão da fixture `parede-ifc4.ifc`, GlobalId de 22
  caracteres derivado do índice), categorias do diff disjuntas a 1% cada
  (alterados/adicionados/removidos, mesma proporção das partes 1 e 2) e
  resumo puro de tempos de quadro (média, p95, máximo, fps). Fail-closed
  fora de 100–50.000 paredes e em quadro inválido.
- `.cursor/skills/ifc-web/e2e/pagina.mjs`: etapa
  `desempenho-diff-visual` no harness da VTX-144 — para 2.000 e 10.000
  paredes, mede geração do IFC, carga no That Open/Fragments
  (`viz.carregar`), destaque das três categorias por GlobalId
  (`viz.destacar`: âmbar/verde/vermelho sobre a união das versões),
  órbita de câmera de 60 quadros com deltas de `requestAnimationFrame`,
  chamadas/triângulos do renderer e pixels/cores distintas do canvas.
- `.cursor/skills/ifc-web/e2e/executar.mjs`: rota local do gerador na
  allowlist (nenhuma requisição externa), timeout do harness de 90 s
  para 240 s e validação fail-closed da etapa nova: escala ausente,
  carga sem evidência, categoria destacando menos que o esperado, menos
  de 30 quadros, p95 de quadro acima de 1.000 ms (travamento) ou
  desenho/pixels sem as cores do diff reprovam o job `ifc-web`.
- `projects/plataforma-projetos/docs/poc/objetos-ifc.md` §8: método,
  limites e restante da parte 3 com donos.

## Testes e medição

- `gerar-modelo-sintetico.test.mjs`: 4 testes puros novos (GlobalId
  válido/determinístico/único; categorias 1% disjuntas em 2.000/10.000;
  IFC com N paredes e GlobalIds únicos, determinístico; resumo de
  quadros) — executados localmente com Node 24, 4/4 OK. Geração local:
  2.000 paredes = 416.559 bytes em ~8 ms; 10.000 = 2.154.198 bytes em
  ~21 ms (máquina local, só geração do texto).
- `executar.test.mjs`: 8 testes (7 existentes atualizados com a etapa
  nova + 1 de reprovação por destaque incompleto/travamento/sem etapa)
  — executados localmente, 8/8 OK.
- Navegador real: roda no job `ifc-web` do CI (Chrome headless,
  WASM/Worker do próprio domínio, SwiftShader sem GPU). Os números de
  carga/diff/quadros de cada execução saem no JSON do harness no log do
  job; não afirmo número de fluidez local porque esta máquina não rodou
  o navegador do harness. O CI verde na HEAD do PR é a evidência da
  execução; o revisor confere o log do job `ifc-web`.
- Sem mudança em Python: ruff/mypy não se aplicam ao diff; o gate é o CI.

## Declaração de reuso

Reaproveitado sem reescrever: harness e2e da VTX-144 (`pagina.mjs`,
`executar.mjs`, validação de rede local e pixels), visualizador That
Open (`visualizador.ts`: `carregar`/`destacar` por GlobalId), padrão de
geometria da fixture `parede-ifc4.ifc`, contrato de destaque da parte 2
(`core/vtx_ifc/diff_objetos.py`, categorias por GlobalId) e a proporção
de 1% alterado das medições das partes 1 e 2. Novo só o gerador
sintético, a etapa de medição e a validação correspondente. Nenhuma
dependência nova, nenhum download em runtime.

## Limites

Fluidez medida no CI é piso por renderização de software (SwiftShader),
não experiência em GPU/aparelho do usuário. Nenhum Speckle, nenhuma
comparação entre visualizadores, nenhum modelo real, nenhum validador do
tek-catalog e nenhuma decisão final nesta parte — restante nomeado
acima com donos. Sem custo, publicação/deploy, segredo, dado pessoal ou
A2 novo. Produtor não mescla nem revisa o próprio PR.
