# Evidência VTX-165 — métricas de produto SaaS (2026-12-16)

## Aceite do mestre

Eventos e painel das métricas do briefing com ferramenta
grátis/auto-hospedada, sem dados pessoais; aceite: plano de eventos e
consultas. Dependências VTX-022 e VTX-149 concluídas na main. A
A2-2026-002 mantinha a VTX-165 aguardando; Samuel a liberou em
2026-12-16 09:11 (supersede essa parte da A2-2026-002; VTX-158/160/
161/162 seguem aguardando), autorizando ressincronizar o PR #549,
corrigir o CI, revisar na HEAD final e mesclar.

## Entrega

- `knowledge/operacao/metricas-produto-saas.md`: plano de eventos
  fechado (7 tipos), tabela `eventos_produto`, definições de pagantes,
  novos pagantes, cancelamentos, churn, MRR, ARPA, receita, pagamentos
  falhos, custo de IA por projeto, margem após IA e razão
  custo/receita, consultas Postgres de referência, reconciliação com o
  gateway e checklist de adoção. Ferramenta: consultas no Postgres que
  o produto já usa; painel visual é decisão separada, nada contratado.
- `core/metricas_saas.py`: política pura fail-closed com as mesmas
  definições — recusa tipo fora do plano, campo desconhecido ou
  pessoal (sem ecoar o valor), valor não inteiro/negativo, assinatura
  paga com valor zero, timestamp sem UTC/Z e `evento_id` duplicado;
  taxa sem denominador é `None`, nunca zero inventado.
- `tests/test_metricas_produto_saas.py`: 15 testes sintéticos (cenário
  completo com 2 pagantes no início, 1 cancelamento, churn 1/2, MRR e
  receita de 19.800 centavos, custo de IA de 1.200 centavos em 2
  projetos; período meio-aberto; cancelamento de não pagante fora do
  churn; troca de plano atualizando o MRR; validações fail-closed;
  contrato do documento, INDEX e roteamento).
- INDEX item 121 e entrada/intenção em `knowledge/roteamento.json`;
  registro completo em `knowledge/catalogo.yaml` com evidência formal
  (134 registros, 54 completos, 80 pendentes, 0 sem registro;
  contagens dos testes VTX-300 atualizadas sem promover nenhum
  registro pendente).

## Verificação

Revisor corrigiu o CI vermelho da HEAD anterior (3 erros de ruff em
`core/metricas_saas.py`/`tests/test_metricas_produto_saas.py` e o
documento novo sem registro no catálogo), completou a consulta SQL de
cancelamentos/churn e a coluna `moeda` no documento, e ressincronizou
contra a main vigente. Testes novos e validador do catálogo verdes
localmente a partir dos arquivos obtidos pela API; suíte completa,
ruff e lint de Markdown pelo CI na HEAD final do PR. ROADMAP
regenerado somente pelo gerador oficial `scripts/gerar_roadmap.py` no
mesmo diff.

## Limites

Nenhuma tabela, painel, conta ou ferramenta foi criada e nenhum número
real de pagantes, churn ou custo é afirmado: eventos de produção e a
primeira série histórica nascem no produto adotante, com a medição da
VTX-149 e as assinaturas da VTX-155 como fontes. Churn de receita só
entra com histórico real e definição própria. Sem custo,
conta, segredo, dado pessoal ou publicação.
