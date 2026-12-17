# Evidência — VTX-093: métricas, custos e alertas

Data: 2026-12-17. Produtor: subagente de Devi (a frente ChatGPT da
VTX-093 recusou repetidamente; área disjunta das frentes
VTX-118/160/285/152 e dos PRs abertos do vtx-core). Somente dado
sintético; sem A2 novo, custo, publicação, segredo ou dado real.
Produtor não mescla nem revisa o próprio PR.

## Aceite

Backlog mestre (`backlog/projeto.yaml`, main `256367c6`): VTX-093,
"Interface web: métricas, custos e alertas", fase F11, entregável
`vtx-acompanhamento/web/`, notas "Vazão, lead time, retrabalho, CI,
cota de tokens, planos ativos", dependências VTX-091 (parcial
nomeada), VTX-092 (concluída) e VTX-118 (implementação mesclada no
acompanhamento, reconciliação parcial nomeada em PR próprio).

## Entrega

- Implementação: `SamAlencar/vtx-acompanhamento` PR #15, branch
  `feat/vtx-093-metricas-custos-alertas`, HEAD do produtor
  `8508e4219f8d5275652de27575a2b72a153244af` sobre a main
  `ff643832` (VTX-118 mesclada, aba de conexões preservada; HEAD do
  produtor `3b96f1c6` mais correção do revisor no comando de build do
  `web/README.md`, travada por teste), CI
  `preview-and-generator-tests` **success** nessa HEAD final exata,
  veredito da revisão independente e merge `1c0180d3` no
  acompanhamento (merged=true confirmado).
- Aba **Métricas, custos e alertas**, distinta da aba de uso de
  recursos da VTX-076: cartões de vazão média semanal, lead time
  mediano (mediana das medianas semanais ponderada por PRs,
  aproximação declarada) com p85 máximo, retrabalho, sucesso de
  CI, custo no período, cota de tokens global e planos ativos;
  série semanal, custos/tokens por projeto e planos com
  renovação/estado; filtro por projeto.
- Alertas derivados dos limiares declarados na fonte: CI abaixo,
  retrabalho acima, lead p85 acima, custo semanal de projeto
  acima, cota em atenção/crítica e plano ativo renovando na
  janela declarada (crítico se vencido), com filtro por
  severidade. Somente leitura: nenhum alerta executa ação.
- Fixture sintética `data/metricas-operacionais.synthetic.json`
  (projetos `demo-*`), contrato
  `docs/contrato-metricas-custos-alertas.md` e evidência
  `docs/evidencias/vtx-093-metricas-custos-alertas-2026-12-17.md`
  no repositório de acompanhamento. Validação fail-closed com
  chaves exatas e projeto real recusado nesta etapa.

## Evidência executada

- `node --check` nos dois módulos novos: OK.
- `node --test tests/metricas-operacionais.test.mjs`: 5/5
  (agregados conferidos: 36 tarefas, vazão 12/semana, retrabalho
  25%, CI 226/246, custo R$ 2.381,50, cota 86,5%, 2 planos
  R$ 360/mês; alertas por limiar; cota crítica e plano vencido;
  20 casos fail-closed; recorte vazio sem métrica inventada).
- Node vizinhos (uso de recursos, aprovações, conexões) + novos:
  28/28. Suíte Python completa do acompanhamento: 78/78 local.
- Simulação de renderização com DOM mínimo e `fetch` da fixture:
  cartões e 4 alertas renderizados.
- CI do PR #15 verde na HEAD exata do produtor.
- Ruff local: não instalado neste ambiente (declarado); o CI do
  vtx-core valida lint e testes deste PR de reconciliação.
- ROADMAP: paridade byte a byte do gerador oficial conferida
  contra a main antes da mudança (36 pendentes); regenerado pelo
  gerador neste PR (36 → 35 pendentes).

## Declaração de reuso

Reaproveita a estrutura de abas, o padrão lógica-pura + testes
Node e o DOM seguro das abas de métricas de uso (VTX-076),
aprovações (VTX-092) e conexões (VTX-118), e a fronteira
somente-leitura da VTX-096. A definição de vazão segue a métrica
declarada por Samuel: tarefas concluídas com evidência por
período, não merges. Nenhuma dependência nova, nenhum código
copiado de fora dos repositórios.

## Limites nomeados

- Publicação protegida e teste negativo sem login: VTX-096,
  parcial nomeada, dono Samuel. Esta entrega não publica nada.
- Fonte com dado real: só atrás do Access, gerada das fontes
  oficiais (backlog/diários, PRs, CI, custos/planos, cota);
  nesta etapa, somente fixture sintética, como determinado no
  despacho.
- VTX-091 segue parcial nomeada (fonte operacional real de
  atividade/handoffs) e a reconciliação da VTX-118 segue parcial
  nomeada em PR próprio; esta aba não duplica nenhuma das duas.
- Custo mensal de plano ativo não é somado ao custo semanal já
  incorrido; cota de tokens é global e não é repartida pelo
  filtro de projeto. As fontes oficiais continuam sendo a fonte
  da verdade; a tela é leitura agregada.
