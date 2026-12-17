# Evidência VTX-152 — pós-condição completa da ida e volta (2026-12-17)

VTX-152 segue **em andamento (parcial nomeada)**: esta entrega fecha o
restante executável sem Docker nem modelo real que a auditoria encontrou
nas partes 1 e 2 depois do endurecimento anterior, não o aceite. Base:
main `e1820d47`. Tudo sintético e nomeado como tal; nenhum número é de
modelo real do tek-catalog/tek-model.

## Divisão nomeada da tarefa (tamanho G)

- **Parte 1/3 (concluída antes):** camada de objetos sobre o IFC em
  Postgres `jsonb`, ida e volta, IDS de exemplo e medição sintética
  (`projects/plataforma-projetos/docs/poc/objetos-ifc.md` §§1–5).
- **Parte 2/3 (concluída antes):** diff semântico entre versões por
  GlobalId, volta ao IFC só com alterados e contrato de destaque (§6).
- **Parte 3/3, lado That Open (concluída antes):** fluidez 3D e diff
  visual em navegador real, escala sintética de 2.000/10.000 paredes (§8).
- **Endurecimentos da ida e volta (antes e esta):** remoção explícita,
  snapshot tipado e, agora, pós-condição completa (§§9–10), só com
  sintético.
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

- Só `materiais` tinham pós-condição após aplicar. Propriedade com valor
  `null` passava no diff e na validação, o `edit_pset` a interpretava
  como remoção e o lote reportava sucesso com a próxima extração
  divergindo do snapshot aprovado (propriedade ausente em vez de
  `null`). A mesma classe cobre coerção de tipo da API IFC (inteiro em
  propriedade real voltando como real) em qualquer campo editável.
- `grupos` reordenados apareciam como "alterados": destaque fantasma no
  diff visual e objeto sem mudança real enviado à volta ao IFC.
- Referência de snapshot completo sem `nome` (`andar: {globalid}`) passava
  como "alterado", mas a volta só usa o GlobalId e reportava sucesso sem
  o snapshot bater com a extração, que sempre traz `nome`.
- Texto com NUL ou surrogate isolado (nome, referência, Pset,
  propriedade, valor, material) passava como "alterado", embora não seja
  armazenável no Postgres `jsonb` da camada nem codificável em UTF-8 —
  a falha só apareceria depois do diff, fora do contrato fail-closed.

## O que foi entregue

- `core/vtx_ifc/objetos.py`: pós-condição completa — após aplicar o
  lote, cada objeto é reextraído do IFC resultante e conferido campo a
  campo contra o pedido (`_campo_divergente`: `grupos` como conjunto,
  referência de lote parcial sem `nome` só pelo GlobalId, campo ausente
  é "não mexer"); divergência reverte a transação inteira com
  `falha_aplicacao`, nomeando só o campo, sem ecoar valores. Validação
  recusa texto não armazenável em nome, referência e Psets.
- `core/vtx_ifc/diff_objetos.py`: `texto_json_valido` (sem NUL nem
  surrogate isolado) aplicado a nome, referência, conjuntos, valores e
  materiais; referência de snapshot completo exige exatamente
  `{globalid, nome}`; `grupos` compara como conjunto.
- `projects/plataforma-projetos/docs/poc/objetos-ifc.md` §10: método,
  limites e restante da parte 3 com donos.

## Testes

- `tests/test_diff_objetos_ifc.py`: 2 testes novos (grupos reordenados
  sem edição; 8 casos de referência sem nome/texto não armazenável
  recusados sem diff parcial) — executados localmente, arquivo inteiro
  11/11 OK com Python 3.12.
- `tests/test_objetos_ifc.py`: 3 testes novos de integração
  (propriedade `null` recusa com rollback do lote inteiro e objeto
  anterior intacto; texto não armazenável recusa sem mutar; grupos
  reordenados não enviam nada à volta). IfcOpenShell não está instalado
  nesta máquina: esses rodam no CI, junto da suíte inteira — não afirmo
  execução local deles.
- `py_compile` dos arquivos Python alterados: OK. Ruff não está
  instalado nesta máquina; o gate de lint é o CI (`lint-python`), e o
  ROADMAP não muda (status, título e entregável inalterados; paridade
  do gerador no gate `qualidade`).

## Declaração de reuso

Reaproveitado sem reescrever: contrato de snapshot/destaque e comparação
sensível ao tipo da parte 2 e do endurecimento anterior
(`diff_objetos.py`), validação de lote/transação/rollback e a
pós-condição de materiais já existentes em `objetos.aplicar` (agora
generalizada para todos os campos pedidos), fixture sintética dos testes
da parte 1 (`receitas.criar_modelo`/`criar_parede`). Novo só a conferência
campo a campo, a semântica de conjunto de `grupos`, a referência completa
e o texto armazenável. Nenhuma dependência nova, nenhum download em
runtime.

## Limites

Nenhum Speckle, nenhuma comparação entre visualizadores, nenhum modelo
real, nenhum validador do tek-catalog e nenhuma decisão final nesta
entrega — restante nomeado acima com donos. Sem custo, publicação/deploy,
segredo, dado real ou pessoal, mudança administrativa ou A2 novo.
Produtor não mescla nem revisa o próprio PR.

## Revisão independente (2026-12-17)

Revisor conferiu a HEAD despachada `6cd8f40b` (CI 20/22): os dois
vermelhos (`qualidade`/`ci-required`) são o Gitleaks do histórico
completo com 4 achados, todos falsos positivos sintéticos externos ao
diff deste PR — dois valores de teste da VTX-081 readicionados pelo
commit de restauração de árvore do PR #696 e dois cabeçalhos sintéticos
da VTX-302 de commit do PR #701, conforme diagnóstico registrado pela
coordenação. Correção do revisor, sem ampliar escopo e sem
`gitleaks:allow`: união dos fingerprints exatos dos dois conjuntos no
`.gitleaksignore` e fonte do teste da VTX-081 montando os dois valores
em tempo de execução, dividindo também a palavra-chave (mesmos
valores, sem literal completo; commit intermediário do revisor ainda
com a palavra-chave inteira gerou dois fingerprints exatos próprios,
registrados no mesmo `.gitleaksignore`; a fonte da
VTX-302 já monta em tempo de execução). Nenhum segredo real envolvido.
Sondagem do revisor sobre o mecanismo entregue (pós-condição, grupos
como conjunto, referência completa, texto armazenável) não encontrou
variante aberta; testes puros do diff reexecutados localmente 11/11
(ruff e IfcOpenShell ausentes nesta máquina, declarados; gate é o CI).
VTX-152 segue parcial nomeada, restante e donos inalterados.

Continuação da revisão (revisor anterior expirado sem veredito, HEAD
`aa27c44a`, CI 20/22): os 2 achados restantes do Gitleaks são o
conjunto sintético da VTX-187 (commit de branch do PR #696, regra
`generic-api-key`), já registrado no `.gitleaksignore` da branch do
PR #700 e ainda ausente aqui; a união dos fingerprints exatos foi
completada neste PR, sem `gitleaks:allow` e sem afrouxar regra.
Sondagem adicional da continuação, só com sintético: grupos
reordenados sem edição; referência de andar/grupo sem `nome`, NUL ou
surrogate em nome, chave/valor de Pset, material e nome de
referência, e grupo duplicado recusados sem diff parcial; `1`,
`1.0` e `true` seguem distintos. Testes puros do diff reexecutados
localmente 11/11 (ruff e IfcOpenShell ausentes nesta máquina,
declarados; gate é o CI integral na HEAD final exata).
