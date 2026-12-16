# VTX-151 — fechamento do ADR de versionamento de modelos IFC (2026-12-16)

## Aceite do mestre

«Proposta de ADR com prós e contras» para identidade por GlobalId,
armazenamento de versões (completo × delta), diff semântico, merge e
conflitos, pesquisando abordagens abertas (ex.: IfcDiff do IfcOpenShell).

## Evidência

O ADR já estava na main em `knowledge/engenharia/bim/versionamento-ifc.md`
e registrado no `knowledge/INDEX.md`, sem fechamento formal:

- identidade por `GlobalId`, risco de exportador que regera ids e
  mitigação com detector (>50% de ids novos) e casamento heurístico (§2);
- medição local com IfcOpenShell/ifcdiff 0.9.0 e 2.000 paredes: diff
  semântico, IfcDiff atributos/propriedades e geometria, GlobalId
  regerados e tamanhos completo × delta (§3);
- quatro opções de armazenamento com prós e contras — A snapshot
  completo, B delta textual, C objetos por hash, D híbrido — e referências
  abertas com licença (Speckle, BIMserver, IFC5/IFCX) (§4);
- diff em níveis elemento/propriedade/geometria/visual (§5), branches e
  merge de 3 vias por elemento com granularidade de propriedade (§6);
- decisão proposta D (snapshot completo + índice por elemento), decisão
  de 31/10 do IFC fechado imutável como entregável e consequências (§§7–8).

## Exercício sintético de fechamento

`tests/test_versionamento_ifc.py` exercita, em simulação sintética com um
modelo de referência mínimo das regras dos §§2 e 6 (não é código de
produto), os casos nomeados no checklist do ADR:

| Caso | Resultado esperado e obtido |
|---|---|
| Merge sem conflito (propriedades distintas + elemento novo) | aplica os dois lados, 0 conflitos |
| Conflito de Pset (mesma propriedade, valores diferentes) | conflito `(g1, Qto.Altura)`, valor não aplicado |
| Remoção × edição e remoção × nova relação `IfcRelVoidsElement` | conflito de elemento nos dois casos |
| Remoção sem edição do outro lado | remoção aplicada, 0 conflitos |
| Detector: GlobalId todos regerados, classes iguais | suspeito (oferecer casamento heurístico) |
| Detector: edição normal (1 elemento novo de 5) | não suspeito |
| Detector: ids regerados mas classes diferentes | não suspeito |

No exercício, «contagem por classe parecida» foi operacionalizado como
mesmo conjunto de classes com contagens iguais; o limiar fino de
produção é decisão da implementação, não deste ADR.

## Limites fora do aceite

- Implementação das tabelas `commit`/`branch`/`elemento_versao`, commit
  via script IfcOpenShell com validação IDS e diff de geometria em fila:
  checklist de implementação do ADR, tarefas próprias.
- Viewer/diff visual: VTX-144; receitas backend e validação IDS reais:
  VTX-145; prova com arquivos reais grandes e camada de objetos: VTX-152.
- A simulação sintética não prova comportamento de exportadores reais
  nem desempenho; a medição do §3 é local e de 31/10/2026.

Sem A2 novo (A2-2026-002 já registrada), custo, conta, segredo, dado
pessoal ou publicação. VTX-151 concluída com evidência, sujeita a CI
verde e veredito independente na HEAD final exata antes do merge
sequencial. Produtor não mescla.
