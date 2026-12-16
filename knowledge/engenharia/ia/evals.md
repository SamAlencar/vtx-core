# Avaliação de qualidade da IA: evals de modelagem IFC

> VTX-163 · 16/12/2026 · Harness local: `scripts/evals_ifc.py` (testes: `tests/test_evals_ifc.py`). Base: funções de domínio da VTX-146 (`funcoes-de-dominio.md`).

## 1. Para que serve

Trocar modelo ou prompt sem medir é apostar. Este harness fixa **10 pedidos de referência** de modelagem, avalia o IFC resultante de cada um contra a especificação IDS do caso e compara a execução nova com a anterior: caso que aprovava e passou a falhar é **regressão nomeada** e bloqueia a troca até ser explicado.

O harness não chama modelo nenhum e não guarda prompt, dado de cliente nem arquivo de projeto: ele recebe os IFCs resultantes já gerados e devolve vereditos por caso. Quem gera (funções de domínio, script isolado ou agente) é indiferente para a avaliação.

## 2. Os 10 casos

| Caso | Pedido de referência (resumo) | Entidade exigida | Propriedade IDS |
|---|---|---|---|
| `parede-externa` | parede externa de alvenaria, 5 m | `IFCWALL` | `Pset_WallCommon.IsExternal` (booleano) |
| `parede-estrutural` | parede estrutural interna | `IFCWALL` | `Pset_WallCommon.LoadBearing` (booleano) |
| `porta-corta-fogo` | porta corta-fogo com classificação | `IFCDOOR` | `Pset_DoorCommon.FireRating` (rótulo) |
| `janela-externa` | janela na fachada | `IFCWINDOW` | `Pset_WindowCommon.IsExternal` (booleano) |
| `laje-portante` | laje do pavimento | `IFCSLAB` | `Pset_SlabCommon.LoadBearing` (booleano) |
| `pilar-portante` | pilar de concreto | `IFCCOLUMN` | `Pset_ColumnCommon.LoadBearing` (booleano) |
| `viga-portante` | viga de concreto | `IFCBEAM` | `Pset_BeamCommon.LoadBearing` (booleano) |
| `cobertura-externa` | cobertura do edifício | `IFCROOF` | `Pset_RoofCommon.IsExternal` (booleano) |
| `escada-interna` | escada entre pavimentos | `IFCSTAIR` | `Pset_StairCommon.IsExternal` (booleano) |
| `ambiente-nomeado` | ambiente da sala | `IFCSPACE` | `Pset_SpaceCommon.IsExternal` (booleano) |

O texto completo de cada pedido e a geração da IDS do caso vivem em `CASOS`/`gerar_ids` em `scripts/evals_ifc.py` — fonte única; esta tabela é só o mapa. Os casos são sintéticos e de referência interna: não são norma, não substituem verificação normativa nem a revisão do projetista.

## 3. Como rodar

```bash
python scripts/evals_ifc.py \
  --resultados resultados.json \
  --modelo "<rótulo do modelo>" \
  --prompt-versao "<versão do prompt>" \
  --baseline relatorio-anterior.json   # opcional, na troca de modelo/prompt
```

`resultados.json` é um objeto `{caso_id: caminho_do_ifc}` com o IFC gerado para cada pedido. A saída é o relatório JSON (modelo, versão do prompt, aprovados/total, erros nomeados por caso e, com `--baseline`, regressões e melhorias). Código de saída: `0` só com os 10 casos aprovados e nenhuma regressão; `1` caso contrário; `2` para manifesto inválido.

## 4. O que cada caso confere (fail-closed)

1. **Esquema aceito:** `FILE_SCHEMA` em `IFC4` ou `IFC4X3_ADD2`; esquema ausente ou outro reprova.
2. **Quantidade mínima** da entidade do caso no IFC resultante.
3. **IDS do caso:** toda entidade aplicável precisa da propriedade exigida, ligada por `IfcRelDefinesByProperties` ao conjunto certo, com o tipo de valor declarado quando a IDS o declara.
4. **Caso ausente reprova** e caso desconhecido no manifesto é reportado — nunca ignorado em silêncio.

## 5. Subconjunto IDS declarado (limite honesto)

O validador local cobre só duas facetas: aplicabilidade por `entity` e requisito `property` (conjunto + nome + tipo opcional). Qualquer outra faceta de requisito (`material`, `classification`, `attribute` etc.) é **recusada com erro nomeado**, nunca aprovada por omissão. IDS com `DOCTYPE`/`ENTITY` é recusada (proteção contra XXE) e há limites de tamanho para IFC e IDS.

Isso é um harness de regressão rápido e sem dependência, não um motor IDS completo: conformidade IDS integral, validação geométrica e IDS de cliente real são papel do motor real (ifctester, skill `ifc-python` da VTX-145) e da revisão do projetista. O leitor STEP é mínimo (entidades, conjuntos de propriedades e relações); texto de atributo contendo `);` pode confundir a divisão de entidades — IFC assim deve ser avaliado pelo motor completo.

## 6. Procedimento na troca de modelo ou prompt

1. Gerar os 10 IFCs com o modelo/prompt novo, a partir dos pedidos de `CASOS`, sem editar os pedidos para "ajudar" o modelo.
2. Rodar o harness com `--baseline` apontando para o relatório da configuração vigente.
3. **Regressão qualquer bloqueia a troca** até a causa ser nomeada (modelo, prompt ou caso desatualizado). Caso desatualizado muda por PR próprio, com o motivo registrado — nunca no mesmo PR da troca.
4. Guardar o relatório novo como baseline da próxima troca, com modelo e versão de prompt rotulados. Sem dado pessoal, sem IFC de cliente e sem texto de prompt no relatório.
5. Melhoria também é registrada: ela mostra o que a troca comprou, não só o que ela não quebrou.

## 7. Checklist

- [ ] Os 10 pedidos rodados sem edição oportunista.
- [ ] Relatório com modelo e versão de prompt rotulados.
- [ ] Zero regressões ou causa nomeada e troca bloqueada.
- [ ] Nenhum IFC de cliente, dado pessoal ou segredo no manifesto/relatório.
- [ ] Limite do subconjunto IDS lembrado: motor completo para conformidade real.
