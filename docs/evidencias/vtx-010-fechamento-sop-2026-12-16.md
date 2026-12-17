# VTX-010 — fechamento do SOP de fluxo entre agentes (16/12/2026)

## Objetivo e limite do aceite

Fechar a VTX-010 pelo seu aceite real: o SOP operável na fase atual
em `knowledge/processos/fluxo-entre-agentes.md`. Os portões da fase
futura não são aceite desta tarefa e seguem em tarefas próprias,
sem serem apagados nem presumidos:

- VTX-227 — identidade GitHub distinta do revisor e integração
  automática na operação com clientes (meta futura; depende de
  conta/GitHub App do Samuel).
- VTX-250 — completar os portões administrativos do ruleset
  (aprovação obrigatória, resolução de conversas e evidência de
  recusa de push direto). A recusa de push direto não foi ensaiada
  e não é alegada como evidência.

Base consultada: main `b7117ef246bea32e92d57257ccf3529ac15a3ecb`
de `SamAlencar/vtx-core`. PR aberto no início: só o #610
(formulários de concepção em etapas), sem duplicação desta tarefa.

## Aceite e onde está demonstrado

| Critério do SOP | Onde | Demonstração |
|---|---|---|
| Etapas com dono, entrada, saída e portão | §2 | tabela 0–7, incl. concepção de UI 1.5 e revisão 5.5 |
| Passagem por artefato, DoR e DoD | §1, §3 | regra de handoff e devolução por entrada incompleta |
| QA distinto do revisor independente | §2 | QA verifica aceite; revisor dá veredito na HEAD exata |
| Produtor não integra o próprio PR | §1, §2, §8 | verificador autorizado mescla na fase atual |
| Contrato entre fatias com dono | §3.1 | representação única, isolamento transversal, formas |
| Checklist de revisão | §3.2 | itens do piloto VTX-051 |
| Reuso da base declarado no PR | §3.3 | declaração com caminho de cada item |
| Registro de frequência de acesso | §3.4 | `registro/frequencia-acesso/AAAA-MM.jsonl` (VTX-076) |
| Coordenação e WIP | §4 | no máximo 1 tarefa ativa por agente |
| Escalação ao Samuel | §5 | escopo, produção, custo, dado sensível, bloqueio |
| Exemplo e checklist do Orquestrador | §6, §7 | exemplo curto e portões conferíveis |

O documento já tinha sido mesclado e revisado (PR #220, HEAD
revisada `51b857184a60f1589baccfdc5a290283710678a4`, CI 12/12) e
recebeu os ajustes da retrospectiva do piloto VTX-051 (VTX-052) e a
obrigação de frequência de acesso (VTX-076), todos com testes de
contrato em `tests/test_fluxo_entre_agentes.py`. A operação real
das frentes em 2026-12-14 a 2026-12-16 seguiu este SOP (produtor e
revisor distintos, veredito na HEAD exata, merge só com CI verde).

## Exercício sintético ponta a ponta

Cenário fictício, sem dado real: pedido "relatório de estoque para
loja fictícia".

1. Triagem (Orquestrador): tipo sistema web, fluxo escolhido,
   ficha salva como artefato.
2. Requisitos (Produto): PRD com critérios de aceite; escopo
   aprovado pelo Samuel fictício do exercício.
3. Arquitetura/Planejamento: ADR e issues pequenas, cada uma
   cabendo em 1 PR; contrato entre fatias com dono nomeado antes
   do despacho paralelo (representação única de "item de estoque",
   isolamento por loja, forma de antes/depois).
4. Implementação (Dev): primeira entrega devolvida na passagem —
   entrada incompleta (critério de aceite sem unidade de medida);
   devolução com pergunta específica, sem adivinhar requisito
   (§3). Segunda entrega com testes e CI verde.
5. QA: reprova por falta de teste de tentativa cruzada entre
   lojas; Dev corrige; QA aprova os critérios de aceite.
6. Revisão independente (sessão diferente da produtora): confere
   aceite, evidência e checklist §3.2; veredito aprovado na HEAD
   exata; produtor não mescla.
7. Publicação: só após aprovação do Samuel; retrospectiva com no
   máximo 3 ajustes, cada um virando tarefa ou PR.
8. Limite de retrabalho: se a issue voltasse uma terceira vez, o
   Orquestrador escalaria ao Samuel ou ao Arquiteto (§3), em vez
   de abrir um quarto ciclo silencioso.

Resultado do exercício: cada passagem citou artefato, o que foi
feito, o que faltava e dúvidas; nenhum portão foi pulado e nenhum
papel aprovou o próprio trabalho.

## Reverificação administrativa (somente leitura)

Em 2026-12-16, pela API do helper, sem alterar configuração:

- `main.protected=true`, HEAD da main
  `b7117ef246bea32e92d57257ccf3529ac15a3ecb`.
- Ruleset `29515867` (`Proteção da main`), enforcement `active`,
  aplicado a `refs/heads/main`.
- Regras: bloqueio de exclusão e non-fast-forward; PR obrigatório;
  checks obrigatórios `unittest`, `lint-python`, `qualidade` e
  `ci-required`.
- Lacunas que seguem abertas (VTX-250):
  `required_approving_review_count=0` e
  `required_review_thread_resolution=false`.
- Nenhum push direto foi ensaiado; nenhuma recusa é alegada.
- Nenhuma configuração administrativa, conta, permissão ou
  auto-merge foi alterado nesta entrega.

## Verificação desta entrega

- `tests/test_fluxo_entre_agentes.py`: testes de contrato do SOP
  e do fechamento (limites VTX-227/VTX-250 preservados, status
  reconciliado no mestre e no diário).
- ROADMAP regenerado somente por `scripts/gerar_roadmap.py`
  (38 para 37 tarefas pendentes); paridade do gerador conferida
  contra a main antes da alteração.
- Registro de frequência de acesso do produtor acrescentado em
  `registro/frequencia-acesso/2026-12.jsonl`.
- Produtor não mescla nem revisa o próprio PR; aguardar CI
  integral e revisão independente na HEAD exata.
