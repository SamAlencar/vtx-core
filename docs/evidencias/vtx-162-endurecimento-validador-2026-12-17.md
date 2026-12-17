# VTX-162 — endurecimento do validador do dataset (17/12/2026)

## Entrega

Reverificação do aceite na `main` `efc69690` (preparação mesclada no
PR #634, `merged=true` conferido pela API): esquema, consentimento,
anonimização, opt-out, retenção, curadoria/vieses, exemplo sintético e
validador já entregues; dependências VTX-146/VTX-150 concluídas. O
restante de ativação segue dono de Samuel/advogado/produto real (abaixo),
mas a sondagem do validador fail-closed reproduziu lacunas executáveis
sem A2, corrigidas neste pacote. A VTX-162 segue **parcial nomeada (não
concluída)**, status `aguardando` no mestre e uma entrada no diário de
2026-12-17: nenhum registro real foi capturado.

## Lacunas reproduzidas e fechadas

| Lacuna (antes) | Correção |
|---|---|
| Tipo não-hashable (`escopo` aninhado, `origem` lista) derrubava o validador com `TypeError` | Enum/escopo só aceitam `str`; recusa com caminho:código |
| `NaN`/`Infinity` em parâmetro passava; constante não finita no JSON também | Número não finito recusa; `parse_constant` recusa o arquivo (saída 2) |
| Chave JSON duplicada escondia o primeiro valor (ex.: consentimento revogado) | `object_pairs_hook` recusa duplicada em qualquer nível (saída 2) |
| Chave composta `nome_do_cliente`, CPF/CNPJ sem formato, `www.`, GlobalId IFC e e-mail em `versao_termo` passavam | Varredura por token de chave e padrões sem formato/`www.`/GlobalId; versão de termo/prompt varrida |
| Campo extra com nome-identificador era ecoado no erro | Só nome de campo seguro é ecoado; o resto devolve código genérico |
| Consentimento/anonimização posteriores à criação, `criado_em` sem hora/fuso e `versao_esquema: 1.0` passavam | Cronologia, instante ISO com fuso e inteiro exato exigidos |
| `id_registro` duplicado no lote passava | Lote recusa com `duplicado_no_lote`, sem ecoar o id |
| `ref_anonima`/`estado` em lista derrubavam com `TypeError` (revisor) | Só `str` entra no conjunto de refs e nas comparações de estado; recusa com código |
| Chave concatenada `globalid`/`nomecliente`/`username` e CPF espaçado passavam (revisor final) | Substring forte de identificador na chave sem separador e padrão de CPF espaçado recusam sem ecoar |
| JSON muito aninhado derrubava a CLI com `RecursionError` (revisor final) | Parser recusa como arquivo inválido, saída 2, sem traceback |

Contrato automatizado ampliado em
`tests/test_vtx162_dataset_fine_tuning.py` (mutações acima, CLI com JSON
estrito e lote duplicado, esta evidência); exemplo sintético do documento
e registro consentido sintético seguem válidos.

## Restante nomeado (parcial)

- Samuel: lançamento/validação comercial (adiada até 3 clientes
  pagantes), decisão de ativar a captura e provedor/custo de treino.
- Advogado: consentimento final alinhado à VTX-160; encarregado VTX-083.
- Produto: captura só após opt-in, anonimizador na origem, vínculo
  pessoa ↔ registros fora do dataset, opt-out, expurgo, acesso restrito.
- Qualidade: primeiro lote real validado e modelo aprovado nas evals
  VTX-163 antes de qualquer uso.

## Declaração de reuso

- `knowledge/engenharia/ia/dataset-fine-tuning.md` e
  `docs/evidencias/vtx-162-dataset-fine-tuning-2026-12-17.md` — contrato e
  aceite da preparação mesclada (PR #634), reusados sem reescrever.
- `scripts/validar_dataset_fine_tuning.py` /
  `tests/test_vtx162_dataset_fine_tuning.py` — validador e contrato
  existentes, endurecidos no mesmo arquivo, sem validador paralelo.
- `backlog/projeto.yaml` (VTX-162) e `backlog/2026-12-17.yaml` — status
  `aguardando` preservado, uma entrada de diário estendida.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.
- `knowledge/ROADMAP.md` — status, título e entregável inalterados, sem
  diff esperado; paridade do gerador conferida no gate de qualidade.

## Limites

Endurecimento de validador com sintéticos: não prova anonimização
perfeita de texto livre (revisão humana amostral segue obrigatória), não
ativa captura, não pede consentimento e não treina modelo. Sem A2
executado, custo, publicação, segredo ou dado real/pessoal. Produtor não mescla
nem revisa o próprio PR; revisão independente confere CI e
veredito na HEAD final exata.
