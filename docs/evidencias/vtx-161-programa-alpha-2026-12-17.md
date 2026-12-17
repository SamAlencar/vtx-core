# VTX-161 — programa alpha com 5 a 10 projetistas: preparação (17/12/2026)

## Entrega

Pacote executável de preparação entregue inteiro em
`knowledge/processos/programa-alpha.md`, sem A2, custo, publicação, contato
com terceiros ou dado real. A VTX-161 segue **parcial nomeada (não
concluída)**, status `aguardando` no mestre e no diário: o programa não foi
ativado e nenhum projetista foi convidado.

## Aceite versus evidência

| Critério do mestre | Evidência |
|---|---|
| Recrutamento | §2 critérios de seleção (5 a 10, inclusão/exclusão, ficha de triagem) e §3 fluxo com portão de ativação e convite um a um aprovado pelo Samuel |
| Termo de teste | §5 minuta com cláusulas mínimas, marcada não vigente/não assinável, revisão por advogado e aprovação do Samuel como portão |
| Roteiro | §6 roteiro de sessões 0–4 com duração alvo, conteúdo e saída registrada |
| Métricas (tempo com/sem IA, uso pelo contratante, colaboração) | §7 planilha de métricas modelo com exemplo sintético `alpha-exemplo`, definições, variação só em pares equivalentes e ausência como não medido |
| Decisão de seguir | §8 seguir/pivotar/parar com critérios de leitura e decisão do Samuel |
| Convite modelo sintético | §4 modelo com campos `[A CONFIRMAR]`, sem preço, prazo ou promessa |
| Checklist de ativação | §9 portões com donos (Samuel, advogado, produto testável) |

Contrato automatizado: `tests/test_vtx161_programa_alpha.py` (estado não
ativado, aceite, fronteiras VTX-160/VTX-162, links, catálogo/roteamento/
INDEX, backlog com uma entrada no diário de 2026-12-17 e esta evidência).

## Catálogo, roteamento e índice

- `knowledge/catalogo.yaml`: +1 registro `experimental`, operacional, sob
  demanda (141 registros, 130 completos, 11 pendentes, 0 sem registro);
  contagens históricas dos testes do catálogo atualizadas no mesmo pacote.
- `knowledge/roteamento.json`: exclusão justificada em `fora_roteamento`
  (programa em preparação, aguardando validação comercial; roteamento
  próprio nasce na ativação).
- `knowledge/INDEX.md`: linha de intenção e documento 123 (parcial).
- ROADMAP: status, título e entregável inalterados, sem diff esperado;
  paridade do gerador (`scripts/gerar_roadmap.py`) a conferir na revisão.

## Restante nomeado (parcial)

- Samuel: gatilho comercial (tarefa adiada até 3 clientes pagantes;
  antecipar é decisão registrada dele), lista de candidatos e convites,
  valores dos critérios de seguir/pivotar/parar e aprovação do termo.
- Advogado: revisão do termo de teste, alinhada às minutas preliminares da
  VTX-160; encarregado de dados pela VTX-083.
- Dependência VTX-084: documento do fluxo de entrevista existe e foi
  reusado, mas a tarefa segue `a fazer` no mestre.
- Produto testável por terceiros com acesso controlado e exclusão de dados;
  turma real de 5 a 10 projetistas, sessões executadas e métricas reais.
- Fora do alpha: captura para fine-tuning (VTX-162) e qualquer cobrança.

## Declaração de reuso

- `backlog/projeto.yaml` (VTX-161) — aceite, dependência VTX-084, adiamento
  até 3 clientes pagantes e entregável.
- `knowledge/processos/fluxos/entrevista-cliente.md` (VTX-084) — condução
  sem induzir e evidência por fato/compromisso, reusados no roteiro e em H4.
- `knowledge/processos/metricas-software-house.md` — fonte antes do número,
  ausência não é zero e métrica ligada a decisão, reusados na planilha.
- `knowledge/processos/governanca-e-aprovacoes.md` — contato comercial, dado
  pessoal e publicação como decisão do Samuel (A2).
- `docs/evidencias/vtx-160-minutas-juridicas-2026-12-17.md` — fronteira do
  termo de teste com as minutas preliminares; nada aqui é parecer jurídico.
- `registro/frequencia-acesso/README.md` — registro de frequência do produtor
  em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Preparação documental com exemplo sintético: não comprova demanda, ganho de
tempo, disposição a pagar nem prontidão do produto. Produtor não mescla nem
revisa o próprio PR; revisão independente confere CI e veredito na HEAD
final exata.
