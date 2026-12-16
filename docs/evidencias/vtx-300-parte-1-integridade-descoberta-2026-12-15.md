# VTX-300 — Parte 1/3: descoberta e integridade automatizadas

Data: 15/12/2026
Base: aa1dad314beafb17aa981973bb1595410c438cc6 (merge do PR #452, lote 52).

## Decisão de particionamento

O aceite total da VTX-300 abrange uma base documental extensa e duas linhas de trabalho distintas: integridade automatizada do catálogo e auditoria/curadoria documental individual. Para evitar incrementos fragmentados, a entrega foi dividida antes da execução em três partes completas:

1. **Parte 1/3 — descoberta e integridade automatizadas:** identificar documentos sem registro, registros órfãos/duplicados, metadados ausentes ou inválidos, referências quebradas/fora do repositório/equivalentes, falhas de resolução e revisão vencida. Esta parte fecha o contrato de validação automatizada e sua regressão integrada.
2. **Parte 2/3 — auditoria documental e reconciliação final da cobertura elegível:** confrontar a matriz de 104 registros pendentes com os documentos, relatórios e exclusões de escopo na base resultante, mantendo cobertura exata e proveniência verificável.
3. **Parte 3/3 — curadoria e maturidade:** atribuir maturidade, proprietário e datas/intervalos de revisão somente quando evidência documental suficiente sustentar cada valor; manter pendente o que não puder ser comprovado.

## Escopo fechado nesta parte

- O validador rejeita raiz de catálogo que não seja objeto e coleção documentos ausente ou mal tipada.
- Registros mal tipados e metadados textuais não-string/vazios geram diagnósticos, sem interromper a varredura.
- revisar_em_dias exige inteiro positivo, rejeitando booleanos (que em Python são subclasses de int); revisado_em exige data ISO válida.
- Classes de uso mal tipadas são diagnosticadas sem exceção de tipo.
- A data de revisão vencida é calculada somente com data e intervalo válidos.
- Permanecem as proteções já integradas: descoberta de documentos sem registro e entradas órfãs, referências inválidas/quebradas/externas, duplicidade textual e equivalente, ciclos de links simbólicos e continuidade da varredura.

## Arquivos

- scripts/validar_catalogo.py: validação defensiva da raiz, dos tipos de metadados e do intervalo de revisão.
- tests/test_vtx300_parte1_integridade.py: regressões integradas para estrutura inválida, metadados mal tipados, uso, referências quebradas e revisão vencida.
- knowledge/INDEX.md: descrição da Parte 1 e das partes restantes.
- backlog/projeto.yaml e backlog/2026-12-15.yaml: particionamento e reconciliação explícitos.

## Baseline observada

- Catálogo: 110 registros; 104 com curadoria pendente; 6 completos.
- Descoberta estrutural: 0 documentos sem registro na base informada.
- Matriz do lote 36: 104 linhas de registros pendentes, com 98 auditorias documentais (97 anteriores + 1 no lote 36) e 6 exclusões de escopo explícitas. A Parte 2 fará a reconciliação final dessa matriz contra a base atual.
- Lotes 40–52: contratos e evidências individuais presentes na árvore da base; o PR #452 integra o lote 52.

## Verificações

- Teste dedicado: python -m unittest tests.test_vtx300_parte1_integridade.
- Suíte: python -m unittest discover tests.
- Lint: ruff check scripts/validar_catalogo.py tests/test_vtx300_parte1_integridade.py.
- CI obrigatório: confirmar todos os gates na HEAD final exata do PR; nenhum resultado é antecipado neste relatório.

## Limites e segurança

- Nenhum documento-fonte foi promovido ou alterado; os 104 registros pendentes continuam pendentes.
- Nenhuma maturidade, proprietário ou revisão foi inferida.
- Fixtures sintéticas e arquivos do próprio repositório; sem contas, credenciais, segredos, dados pessoais, custos, deploy, publicação, ações administrativas ou A2.
- ROADMAP não editado manualmente; permanece exclusivamente sob scripts/gerar_roadmap.py.
- Parte 1/3 não conclui a VTX-300. Partes 2/3 e 3/3 continuam abertas.
- Produtor não mescla.
