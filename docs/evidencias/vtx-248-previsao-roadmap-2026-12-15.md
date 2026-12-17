# VTX-248 — Previsão de conclusão no ROADMAP: evidência de fechamento (2026-12-15)

Base conferida: `main` em `c752eb212d0eb2275cbc73c02b70f66d2584936d`
(merge do PR #502/VTX-293). Produtor não mescla o próprio PR; o fechamento
vale com CI verde e veredito independente na HEAD final exata.

## Aceite do mestre, item a item

Aceite registrado em `backlog/projeto.yaml` (VTX-248): campo `tamanho`
(P, M ou G) em toda tarefa aberta; previsão por throughput dos diários com
o método da VTX-030 (`knowledge/gestao/estimativas.md`); data-base igual ao
diário mais recente, para o ROADMAP ser reproduzível;
`tests/test_previsao_backlog.py`; `validar_backlog` recusando tamanho fora
de P/M/G; e `gerar_roadmap` escrevendo a seção de previsão.

| Item do aceite | Evidência na main conferida |
|---|---|
| Tamanho P/M/G em toda tarefa aberta | `test_toda_tarefa_aberta_tem_tamanho` em `tests/test_previsao_backlog.py`, sobre o backlog real carregado por `backlog_lib.carregar` |
| Previsão por throughput dos diários (método VTX-030) | `scripts/previsao_backlog.py`: janela de 28 dias, dia ativo com trabalho registrado (inclui dias sem conclusão, throughput zero), cada conclusão contada uma vez na primeira data, P50 otimista e P15/ondas realista; testes de janela, dia ativo, primeira conclusão, aguardando e ciclo em `tests/test_previsao_backlog.py` |
| Data-base reproduzível | Data-base é a do diário mais recente (`throughput` usa `max` das datas), não o relógio; ROADMAP da main traz "Previsão de conclusão (base 15/12/2026)" |
| Tarefas distintas versus unidades de esforço | P/M valem 1 unidade e G vale 2; `test_contagem_de_tarefas_separada_de_unidades_de_esforco` e `test_resumo_nomeia_tarefas_e_unidades` |
| `validar_backlog` recusa tamanho fora de P/M/G | `scripts/validar_backlog.py` emite erro `tamanho ... fora de P, M ou G (VTX-248)`; o check `qualidade` do CI roda o validador sobre o backlog real |
| `gerar_roadmap` escreve a seção | Seção "Previsão de conclusão" no `knowledge/ROADMAP.md` da main (87 tarefas pendentes; 69 executáveis/75 unidades; tabela por fase com otimista/realista/aguardando/G a refinar) e `test_roadmap_versionado_corresponde_ao_gerador` garantindo paridade com `scripts/gerar_roadmap.py` |

## Lacuna fechada neste pacote: filtro de pilotos

A parcial registrada da VTX-248 era o resumo geral misturar os pilotos
(F11 acompanhamento e F13 plataforma-projetos) com o restante executável —
na main conferida, 29 das 69 tarefas executáveis são dos pilotos
(F11: 11; F13: 18), restando 40 fora deles. A leitura que o Samuel pede
(executáveis fora dos pilotos) exigia conta manual a partir da tabela.

Neste pacote, `prever` passa a calcular o subtotal executável fora dos
pilotos (`FASES_PILOTO = {"F11", "F13"}`: tarefas, unidades e datas
otimista/realista próprias, com a cadeia de dependências dessas tarefas) e
a seção gerada ganha a linha "Fora dos pilotos (F11/F13), só executáveis".
Os pilotos continuam nas linhas por fase e nos totais gerais — nada é
escondido nem removido da previsão. Teste sintético novo
(`test_fora_dos_pilotos_separa_f11_e_f13`) cobre piloto executável,
piloto concluído, aguardando fora dos pilotos e a linha do resumo; o teste
do ROADMAP real passa a exigir a linha. Método atualizado em
`knowledge/gestao/estimativas.md` §3.1.

## Reconciliação do backlog

- `backlog/projeto.yaml`: VTX-248 `concluído`, aceite preservado e
  evidência registrada nas notas.
- `backlog/2026-12-15.yaml`: entrada `concluído` da VTX-248.
- `knowledge/ROADMAP.md`: regenerado somente pelo gerador oficial
  `scripts/gerar_roadmap.py` no mesmo diff (a VTX-248 sai da lista e a
  seção de previsão ganha a linha fora dos pilotos; números finais são os
  do gerador na HEAD do PR, conferidos pelo teste de paridade no CI).

## Limites

- A previsão continua sendo estimativa por throughput histórico, não
  compromisso: tarefas `aguardando` seguem sem data absoluta e G continua
  aproximado como 2 unidades até a decomposição.
- Calibração do método contra prazo real é a VTX-030, não alterada.
- Sem A2, custo, conta nova, segredo, dado pessoal, publicação ou deploy.

---

## Complemento de rastreabilidade — 2026-12-17

Revalidação somente-leitura pela API GitHub da main vigente (base deste
complemento): a VTX-248 permanece `concluído` no mestre. O PR #504 está
fechado e mesclado; seu pacote contém a implementação do subtotal
executável fora dos pilotos F11/F13, testes e regeneração oficial do
ROADMAP. A main atual já exibe a previsão com data-base 17/12/2026 e a
linha "Fora dos pilotos (F11/F13), só executáveis".

A suíte existente `tests/test_previsao_backlog.py` cobre explicitamente:
dia ativo sem conclusão (zero no denominador), dia sem atividade,
múltiplas conclusões no mesmo dia, ID repetido contado uma vez, ciclos
rejeitados com IDs, tarefas versus unidades, subtotal fora dos pilotos e
paridade do ROADMAP versionado com o gerador. O aceite funcional original
não foi reaberto nem duplicado.

### Declaração de reuso

- **Reaproveitados:** `scripts/arsenal/medir_uso.py` e seu validador
  `validar_registro_acesso` para manter o formato já adotado; o registro
  JSONL existente e o esquema da VTX-076; esta evidência original como
  fonte canônica; o diário atual como trilha da reconciliação.
- **Consultados:** `backlog/projeto.yaml`, `backlog/2026-12-15.yaml`,
  `knowledge/ROADMAP.md`, `knowledge/gestao/estimativas.md`,
  `scripts/previsao_backlog.py`, `scripts/gerar_roadmap.py`,
  `tests/test_previsao_backlog.py` e o README/esquema da frequência.
- Não foi criado instrumento paralelo, copiado código externo ou feito
  clone. A lógica de previsão e o gerador oficial permanecem os já
  entregues no PR #504.

### Frequência de acesso

A conferência do JSONL mensal não encontrou registro anterior da VTX-248.
Para não fabricar histórico, este complemento registra somente a execução
de rastreabilidade de 17/12/2026 como `origem: declarado`; não reconstrói
os acessos históricos da implementação de 15/12. Registro:
`2026-12-17-vtx-248-produtor-rastreabilidade` em
`registro/frequencia-acesso/2026-12.jsonl`.

### ROADMAP e limites

Nenhum campo de status, tamanho, prioridade ou dependência foi alterado
neste complemento; por isso o ROADMAP gerado vigente foi preservado sem
edição manual nem regeneração artificial. A paridade continua protegida
por `test_roadmap_versionado_corresponde_ao_gerador`. Previsões continuam
estimativas, não compromissos. Sem A2, custo, publicação, segredo, dado
pessoal ou mudança administrativa. O revisor independente corrigiu a
linha em branco excedente no fim deste arquivo (lint-markdown MD012 na
HEAD despachada), ajustou o teste de contrato para validar os registros
do produtor e do revisor e registrou a própria frequência declarada
(`2026-12-17-vtx-248-revisor-rastreabilidade`), sem ampliar o escopo.
